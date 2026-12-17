#!/usr/bin/env python3
"""Extend retro/facts/ISRG.json with 2014-2017 (filings accepted 2013-12-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_isrg.py and gen_isrg_1013.py: each raw figure is read from its own labelled row of a named table of
its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1035267 <dir>
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2013-12-01 --to 2018-01-01 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/isrg/gen_isrg_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/ISRG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_isrg_1417.json

--facts-in is the 2008-2013 sheet gen_isrg_1013.py writes (default: retro/facts/ISRG.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "ISRG 2014-2017". Later batches append with their own generator (gen_isrg_1821.py
and on), asserting every fact written here unchanged.
"""
import argparse
import copy
import datetime as dt
import glob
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1035267
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ISRG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ISRG.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) <= "2013-12-31", "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]*\.?\d+\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, n=None, nth=1, keep_pct=False):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor`, whose other cells are numbers (footnote markers dropped); returns (numbers, the row's text)."""
    lines = text(p)[1]
    i = 0 if anchor is None else next(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        rest = [c for c in cs[1:] if c and not re.fullmatch(r"\(\d\)", c)]
        if re.fullmatch(label, cs[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest if keep_pct or not c.endswith("%")]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0) or day not in TDAYS:
        day = min(d for d in TDAYS if d > day)
    return day, t


def filed(acc):
    d, t = pub(acc)
    when = ("after the close" if (t.hour, t.minute) >= (16, 0) else "before the open" if (t.hour, t.minute) < (9, 30)
            else "during the session")
    return f"accepted {t.strftime('%Y-%m-%d %H:%M')} ET, {when}" + (f"; counts from {d}, public before the open of that day" if d != t.date().isoformat() else "")


def url(acc):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt"


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
mgn = lambda a, b: round(a / b * 100, 2)


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
mgn = lambda a, b: round(a / b * 100, 2)

# ── sources: the FY2013-FY2016 10-Ks, the Q4 2013 to Q3 2017 earnings releases (the Q1 2014 8-K also files the call transcript,
# exhibit 99.3), the preliminary-results 8-Ks, the repurchase 8-Ks and the three-for-one split 8-Ks; ids continue the 2008-2013
# sheet's (IS1-IS44), in order of publication ──
TENK = {2013: "0001035267-14-000009", 2014: "0001035267-15-000014", 2015: "0001035267-16-000130", 2016: "0001035267-17-000021"}
REL = {"Q4 2013": "0001035267-14-000006", "Q1 2014": "0001035267-14-000043", "Q2 2014": "0001035267-14-000069",
       "Q3 2014": "0001035267-14-000101", "Q4 2014": "0001035267-15-000005", "Q1 2015": "0001035267-15-000034",
       "Q2 2015": "0001035267-15-000068", "Q3 2015": "0001035267-15-000102", "Q4 2015": "0001035267-16-000121",
       "Q1 2016": "0001035267-16-000173", "Q2 2016": "0001035267-16-000213", "Q3 2016": "0001035267-16-000237",
       "Q4 2016": "0001035267-17-000007", "Q1 2017": "0001035267-17-000060", "Q2 2017": "0001035267-17-000097",
       "Q3 2017": "0001035267-17-000139"}
PRELIM = {"Q4 2013": "0001035267-14-000003", "Q1 2014": "0001035267-14-000037", "Q4 2014": "0001035267-15-000002",
          "Q4 2015": "0001035267-16-000119", "Q4 2016": "0001035267-17-000004"}
BUYBACKS = {"0001035267-14-000060": "2014-05-02", "0001035267-15-000012": "2015-02-02", "0001035267-16-000248": "2016-12-13",
            "0001035267-17-000169": "2017-12-07"}
SPLIT8K, SPLITVOTE = "0001035267-17-000116", "0001035267-17-000136"
SID = {}
sources = f["sources"]
n0 = len(sources)
assert n0 == 44 and list(sources) == [f"IS{i}" for i in range(1, 45)], "the 2008-2013 sheet's sources IS1-IS44"
SRC = []
for q, acc in REL.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
                f"{q} print: revenue by product line, the unaudited consolidated statements of income" +
                (", the year's actuals" if q.startswith("Q4") else "") +
                ("; the conference call transcript (exhibit 99.3): the 2014 procedure growth estimate" if q == "Q1 2014" else "") +
                ("; the $2.0 billion accelerated share repurchase (text only)" if q == "Q4 2016" else "")))
for y, acc in TENK.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. FY{y} 10-K",
                f"history vintage: Item 6 (revenue, diluted EPS and shares, {y - 4}-{y}), the statements of income and cash flows, "
                f"the MD&A revenue table"))
for q, acc in PRELIM.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {ROWS[acc][0]} (exhibit 99.1, preliminary {q} results)",
                f"the {q} revenue estimate (a guide for the quarter just ended)" +
                ("; the next year's procedure growth estimate (display only)" if q.startswith("Q4") and q != "Q4 2013" else "")))
for acc, d in BUYBACKS.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {d} (share repurchase)", "a repurchase program (text only)"))
SRC.append((SPLIT8K, "Intuitive Surgical, Inc. 8-K of 2017-08-11 (exhibit 99.1, three-for-one stock split)",
            "the three-for-one split: approved by the Board, subject to the stockholders' approval, split-adjusted trading from 2017-10-06"))
SRC.append((SPLITVOTE, "Intuitive Surgical, Inc. 8-K of 2017-09-25 (Item 5.07, special meeting of stockholders)",
            "the stockholders' approval of the amendment effecting the three-for-one split"))
for acc, title, sup in sorted(SRC, key=lambda s: (pub(s[0])[1], s[0])):
    sid = f"IS{len(sources) + 1}"
    d, _ = pub(acc)
    assert START <= d <= CUT, (acc, d)
    sources[sid] = {"published": d, "filed": filed(acc), "title": title, "url": url(acc), "supports": sup}
    SID[acc] = sid

# ── history vintages: the FY2013-FY2016 10-Ks; each year from the latest filing that reports it, the years Item 6 no longer prints
# carried from the latest earlier vintage; the ten fiscal years to the latest one (FY2004 and the FY2003 loss note leave with the
# FY2014 10-K); FY2012 and FY2013 at the company's figures excluding the one-time tax benefits (the Q4 2013 release, the first filing
# that prints them: the ACN rule) ──
P = {y: path(TENK[y], "10-K__*.rows.txt") for y in TENK}
P13 = path(REL["Q4 2013"], "EX-99.1*.rows.txt")
I6 = r"^ITEM 6"
ADJ_Q = quote(P13, "Net income for the years ended December 31, 2013 and 2012, included one-time tax benefits of $34 million and $47 "
                   "million, respectively, associated with various items, including the expiration of the statutes of limitations in "
                   "multiple jurisdictions. Excluding these one-time benefits, net income and earnings per share for the years ended "
                   "December 31, 2013 and 2012, would have been $637 million, or $15.88 per share and $610 million, or $14.84 per share, "
                   "respectively.")
ADJ = {"2013": 15.88, "2012": 14.84}
ADJ_NOTE = (f"FY12 $14.84 and FY13 $15.88 are the company's figures excluding only the one-time tax benefits ({SID[REL['Q4 2013']]}, "
            f"the Q4 2013 release, the first filing that prints a year excluding only one-offs: the ACN rule; GAAP $15.98 and $16.73)")
BIZ = ("Intuitive designs, manufactures and markets da Vinci Surgical Systems and related instruments and accessories, which taken "
       "together, are advanced surgical systems that we consider an advanced generation of surgery.")
RISK = "ECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR COMPANY."
DIV_Q = ("We have never declared or paid any cash dividends on our common stock. We intend to retain earnings for use in the "
         "operation and expansion of our business.")
CLOUD15 = ("In April 2015, the FASB issued ASU No. 2015-05, Customer’s Accounting of Fees Paid in Cloud Computing Arrangement,")
CLOUDY15 = "advising our customers to inspect the drapes for cloudy or waxy appearances"
CLIMATE = "changes in political climate"
vintages = f["history_vintages"]
assert [v["published"] for v in vintages][-1] == "2013-02-05", "the 2008-2013 sheet's last vintage is the FY2012 10-K"
gaap = dict(vintages[-1]["eps_normalized"])            # the GAAP figures each 10-K reprints (2012: $15.98)
for y in (2013, 2014, 2015, 2016):
    p = P[y]
    # the FY2016 10-K's statement of income carries no title row in its text: it is the table after the balance sheet
    st = r"^CONSOLIDATED STATEMENTS OF INCOME$" if y < 2016 else r"^Total liabilities and stockholders’ equity \|"
    rev, rr = row(p, r"Revenue", I6)
    eps, er = row(p, r"Diluted", I6, nth=1)
    sh, sr = row(p, r"Diluted", I6, nth=2)
    yrs = list(range(y, y - 5, -1))
    assert len(rev) == len(eps) == len(sh) == 5 and all(e > 0 for e in eps)
    rows = [rr, er, sr]
    srev, srr = row(p, r"Total revenue", st)
    oi, oir = row(p, r"Income from operations", st)
    pti, ptr = row(p, r"Income before taxes", st)
    tax, txr = row(p, r"Income tax expense", st)
    ocf, ocr = row(p, r"Net cash provided by operating activities\.?", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap, cpr = row(p, r"Purchase of property.*", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    assert srev[0] == rev[0], (y, srev, rev)
    rows += [srr, oir, ptr, txr, ocr, cpr]
    TAB = r"summarizes our revenue"
    ia, ir = row(p, r"Instruments and accessories", TAB)
    sy, syr = row(p, r"Systems", TAB)
    sv, svr = row(p, r"Services?", TAB)
    assert round(ia[0] + sy[0] + sv[0], 1) == round(srev[0], 1), (y, "the product lines must add to total revenue")
    rows += [ir, syr, svr]
    div = quote(p, DIV_Q)
    low = text(p)[0].lower()
    assert "cyclical" not in low
    for w in ("e-commerce", "ecommerce", "electronic commerce", "streaming", "greenhouse", "oil and gas", "petroleum", "fossil",
              "carbon", "reserves of oil", "refiner", "refining"):
        assert w not in low, (y, w)
    assert low.count("climate") == 1 and CLIMATE in text(p)[0], (y, "the one 'climate' is the political climate")
    if y == 2015:
        assert low.count("cloud") == 5
        cloud_note = (f"the FY{y} 10-K does not name cloud computing as a market or a competitor: the word 'cloud' occurs only in an "
                      f"accounting standard's title ('{quote(p, CLOUD15)}') and its guidance, and as a drape's appearance ('"
                      f"{quote(p, CLOUDY15)}')")
    else:
        assert "cloud" not in low
        cloud_note = f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)"
    theme_note = (f"the FY{y} 10-K names no e-commerce, online retail, streaming, oil, gas, refining or greenhouse gas (asserted), and "
                  f"its one 'climate' is '{quote(p, CLIMATE)}' (its operations outside the U.S.)")
    why = (f"'{quote(p, BIZ)}' The economic risk factor: '{quote(p, RISK)}' (the word 'cyclical' does not occur in this 10-K)")
    prev = vintages[-1]                                   # the latest earlier vintage
    keep = list(range(y - 9, y + 1))                      # the ten fiscal years to the latest one
    carried = [yy for yy in keep if yy not in yrs]
    for yy in yrs:                                        # a year this 10-K reprints: the same GAAP figure, to its rounding
        if str(yy) in gaap:
            assert eps[yrs.index(yy)] == gaap[str(yy)], (y, yy, "a restated EPS: decide an encoding first")
            assert abs(round(rev[yrs.index(yy)] / 1e3, 6) - prev["revenue_usd_b"][str(yy)]) < 0.00006, (y, yy, "a restated revenue")
            assert abs(sh[yrs.index(yy)] - prev["diluted_shares_m"][str(yy)]) < 0.06, (y, yy, "restated shares")
        gaap[str(yy)] = eps[yrs.index(yy)]
    eps_n = {str(yy): (ADJ.get(str(yy), eps[yrs.index(yy)]) if yy in yrs else prev["eps_normalized"][str(yy)]) for yy in keep}
    rev_n = {str(yy): (round(rev[yrs.index(yy)] / 1e3, 6) if yy in yrs else prev["revenue_usd_b"][str(yy)]) for yy in keep}
    sh_n = {str(yy): (round(sh[yrs.index(yy)], 3) if yy in yrs else prev["diluted_shares_m"][str(yy)]) for yy in keep}
    for yy in carried:
        assert str(yy) in prev["eps_normalized"], (y, yy)
    cf = (f"; {', '.join(str(c) for c in carried)} carried from the latest earlier vintage ({prev['sources'][0]}, the FY"
          f"{prev['fy_label'][2:]} 10-K's own figures, or the figures it carried)" if carried else "")
    oo = {2014: ("FY14 kept at GAAP $11.11 with its $82.4M of product liability litigation charges and the Q4 release's $20M of "
                 "income tax reserve releases (each under half of the year's $418.8M; the company's non-GAAP EPS also removes "
                 "share-based compensation and intangible amortization, which recur)"),
          2015: ("FY15 kept at GAAP $15.54 with its $13.2M of litigation charges and its discrete tax benefits ($8M in Q2, $29M in "
                 "Q3; each under half of the year's $588.8M)"),
          2016: ("FY16 kept at GAAP $18.73 with its $12.1M of net litigation charges, the $7.1M medical device excise tax refund and "
                 "Q3's $15.8M one-time tax benefit (each under half of the year's $735.9M)")}
    v = {"published": pub(TENK[y])[0], "sources": [SID[TENK[y]]], "company": "Intuitive Surgical, Inc.", "exchange": "NASDAQ",
         "business_line": "da Vinci Surgical Systems, instruments and accessories, and service",
         "eps_normalized": eps_n}
    if 2004 in keep:
        v["eps_first_excluded"] = prev["eps_first_excluded"]
    v.update({"revenue_usd_b": rev_n, "diluted_shares_m": sh_n,
              "carried_from": {str(c): prev["carried_from"].get(str(c), prev["sources"][0]) for c in carried},
              "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it, but where a filing prints a year "
                                "excluding only one-offs (the ACN rule): the releases' non-GAAP measures (" +
                                ("2006 and Q1 2007" if y == 2013 else "2006, Q1 2007, and from Q2 2014") +
                                ") remove share-based compensation" + (", which recurs" if y == 2013 else
                                " and intangible amortization, which recur") + " (the AVGO, PFE, V and AMGN rule); " + ADJ_NOTE + (f"; FY05 kept at $2.51 with its $22.2M one-time deferred tax benefit "
                                "(the mirror test not met)" + (", FY04 with its $1.1M Goleta charges; FY2004-FY2005" if 2004 in keep else
                                "; FY2005") + " taxed at little or nothing, fully taxed from 2006, as published" if 2005 in keep else "") +
                                "".join(f"; {oo[k]}" for k in sorted(oo) if k <= y) + cf +
                                ("; the ten fiscal years to the latest one (FY04 and the FY03 loss note leave with this 10-K)"
                                 if y == 2014 else "")),
              "fy_label": f"FY{y % 100:02d}",
              "prev_fy_op_margin": mgn(oi[0], srev[0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations on revenue, as reported",
              "prev_fy_pretax_margin": mgn(pti[0], srev[0]),
              "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before taxes on revenue, as reported",
              "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"FY{y % 100:02d} income tax expense on income before taxes",
              "prev_fy_sales_growth": pct(rev[0], rev[1]), "prev_fy_ia_growth": pct(ia[0], ia[1]),
              "prev_fy_sys_growth": pct(sy[0], sy[1]),
              "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}' ({SID[TENK[y]]})",
              "groups": [["Instruments and accessories", ia[0], pct(ia[0], ia[1])], ["Systems", sy[0], pct(sy[0], sy[1])],
                         ["Services", sv[0], pct(sv[0], sv[1])]],
              "groups_basis": f"{y} revenue by product line (USD millions, the MD&A table)",
              "why": why, "ocf_b": round(ocf[0] / 1e3, 3), "capex_b": round(-cap[0] / 1e3, 3),
              "fcf_b": round((ocf[0] + cap[0]) / 1e3, 3), "fcf_label": f"FY{y % 100:02d}",
              "capex_label": cells(cpr)[0],
              "cash_return_text": "no repurchase program", "pe_window_start": "2004-01-01",
              "cloud_note": cloud_note, "theme_note": theme_note, "rows": rows})
    if not v["carried_from"]:
        del v["carried_from"]
    vintages.append(v)

# ── prints: each against the year-ago quarter in the release's own columns (this quarter, the prior quarter, the year-ago one) ──
STMT = r"STATEMENTS OF INCOME"
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
prints = f["prints"]
assert [p["quarter"] for p in prints][-1] == "Q3 2013"
NOTES = {
    "Q1 2014": [("the release: '", "Revenue reflects a reduction of first quarter of 2014 system revenue by approximately $24 million as "
                 "well as instrument and accessory revenue by $2 million associated with a customer trade-out program for the newly "
                 "launched da Vinci® Xi™ Surgical System.", "' (a deferral of revenue, as reported: the 2009 Si reading); and '"),
                ("", "First quarter 2014 net income, including the $67 million litigation accrual and reflecting the $26 million revenue "
                 "deferral associated with the da Vinci Xi customer trade-out program, was $44 million, or $1.13 per diluted share,",
                 "' (EPS as reported)")],
    "Q2 2014": [("'", "Non-GAAP revenue excludes $6 million of net revenue associated with da Vinci Xi trade-out offers.",
                 "' (GAAP revenue as reported; the non-GAAP figures also remove share-based compensation and intangible amortization, "
                 "which recur)")],
    "Q4 2014": [("'", "Net income for the fourth quarter of 2014 included $20 million of income tax reserve releases.", "' (EPS as reported)")],
    "Q2 2015": [("'", "Second quarter 2015 GAAP and non-GAAP* net income benefited from $8 million of discrete income tax items.",
                 "' (EPS as reported)")],
    "Q3 2015": [("'", "Third quarter 2015 GAAP and non-GAAP* net income benefited by approximately $29 million, or $0.77 per diluted "
                 "share, relating to certain tax benefits recorded during the quarter.", "' (EPS as reported)")],
    "Q3 2016": [("'", "quarter 2016 GAAP and non-GAAP* net income benefited from a $7 million pre-tax refund of previously paid Medical "
                 "Device Excise Tax and $16 million, or $0.40 per share, relating to certain tax benefits.", "' (EPS as reported)")],
    "Q1 2017": [("'", "First quarter 2017 GAAP net income benefited from the adoption of a new accounting standard which required that $33 "
                 "million, or $0.85 per share, of excess tax benefits related to employee share-based compensation awards be recorded "
                 "as a component of income tax expense.", "' (EPS as reported: the excess tax benefits recur with every vesting)")],
    "Q2 2017": [("'", "Second quarter 2017 GAAP net income benefited from the adoption of a new accounting standard in first quarter of "
                 "2017, which required that $30.6 million, or $0.80 per share, of excess tax benefits related to employee share-based "
                 "compensation awards be recorded as a component of income tax expense.", "' (EPS as reported)")],
    "Q3 2017": [("'", "Third quarter 2017 GAAP and non-GAAP* net income benefited from $68 million, or $0.59 per diluted share, related to "
                 "certain tax benefits recorded during the quarter.", "' (EPS as reported); the release's figures are after the "
                 "three-for-one split ('"),
                ("", "All share and per share information have been retroactively adjusted to reflect the stock split.", "')")],
}
for q, acc in REL.items():
    p = path(acc, "EX-99.1*.rows.txt")
    take = lambda lab, nth=1: row(p, lab, STMT, n=3, nth=nth)
    rev, rr = take(r"Total revenue( \(\d\))?")
    gp, gr = take(r"Gross profit( \(\d\))?")
    oi, orr = take(r"Income from operations( \(\d\))?")
    pti, pr = take(r"Income before (income )?taxes( \(\d\))?")
    eps, er = take(r"Diluted( \(\d\))?", 1)
    sh, sr = take(r"Diluted( \(\d\))?", 2)
    ia, ir = take(r"Instruments (&|and) [Aa]ccessories")
    sy, syr = take(r"Systems")
    c, cy = 0, 2
    raw = {"rev_m": rev[c], "rev_prior_m": rev[cy], "ia_m": ia[c], "ia_prior_m": ia[cy], "sys_m": sy[c], "sys_prior_m": sy[cy],
           "gp_m": gp[c], "gp_prior_m": gp[cy], "oi_m": oi[c], "oi_prior_m": oi[cy], "pti_m": pti[c], "pti_prior_m": pti[cy],
           "eps_q": eps[c], "eps_q_prior": eps[cy], "dil_sh_m": sh[c]}
    g, g0 = mgn(raw["gp_m"], raw["rev_m"]), mgn(raw["gp_prior_m"], raw["rev_prior_m"])
    m, m0 = mgn(raw["oi_m"], raw["rev_m"]), mgn(raw["oi_prior_m"], raw["rev_prior_m"])
    t, t0 = mgn(raw["pti_m"], raw["rev_m"]), mgn(raw["pti_prior_m"], raw["rev_prior_m"])
    fy, qq = int(q[3:]), int(q[1])
    d, tm = pub(acc)
    assert (tm.hour, tm.minute) >= (16, 0), (q, "every earnings 8-K of the range after the close")
    pr_ = {"quarter": q, "fy": fy, "q": qq, "source": SID[acc], "published": d, "release_time": filed(acc),
           "release": tm.date().isoformat(), "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 4),
           "sales_pct": pct(raw["rev_m"], raw["rev_prior_m"]), "ia_pct": pct(raw["ia_m"], raw["ia_prior_m"]),
           "sys_pct": pct(raw["sys_m"], raw["sys_prior_m"]), "gm": g, "gm_bp": round((g - g0) * 100, 1), "opm": m,
           "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1), "eps_q": raw["eps_q"],
           "eps_q_prior": raw["eps_q_prior"], "eps_pct": pct(raw["eps_q"], raw["eps_q_prior"]),
           "diluted_shares_m": raw["dil_sh_m"], "rows": [rr, gr, orr, pr, er, sr, ir, syr], "next_print": NEXT[q],
           "note": ("GAAP figures as the release reports them" + (" (it publishes no figure excluding a one-off)" if q in ("Q4 2013", "Q1 2014") else
                    " (its non-GAAP figures also remove share-based compensation and intangible amortization, which recur)") +
                    ", the year-ago quarter from its own column; instruments and accessories and systems from the statement of "
                    "income's product lines (USD millions)")}
    for pre, s, post in NOTES.get(q, []):
        pr_["note"] += ("; " if pre.startswith("'") or pre.startswith("the") else "") + pre + quote(p, s) + post
    if q in PRELIM:
        pr_["note"] += f"; the release reports revenue consistent with the preliminary 8-K ({SID[PRELIM[q]]})"
    if q.startswith("Q4"):
        yt = lambda lab, nth=1: row(p, lab, STMT, n=2, nth=nth)
        yrev, yr = yt(r"Total revenue( \(\d\))?")
        yoi, yor = yt(r"Income from operations( \(\d\))?")
        ypti, ypr = yt(r"Income before (income )?taxes( \(\d\))?")
        ytax, ytr = yt(r"Provision for income taxes( \(\d\))?|Income tax expense( \(\d\))?")
        yeps, yer = yt(r"Diluted( \(\d\))?", 1)
        ysh, ysr = yt(r"Diluted( \(\d\))?", 2)
        yia, yir = yt(r"Instruments (&|and) [Aa]ccessories")
        ysy, ysyr = yt(r"Systems")
        e = ADJ["2013"] if fy == 2013 else yeps[0]
        pr_["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": e,
                            "revenue_usd_b": round(yrev[0] / 1e3, 6),
                            "diluted_shares_m": round(ysh[0], 3), "op_margin": mgn(yoi[0], yrev[0]),
                            "pretax_margin": mgn(ypti[0], yrev[0]),
                            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes on revenue, as reported ({SID[acc]})",
                            "tax_rate": round(ytax[0] / ypti[0], 4),
                            "tax_note": f"FY{fy % 100:02d} income tax expense on income before taxes",
                            "sales_growth": pct(yrev[0], yrev[1]), "ia_growth": pct(yia[0], yia[1]), "sys_growth": pct(ysy[0], ysy[1]),
                            "normalization_note": (f"FY{fy % 100:02d} ${e:.2f} diluted, the {q} release's twelve-month statement (GAAP)"
                                                   if fy != 2013 else
                                                   f"FY13 $15.88, the {q} release's figure excluding only the one-time tax benefits "
                                                   f"(GAAP ${yeps[0]:.2f}, its twelve-month statement: the ACN rule), and FY12 $14.84 "
                                                   f"from the same release (GAAP $15.98): '{ADJ_Q}'"),
                            "rows": [yr, yor, ypr, ytr, yer, ysr, yir, ysyr]}
        if fy == 2013:
            assert yeps[0] == 16.73 and yeps[1] == 15.98
            pr_["fy_actual"]["restates"] = {"2012": ADJ["2012"]}
    prints.append(pr_)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each Q4 release lists for the year ──
p14, p15, p16 = (path(REL[q], "EX-99.1*.rows.txt") for q in ("Q4 2014", "Q4 2015", "Q4 2016"))
ni = {y: row(P[y], r"Net income( \(1\))?", I6)[0][0] for y in (2013, 2014, 2015, 2016)}
lit14, l14r = row(p14, r"Product liability litigation charges", r"Non-GAAP|NON-GAAP", nth=1)
lit16, l16r = row(p16, r"Litigation charges \(recoveries\)", r"Non-GAAP|NON-GAAP", nth=1)
otb16, o16r = row(p16, r"Income tax expense", r"^\(2\) Includes certain one-time tax benefits", n=2)   # the twelve months' footnote
f["one_off_tests"]["2013"] = {"source": SID[REL["Q4 2013"]], "charges_m": 0.0, "gains_m": 34.0, "net_income_m": ni[2013],
                              "quote": ADJ_Q, "note": "the company's figure excluding these benefits is used (FY13 $15.88)"}
f["one_off_tests"]["2014"] = {"source": SID[REL["Q4 2014"]], "charges_m": lit14[3], "gains_m": 20.0, "net_income_m": ni[2014],
                              "rows": [l14r], "quote": quote(p14, "Net income for the fourth quarter of 2014 included $20 million of "
                                                                  "income tax reserve releases."),
                              "note": "the pre-tax product liability litigation charges of the year (the release's reconciliation); "
                                      "the Xi trade-out deferrals were recognized within the year"}
f["one_off_tests"]["2015"] = {"source": SID[REL["Q4 2016"]], "charges_m": lit16[4], "gains_m": otb16[1], "net_income_m": ni[2015],
                              "rows": [l16r, o16r], "note": "the year's litigation charges (the Q4 2016 release's reconciliation, FY15 "
                                                            "column) and its certain one-time tax benefits (the same release's footnote)"}
f["one_off_tests"]["2016"] = {"source": SID[REL["Q4 2016"]], "charges_m": lit16[3], "gains_m": round(otb16[0] + 7.1, 1),   # with the $7.1M refund
                              "net_income_m": ni[2016], "rows": [l16r, o16r],
                              "note": "the year's net litigation charges, the certain one-time tax benefit and the $7.1M pre-tax "
                                      "medical device excise tax refund"}
for y in ("2013", "2014", "2015", "2016"):
    t = f["one_off_tests"][y]
    t["distorted"] = t["charges_m"] > t["net_income_m"] or t["gains_m"] > t["net_income_m"] - t["gains_m"]
    assert not t["distorted"], (y, t)

# ── guides: the preliminary-results 8-Ks' revenue estimates for the quarter just ended (the TMO and AMD rule, as the 8-Ks of
# 2009-01-07 and 2013-07-08 were read); the next year's procedure growth estimates (the January 8-Ks and the Q1 2014 call
# transcript) are a volume component, display only (the XOM production and NEM ounces rule); no filing gives a revenue, EPS or margin
# guide for a year in numbers ──
PQ = {"Q4 2013": ("The Company expects revenue for the fourth quarter of 2013 of approximately $576 million, down approximately 5% from "
                  "$609 million for the fourth quarter of 2012.", [-5, -5]),
      "Q1 2014": ("The Company anticipates revenue for the first quarter of 2014 to be approximately $465 million, down 24% compared "
                  "with $611 million for the first quarter of 2013.", [-24, -24]),
      "Q4 2014": ("The Company expects GAAP revenue for the fourth quarter of 2014 of approximately $605 million, up approximately 5% "
                  "from $576 million for the fourth quarter of 2013.", [5, 5]),
      "Q4 2015": ("The Company expects revenue for the fourth quarter of 2015 of approximately $677 million, an increase of "
                  "approximately 12% compared with $605 million for the fourth quarter of 2014.", [12, 12]),
      "Q4 2016": ("The Company expects revenue for the fourth quarter of 2016 of approximately $757 million, an increase of "
                  "approximately 12% compared with $677 million for the fourth quarter of 2015.", [12, 12])}
PROC = {"Q4 2014": (2015, "The Company expects 2015 procedure growth of approximately 7% to 10%.", [7, 10]),
        "Q4 2015": (2016, "The Company expects total da Vinci procedures to grow approximately 9% to 12% in 2016.", [9, 12]),
        "Q4 2016": (2017, "The Company expects total da Vinci procedures to grow approximately 9% to 12% in 2017.", [9, 12])}
for q, acc in PRELIM.items():
    pp = path(acc, "EX-99.1*.rows.txt")
    s, rng = PQ[q]
    doc = f"8-K of {ROWS[acc][0]}"
    basis = ("the preliminary revenue of the quarter just ended against the year-ago quarter, as stated (an estimate for a quarter just "
             "ended read as its guide: the TMO and AMD rule)")
    if q == "Q1 2014":
        basis += ("; GAAP, net of the da Vinci Xi trade-out deferral as reported ('" + quote(pp, "Excluding the impact of the trade-out "
                  "program, revenue would have been $491 million, a decrease of 20% compared with the prior year.") + "')")
    f["guides"].append({"fy": int(q[3:]), "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, s),
                        "q_rev_guide": [{"quarter": q, "pct": rng, "basis": basis}]})
    if q in PROC:
        y, s2, r2 = PROC[q]
        f["guides"].append({"fy": y, "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, s2),
                            "procedure_growth": r2})
tr = path(REL["Q1 2014"], "EX-99.3*.rows.txt")
f["guides"].append({"fy": 2014, "published": pub(REL["Q1 2014"])[0], "source": SID[REL["Q1 2014"]],
                    "doc": "Q1 2014 8-K (exhibit 99.3, the call transcript)",
                    "quote": quote(tr, "we are adjusting our 2014 procedure growth estimate to a range of between 2% and 8%."),
                    "procedure_growth": [2, 8],
                    "revenue_words": quote(tr, "Due to these factors affecting the capital side of our business, we will not be providing "
                                               "a revenue forecast at this time.")})
f["guides"].sort(key=lambda g: g["published"])
assert f["guides"][:len(old["guides"])] == old["guides"]

# ── capital return: the repurchase programs, text from their dates ──
BQ = {"0001035267-14-000060": ("EX-99.1*", "today announced that it has entered into an accelerated share repurchase program (the "
                               "\"ASR Program\") with Goldman, Sachs & Co., (\"Goldman\") pursuant to which Intuitive Surgical will "
                               "repurchase $1 billion of its common stock from Goldman."),
      "0001035267-15-000012": ("EX-99.1*", "today announced that its Board of Directors has authorized the Company to repurchase up to "
                               "$1.0 billion of the Company’s outstanding common stock."),
      "0001035267-16-000248": ("EX-99.1*", "today announced that its Board of Directors has increased the authorized amount available "
                               "under the Company’s share repurchase program to $3.0 billion."),
      REL["Q4 2016"]: ("EX-99.1*", "Intuitive Surgical has entered into an accelerated share repurchase program (the “ASR Program”) on "
                       "January 24, 2017, with Goldman, Sachs & Co. (“Goldman”) pursuant to which Intuitive Surgical will repurchase "
                       "$2.0 billion of its common stock from Goldman."),
      "0001035267-17-000169": ("8-K*", "On December 7, 2017, Intuitive Surgical, Inc. (“Intuitive”) completed its previously announced "
                               "accelerated share repurchase program (the “ASR Program”) to repurchase $2.0 billion of its common stock "
                               "with Goldman, Sachs & Co. (“Goldman”).")}
for acc, (pat, s) in sorted(BQ.items(), key=lambda kv: pub(kv[0])[0]):
    f["buyback_programs"].append({"published": pub(acc)[0], "source": SID[acc], "text": quote(path(acc, pat + ".rows.txt"), s)})

# ── the three-for-one split: Yahoo's factor of 2017-10-06, the first split-adjusted trading day the 8-K of 2017-08-11 names ──
sp = path(SPLIT8K, "EX-99.1*.rows.txt")
f["splits"].append({"effective": "2017-10-06", "ratio": 3.0, "source": SID[SPLIT8K], "published": pub(SPLIT8K)[0],
                    "quote": quote(sp, "each Intuitive stockholder of record at the close of business on the record date of September 29, "
                                       "2017, will receive two additional shares for every one share held on the record date, and trading "
                                       "will begin on a split-adjusted basis on October 6, 2017."),
                    "approved": {"source": SID[SPLITVOTE], "published": pub(SPLITVOTE)[0],
                                 "quote": quote(path(SPLITVOTE, "8-K*.rows.txt"), "Proposal No. 1 was approved.")},
                    "note": ("per-share facts published before the effective date are divided by 3 and share counts multiplied by 3 from "
                             "it (build_unp's on_basis)")})

# ── the listing: Nasdaq: ISRG on every date (each release) ──
for q, acc in REL.items():
    assert re.search(r"Intuitive Surgical, Inc\. \(NASDAQ: ISRG\)", text(path(acc, "EX-99.1*.rows.txt"))[0], re.I), q

# ── every earlier fact unchanged ──
for k in old:
    if k in ("sources", "history_vintages", "prints", "guides", "buyback_programs", "one_off_tests", "splits"):
        continue
    assert f[k] == old[k], k
for k in ("history_vintages", "prints", "guides", "buyback_programs", "splits"):
    assert f[k][:len(old[k])] == old[k], k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
for s in f["sources"].values():
    assert s["published"] <= CUT
f["_doc"] = old["_doc"].replace("and gen_isrg_1013.py (2010-2013)", "gen_isrg_1013.py (2010-2013) and gen_isrg_1417.py (2014-2017)")
assert f["_doc"] != old["_doc"]

out = A.out or os.path.join(REPO, "retro", "facts", "ISRG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_isrg_1417.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(f['sources'])} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {cl}")
for pr in prints[-16:]:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ia_pct"], pr["sys_pct"], pr["gm_bp"], pr["opm_bp"], pr["eps_q"], pr["eps_pct"],
          pr.get("fy_actual", {}).get("eps_normalized"))
for v in vintages[-4:]:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
