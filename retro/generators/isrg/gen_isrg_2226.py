#!/usr/bin/env python3
"""Extend retro/facts/ISRG.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_isrg.py and the later generators: each raw figure is read from its own labelled row of a named table of
its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-12-11 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1035267 <dir>
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2021-12-01 --to 2026-12-17 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/isrg/gen_isrg_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/ISRG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_isrg_2226.json

--facts-in is the 2008-2021 sheet gen_isrg_1821.py writes (default: retro/facts/ISRG.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "ISRG 2022-2026", the series' last range.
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
START, CUT = "2022-01-01", "2026-12-11"
CIK = 1035267
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ISRG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ISRG.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) <= "2021-12-31", "--facts-in must be the 2008-2021 sheet"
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




def ex991(acc):
    """Exhibit 99.1 of an 8-K (the file name carries '991'; from 2024 some exhibits are tagged EX-99 alone)."""
    return path(acc, "EX-99*991*.rows.txt")


def year_split(published):
    """The divisor that puts a per-share figure published on `published` on the 2021 split's basis (the 2017 split applied already
    in the earlier vintage's own figure where published before 2017-10-06 is the builder's on_basis, not this check's)."""
    return 3.0 if published < "2021-10-05" else 1.0


# ── sources: the FY2021-FY2025 10-Ks, the Q4 2021 to Q3 2026 earnings releases, the January preliminary-results 8-Ks, the repurchase
# 8-Ks of 2022 and the distribution-business acquisition 8-K of 2026-03-02; ids continue the 2008-2021 sheet's (IS1-IS103), in order
# of publication ──
TENK = {2021: "0001035267-22-000014", 2022: "0001035267-23-000019", 2023: "0001035267-24-000021", 2024: "0001035267-25-000017",
        2025: "0001035267-26-000010"}
REL = {"Q4 2021": "0001035267-22-000006", "Q1 2022": "0001035267-22-000081", "Q2 2022": "0001035267-22-000123",
       "Q3 2022": "0001035267-22-000165", "Q4 2022": "0001035267-23-000006", "Q1 2023": "0001035267-23-000087",
       "Q2 2023": "0001035267-23-000155", "Q3 2023": "0001035267-23-000192", "Q4 2023": "0001035267-24-000009",
       "Q1 2024": "0001035267-24-000133", "Q2 2024": "0001035267-24-000203", "Q3 2024": "0001035267-24-000244",
       "Q4 2024": "0001035267-25-000008", "Q1 2025": "0001035267-25-000106", "Q2 2025": "0001035267-25-000183",
       "Q3 2025": "0001035267-25-000206", "Q4 2025": "0001035267-26-000006", "Q1 2026": "0001035267-26-000029",
       "Q2 2026": "0001035267-26-000047", "Q3 2026": "0001035267-26-000067"}
PRELIM = {"Q4 2021": "0001035267-22-000003", "Q4 2022": "0001035267-23-000003", "Q4 2023": "0001035267-24-000006",
          "Q4 2024": "0001035267-25-000005", "Q4 2025": "0001035267-26-000003"}
ASR = {"0001035267-22-000136": "Goldman Sachs", "0001035267-22-000176": "Citibank"}
DEAL_DONE = "0001035267-26-000012"
SID = {}
sources = f["sources"]
assert len(sources) == 103 and list(sources) == [f"IS{i}" for i in range(1, 104)], "the 2008-2021 sheet's sources IS1-IS103"
SRC = []
for q, acc in REL.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
                f"{q} print: revenue by product line, the unaudited consolidated statements of income" +
                (", the year's actuals and its listed items" if q.startswith("Q4") else "") +
                ("; the year's financial outlook (procedure growth and non-GAAP cost outlooks, display only)"
                 if (int(q[3:]), int(q[1])) >= (2024, 4) else "") +
                ("; the agreement to acquire the da Vinci and Ion distribution businesses in Italy, Spain, Portugal and associated "
                 "territories (Item 8.01, text while pending)" if q == "Q4 2024" else "") +
                ("; an increase of the repurchase authorization (text)" if q == "Q2 2022" else "")))
for y, acc in TENK.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. FY{y} 10-K",
                f"history vintage: the statements of income ({y - 2}-{y}: revenue, diluted EPS and shares; Item 6 is reserved) and cash "
                f"flows, the MD&A revenue table" + ("; the repurchase authorization of May 2025 (text)" if y == 2025 else "")))
for q, acc in PRELIM.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {ROWS[acc][0]} (exhibit 99.1, preliminary {q} results)",
                f"the {q} revenue estimate (a guide for the quarter just ended); the next year's procedure growth estimate (display only)"))
for acc, bank in ASR.items():
    SRC.append((acc, f"Intuitive Surgical, Inc. 8-K of {ROWS[acc][0]} (Item 8.01, accelerated share repurchase)",
                f"a $1 billion accelerated share repurchase with {bank} (text only)"))
SRC.append((DEAL_DONE, f"Intuitive Surgical, Inc. 8-K of {ROWS[DEAL_DONE][0]} (Item 8.01, exhibit 99.1)",
            "the completion of the acquisition of the da Vinci and Ion distribution business (text)"))
for acc, title, sup in sorted(SRC, key=lambda s: (pub(s[0])[1], s[0])):
    sid = f"IS{len(sources) + 1}"
    d, _ = pub(acc)
    assert START <= d <= CUT, (acc, d)
    sources[sid] = {"published": d, "filed": filed(acc), "title": title, "url": url(acc), "supports": sup}
    SID[acc] = sid

# ── history vintages: the FY2021-FY2025 10-Ks reserve Item 6, so each takes its statement of income's three years (revenue, diluted EPS
# and shares) and carries the rest from the latest earlier vintage with their own publication dates (eps_published, shares_published:
# build_unp's on_basis puts a figure published before a split on the split basis); the ten fiscal years to the latest one; no 10-K
# restates an earlier year (asserted: each year it reprints equals the earlier filing's on the 2021 split's basis) ──
P = {y: path(TENK[y], "10-K__*.rows.txt") for y in TENK}
ST = r"^CONSOLIDATED STATEMENTS OF INCOME$"
ADJ = {"2013": 15.88, "2012": 14.84}
ADJ_PUB = f["prints"][[p["quarter"] for p in f["prints"]].index("Q4 2013")]["published"]     # the Q4 2013 release (2014-01-24)
BIZ = "Intuitive is committed to advancing minimally invasive care through a comprehensive ecosystem of products and services."
RISK = {2021: "ECONOMIC CONDITIONS COULD HAVE A MATERIAL ADVERSE EFFECT ON OUR COMPANY.",
        2022: "MACROECONOMIC CONDITIONS COULD HAVE A MATERIALLY ADVERSE IMPACT ON OUR BUSINESS, FINANCIAL CONDITION, OR RESULTS OF OPERATIONS.",
        2023: "MACROECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR BUSINESS, FINANCIAL CONDITION, OR RESULTS OF OPERATIONS.",
        2024: "MACROECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR BUSINESS, FINANCIAL CONDITION, OR RESULTS OF OPERATIONS.",
        2025: "MACROECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR BUSINESS, FINANCIAL CONDITION, OR RESULTS OF OPERATIONS."}
DIV_Q = {2021: "We have never declared or paid any cash dividends on our common stock. We intend to retain earnings for use in the operation "
               "and expansion of our business."}
for y in (2022, 2023, 2024, 2025):
    DIV_Q[y] = ("We have never declared or paid any cash dividends on our common stock. We currently intend to retain earnings for use in "
                "the operation and expansion of our business.")
CLOUD_OWN = "Secure-by-design, cloud-enabled products analyze and simplify essential data to continuously optimize"
CLIMATE_PHYS = "Moreover, global climate change could result in certain types of natural disasters occurring more frequently or with more intense effects."
GHG = {2021: ("In addition, global climate change resulting from increased concentrations of carbon dioxide and other greenhouse gases in "
              "the atmosphere could present risks to our future operations"),
       2022: ("In addition, the increasing concern over climate change has resulted and may continue to result in more legal and "
              "regulatory requirements designed to mitigate the effects of climate change on the environment, including regulating "
              "greenhouse gas emissions"),
       2023: ("In addition, the increasing concern over climate change has resulted and may continue to result in more legal and "
              "regulatory requirements designed to mitigate the effects of climate change on the environment, including regulating "
              "greenhouse gas emissions"),
       2024: ("In addition, the increasing concern over climate change has resulted, and may continue to result, in more legal and "
              "regulatory requirements designed to mitigate the effects of climate change on the environment, including regulating "
              "greenhouse gas emissions"),
       2025: None}
AI_OWN = {2023: ("Incorporating artificial intelligence into our products, services, and operations may result in legal and regulatory "
                 "risks or reputational harm or have other adverse consequences to our business, financial condition, or results of "
                 "operations."),
          2024: ("Incorporating artificial intelligence technologies into our products, services, and operations may result in legal and "
                 "regulatory risks or have other adverse consequences to our business, financial condition, or results of operations."),
          2025: ("Incorporating artificial intelligence technologies into our products, services, and operations may result in legal and "
                 "regulatory risks or have other adverse consequences to our business, financial condition, or results of operations.")}
AI_CYBER = "Techniques used to compromise or sabotage systems, including the use of advanced technologies, such as machine learning or"
WL_COVID = {2021: ("These procedures have been an increased area of focus in 2021 and 2020 and may also have benefited from certain patients "
                   "prioritizing weight loss as obesity is a significant COVID-19 risk factor."),
            2022: ("These procedures have been an increased area of focus and may also have benefited from certain patients prioritizing "
                   "weight loss, as obesity is a significant COVID-19 risk factor.")}
WL_DRUGS = {2023: ("The availability and effectiveness of weight loss drugs have adversely impacted our da Vinci surgical system bariatric "
                   "procedures by causing some patients to reconsider the surgical option."),
            2024: ("The availability and effectiveness of weight loss drugs have reduced the number of bariatric procedures performed, "
                   "including those bariatric procedures performed using our da Vinci surgical system, as some patients reconsider the "
                   "surgical treatment option."),
            2025: ("The availability and effectiveness of weight loss drugs have reduced the number of bariatric procedures performed, "
                   "including those bariatric procedures performed using our da Vinci surgical system, as some patients reconsider the "
                   "surgical treatment option.")}
OBESITY = "A body of literature points to the benefit of surgery to treat patients with morbid obesity and its secondary effects, such as diabetes."
vintages = f["history_vintages"]
assert vintages[-1]["published"] == "2021-02-10", "the 2008-2021 sheet's last vintage is the FY2020 10-K"
for y in TENK:
    p = P[y]
    rev, rr = row(p, r"Total revenue", ST, n=3)
    oi, oir = row(p, r"Income from operations", ST, n=3)
    pti, ptr = row(p, r"Income before taxes", ST, n=3)
    tax, txr = row(p, r"Income tax expense( \(benefit\))?", ST, n=3)
    nia, nir = row(p, r"Net income attributable to Intuitive Surgical, Inc\.", ST, n=3)
    eps, er = row(p, r"Diluted", ST, n=3, nth=1)
    sh, sr = row(p, r"Diluted", ST, n=3, nth=2)
    gp, gpr = row(p, r"Gross profit", ST, n=3)
    ocf, ocr = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS", n=3)
    cap, cpr = row(p, r"Purchases? of property, plant, and equipment( and intellectual property)?", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS", n=3)
    TAB = r"summarizes our revenue"
    ia, ir = row(p, r"Instruments and accessories", TAB, n=3)
    sy, syr = row(p, r"Systems", TAB, n=3)
    sv, svr = row(p, r"Services?", TAB, n=3)
    assert round(ia[0] + sy[0] + sv[0], 1) == round(rev[0], 1), (y, "the product lines must add to total revenue")
    assert all(e > 0 for e in eps)
    rows = [rr, er, sr, gpr, oir, ptr, txr, nir, ocr, cpr, ir, syr, svr]
    yrs = [y, y - 1, y - 2]
    prev = vintages[-1]
    ppub = lambda d, yy: prev.get(d, {}).get(str(yy), prev["published"])
    for yy in yrs[1:]:                                    # a year this 10-K reprints: the earlier filing's figure on the 2021 split basis
        k = str(yy)
        if k in prev["eps_normalized"]:
            want = prev["eps_normalized"][k] / year_split(ppub("eps_published", yy))
            assert eps[yrs.index(yy)] == round(want + 1e-9, 2), (y, yy, eps[yrs.index(yy)], want, "a restated EPS")
            assert abs(round(rev[yrs.index(yy)] / 1e3, 6) - prev["revenue_usd_b"][k]) < 0.00006, (y, yy, "a restated revenue")
            assert abs(sh[yrs.index(yy)] - prev["diluted_shares_m"][k] * year_split(ppub("shares_published", yy))) < 0.31, (y, yy, "shares")
    keep = list(range(y - 9, y + 1))
    carried = [yy for yy in keep if yy not in yrs]
    eps_n, eps_p, sh_p = {}, {}, {}
    for yy in keep:
        k = str(yy)
        if k in ADJ:
            eps_n[k], eps_p[k] = ADJ[k], ADJ_PUB
        elif yy in yrs:
            eps_n[k] = eps[yrs.index(yy)]
        else:
            eps_n[k], eps_p[k] = prev["eps_normalized"][k], ppub("eps_published", yy)
        if yy not in yrs:
            sh_p[k] = ppub("shares_published", yy)
    me = pub(TENK[y])[0]
    eps_p = {k: d for k, d in eps_p.items() if d != me}
    sh_p = {k: d for k, d in sh_p.items() if d != me}
    rev_n = {str(yy): (round(rev[yrs.index(yy)] / 1e3, 6) if yy in yrs else prev["revenue_usd_b"][str(yy)]) for yy in keep}
    sh_n = {str(yy): (round(sh[yrs.index(yy)], 3) if yy in yrs else prev["diluted_shares_m"][str(yy)]) for yy in keep}
    cf = (f"; {', '.join(str(c) for c in carried)} carried from the latest earlier vintage ({prev['sources'][0]}, the FY"
          f"{prev['fy_label'][2:]} 10-K's own figures, or the figures it carried)")
    low = text(p)[0].lower()
    assert "cyclical" not in low
    for w in ("e-commerce", "ecommerce", "electronic commerce", "online retail", "streaming", "oil and gas", "petroleum", "fossil",
              "refinery", "refining", "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc", "glp-1", "glp1",
              "semaglutide", "tirzepatide", "offshore", "outsourc"):
        assert w not in low, (y, w)
    div = quote(p, DIV_Q[y])
    why = f"'{quote(p, BIZ)}' The economic risk factor: '{quote(p, RISK[y])}' (the word 'cyclical' does not occur in this 10-K)"
    cloud_note = (f"the FY{y} 10-K names the cloud as Intuitive's own cloud-enabled products and analytics ('{quote(p, CLOUD_OWN)} ...') "
                  f"and, in places, the cloud networks competing for its semiconductor supply or an accounting policy for its own hosting "
                  f"arrangements: no public cloud displacing a product Intuitive sells")
    ghg = (f"; its greenhouse gas words are '{quote(p, GHG[y])} ...', a cost and risk to its own operations" if GHG[y] else "")
    if y == 2025:
        assert "greenhouse" not in low
    theme_note = (f"the FY{y} 10-K names no e-commerce, online retail, streaming, oil, gas or refining business (asserted); its "
                  f"'climate' is climate change as a physical risk to its own facilities ('{quote(p, CLIMATE_PHYS)}')" + ghg +
                  ": Intuitive holds no reserves and runs no refinery")
    later_note = f"the FY{y} 10-K names no electric vehicle, cryptocurrency, blockchain or digital currency (asserted)"
    if y in AI_OWN:
        assert "generative" in low or y == 2023
        genai_note = (f"the FY{y} 10-K names artificial intelligence as a technology Intuitive incorporates into its own products and "
                      f"operations ('{quote(p, AI_OWN[y])}') and among the techniques used against its systems ('{quote(p, AI_CYBER)} ...'): "
                      f"no AI product substituting a product Intuitive sells")
    else:
        assert "artificial intelligence" not in low and "generative" not in low
        genai_note = f"the FY{y} 10-K does not name artificial intelligence or generative AI (asserted)"
    if y in WL_DRUGS:
        glp1_ack = {"doc": f"FY{y} 10-K", "source": SID[TENK[y]], "published": me, "risk_quote": quote(p, WL_DRUGS[y]),
                    "scope_quote": quote(p, OBESITY)}
        glp1_note = None
    else:
        glp1_ack = None
        assert "weight loss drug" not in low and not re.search(r"drugs?[^.]{0,80}weight loss|weight loss[^.]{0,80}drugs?", low), y
        glp1_note = (f"the FY{y} 10-K names weight loss only as a COVID-era reason for bariatric procedures ('{quote(p, WL_COVID[y])}') "
                     f"and names no drug for weight loss (asserted)")
    oo = {2021: ("FY21 kept at GAAP $4.66 with the $30.0M Intuitive Foundation contribution, an $11.1M discrete tax expense, $14.7M of "
                 "gains on strategic investments and a $66.4M one-time tax benefit (each under half of the year's $1,704.6M)"),
          2022: "FY22 kept at GAAP $3.65 with $21.0M of losses on strategic investments (under half of the year's $1,322.3M)",
          2023: ("FY23 kept at GAAP $5.03 with the $40.0M Foundation contribution and $182.2M of one-time and discrete tax benefits "
                 "(the Swiss items and a release of unrecognized tax benefits; each under half of the year's $1,798.0M)"),
          2024: ("FY24 kept at GAAP $6.42 with the $45.0M Foundation contribution and a $27.0M discrete tax benefit (each under half of "
                 "the year's $2,322.6M)"),
          2025: ("FY25 kept at GAAP $7.87 with the $70.0M Foundation contribution and a $45.5M discrete tax benefit (each under half of "
                 "the year's $2,856.0M)")}
    v = {"published": me, "sources": [SID[TENK[y]]], "company": "Intuitive Surgical, Inc.", "exchange": "NASDAQ",
         "business_line": "da Vinci Surgical Systems, instruments and accessories, and service",
         "eps_normalized": eps_n, "eps_published": eps_p, "revenue_usd_b": rev_n, "diluted_shares_m": sh_n, "shares_published": sh_p,
         "carried_from": {str(c): prev.get("carried_from", {}).get(str(c), prev["sources"][0]) for c in carried},
         "normalization": ("GAAP diluted EPS attributable to Intuitive Surgical, Inc., each year from the latest filing that reports it "
                           "(the 10-K reserves Item 6, so its statement of income's three years, the rest carried), but where a filing "
                           "prints a year excluding only one-offs (the ACN rule): the releases' non-GAAP measures remove share-based "
                           "compensation, intangible amortization, expensed IP and the excess tax benefits of share-based compensation, "
                           "which recur; FY12 $14.84 and FY13 $15.88 are the company's figures excluding only the one-time tax benefits "
                           "(the Q4 2013 release, as decided in 2014-2017)" + "".join(f"; {oo[k]}" for k in sorted(oo) if k <= y) + cf),
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": mgn(oi[0], rev[0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations on revenue, as reported",
         "prev_fy_pretax_margin": mgn(pti[0], rev[0]),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before taxes on revenue, as reported",
         "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"FY{y % 100:02d} income tax expense on income before taxes",
         "prev_fy_sales_growth": pct(rev[0], rev[1]), "prev_fy_ia_growth": pct(ia[0], ia[1]), "prev_fy_sys_growth": pct(sy[0], sy[1]),
         "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}' ({SID[TENK[y]]})",
         "groups": [["Instruments and accessories", ia[0], pct(ia[0], ia[1])], ["Systems", sy[0], pct(sy[0], sy[1])],
                    ["Services", sv[0], pct(sv[0], sv[1])]],
         "groups_basis": f"{y} revenue by product line (USD millions, the MD&A table)",
         "why": why, "ocf_b": round(ocf[0] / 1e3, 3), "capex_b": round(-cap[0] / 1e3, 3), "fcf_b": round((ocf[0] + cap[0]) / 1e3, 3),
         "fcf_label": f"FY{y % 100:02d}", "capex_label": cells(cpr)[0],
         "cash_return_text": "no repurchase program", "pe_window_start": "2004-01-01",
         "cloud_note": cloud_note, "theme_note": theme_note, "later_theme_note": later_note, "genai_note": genai_note,
         "rows": rows}
    if glp1_ack:
        v["glp1_acknowledged"] = glp1_ack
    else:
        v["glp1_note"] = glp1_note
    for k in ("eps_published", "shares_published", "carried_from"):
        if not v[k]:
            del v[k]
    vintages.append(v)

# ── prints: each against the year-ago quarter in the release's own columns (this quarter, the prior quarter, the year-ago one) ──
STMT = r"QUARTERLY CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
YEAR = r"TWELVE MONTHS ENDED CONDENSED|ANNUAL CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
prints = f["prints"]
assert [p["quarter"] for p in prints][-1] == "Q3 2021"
NOTES = {   # (release-sentence prefix, the reading); every sentence quoted whole from its release
    "Q2 2026": [("Additionally, second quarter 2026 GAAP net income included a benefit of $28 million", "EPS and cost of revenue as "
                                                                                                         "reported")],
    "Q3 2026": [("In October 2026, following a mediation", "the charge in selling, general and administrative expenses as reported; "
                                                           "the settlement pending court approval"),
                ("Additionally, third quarter 2026 GAAP net income included a benefit of $22 million", "as reported")],
}
for q, acc in REL.items():
    p = ex991(acc)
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
    assert raw["eps_q_prior"] > 0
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
           "note": ("GAAP figures as the release reports them (its non-GAAP figures also remove share-based compensation, "
                    + ("intangible asset charges" if q == "Q4 2021" else "intangible amortization, expensed IP") +
                    " and the excess tax benefits, which recur), the year-ago quarter from its own column; "
                    "instruments and accessories and systems from the statement of income's product lines (USD millions); EPS "
                    "attributable to Intuitive Surgical, Inc.")}
    if (fy, qq) >= (2026, 2):
        pr_["note"] += "; the da Vinci and Ion distribution businesses acquired on 2026-03-01 in the figures as published"
    elif (fy, qq) == (2026, 1):
        pr_["note"] += "; the da Vinci and Ion distribution businesses acquired on 2026-03-01 in the figures as published (from that day)"
    for prefix, reading in NOTES.get(q, []):
        pr_["note"] += f"; '{sent(p, prefix)}' ({reading})"
    if q in PRELIM:
        pr_["note"] += f"; the release reports revenue consistent with the preliminary 8-K ({SID[PRELIM[q]]})"
    if q.startswith("Q4"):
        yt = lambda lab, nth=1: row(p, lab, YEAR, n=2, nth=nth)
        yrev, yr = yt(r"Total revenue( \(\d\))?")
        yoi, yor = yt(r"Income from operations( \(\d\))?")
        ypti, ypr = yt(r"Income before (income )?taxes( \(\d\))?")
        ytax, ytr = yt(r"Income tax expense( \(benefit\))?( \(\d\))?")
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
        prior = [x for x in prints if x.get("fy_actual", {}).get("fy") == fy - 1][-1]["fy_actual"]["eps_normalized"]
        assert yeps[1] == round(prior / (3 if fy - 1 <= 2020 else 1) + 1e-9, 2), (q, "the release's prior year equals the earlier print's")
    prints.append(pr_)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each Q4 release's twelve-month footnotes list (pre-tax and tax
# items as listed); the excess tax benefits of share-based compensation, the amortization of intangible assets and expensed IP recur
# and are left out, as decided in 2014-2021 ──
def fn(q, lab, col=0):
    vals, r = row(ex991(REL[q]), lab, YEAR, n=2)
    return abs(vals[col]), r


items = {2021: (["Contributions to the Intuitive Foundation", "Discrete tax expense arising from the conclusion of a tax matter"],
                ["Gains on strategic investments", "One-time tax benefit from re-measurement of certain deferred tax assets"]),
         2022: (["Gains \\(losses\\) on strategic investments"], []),
         2023: (["Contribution to the Intuitive Foundation"],
                ["One-time tax benefit from re-measurement of Swiss deferred tax assets",
                 "One-time tax benefit from receipt of certain tax assets by our Swiss entity",
                 "Discrete tax benefit from release of unrecognized tax benefits"]),
         2024: (["Contribution to the Intuitive Foundation"], ["Discrete tax benefit from release of unrecognized tax benefits"]),
         2025: (["Contribution to the Intuitive Foundation"], ["Discrete tax benefit from release of unrecognized tax benefits"])}
for y, (chs, gns) in items.items():
    q = f"Q4 {y}"
    rs, ch, gn = [], 0.0, 0.0
    for lab in chs:
        v_, r_ = fn(q, lab)
        ch += v_
        rs.append(r_)
    for lab in gns:
        v_, r_ = fn(q, lab)
        gn += v_
        rs.append(r_)
    if y == 2022:
        assert row(ex991(REL[q]), r"Gains \(losses\) on strategic investments", YEAR, n=2)[0][0] < 0, "2022's is a loss"
    nia_y = row(P[y], r"Net income attributable to Intuitive Surgical, Inc\.", ST, n=3)[0][0]
    t = {"source": SID[REL[q]], "charges_m": round(ch, 1), "gains_m": round(gn, 1), "net_income_m": nia_y, "rows": rs,
         "note": "the items the Q4 release's twelve-month footnotes list (pre-tax and tax items as listed); the excess tax benefits of "
                 "share-based compensation, the amortization of intangible assets and expensed IP recur"}
    t["distorted"] = t["charges_m"] > t["net_income_m"] or t["gains_m"] > t["net_income_m"] - t["gains_m"]
    assert not t["distorted"], (y, t)
    f["one_off_tests"][str(y)] = t

# ── guides: the January preliminary-results 8-Ks' revenue estimates for the quarter just ended (the TMO and AMD rule, as before) and
# the next year's procedure growth estimates (a volume component, display only); from the Q4 2024 release each release files the year's
# financial outlook: the procedure growth estimate (display only) and non-GAAP gross margin and operating expense growth outlooks
# (components: no operating margin and no revenue guide, so no field; 'cost_outlook', display only) ──
PQ = {"Q4 2021": ("The Company expects fourth quarter 2021 revenue of approximately $1.55 billion, an increase of 17% compared with $1.33 "
                  "billion in the fourth quarter of 2020.", [17, 17]),
      "Q4 2022": ("The Company expects fourth quarter 2022 revenue of approximately $1.66 billion, an increase of 7% compared with $1.55 "
                  "billion in the fourth quarter of 2021.", [7, 7]),
      "Q4 2023": ("The Company expects fourth quarter 2023 revenue of approximately $1.93 billion, an increase of 17% compared with $1.66 "
                  "billion in the fourth quarter of 2022.", [17, 17]),
      "Q4 2024": ("The Company expects fourth quarter 2024 revenue of approximately $2.41 billion, an increase of 25% compared with $1.93 "
                  "billion in the fourth quarter of 2023.", [25, 25]),
      "Q4 2025": ("The Company expects fourth quarter 2025 revenue of approximately $2.87 billion, an increase of 19% compared with $2.41 "
                  "billion in the fourth quarter of 2024.", [19, 19])}
PROC_RE = re.compile(r"(?:The Company expects worldwide da Vinci procedures to increase approximately|Worldwide da Vinci procedure growth "
                     r"of approximately) ([\d.]+)% to ([\d.]+)% in (20\d\d)[^.]*?(?:\.\d[^.]*?)*\.")
num_ = lambda s: float(s) if "." in s else int(s)
for q, acc in PRELIM.items():
    pp = ex991(acc)
    s, rng = PQ[q]
    doc = f"8-K of {ROWS[acc][0]}"
    basis = ("the preliminary revenue of the quarter just ended against the year-ago quarter, as stated (an estimate for a quarter just "
             "ended read as its guide: the TMO and AMD rule)")
    f["guides"].append({"fy": int(q[3:]), "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, s),
                        "q_rev_guide": [{"quarter": q, "pct": rng, "basis": basis}]})
    m = PROC_RE.search(text(pp)[0])
    assert m and int(m.group(3)) == int(q[3:]) + 1, q
    f["guides"].append({"fy": int(m.group(3)), "published": pub(acc)[0], "source": SID[acc], "doc": doc, "quote": quote(pp, m.group(0)),
                        "procedure_growth": [num_(m.group(1)), num_(m.group(2))]})
for q, acc in REL.items():
    if (int(q[3:]), int(q[1])) < (2024, 4):
        t_ = text(ex991(acc))[0]
        assert "Financial Outlook" not in t_ and not PROC_RE.search(t_), (q, "no outlook filed before the Q4 2024 release")
        continue
    pp = ex991(acc)
    t_ = text(pp)[0]
    blk = t_[t_.index("Financial Outlook"):t_.index("The 20", t_.index("Financial Outlook") + 20)]
    m = PROC_RE.search(blk)
    fy_ = int(m.group(3))
    assert fy_ == int(q[3:]) + (1 if q.startswith("Q4") else 0), q
    gm_ = re.search(r"(?:The Company expects n|N)on-GAAP\* gross profit margin to be within a range of [^.]*?(?:\.\d[^.]*?)*\.", blk)
    ox_ = re.search(r"(?:The Company expects n|N)on-GAAP\* operating expense growth [^.]*?(?:\.\d[^.]*?)*\.", blk)
    g_ = {"fy": fy_, "published": pub(acc)[0], "source": SID[acc], "doc": f"{q} release", "quote": quote(pp, m.group(0)),
          "procedure_growth": [num_(m.group(1)), num_(m.group(2))],
          "cost_outlook": [quote(pp, gm_.group(0)), quote(pp, ox_.group(0))]}
    w_ = re.search(r"The Company expects to be closer to the midpoint of this range\.", blk)
    if w_:
        g_["procedure_words"] = quote(pp, w_.group(0))
    f["guides"].append(g_)
f["guides"].sort(key=lambda g: g["published"])
assert f["guides"][:len(old["guides"])] == old["guides"]

# ── capital return: the repurchase authorizations and accelerated repurchases, text from their dates; no dividend ──
BQ = [(REL["Q2 2022"], "EX-99*991*", "In July 2022, the Company’s Board of Directors increased the authorized amount available under the "
                                     "Company’s common stock repurchase program up to $3.5 billion."),
      ("0001035267-22-000136", "8-K__*", "On August 1, 2022, pursuant to existing stock repurchase authorizations, Intuitive Surgical, Inc. "
                                         "(the “Company”) entered into an accelerated share repurchase agreement (the “ASR Agreement”) with "
                                         "Goldman Sachs & Co. LLC (the “Dealer”) to repurchase an aggregate of $1 billion of the Company’s "
                                         "shares of common stock (the “ASR”)."),
      ("0001035267-22-000176", "8-K__*", "On October 24, 2022, pursuant to existing stock repurchase authorizations, Intuitive Surgical, "
                                         "Inc. (the “Company”) entered into an accelerated share repurchase agreement (the “ASR Agreement”) "
                                         "with Citibank, N.A. (the “Dealer”) to repurchase an aggregate of $1 billion of the Company’s shares "
                                         "of common stock (the “ASR”)."),
      (TENK[2025], "10-K__*", "The most recent authorization occurred in May 2025, when the Board increased the authorized amount "
                              "available under the Repurchase Program to $4.0 billion, including amounts remaining under previous "
                              "authorization.")]
for acc, pat, s in sorted(BQ, key=lambda kv: pub(kv[0])[0]):
    f["buyback_programs"].append({"published": pub(acc)[0], "source": SID[acc], "text": quote(path(acc, pat + ".rows.txt"), s)})
for y in (2022, 2023, 2024):      # the FY2022-FY2024 10-Ks name the July 2022 authorization as the most recent (asserted)
    assert "The most recent authorization occurred in July 2022" in text(P[y])[0], y

# ── the acquisition of the da Vinci and Ion distribution businesses: text while pending (the Q4 2024 release's 8-K, Item 8.01), in the
# figures as published from its completion (the 8-K of 2026-03-02); 'deals', display only ──
f["deals"] = [
    {"published": pub(REL["Q4 2024"])[0], "source": SID[REL["Q4 2024"]], "status": "pending",
     "text": quote(path(REL["Q4 2024"], "8-K__*.rows.txt"),
                   "On January 21, 2025, Intuitive announced that it has entered into a definitive agreement with the current Intuitive "
                   "technology distributors ab medica, Abex, Excelencia Robotica, and their affiliates to acquire the da Vinci and Ion "
                   "distribution businesses in Italy, Spain, Portugal, Malta, and San Marino, and associated territories.")},
    {"published": pub(DEAL_DONE)[0], "source": SID[DEAL_DONE], "status": "completed",
     "text": quote(path(DEAL_DONE, "8-K__*.rows.txt"),
                   "On March 2, 2026, Intuitive Surgical, Inc. (the “Company”) issued a press release announcing the completion of its "
                   "acquisition on March 1, 2026, of the da Vinci and Ion distribution business operated by ab medica, Abex, Excelencia "
                   "Robótica, and their affiliates.")}]

# ── the listing and name: Nasdaq: ISRG on every date; every filing is made by Intuitive Surgical, Inc. (each 10-K's cover), 'Intuitive'
# the brand of the releases; Yahoo records no split or other factor after 2021-10-05 (the builder asserts it) ──
for q, acc in REL.items():
    assert re.search(r"Intuitive( Surgical, Inc\.)?( \([^()]*\))? \(NASDAQ: ?ISRG\)", text(ex991(acc))[0], re.I), q
for y in TENK:
    assert re.search(r"INTUITIVE SURGICAL, INC\.", text(P[y])[0]) and re.search(r"Nasdaq Global Select Market", text(P[y])[0], re.I), y

# ── every earlier fact unchanged ──
for k in old:
    if k in ("sources", "history_vintages", "prints", "guides", "buyback_programs", "one_off_tests", "_doc"):
        continue
    assert f[k] == old[k], k
for k in ("history_vintages", "prints", "guides", "buyback_programs"):
    assert f[k][:len(old[k])] == old[k], k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
for s in f["sources"].values():
    assert s["published"] <= CUT
f["_doc"] = old["_doc"].replace("gen_isrg_1417.py (2014-2017) and gen_isrg_1821.py (2018-2021)",
                                "gen_isrg_1417.py (2014-2017), gen_isrg_1821.py (2018-2021) and gen_isrg_2226.py (2022-2026)")
assert f["_doc"] != old["_doc"]

out = A.out or os.path.join(REPO, "retro", "facts", "ISRG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_isrg_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(f['sources'])} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {cl}")
for pr in prints[-20:]:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ia_pct"], pr["sys_pct"], pr["gm_bp"], pr["opm_bp"], pr["eps_q"], pr["eps_pct"],
          pr.get("fy_actual", {}).get("eps_normalized"))
for v in vintages[-5:]:
    print(v["published"], v["eps_normalized"], v.get("eps_published"), v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"])
for k, t in f["one_off_tests"].items():
    if k[:4].isdigit() and len(k) == 4 and int(k) >= 2021:
        print(k, t.get("charges_m"), t.get("gains_m"), t.get("net_income_m"))
for g in f["guides"][len(old["guides"]):]:
    print(g["published"], g["fy"], g.get("q_rev_guide"), g.get("procedure_growth"), g.get("procedure_words", ""))
