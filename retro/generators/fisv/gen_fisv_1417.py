#!/usr/bin/env python3
"""
Extend retro/facts/FISV.json with 2014-2017 (filings accepted 2013-12-19 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fisv.py and gen_fisv_1013.py (whose helpers it imports): each raw figure is read from its own
labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quotation is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 798354 <dir>
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 2013-12-19 --to 2018-03-15 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/fisv/gen_fisv.py --filings <dir> --out <dir>/FISV_0809.json
    python3 -I retro/generators/fisv/gen_fisv_1013.py --filings <dir> --facts-in <dir>/FISV_0809.json --out <dir>/FISV_0813.json
    python3 -I retro/generators/fisv/gen_fisv_1417.py --filings <dir> --facts-in <dir>/FISV_0813.json [--out retro/facts/FISV.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fisv_1417.json

--facts-in is the 2008-2013 sheet gen_fisv_1013.py writes (default: retro/facts/FISV.json, which must then hold 2008-2013 only). (The
fetch reaches 2018-03-15 only so the listing is complete; nothing accepted after 2017-12-31 is read.) What the batch reads and decides
is in retro/README.md, "FISV 2014-2017". Later batches append with their own generator (gen_fisv_1821.py and on).
"""
import argparse
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import gen_fisv as G  # noqa: E402   (Filing, record, nums, g1, URL, CIK; G.CHECK collects this run's strings)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--filings", required=True)
ap.add_argument("--facts-in")
ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FISV.json"))
A = ap.parse_args()
R = A.filings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FISV.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
assert any(s["published"] > "2009-12-31" for s in old["sources"].values()), "--facts-in must hold 2010-2013"
f_ = copy.deepcopy(old)
F = lambda acc, pat="*": G.Filing(R, acc, pat)
sid = {}


def add_source(key, published, filed, title, acc, supports):
    n = f"FV{len(f_['sources']) + 1}"
    assert n not in f_["sources"]
    f_["sources"][n] = {"published": published, "filed": filed, "title": title,
                        "url": G.URL.format(cik=G.CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    sid[key] = n
    return n


# ── the 10-Ks: fiscal year -> (accession, the date a fact gets, EDGAR's acceptance) ──
TENK = {
    2013: ("0001193125-14-060861", "2014-02-21", "accepted 2014-02-20 16:55 ET, after the close: counts from 2014-02-21"),
    2014: ("0001193125-15-056319", "2015-02-23", "accepted 2015-02-20 16:13 ET, after the close: counts from 2015-02-23"),
    2015: ("0001628280-16-011435", "2016-02-22", "accepted 2016-02-19 16:54 ET, after the close: counts from 2016-02-22"),
    2016: ("0000798354-17-000006", "2017-02-24", "accepted 2017-02-23 16:49 ET, after the close: counts from 2017-02-24"),
}
K = {fy: F(v[0], "10-K__*") for fy, v in TENK.items()}
for fy in sorted(TENK):
    acc, pub, filed = TENK[fy]
    add_source(("10-K", fy), pub, filed, f"Fiserv FY{fy} 10-K (CIK 798354)", acc,
               "the selected financial data, the statements of income and cash flows and the segment note; history vintage")

# Item 6 (five years, millions; per-share figures on the 2013 split's basis) and the statement of income (three years)
ITEM6 = {2013: (r"^Total revenue \| 4,814 \| 4,436 \| 4,289 \| 4,088 \| 4,032$", r"^Continuing operations \| 2\.44 \| 2\.15 \| 1\.69"),
         2014: (r"^Total revenue \| 5,066 \| 4,814 \| 4,436 \| 4,289 \| 4,088$", r"^Continuing operations \| 2\.99 \| 2\.44 \| 2\.15"),
         2015: (r"^Total revenue \| 5,254 \| 5,066 \| 4,814 \| 4,436 \| 4,289$", r"^Continuing operations \| 2\.99 \| 2\.99 \| 2\.44"),
         2016: (r"^Total revenue \| 5,505 \| 5,254 \| 5,066 \| 4,814 \| 4,436$", r"^Continuing operations \| 4\.15 \| 2\.99 \| 2\.99")}
FIVE, STMT = {}, {}
for fy, (rr, er) in ITEM6.items():
    f = K[fy]
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"^Item 6\.?( \|)? Selected Financial Data", ln))
    rl, rv = f.row(rr, i)
    el, ev = f.row(er, i)       # the second 'Continuing operations' row after Item 6's basic one: diluted
    assert len(rv) == 5 and len(ev) == 5
    bl, bv = f.row(r"^Continuing operations \|", i)
    assert bl != el, (fy, "Item 6's first continuing row is basic, the diluted row follows")
    FIVE[fy] = ({fy - k: (ev[k], rv[k] * 1000.0) for k in range(5)}, [rl, el])
    j = f.index("Consolidated Statements of Income")
    j = next(k for k in range(j, len(f.lines)) if re.match(r"^Processing and services \| [\d,]+ \| [\d,]+ \| [\d,]+$", f.lines[k]))
    got = {}
    for k_, r_ in {"ps": r"^Processing and services \| [\d,]+ \| [\d,]+ \| [\d,]+$", "rev": r"^Total revenues? \| [\d,]+ \| [\d,]+ \| [\d,]+$",
                   "oi": r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+$",
                   "pti": r"^Income from continuing operations before income taxes and income from investment in unconsolidated affiliate "
                          r"\| [\d,]+ \| [\d,]+ \| [\d,]+$",
                   "tax": r"^Income tax provision \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$", "sh": r"^Diluted \| [\d.]+ \| [\d.]+ \| [\d.]+$"}.items():
        got[k_] = f.row(r_, j)
    STMT[fy] = {k: [x * (1.0 if k == "sh" else 1000.0) for x in v[1]] for k, v in got.items()} | {"rows": {k: v[0] for k, v in got.items()}}
    for k_ in ("ps", "rev", "oi", "pti", "tax", "sh"):
        assert len(STMT[fy][k_]) == 3, (fy, k_)
    assert STMT[fy]["rev"][0] == FIVE[fy][0][fy][1], (fy, "Item 6 and the statement agree on the year's revenue")

# ── the 2013-2016 history vintages: each year from the latest filing that reports it; years before the new 10-K's Item 6 (EPS and
# revenue) or statement (diluted shares) carried from the latest earlier vintage, with their own sources (so the builder's on_basis
# restates the ones published before the 2013 split) ──
vintages = f_["history_vintages"]
BIZ = r"Fiserv, Inc\. is a leading global provider of financial services technology\."
SEG = {2013: (r"^Total revenue \| 2,552 \| 2,309 \| \(47\) \| 4,814$", r"^Total revenue \| 2,443 \| 2,040 \| \(47\) \| 4,436$"),
       2014: (r"^Total revenue \| 2,747 \| 2,367 \| \(48\) \| 5,066$", r"^Total revenue \| 2,552 \| 2,309 \| \(47\) \| 4,814$"),
       2015: (r"^Total revenue \| 2,862 \| 2,443 \| \(51\) \| 5,254$", r"^Total revenue \| 2,747 \| 2,367 \| \(48\) \| 5,066$"),
       2016: (r"^Total revenue \| 3,090 \| 2,477 \| \(62\) \| 5,505$", r"^Total revenue \| 2,862 \| 2,443 \| \(51\) \| 5,254$")}
# the later live themes (ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION from 2015-12-12), read on each 10-K's
# own words: the FY2013 10-K is the vintage in force on 2015-01-01, so every vintage of the range carries the reading
ECOM = r"The success of our electronic commerce business(es)? also relies in part on [^.]*\."
for fy in sorted(TENK):
    f = K[fy]
    prev = vintages[-1]
    me = sid[("10-K", fy)]
    eps, esrc, rev, rsrc, sh, ssrc, shp = {}, {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if y in FIVE[fy][0]:
            eps[ys], esrc[ys] = FIVE[fy][0][y][0], me
            rev[ys], rsrc[ys] = round(FIVE[fy][0][y][1] / 1e6, 6), me
        else:
            eps[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in (fy, fy - 1, fy - 2):
            sh[ys], ssrc[ys] = round(STMT[fy]["sh"][fy - y], 3), me
        else:
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
            if ys in prev.get("shares_published_m", {}):
                shp[ys] = prev["shares_published_m"][ys]
    S = STMT[fy]
    cfo_l, cfo = f.row(r"^Net cash provided by operating activities from continuing operations \| [\d,]+ \|")
    k0 = f.lines.index(cfo_l)
    capex_l, capex = f.row(r"^Capital expenditures, including capitalization of software costs \|", k0)
    buy_l, buy = f.row(r"^Purchases of treasury stock( , including employee shares withheld for tax obligations|, including employee shares "
                       r"withheld for tax obligations)? \| \(", k0)
    cfo, capex, buy = cfo[0], capex[0], buy[0]
    cyc = re.findall(r"[^.|]*\bcyclical\b[^.]*\.", f.flat, re.I)
    assert not cyc, (fy, "a 10-K calls something cyclical: read it first", cyc)
    why = (f"'{f.find(BIZ)}' (the FY{fy} 10-K's own words); the FY{fy} 10-K does not use the word cyclical: DURABLE (the MU, CAT "
           "and TMO rule; label only)")
    cq = f.find(r"Our principal competitors include [^.]*\.")
    ci = max(i for i, ln in enumerate(f.lines) if ln.strip() == "Competition")
    sect = " ".join(f.lines[ci:ci + 14])
    assert not re.search(r"\bIndian?\b|off-?shore", sect, re.I), (fy, "an offshore competitor named in the Competition section")
    assert not re.search(r"\boffshore\b", f.flat, re.I), (fy, "the 10-K uses the word offshore: quote it")
    assert not re.search(r"\bcloud\b", f.flat, re.I), (fy, "the 10-K uses the word cloud: read it first")
    for w in (r"e-?commerce", r"streaming", r"climate", r"greenhouse", r"carbon", r"\boil\b", r"fossil", r"cord[- ]cutting", r"television"):
        assert not re.search(w, f.flat, re.I), (fy, "the 10-K uses a theme's word: read it first", w)
    offshore = {"competitors_quote": cq,
                "absent": f"Fiserv's FY{fy} 10-K names no offshore or Indian provider among its competitors ('{cq}'); it does not use the word "
                          "offshore"}
    cloud = {"absent": f"the FY{fy} 10-K does not contain the word cloud (its competitors: '{cq}')"}
    ecq = f.find(ECOM)
    theme_notes = {
        "ECOMMERCE": (f"out of scope: Fiserv is a financial services technology provider, not a physical retailer, mall, grocer or "
                      f"distributor; the FY{fy} 10-K does not use the word e-commerce, and its 'electronic commerce' is Fiserv's own "
                      f"payments business ('{ecq}')"),
        "STREAMING": (f"out of scope: Fiserv owns no linear TV network or pay-TV bundle; the FY{fy} 10-K does not use the words streaming, "
                      "television or cord-cutting"),
        "ENERGY_TRANSITION": (f"out of scope: Fiserv holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K does not use the "
                              "words climate, greenhouse, carbon, oil or fossil"),
    }
    cur_l, pri_l = SEG[fy]
    gl = [f.row(cur_l)[0], f.row(pri_l)[0]]
    cur, pri = G.nums(gl[0]), G.nums(gl[1])
    groups = [[n_, round(cur[k] / 1000, 4), G.g1(pri[k], cur[k])] for k, n_ in enumerate(["Payments", "Financial"])]
    basis = f"FY{fy % 100:02d} segment total revenues before Corporate and Other (the FY{fy} 10-K's segment note)"
    rv_, oi_, pt_, ps_ = S["rev"], S["oi"], S["pti"], S["ps"]
    tx = abs(S["tax"][0])
    nd = f.find(r"We have never paid dividends on our common stock, and we do not anticipate paying dividends in the foreseeable future\.")
    spans = []
    for y in sorted(esrc):
        k_ = esrc[y]
        if spans and spans[-1][2] == k_:
            spans[-1][1] = y
        else:
            spans.append([y, y, k_])
    src_title = lambda s: f_["sources"][s]["title"].replace("Fiserv ", "the ").replace(" (CIK 798354)", "")
    norm_txt = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                + "; ".join((f"{a}-{b}" if a != b else a) + f" {src_title(k_)}" for a, b, k_ in spans)
                + f"; the FY{fy} 10-K's five years on the 2013 two-for-one split's basis, the earlier ones as their own filings published "
                  "them, before it; net income per diluted share where a table reports no continuing figure, to FY2003: seams as "
                  "published, the dispositions of each filing in its own years); the company's adjusted EPS removes the recurring "
                  f"amortization of acquisition-related intangible assets, so GAAP stands; no year of {fy - 9}-{fy} meets the AAPL FY2002 "
                  "test or its mirror (the largest listed items, 2008's loss on the sale of businesses, 2011's $85M loss on early debt "
                  "extinguishment, 2013's StoneRiver gain"
                + (", 2015's $85M loss on early debt extinguishment" if fy >= 2015 else "")
                + (" and 2016's StoneRiver gain" if fy >= 2016 else "")
                + ", are under a fifth of their years' EPS)")
    v = {
        "published": TENK[fy][1], "sources": [me], "company": "Fiserv, Inc.", "exchange": "Nasdaq", "symbol": "FISV",
        "business_line": ("financial services technology for banks, thrifts, credit unions and other financial institutions: account and "
                          "transaction processing, outsourcing, electronic bill payment, debit and Internet banking"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published_m": shp,
        "pe_window_start": f"{fy - 9}-01-01",
        "prev_fy_op_margin": round(oi_[0] / rv_[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi_[0] / 1000:,.1f}M / total revenue ${rv_[0] / 1000:,.1f}M (FY{fy} 10-K)",
        "check_pretax_margin": round(pt_[0] / rv_[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes / total revenue",
        "tax_rate": round(tx / pt_[0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax provision ${tx / 1000:,.1f}M / pre-tax income from continuing operations ${pt_[0] / 1000:,.1f}M",
        "prev_fy_sales_growth": G.g1(rv_[1], rv_[0]), "prev_fy_ps_growth": G.g1(ps_[1], ps_[0]),
        "normalization": norm_txt,
        "shares_note": ("diluted weighted-average shares, millions (each year from the latest statement of income that reports it; the "
                        "FY1999 and FY2000 statements' counts times 1.5 for the 2001 three-for-two split; counts published before the 2013 "
                        "two-for-one split as published, restated by the builder)"),
        "margin_signal_name": "Operating margin change (GAAP)", "kind": "DURABLE",
        "kind_text": "A financial-institution processor", "why": why, "offshore": offshore, "cloud": cloud, "theme_notes": theme_notes,
        "groups": groups, "groups_basis": basis, "group_rows": gl,
        "fcf_b": round((cfo + capex) / 1000, 3),
        "revenue_note": ("total revenues, each year from the latest filing that reports them ('Revenues' to FY2001, without customer "
                         "reimbursements; 'Total revenues' from the FY2002 statement of income, which adds the reimbursements back to 2000 "
                         "under EITF 01-14: a seam between 1999 and 2000, as published; 'Total revenue' from the FY2010 10-K)"),
        "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities from continuing operations ${cfo:,.1f}M less capital expenditures "
                    f"${-capex:,.1f}M (the statement of cash flows)",
        "cash_return_text": f"purchases of treasury stock ${-buy:,.1f}M in {fy} (the statement of cash flows); no dividend",
        "rows": {"cfo": cfo_l, "capex": capex_l, "buy": buy_l, "tax": S["rows"]["tax"], "stmt": list(S["rows"].values()),
                 "five": FIVE[fy][1]},
        "split_note": prev["split_note"],
        "carried_from": prev["published"],
        "no_dividend_quote": nd,
    }
    vintages.append(v)

# ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 print (early February)", 4: "Q1 print (late April)"}
REL = [  # quarter, fy, q, accession, published, acceptance (ET)
    ("Q4 2013", 2013, 4, "0001193125-14-036870", "2014-02-06", "2014-02-05 16:14"),
    ("Q1 2014", 2014, 1, "0001193125-14-167333", "2014-04-30", "2014-04-29 16:31"),
    ("Q2 2014", 2014, 2, "0001193125-14-284652", "2014-07-30", "2014-07-29 16:18"),
    ("Q3 2014", 2014, 3, "0001193125-14-385056", "2014-10-29", "2014-10-28 16:14"),
    ("Q4 2014", 2014, 4, "0001193125-15-031591", "2015-02-04", "2015-02-03 16:27"),
    ("Q1 2015", 2015, 1, "0001193125-15-172138", "2015-05-06", "2015-05-05 16:21"),
    ("Q2 2015", 2015, 2, "0001193125-15-268301", "2015-07-30", "2015-07-29 16:19"),
    ("Q3 2015", 2015, 3, "0001193125-15-354711", "2015-10-28", "2015-10-27 16:18"),
    ("Q4 2015", 2015, 4, "0001193125-16-447656", "2016-02-03", "2016-02-02 16:14"),
    ("Q1 2016", 2016, 1, "0001193125-16-579922", "2016-05-06", "2016-05-05 16:15"),
    ("Q2 2016", 2016, 2, "0000798354-16-000015", "2016-08-03", "2016-08-02 16:14"),
    ("Q3 2016", 2016, 3, "0000798354-16-000020", "2016-10-27", "2016-10-26 16:18"),
    ("Q4 2016", 2016, 4, "0000798354-17-000003", "2017-02-09", "2017-02-08 16:19"),
    ("Q1 2017", 2017, 1, "0000798354-17-000009", "2017-04-27", "2017-04-26 16:13"),
    ("Q2 2017", 2017, 2, "0000798354-17-000017", "2017-08-02", "2017-08-01 16:19"),
    ("Q3 2017", 2017, 3, "0000798354-17-000021", "2017-11-01", "2017-10-31 16:15"),
]
relmap = {x[0]: x for x in REL}
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
PTI = (r"^Income (from continuing operations )?before income taxes ?and ?income from investment in unconsolidated affiliate( \d)? "
       r"\| [\d,]+")
EPS_ROW = r"^(Continuing operations|GAAP earnings per share - diluted)[ ()\d]*\| \d+\.\d\d"
for quarter, fy, q, acc, pub, acc_t in REL:
    f = F(acc, "EX-99.1*")
    timing = f"8-K accepted {acc_t} ET, after the close: counts from {pub}"
    src = add_source(("rel", quarter), pub, timing.replace("8-K ", ""), f"Fiserv {quarter} results (8-K Item 2.02, Exhibit 99.1)", acc,
                     f"{quarter}: processing and services and total revenue, operating income, pre-tax income, diluted EPS and shares, "
                     "internal revenue growth" + (", the full year" if q == 4 else "") + ", the outlook")
    assert re.search(r"(Fourth|First|Second|Third) Quarter", f.text) and f"{fy}" in f.text
    i0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^(Fiserv, Inc\. )?Condensed Consolidated Statements of Income", ln))
    rows, v = {}, {}
    for k, r_ in {"ps": r"^Processing and services \| [\d,]+", "rev": r"^Total revenues? \| [\d,]+", "oi": r"^Operating income \| [\d,]+",
                  "pti": PTI, "eps": EPS_ROW,
                  "sh": r"^Diluted shares used in computing earnings( \(loss\))? per share \|"}.items():
        rows[k], v[k] = f.row(r_, i0)
    eps_basis = ("diluted from continuing operations" if rows["eps"].startswith("Continuing operations") else
                 "GAAP diluted (no discontinued operations, so the figure from continuing operations)")
    ig = next(i for i, ln in enumerate(f.lines) if re.match(r"^(Adjusted )?Internal Revenue Growth( \d)? \|", ln))
    il, _ = f.row(r"^Total Company( \(\d\))? \|", ig)
    c0 = il.split("|")[1].strip()
    ival = -int(re.sub(r"\D", "", c0)) if c0.startswith("(") else int(c0.rstrip("%"))
    rows["internal"] = il
    raw = {"ps_m": v["ps"][0], "ps_prior_m": v["ps"][1], "rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "oi_m": v["oi"][0],
           "oi_prior_m": v["oi"][1], "pti_m": v["pti"][0], "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0], "internal_pct": float(ival)}
    adj_lbl = f.lines[ig].startswith("Adjusted")
    iscope = (("total company, adjusted" if adj_lbl else "total company, 'internal revenue growth'")
              + " (without postage reimbursements, with deferred revenue purchase accounting adjustments, excluding acquired revenue"
              + ("" if adj_lbl else " and dispositions") + ")")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "release_time": timing,
         "raw": raw, "rows": rows, "internal_scope": iscope,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": G.g1(raw["rev_prior_m"], raw["rev_m"]),
         "ps_pct": G.g1(raw["ps_prior_m"], raw["ps_m"]), "internal_pct": float(ival),
         "eps_pct": round((raw["eps_q"] - raw["eps_q_prior"]) / abs(raw["eps_q_prior"]) * 100 + 0.0, 1),
         "opm": mg(raw["oi_m"], raw["rev_m"]),
         "opm_bp": round((mg(raw["oi_m"], raw["rev_m"]) - mg(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": NEXT[q]}
    p["sales_note"] = (f"total revenue ${raw['rev_m']:,.1f}M vs ${raw['rev_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%), "
                       f"processing and services ${raw['ps_m']:,.1f}M vs ${raw['ps_prior_m']:,.1f}M ({p['ps_pct']:+.1f}%)")
    p["seg_note"] = f"internal revenue growth {ival:+d}% as stated ({iscope}; the release's table: '{il}')"
    p["margin_note"] = (f"operating margin {p['opm']:.2f}% of total revenue ({p['opm_bp']:+.0f}bp), pre-tax income "
                        f"${raw['pti_m']:,.1f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"{eps_basis} ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f} (GAAP)"
    if q == 4:
        tl, tv = f.row(r"^Income tax provision( \(\d\))*( \(\d\))? \| \(?[\d,]+", i0)
        yr = {k: v[k][2] for k in ("ps", "rev", "oi", "pti", "sh")}
        yp = {k: v[k][3] for k in ("ps", "rev", "sh")}
        tax = abs(tv[2])
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": v["eps"][2], "revenue_usd_b": round(yr["rev"] / 1000, 6),
            "diluted_shares_m": round(yr["sh"], 3), "margin": mg(yr["oi"], yr["rev"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.1f}M / total revenue ${yr['rev']:,.1f}M ({quarter} release)",
            "pretax_margin": mg(yr["pti"], yr["rev"]), "tax_rate": round(tax / yr["pti"], 4),
            "tax_note": f"FY{fy % 100:02d} income tax provision ${tax:,.1f}M / pre-tax income ${yr['pti']:,.1f}M ({quarter} release)",
            "sales_growth": G.g1(yp["rev"], yr["rev"]), "ps_growth": G.g1(yp["ps"], yr["ps"]),
            "note": f"the {quarter} release's full year: {eps_basis} EPS ${v['eps'][2]:.2f}, total revenue "
                    f"${yr['rev']:,.1f}M, {yr['sh']:,.3f}M diluted shares (GAAP; the 10-K replaces them)",
            "prior": {"fy": fy - 1, "eps": v["eps"][3], "revenue_usd_b": round(yp["rev"] / 1000, 6), "diluted_shares_m": round(yp["sh"], 3)}}
        p["rows"]["tax"] = tl
        f_["restatements"].append({"published": pub, "source": src, "doc": f"{quarter} release", "eps": {str(fy - 1): v["eps"][3]},
                                   "revenue_usd_b": {str(fy - 1): round(yp["rev"] / 1000, 6)},
                                   "diluted_shares_m": {str(fy - 1): round(yp["sh"], 3)},
                                   "why": "the year-ago column as the release publishes it"
                                          + (", on the 2013 split's basis and without Club Solutions (discontinued)" if fy == 2013 else "")})
    f_["prints"].append(p)

# ── EPS: every range of 2014-2017 is the adjusted EPS (it removes the recurring amortization of acquisition-related intangible
# assets): display only, no field (the 2008-2013 reading) ──
WHY = (r"(Examples of non-cash or (unusual|other) items may include, but are not limited to, [^.]*non-cash intangible asset amortization "
       r"expense associated with acquisitions[^.]*\.|Non-cash or other items may be significant and include, but are not limited to, "
       r"[^.]*non-cash intangible asset amortization expense associated with acquisitions[^.]*\.)")
ADJ = [("Q4 2013", 2014, [3.28, 3.37], r"The company expects adjusted earnings per share in a range of \$3\.28 to \$3\.37"),
       ("Q1 2014", 2014, [3.28, 3.37], r"adjusted earnings per share in a range of \$3\.28 to \$3\.37"),
       ("Q2 2014", 2014, [3.31, 3.37], r"The company now expects 2014 adjusted earnings per share to be in a range of \$3\.31 to \$3\.37"),
       ("Q3 2014", 2014, [3.34, 3.38], r"The company now expects 2014 adjusted earnings per share to be in a range of \$3\.34 to \$3\.38"),
       ("Q4 2014", 2015, [3.73, 3.83], r"The company also expects adjusted earnings per share in a range of \$3\.73 to \$3\.83"),
       ("Q1 2015", 2015, [3.73, 3.83], r"adjusted earnings per share in a range of \$3\.73 to \$3\.83"),
       ("Q2 2015", 2015, [3.73, 3.83], r"adjusted earnings per share in a range of \$3\.73 to \$3\.83"),
       ("Q3 2015", 2015, [3.84, 3.87], r"adjusted earnings per share in a range of \$3\.84 to \$3\.87 versus the previous range of \$3\.73 to "
                                       r"\$3\.83"),
       ("Q4 2015", 2016, [4.32, 4.44], r"The company also expects adjusted earnings per share in a range of \$4\.32 to \$4\.44"),
       ("Q1 2016", 2016, [4.32, 4.44], r"adjusted earnings per share in a range of \$4\.32 to \$4\.44"),
       ("Q2 2016", 2016, [4.38, 4.45], r"The company now expects 2016 adjusted earnings per share to be in a range of \$4\.38 to \$4\.45"),
       ("Q3 2016", 2016, [4.43, 4.46], r"adjusted earnings per share in a range of \$4\.43 to \$4\.46"),
       ("Q4 2016", 2017, [5.03, 5.17], r"The company also expects adjusted earnings per share in a range of \$5\.03 to \$5\.17"),
       ("Q1 2017", 2017, [5.03, 5.17], r"adjusted earnings per share in a range of \$5\.03 to \$5\.17"),
       ("Q2 2017", 2017, [5.03, 5.17], r"adjusted earnings per share in a range of \$5\.03 to \$5\.17"),
       ("Q3 2017", 2017, [5.05, 5.12], r"adjusted earnings per share in a range of \$5\.05 to \$5\.12")]
for qtr, gfy, rng, rx in ADJ:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    assert all(f"${x:.2f}" in qt for x in rng), (qtr, qt)
    why = f.find(WHY)
    f_["adj_eps_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release",
                                 "eps_adj": rng, "quote": qt, "adj_why": why})

# ── revenue: the fiscal year's internal revenue growth guide (no next-quarter guide in 2014-2017) ──
BASIS = ("adjusted internal revenue growth (the company's organic measure: adjusted revenue without postage reimbursements and deferred "
         "revenue purchase accounting adjustments, excluding acquired revenue)")
BASIS15 = ("internal revenue growth (the company's organic measure, so named from the Q4 2014 release's outlook: adjusted revenue "
           "without postage reimbursements, with deferred revenue purchase accounting adjustments, excluding acquisitions and "
           "dispositions)")
RG = [("Q4 2013", 2014, [4, 4.5], r"Fiserv expects adjusted revenue growth in a range of 4 to 5 percent, and adjusted internal revenue "
                                  r"growth of 4 to 4\.5 percent"),
      ("Q1 2014", 2014, [4, 4.5], r"Fiserv continues to expect 2014 adjusted revenue growth in a range of 4 to 5 percent, adjusted internal "
                                  r"revenue growth of 4 to 4\.5 percent"),
      ("Q2 2014", 2014, [4, 4.5], r"Fiserv continues to expect 2014 adjusted revenue growth in a range of 4 to 5 percent and adjusted "
                                  r"internal revenue growth of 4 to 4\.5 percent"),
      ("Q3 2014", 2014, [4, 4.5], r"Fiserv continues to expect 2014 adjusted revenue growth in a range of 4 to 5 percent and adjusted "
                                  r"internal revenue growth of 4 to 4\.5 percent"),
      ("Q4 2014", 2015, [5, 6], r"Fiserv expects adjusted internal revenue to grow in a range of 5 to 6 percent"),
      ("Q1 2015", 2015, [5, 6], r"Fiserv continues to expect 2015 internal revenue growth in a range of 5 to 6 percent"),
      ("Q2 2015", 2015, [5, 6], r"Fiserv continues to expect 2015 internal revenue growth in a range of 5 to 6 percent"),
      ("Q3 2015", 2015, [5, 5], r"Fiserv expects 2015 internal revenue growth of 5 percent"),
      ("Q4 2015", 2016, [5, 6], r"Fiserv expects internal revenue to grow in a range of 5 to 6 percent"),
      ("Q1 2016", 2016, [5, 6], r"Fiserv continues to expect 2016 internal revenue growth in a range of 5 to 6 percent"),
      ("Q2 2016", 2016, [5, 6], r"Fiserv continues to expect 2016 internal revenue growth in a range of 5 to 6 percent"),
      ("Q3 2016", 2016, [4, 4], r"Fiserv expects 2016 internal revenue growth of 4 percent"),
      ("Q4 2016", 2017, [4, 5], r"Fiserv expects internal revenue to grow in a range of 4 to 5 percent"),
      ("Q1 2017", 2017, [4, 5], r"Fiserv continues to expect 2017 internal revenue growth in a range of 4 to 5 percent"),
      ("Q2 2017", 2017, [4, 5], r"Fiserv continues to expect 2017 internal revenue growth in a range of 4 to 5 percent"),
      ("Q3 2017", 2017, [4, 4], r"For the full year, Fiserv expects internal revenue growth of 4 percent")]
for qtr, gfy, rng, rx in RG:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    extra = ("; the adjusted revenue growth in the same sentence, with acquisitions in, is shown only"
             if "adjusted revenue growth" in qt.replace("adjusted internal revenue growth", "") else "")
    point = "; a point" if rng[0] == rng[1] else ""
    f_["rev_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release", "kind": "fy",
                             "quarter": None, "rev_growth": rng, "quote": qt,
                             "basis": (BASIS if gfy == 2014 else BASIS15) + extra + point})
f_["guide_words"].sort(key=lambda w: w["published"])
f_["rev_guides"].sort(key=lambda g: g["published"])
f_["adj_eps_guides"].sort(key=lambda g: g["published"])

# ── no dividend (each 10-K repeats it) ──
for fy in sorted(TENK):
    f_["dividends"].append({"published": TENK[fy][1], "quarterly": 0.0, "source": sid[("10-K", fy)],
                            "note": f"no dividend: '{vintages[-4 + (fy - 2013)]['no_dividend_quote']}' (the FY{fy} 10-K)"})

f_["_doc"] = ("Point-in-time fact sheet for FISV retrospectives (retro/build_fisv.py): Fiserv, Inc. (Nasdaq: FISV, CIK 798354). Generated by "
              "retro/generators/fisv/gen_fisv.py (2008-2009), gen_fisv_1013.py (2010-2013) and gen_fisv_1417.py (2014-2017) from Fiserv's "
              "own SEC filings; do not edit by hand.")

# every earlier fact unchanged
for k in old:
    if k in ("_doc", "price_basis"):
        continue
    if isinstance(old[k], list):
        assert f_[k][:len(old[k])] == old[k] or k in ("guide_words", "rev_guides", "adj_eps_guides"), k
    elif isinstance(old[k], dict):
        assert all(f_[k][x] == old[k][x] for x in old[k]), k
for k in ("guide_words", "rev_guides", "adj_eps_guides"):
    assert all(x in f_[k] for x in old[k]) and [x for x in f_[k] if x["published"] <= "2013-12-31"] == old[k], k
for x in f_["sources"].values():
    assert x["published"] <= "2017-12-31", x
with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(f_, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_fisv_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(f_['prints'])} prints, {len(vintages)} vintages; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages[-4:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"])
for p in f_["prints"][-16:]:
    print(p["quarter"], {k: p[k] for k in ("sales_pct", "ps_pct", "internal_pct", "eps_q", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp",
                                          "diluted_shares_m")}, p.get("fy_actual", {}).get("eps"))
