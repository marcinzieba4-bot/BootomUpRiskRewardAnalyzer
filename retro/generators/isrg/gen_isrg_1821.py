#!/usr/bin/env python3
"""Extend retro/facts/ISRG.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_isrg.py, gen_isrg_1013.py and gen_isrg_1417.py: each raw figure is read from its own labelled row of a named table of
its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1035267 <dir>
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2017-12-01 --to 2022-01-10 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/isrg/gen_isrg_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/ISRG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_isrg_1821.json

--facts-in is the 2008-2017 sheet gen_isrg_1417.py writes (default: retro/facts/ISRG.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "ISRG 2018-2021". Later batches append with their own generator (gen_isrg_2226.py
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1035267
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ISRG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ISRG.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) <= "2017-12-31", "--facts-in must be the 2008-2017 sheet"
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




def sent(p, prefix):
    """The sentence of filing p that starts with `prefix`, to its full stop (a stop followed by a digit is a decimal point)."""
    t = text(p)[0]
    i = t.index(prefix)
    stop = re.compile(r"(?<!\b[A-Z]\.[A-Z])\.(?=\s|$)")   # not the stop of an abbreviation such as U.S.
    m = stop.search(t, i + len(prefix) - 1)
    return quote(p, t[i:m.end()])


def split_basis(published):
    """The divisor that puts a per-share figure published on `published` on the 2017 split's basis (the 2021 split is the builder's)."""
    return 3.0 if published < "2017-10-06" else 1.0


# ── sources: the FY2017-FY2020 10-Ks, the Q4 2017 to Q3 2021 earnings releases, the preliminary-results 8-Ks (each January, and the
# 8-K of 2020-04-08 that withdraws the 2020 procedure guidance), the repurchase 8-K of 2019-02-01 and the 2021 three-for-one split
# 8-Ks; ids continue the 2008-2017 sheet's (IS1-IS75), in order of publication ──
TENK = {2017: "0001035267-18-000013", 2018: "0001035267-19-000012", 2019: "0001035267-20-000032", 2020: "0001035267-21-000028"}
REL = {"Q4 2017": "0001035267-18-000005", "Q1 2018": "0001035267-18-000046", "Q2 2018": "0001035267-18-000081",
       "Q3 2018": "0001035267-18-000123", "Q4 2018": "0001035267-19-000005", "Q1 2019": "0001035267-19-000036",
       "Q2 2019": "0001035267-19-000084", "Q3 2019": "0001035267-19-000137", "Q4 2019": "0001035267-20-000011",
       "Q1 2020": "0001035267-20-000073", "Q2 2020": "0001035267-20-000107", "Q3 2020": "0001035267-20-000163",
       "Q4 2020": "0001035267-21-000011", "Q1 2021": "0001035267-21-000063", "Q2 2021": "0001035267-21-000115",
       "Q3 2021": "0001035267-21-000174"}
PRELIM = {"Q4 2017": "0001035267-18-000003", "Q4 2018": "0001035267-19-000002", "Q4 2019": "0001035267-20-000003",
          "Q4 2020": "0001035267-21-000008"}
WITHDRAW = "0001035267-20-000071"
BUYBACKS = {"0001035267-19-000009": "2019-02-01"}
SPLIT8K, SPLITVOTE = "0001035267-21-000144", "0001035267-21-000170"
SID = {}
sources = f["sources"]
n0 = len(sources)
assert n0 == 75 and list(sources) == [f"IS{i}" for i in range(1, 76)], "the 2008-2017 sheet's sources IS1-IS75"
SRC = []
for q, acc in REL.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
                f"{q} print: revenue by product line, the unaudited consolidated statements of income" +
                (", the year's actuals and its listed items" if q.startswith("Q4") else "")))
for y, acc in TENK.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. FY{y} 10-K",
                f"history vintage: Item 6 (revenue, diluted EPS and shares, {y - 4}-{y}), the statements of income and cash flows, "
                f"the MD&A revenue table"))
for q, acc in PRELIM.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {ROWS[acc][0]} (exhibit 99.1, preliminary {q} results)",
                f"the {q} revenue estimate (a guide for the quarter just ended)" +
                ("; the next year's procedure growth estimate (display only)" if q != "Q4 2020" else "")))
SRC.append((WITHDRAW, f"Intuitive Surgical, Inc. 8-K of {ROWS[WITHDRAW][0]} (exhibit 99.1, preliminary first quarter 2020 results)",
            "the withdrawal of the full year 2020 financial and procedure guidance (no revenue figure for the quarter)"))
for acc, d in BUYBACKS.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {d} (Item 7.01, share repurchase program)", "a repurchase program (text only)"))
SRC.append((SPLIT8K, "Intuitive Surgical, Inc. 8-K of 2021-08-05 (exhibit 99.1, three-for-one stock split)",
            "the three-for-one split: approved by the Board, subject to the stockholders' approval, split-adjusted trading expected from "
            "2021-10-05"))
SRC.append((SPLITVOTE, "Intuitive Surgical, Inc. 8-K of 2021-09-23 (Item 5.07, special meeting of stockholders)",
            "the stockholders' approval of the amendment effecting the three-for-one split"))
for acc, title, sup in sorted(SRC, key=lambda s: (pub(s[0])[1], s[0])):
    sid = f"IS{len(sources) + 1}"
    d, _ = pub(acc)
    assert START <= d <= CUT, (acc, d)
    sources[sid] = {"published": d, "filed": filed(acc), "title": title, "url": url(acc), "supports": sup}
    SID[acc] = sid

# ── history vintages: the FY2017-FY2020 10-Ks; each year from the latest filing that reports it, the years Item 6 no longer prints
# carried from the latest earlier vintage with their own publication dates (eps_published, shares_published: build_unp's on_basis
# puts a figure published before the 2017-10-06 split on the split basis); the ten fiscal years to the latest one; FY2012 and FY2013
# at the company's figures excluding the one-time tax benefits (the Q4 2013 release, as decided in 2014-2017); the FY2018 10-K
# restates 2016 and 2017 for ASC 606 (the full retrospective method), 2014-2015 as first published (a seam) ──
P = {y: path(TENK[y], "10-K__*.rows.txt") for y in TENK}
I6 = r"^ITEM 6"
ADJ = {"2013": 15.88, "2012": 14.84}
ADJ_PUB = f["prints"][[p["quarter"] for p in f["prints"]].index("Q4 2013")]["published"]     # the Q4 2013 release (2014-01-24)
BIZ = {2017: ("Intuitive designs, manufactures, and markets da Vinci Surgical Systems and related instruments and accessories, which "
              "taken together, are advanced surgical systems that we consider an advanced generation of surgery."),
       2018: "Intuitive is committed to advancing patient care in surgery and other acute medical interventions.",
       2019: "Intuitive is committed to advancing patient care in surgery and other acute medical interventions.",
       2020: None}
RISK = {2017: "ECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR COMPANY.",
        2018: "ECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR COMPANY.",
        2019: "ECONOMIC CONDITIONS COULD HAVE A MATERIAL ADVERSE EFFECT ON OUR COMPANY.",
        2020: "ECONOMIC CONDITIONS COULD HAVE A MATERIAL ADVERSE EFFECT ON OUR COMPANY."}
DIV_Q = ("We have never declared or paid any cash dividends on our common stock. We intend to retain earnings for use in the "
         "operation and expansion of our business")
CLIMATE = "changes in political climate"
CLOUD_ASU = "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"
CLOUD20 = "The vast majority of our systems are connected to the Intuitive cloud to enable proactive monitoring and provide software updates."
CLIMATE20 = ("Moreover, global climate change could result in certain types of natural disasters occurring more frequently or with more "
             "intense effects.")
TAX_FN = ("Reflects the provisional estimated amounts recorded for the enactment of the 2017 Tax Act.")
ASC606 = ("Does not reflect the impact of the adoption of ASC Topic 606, Revenue from Contracts with Customers, effective January 1, 2018, "
          "using the full retrospective method, which restated fiscal years 2017 and 2016.")
vintages = f["history_vintages"]
assert [v["published"] for v in vintages][-1] == "2017-02-06", "the 2008-2017 sheet's last vintage is the FY2016 10-K"
gaap = {y: e / split_basis(vintages[-1]["published"]) for y, e in vintages[-1]["eps_normalized"].items()}  # on the 2017 split basis
gaap.update({"2012": 15.98 / 3, "2013": 16.73 / 3})       # the GAAP figures each 10-K reprints (Item 6), not the company's
RESTATED_606 = {2018: {"2016", "2017"}}                   # the FY2018 10-K's Item 6, restated for ASC 606 (its own footnote)
for y in (2017, 2018, 2019, 2020):
    p = P[y]
    st = r"^CONSOLIDATED STATEMENTS OF INCOME$"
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
    ocf, ocr = row(p, r"Net cash provided by operating activities( \(\d\))?", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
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
    for w in ("e-commerce", "ecommerce", "electronic commerce", "online retail", "streaming", "greenhouse", "oil and gas", "petroleum",
              "fossil", "carbon", "refiner", "refining", "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc"):
        assert w not in low, (y, w)
    assert CLIMATE in text(p)[0]
    if y < 2020:
        assert low.count("climate") == 1, (y, "the one 'climate' is the political climate")
        theme_note = (f"the FY{y} 10-K names no e-commerce, online retail, streaming, oil, gas, refining or greenhouse gas (asserted), and "
                      f"its one 'climate' is '{quote(p, CLIMATE)}' (its operations outside the U.S.)")
    else:
        assert low.count("climate") == 4
        theme_note = (f"the FY{y} 10-K names no e-commerce, online retail, streaming, oil, gas, refining or greenhouse gas (asserted); its "
                      f"'climate' is '{quote(p, CLIMATE)}' (its operations outside the U.S.), the global economic climate and, in its "
                      f"natural disasters risk factor, a physical risk to its California facilities: '{quote(p, CLIMATE20)}'")
    later_note = (f"the FY{y} 10-K names no electric vehicle, cryptocurrency, blockchain or digital currency (asserted)")
    if y == 2017:
        assert "cloud" not in low
        cloud_note = f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)"
    elif y < 2020:
        assert low.count("cloud") == 2
        cloud_note = (f"the FY{y} 10-K does not name cloud computing as a market or a competitor: the word 'cloud' occurs only in an "
                      f"accounting standard's title ('{quote(p, CLOUD_ASU)}', ASU No. 2018-15)")
    else:
        assert low.count("cloud") == 5
        cloud_note = (f"the FY{y} 10-K names the cloud only as Intuitive's own systems' connectivity ('{quote(p, CLOUD20)}'), its "
                      f"simulator and analytics and an accounting policy for hosting arrangements: no public cloud displacing a product "
                      f"Intuitive sells")
    if BIZ[y]:
        biz = quote(p, BIZ[y])
    else:
        biz = sent(p, "Intuitive is committed to advancing patient care")
    why = (f"'{biz}' The economic risk factor: '{quote(p, RISK[y])}' (the word 'cyclical' does not occur in this 10-K)")
    prev = vintages[-1]                                   # the latest earlier vintage
    keep = list(range(y - 9, y + 1))                      # the ten fiscal years to the latest one
    carried = [yy for yy in keep if yy not in yrs]
    for yy in yrs:                                        # a year this 10-K reprints: the same GAAP figure (split basis), to its rounding
        if str(yy) in gaap:
            if str(yy) in RESTATED_606.get(y, ()):
                assert eps[yrs.index(yy)] != round(gaap[str(yy)], 2), (y, yy, "the ASC 606 restatement")
            else:
                assert eps[yrs.index(yy)] == round(gaap[str(yy)], 2), (y, yy, eps[yrs.index(yy)], gaap[str(yy)], "a restated EPS")
                assert abs(round(rev[yrs.index(yy)] / 1e3, 6) - prev["revenue_usd_b"][str(yy)]) < 0.00006, (y, yy, "a restated revenue")
                assert abs(sh[yrs.index(yy)] - prev["diluted_shares_m"][str(yy)] * split_basis(prev.get("shares_published", {}).get(
                    str(yy), prev["published"]))) < 0.31, (y, yy, "restated shares")
        gaap[str(yy)] = eps[yrs.index(yy)]
    ppub = lambda d, yy: prev.get(d, {}).get(str(yy), prev["published"])
    eps_n, eps_p, sh_p = {}, {}, {}
    for yy in keep:
        k = str(yy)
        if k in ADJ:                                      # the company's figure from the Q4 2013 release, on its own date
            eps_n[k], eps_p[k] = ADJ[k], ADJ_PUB
        elif yy in yrs:
            eps_n[k] = eps[yrs.index(yy)]
        else:
            eps_n[k], eps_p[k] = prev["eps_normalized"][k], ppub("eps_published", yy)
        if yy not in yrs:
            sh_p[k] = ppub("shares_published", yy)
    eps_p = {k: d for k, d in eps_p.items() if d != pub(TENK[y])[0]}
    sh_p = {k: d for k, d in sh_p.items() if d != pub(TENK[y])[0]}
    rev_n = {str(yy): (round(rev[yrs.index(yy)] / 1e3, 6) if yy in yrs else prev["revenue_usd_b"][str(yy)]) for yy in keep}
    sh_n = {str(yy): (round(sh[yrs.index(yy)], 3) if yy in yrs else prev["diluted_shares_m"][str(yy)]) for yy in keep}
    for yy in carried:
        assert str(yy) in prev["eps_normalized"], (y, yy)
    cf = (f"; {', '.join(str(c) for c in carried)} carried from the latest earlier vintage ({prev['sources'][0]}, the FY"
          f"{prev['fy_label'][2:]} 10-K's own figures, or the figures it carried)" if carried else "")
    oo = {2017: ("FY17 kept at GAAP with the 2017 Tax Act's $317.8M one-time income tax expense and its $60.6M of certain one-time tax "
                 "benefits (each under half of the year's $660.0M; the releases give their per-share effects, never a year's EPS "
                 "without them)"),
          2018: ("FY18 kept at GAAP $9.49 with its $45.2M of litigation charges, the $25.2M Intuitive Foundation contribution and $7.1M "
                 "of certain one-time tax benefits (each under half of the year's $1,127.9M)"),
          2019: ("FY19 kept at GAAP $11.54 with the $51.3M one-time Swiss tax reform benefit (under half of the year's $1,379.3M)"),
          2020: ("FY20 kept at GAAP $8.82 with the $80.0M COVID-19 customer relief program, the $25.0M Foundation contribution, a "
                 "$36.8M discrete tax expense and $66.4M of unrealized gains on strategic investments (each under half of the year's "
                 "$1,060.6M)")}
    foot = ""
    if y == 2017:
        foot = f"; Item 6's footnote: '{quote(p, TAX_FN)}'"
    if y == 2019:
        foot = f"; Item 6's footnote on 2015: '{quote(p, ASC606)}'"
    if y >= 2018:
        foot += ("; FY2016-FY2017 restated for ASC 606 (the full retrospective method) from the FY2018 10-K (FY17 $5.77, FY16 $6.26), "
                 "FY2015 and earlier as first published (a seam)")
    v = {"published": pub(TENK[y])[0], "sources": [SID[TENK[y]]], "company": "Intuitive Surgical, Inc.", "exchange": "NASDAQ",
         "business_line": "da Vinci Surgical Systems, instruments and accessories, and service",
         "eps_normalized": eps_n, "eps_published": eps_p, "revenue_usd_b": rev_n, "diluted_shares_m": sh_n,
         "shares_published": sh_p,
         "carried_from": {str(c): prev.get("carried_from", {}).get(str(c), prev["sources"][0]) for c in carried},
         "normalization": ("GAAP diluted EPS (net income attributable to Intuitive Surgical, Inc. from FY2018), each year from the latest "
                           "filing that reports it, but where a filing prints a year excluding only one-offs (the ACN rule): the releases' "
                           "non-GAAP measures remove share-based compensation, intangible asset charges and the excess tax benefits of "
                           "share-based compensation, which recur (the AVGO, PFE, V and AMGN rule); FY12 $14.84 and FY13 $15.88 are the "
                           "company's figures excluding only the one-time tax benefits (the Q4 2013 release, as decided in 2014-2017; GAAP "
                           "$15.98 and $16.73 before the 2017 split)" + "".join(f"; {oo[k]}" for k in sorted(oo) if k <= y) + foot + cf),
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": mgn(oi[0], srev[0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations on revenue, as reported",
         "prev_fy_pretax_margin": mgn(pti[0], srev[0]),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before taxes on revenue, as reported",
         "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"FY{y % 100:02d} income tax expense on income before taxes",
         "prev_fy_sales_growth": pct(rev[0], rev[1]), "prev_fy_ia_growth": pct(ia[0], ia[1]),
         "prev_fy_sys_growth": pct(sy[0], sy[1]),
         "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}.' ({SID[TENK[y]]})",
         "groups": [["Instruments and accessories", ia[0], pct(ia[0], ia[1])], ["Systems", sy[0], pct(sy[0], sy[1])],
                    ["Services", sv[0], pct(sv[0], sv[1])]],
         "groups_basis": f"{y} revenue by product line (USD millions, the MD&A table)",
         "why": why, "ocf_b": round(ocf[0] / 1e3, 3), "capex_b": round(-cap[0] / 1e3, 3),
         "fcf_b": round((ocf[0] + cap[0]) / 1e3, 3), "fcf_label": f"FY{y % 100:02d}",
         "capex_label": cells(cpr)[0],
         "cash_return_text": "no repurchase program", "pe_window_start": "2004-01-01",
         "cloud_note": cloud_note, "theme_note": theme_note, "later_theme_note": later_note, "rows": rows}
    for k in ("eps_published", "shares_published", "carried_from"):
        if not v[k]:
            del v[k]
    vintages.append(v)

# ── prints: each against the year-ago quarter in the release's own columns (this quarter, the prior quarter, the year-ago one) ──
STMT = r"STATEMENTS OF (INCOME|OPERATIONS)"
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
prints = f["prints"]
assert [p["quarter"] for p in prints][-1] == "Q3 2017"
NOTES = {   # (release-sentence prefix, the reading); every sentence quoted whole from its release
    "Q4 2017": [("Fourth quarter 2017 GAAP net loss reflects $318 million", "EPS as reported: a loss quarter")],
    "Q3 2019": [("As a result of the enactment of Swiss tax reform, third quarter 2019 GAAP net income included", "EPS as reported")],
    "Q1 2020": [("However, as noted in the Company's April 8 press release, the Company experienced", "revenue as reported")],
    "Q2 2020": [("Second quarter 2020 revenue included a $59 million decrease in service revenue", "a reduction of revenue, as "
                                                                                                 "reported: the 2009 Si and 2014 Xi reading")],
    "Q3 2020": [("Third quarter 2020 revenue included a $23 million decrease in service revenue", "as reported")],
    "Q2 2021": [("In conjunction with the Company's 2020 COVID-19 Customer Relief Program, second quarter 2020 revenue",
                 "the year-ago quarter as reported")],
    "Q1 2018": [("Effective in the first quarter 2018, the Company adopted a new revenue standard", "the year-ago quarter as the release "
                                                                                                   "restates it")],
    "Q3 2021": [("Additionally, in conjunction with the Company's 2020 COVID-19 Customer Relief Program, third quarter 2020 revenue",
                 "the year-ago quarter as reported"),
                ("All share and per-share information have been retroactively adjusted to reflect a three-for-one stock split.",
                 "the release's figures are after the three-for-one split")],
}
for q, acc in REL.items():
    p = path(acc, "EX-99.1*.rows.txt")
    take = lambda lab, nth=1: row(p, lab, STMT, n=3, nth=nth)
    rev, rr = take(r"Total revenue( \(\d\))?")
    gp, gr = take(r"Gross profit( \(\d\))?")
    oi, orr = take(r"Income from operations( \(\d\))?")
    pti, pr = take(r"Income before (income )?taxes( \(\d\))?")
    eps, er = take(r"Diluted( \(\d\))?", 1)
    sh, sr = take(r"Diluted(\*| \(\d\))?", 2)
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
    assert (tm.hour, tm.minute) >= (16, 0) or q == "Q3 2021", (q, "every earnings 8-K of the range after the close but Q3 2021's")
    ya = next((x for x in prints if x["quarter"] == f"Q{qq} {fy - 1}"), None)   # the year-ago quarter's own print
    eg = (pct(raw["eps_q"], raw["eps_q_prior"]) if raw["eps_q_prior"] > 0 else      # a year-ago loss: growth on its absolute value
          round((raw["eps_q"] - raw["eps_q_prior"]) / abs(raw["eps_q_prior"]) * 100 + 0.0, 1))   # (the CAT rule)
    pr_ = {"quarter": q, "fy": fy, "q": qq, "source": SID[acc], "published": d, "release_time": filed(acc),
           "release": tm.date().isoformat(), "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 4),
           "sales_pct": pct(raw["rev_m"], raw["rev_prior_m"]), "ia_pct": pct(raw["ia_m"], raw["ia_prior_m"]),
           "sys_pct": pct(raw["sys_m"], raw["sys_prior_m"]), "gm": g, "gm_bp": round((g - g0) * 100, 1), "opm": m,
           "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1), "eps_q": raw["eps_q"],
           "eps_q_prior": raw["eps_q_prior"], "eps_pct": eg,
           "diluted_shares_m": raw["dil_sh_m"], "rows": [rr, gr, orr, pr, er, sr, ir, syr], "next_print": NEXT[q],
           "note": ("GAAP figures as the release reports them (its non-GAAP figures also remove share-based compensation, intangible "
                    "asset charges and the excess tax benefits, which recur), the year-ago quarter from its own column"
                    + (" (restated for ASC 606: the year-ago quarter's own print had revenue of $%.1fM)" % ya["raw"]["rev_m"]
                       if ya and abs(ya["raw"]["rev_m"] - raw["rev_prior_m"]) > 0.05 else "") + "; instruments and accessories and systems from the "
                    "statement of income's product lines (USD millions)" + ("; EPS attributable to Intuitive Surgical, Inc." if
                                                                           (fy, qq) >= (2018, 4) else ""))}
    if raw["eps_q_prior"] < 0:
        pr_["note"] += "; EPS growth on the year-ago loss's absolute value (the CAT rule)"
    if q == "Q4 2017":
        pr_["note"] += f"; diluted shares as the release prints them ('{quote(p, 'The fourth quarter 2017 diluted share amount did not include approximately 5.2 million shares, because including such shares would have been anti-dilutive due to the net loss incurred in the period.')}')"
    for prefix, reading in NOTES.get(q, []):
        pr_["note"] += f"; '{sent(p, prefix)}' ({reading})"
    if q in PRELIM:
        pr_["note"] += f"; the release reports revenue consistent with the preliminary 8-K ({SID[PRELIM[q]]})"
    if q.startswith("Q4"):
        yt = lambda lab, nth=1: row(p, lab, r"TWELVE MONTHS|Twelve months ended", n=2, nth=nth)
        yrev, yr = yt(r"Total revenue( \(\d\))?")
        yoi, yor = yt(r"Income from operations( \(\d\))?")
        ypti, ypr = yt(r"Income before (income )?taxes( \(\d\))?")
        ytax, ytr = yt(r"Provision for income taxes( \(\d\))?|Income tax expense( \(\d\))?")
        yeps, yer = yt(r"Diluted( \(\d\))?", 1)
        ysh, ysr = yt(r"Diluted( \(\d\))?", 2)
        yia, yir = yt(r"Instruments (&|and) [Aa]ccessories")
        ysy, ysyr = yt(r"Systems")
        pr_["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": yeps[0],
                            "revenue_usd_b": round(yrev[0] / 1e3, 6),
                            "diluted_shares_m": round(ysh[0], 3), "op_margin": mgn(yoi[0], yrev[0]),
                            "pretax_margin": mgn(ypti[0], yrev[0]),
                            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes on revenue, as reported ({SID[acc]})",
                            "tax_rate": round(ytax[0] / ypti[0], 4),
                            "tax_note": f"FY{fy % 100:02d} income tax expense on income before taxes",
                            "sales_growth": pct(yrev[0], yrev[1]), "ia_growth": pct(yia[0], yia[1]), "sys_growth": pct(ysy[0], ysy[1]),
                            "normalization_note": f"FY{fy % 100:02d} ${yeps[0]:.2f} diluted, the {q} release's twelve-month statement (GAAP)",
                            "rows": [yr, yor, ypr, ytr, yer, ysr, yir, ysyr]}
        if fy == 2018:        # the release prints FY2017 restated for ASC 606 ($5.77; the FY2017 10-K's $5.67): from its date
            assert yeps[1] == 5.77
            pr_["fy_actual"]["restates"] = {"2017": yeps[1]}
            pr_["fy_actual"]["normalization_note"] += "; FY17 $5.77 restated for ASC 606 by the same release's twelve-month statement"
    prints.append(pr_)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each Q4 release lists for the year (the footnotes of its
# twelve-month statement: pre-tax items as listed, tax items as listed; the excess tax benefits of share-based compensation and the
# intangible asset charges recur and are left out, as decided in 2014-2017) ──
def fn(q, lab, col=0):
    vals, r = row(path(REL[q], "EX-99.1*.rows.txt"), lab, r"TWELVE MONTHS|Twelve months ended", n=2)
    return abs(vals[col]), r


nia = {y: row(P[y], r"Net income( attributable to Intuitive Surgical, Inc\.)?", I6)[0][0] for y in (2017, 2018, 2019, 2020)}
items = {2017: (["Income tax expense related to the 2017 Tax Act\\*\\*"], ["Certain one-time tax benefit"]),
         2018: (["Litigation charges", "Contributions to the Intuitive Foundation", "One-time impact of the enactment of the 2017 Tax Act\\*"],
                ["Certain one-time tax benefits"]),
         2019: (["Contributions to the Intuitive Foundation"], ["One-time tax benefit related to the enactment of Swiss tax reform"]),
         2020: (["Customer relief program", "Contributions to the Intuitive Foundation", "Discrete tax expense arising from the conclusion of a tax matter"],
                ["Unrealized gains on strategic investments", "One-time tax benefit related to the enactment of Swiss tax reform"])}
QQ = {2017: "Q4 2017", 2018: "Q4 2018", 2019: "Q4 2019", 2020: "Q4 2020"}
for y, (chs, gns) in items.items():
    rs, ch, gn = [], 0.0, 0.0
    for lab in chs:
        v_, r_ = fn(QQ[y], lab)
        ch += v_
        rs.append(r_)
    for lab in gns:
        v_, r_ = fn(QQ[y], lab)
        gn += v_
        rs.append(r_)
    t = {"source": SID[REL[QQ[y]]], "charges_m": round(ch, 1), "gains_m": round(gn, 1), "net_income_m": nia[y], "rows": rs,
         "note": "the items the Q4 release's twelve-month footnotes list (pre-tax and tax items as listed); the excess tax benefits of "
                 "share-based compensation and the intangible asset charges recur" + (" (the litigation charges of 2017 are listed only "
                                                                                       "from the Q4 2018 release, $17.5M)" if y == 2017 else "")}
    if y == 2017:
        t["charges_m"] = round(t["charges_m"] + 17.5, 1)
    t["distorted"] = t["charges_m"] > t["net_income_m"] or t["gains_m"] > t["net_income_m"] - t["gains_m"]
    assert not t["distorted"], (y, t)
    f["one_off_tests"][str(y)] = t

# ── guides: the January preliminary-results 8-Ks' revenue estimates for the quarter just ended (the TMO and AMD rule, as before); the
# next year's procedure growth estimates are a volume component, display only (the 2014-2017 reading), and the 8-K of 2020-04-08
# withdraws the 2020 one ('withdrawn'); no filing gives a revenue, EPS or margin guide for a year in numbers ──
PQ = {"Q4 2017": ("The Company expects revenue for the fourth quarter of 2017 of approximately $892 million, an increase of approximately "
                  "18% compared with $757 million for the fourth quarter of 2016.", [18, 18]),
      "Q4 2018": ("The Company expects revenue for the fourth quarter of 2018 of approximately $1.047 billion, an increase of approximately "
                  "17% compared with $0.892 billion for the fourth quarter of 2017.", [17, 17]),
      "Q4 2019": ("The Company expects fourth quarter 2019 revenue of approximately $1.278 billion, an increase of 22% compared with "
                  "$1.047 billion in the fourth quarter of 2018.", [22, 22]),
      "Q4 2020": ("The Company expects fourth quarter 2020 revenue of approximately $1.33 billion, an increase of 4% compared with $1.28 "
                  "billion in the fourth quarter of 2019.", [4, 4])}
PROC = {"Q4 2017": (2018, "The Company expects total da Vinci procedures to grow approximately 11% to 15% in 2018.", [11, 15]),
        "Q4 2018": (2019, "The Company expects total da Vinci procedures to grow approximately 13% to 17% in 2019.", [13, 17]),
        "Q4 2019": (2020, "The Company expects worldwide da Vinci procedures to increase approximately 13% to 16% in 2020.", [13, 16])}
for q, acc in PRELIM.items():
    pp = path(acc, "EX-99.1*.rows.txt")
    s, rng = PQ[q]
    doc = f"8-K of {ROWS[acc][0]}"
    basis = ("the preliminary revenue of the quarter just ended against the year-ago quarter, as stated (an estimate for a quarter just "
             "ended read as its guide: the TMO and AMD rule)")
    f["guides"].append({"fy": int(q[3:]), "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, s),
                        "q_rev_guide": [{"quarter": q, "pct": rng, "basis": basis}]})
    if q in PROC:
        y, s2, r2 = PROC[q]
        f["guides"].append({"fy": y, "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, s2),
                            "procedure_growth": r2})
    else:
        assert not re.search(r"procedures to (grow|increase)[^.]*20\d\d", text(pp)[0]), (q, "no procedure growth estimate")
wp = path(WITHDRAW, "EX-99.1*.rows.txt")
assert not re.search(r"revenue (for the first quarter|of approximately)", text(wp)[0]), "the 8-K of 2020-04-08 states no revenue"
f["guides"].append({"fy": 2020, "published": pub(WITHDRAW)[0], "source": SID[WITHDRAW], "doc": f"8-K of {ROWS[WITHDRAW][0]}",
                    "quote": quote(wp, "The Company is withdrawing its full year 2020 financial and procedure guidance."),
                    "withdrawn": "the financial guidance it names was given on the call, never filed"})
f["guides"].sort(key=lambda g: g["published"])
assert f["guides"][:len(old["guides"])] == old["guides"]

# ── capital return: the repurchase program, text from its date; no dividend ──
BQ = {"0001035267-19-000009": ("8-K*", "On January 31, 2019, the Board of Directors of Intuitive Surgical, Inc. (the “Company”) increased "
                               "the authorized amount available under the Company’s common stock repurchase program (“Repurchase "
                               "Program”) to an aggregate of $2.0 billion, including amounts remaining under previous authorization.")}
for acc, (pat, s) in sorted(BQ.items(), key=lambda kv: pub(kv[0])[0]):
    f["buyback_programs"].append({"published": pub(acc)[0], "source": SID[acc], "text": quote(path(acc, pat + ".rows.txt"), s)})

# ── the three-for-one split of 2021: Yahoo's factor of 2021-10-05, the split-adjusted trading date the 8-K of 2021-08-05 names ──
sp = path(SPLIT8K, "EX-99.1*.rows.txt")
f["splits"].append({"effective": "2021-10-05", "ratio": 3.0, "source": SID[SPLIT8K], "published": pub(SPLIT8K)[0],
                    "quote": quote(sp, "Subject to stockholder approval of the Amendment to the Certificate of Incorporation, each Intuitive "
                                       "stockholder of record at the close of business on the record date of September 27, 2021, will "
                                       "receive two additional shares for every one share held on the record date, and trading is expected "
                                       "to begin on a split-adjusted basis on October 5, 2021."),
                    "approved": {"source": SID[SPLITVOTE], "published": pub(SPLITVOTE)[0],
                                 "quote": quote(path(SPLITVOTE, "8-K*.rows.txt"), "Proposal No. 1 was approved.")},
                    "note": ("per-share facts published before the effective date are divided by 3 and share counts multiplied by 3 from "
                             "it (build_unp's on_basis)")})

# ── the listing and name: Nasdaq: ISRG on every date (each release; from 2020 the releases call the company 'Intuitive', its brand,
# while every filing is made by Intuitive Surgical, Inc., the registrant's unchanged name: each 10-K's cover) ──
for q, acc in REL.items():
    assert re.search(r"Intuitive( Surgical, Inc\.)?( \([^()]*\))? \(NASDAQ: ?ISRG\)", text(path(acc, "EX-99.1*.rows.txt"))[0], re.I), q
for y in TENK:
    assert re.search(r"INTUITIVE SURGICAL, INC\.", text(P[y])[0]) and re.search(r"Nasdaq Global Select Market", text(P[y])[0], re.I), y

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
f["_doc"] = old["_doc"].replace("gen_isrg_1013.py (2010-2013) and gen_isrg_1417.py (2014-2017)",
                                "gen_isrg_1013.py (2010-2013), gen_isrg_1417.py (2014-2017) and gen_isrg_1821.py (2018-2021)")
assert f["_doc"] != old["_doc"]

out = A.out or os.path.join(REPO, "retro", "facts", "ISRG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_isrg_1821.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(f['sources'])} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {cl}")
for pr in prints[-16:]:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ia_pct"], pr["sys_pct"], pr["gm_bp"], pr["opm_bp"], pr["eps_q"], pr["eps_pct"],
          pr.get("fy_actual", {}).get("eps_normalized"))
for v in vintages[-4:]:
    print(v["published"], v["eps_normalized"], v.get("eps_published"), v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for k, t in f["one_off_tests"].items():
    print(k, t.get("charges_m"), t.get("gains_m"), t.get("net_income_m"))
