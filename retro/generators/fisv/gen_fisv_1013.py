#!/usr/bin/env python3
"""
Extend retro/facts/FISV.json with 2010-2013 (filings accepted 2009-12-19 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fisv.py (whose helpers it imports): each raw figure is read from its own labelled row (the row text
is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quotation is asserted
present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the
repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 798354 <dir>
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 2009-12-19 --to 2014-03-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fisv/gen_fisv.py --filings <dir> --out <dir>/FISV_0809.json
    python3 -I retro/generators/fisv/gen_fisv_1013.py --filings <dir> --facts-in <dir>/FISV_0809.json [--out retro/facts/FISV.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fisv_1013.json

--facts-in is the 2008-2009 sheet gen_fisv.py writes (default: retro/facts/FISV.json, which must then hold 2008-2009 only). (The fetch
reaches 2014-03-15 only so the listing is complete; nothing accepted after 2013-12-31 is read.) What the batch reads and decides is in
retro/README.md, "FISV 2010-2013". Later batches append with their own generator (gen_fisv_1417.py and on).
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
import gen_fisv as G  # noqa: E402   (Filing, record, nums, pct, g1, URL, CIK; G.CHECK collects this run's strings)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--filings", required=True)
ap.add_argument("--facts-in")
ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FISV.json"))
A = ap.parse_args()
R = A.filings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FISV.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
    2009: ("0001193125-10-042577", "2010-02-26", "accepted 2010-02-26 14:29 ET, during the session"),
    2010: ("0001193125-11-045000", "2011-02-24", "accepted 2011-02-24 13:44 ET, during the session"),
    2011: ("0001193125-12-077375", "2012-02-24", "accepted 2012-02-24 12:26 ET, during the session"),
    2012: ("0001193125-13-071589", "2013-02-25", "accepted 2013-02-22 16:37 ET, after the close: counts from 2013-02-25"),
}
K = {fy: F(v[0], "10-K__*") for fy, v in TENK.items()}
for fy in sorted(TENK):
    acc, pub, filed = TENK[fy]
    add_source(("10-K", fy), pub, filed, f"Fiserv FY{fy} 10-K (CIK 798354)", acc,
               "the selected financial data, the statements of income and cash flows and the segment note; history vintage")

# Item 6 (five years, millions) and the statement of income (three years)
ITEM6 = {2009: (r"^Total revenues \| 4,077 \| 4,587 \| 3,677 \| 3,301 \| 3,009$", r"^Continuing operations \| 3\.04 \| 2\.20 \| 2\.44"),
         2010: (r"^Total revenue \| 4,133 \| 4,077 \| 4,587 \| 3,677 \| 3,301$", r"^Continuing operations \| 3\.34 \| 3\.04 \| 2\.20"),
         2011: (r"^Total revenue \| 4,337 \| 4,133 \| 4,077 \| 4,587 \| 3,677$", r"^Continuing operations \| 3\.40 \| 3\.34 \| 3\.04"),
         2012: (r"^Total revenue \| 4,482 \| 4,337 \| 4,133 \| 4,077 \| 4,587$", r"^Continuing operations \| 4\.34 \| 3\.40 \| 3\.34")}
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

# ── the 2009-2012 history vintages: each year from the latest filing that reports it; years before the new 10-K's Item 6 (EPS and
# revenue) or statement (diluted shares) carried from the latest earlier vintage ──
vintages = f_["history_vintages"]
BIZ = {2009: r"Fiserv, Inc\. and its subsidiaries \(collectively, the “Company”\) provide integrated information management and electronic "
             r"commerce systems and services, including transaction processing, electronic bill payment and presentment, business process "
             r"outsourcing, document distribution services, and software and systems solutions\.",
       2010: r"We provide financial services technology solutions, including electronic commerce systems and services such as transaction "
             r"processing, electronic bill payment and presentment, business process outsourcing, document distribution services, and "
             r"software and systems solutions\.",
       2011: r"We are a leading global provider of financial services technology\. We provide account processing systems, electronic "
             r"payments processing products and services, Internet and mobile banking systems, and related services\.",
       2012: r"We are a leading global provider of financial services technology\. We provide account processing systems, electronic "
             r"payments processing products and services, internet and mobile banking systems, and related services\."}
SEG = {2009: (r"^Total revenues \| 1,942 \| 2,160 \| \(25\) \| 4,077$", r"^Total revenues \| 1,992 \| 2,131 \| 513 \| \(49\) \| 4,587$",
              ["Financial", "Payments"]),
       2010: (r"^Total revenue \| 2,208 \| 1,951 \| \(26\) \| 4,133$", r"^Total revenue \| 2,160 \| 1,942 \| \(25\) \| 4,077$",
              ["Payments", "Financial"]),
       2011: (r"^Total revenue \| 2,381 \| 2,004 \| \(48\) \| 4,337$", r"^Total revenue \| 2,208 \| 1,951 \| \(26\) \| 4,133$",
              ["Payments", "Financial"]),
       2012: (r"^Total revenue \| 2,489 \| 2,040 \| \(47\) \| 4,482$", r"^Total revenue \| 2,381 \| 2,004 \| \(48\) \| 4,337$",
              ["Payments", "Financial"])}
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
    buy_l, buy = f.row(r"^Purchases of treasury stock \|", k0)
    cfo, capex, buy = cfo[0], capex[0], buy[0]
    cyc = re.findall(r"[^.|]*\bcyclical\b[^.]*\.", f.flat, re.I)
    assert not cyc, (fy, "a 10-K calls something cyclical: read it first", cyc)
    why = (f"'{f.find(BIZ[fy])}' (the FY{fy} 10-K's own words); the FY{fy} 10-K does not use the word cyclical: DURABLE (the MU, CAT "
           "and TMO rule; label only)")
    cq = f.find(r"Our principal competitors include [^.]*\.")
    ci = max(i for i, ln in enumerate(f.lines) if ln.strip() == "Competition")
    sect = " ".join(f.lines[ci:ci + 14])
    assert not re.search(r"\bIndian?\b|off-?shore", sect, re.I), (fy, "an offshore competitor named in the Competition section")
    assert not re.search(r"\boffshore\b", f.flat, re.I), (fy, "the 10-K uses the word offshore: quote it")
    assert not re.search(r"\bcloud\b", f.flat, re.I), (fy, "the 10-K uses the word cloud: read it first")
    offshore = {"competitors_quote": cq,
                "absent": f"Fiserv's FY{fy} 10-K names no offshore or Indian provider among its competitors ('{cq}'); it does not use the word "
                          "offshore"}
    cloud = {"absent": f"the FY{fy} 10-K does not contain the word cloud (its competitors: '{cq}')"}
    cur_l, pri_l, names = SEG[fy]
    gl = [f.row(cur_l)[0], f.row(pri_l)[0]]
    cur, pri = G.nums(gl[0]), G.nums(gl[1])
    if fy == 2009:      # the prior year's row has an Insurance column (sold 51% in 2008): Financial and Payments are its first two
        pass
    groups = [[n_, round(cur[k] / 1000, 4), G.g1(pri[k], cur[k])] for k, n_ in enumerate(names)]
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
                + "; net income per diluted share where a table reports no continuing figure, to FY2003: seams as published, the "
                  "dispositions of each filing in its own years); the company's adjusted EPS removes the recurring amortization of "
                  f"acquisition-related intangible assets, so GAAP stands; no year of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror "
                  "(the largest listed items, 2005's realized gain from the sale of investments, 2008's loss on the sale of businesses"
                + (" and 2011's $85M loss on early debt extinguishment" if fy >= 2011 else "")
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
                        "FY1999 and FY2000 statements' counts times 1.5 for the 2001 three-for-two split)"),
        "margin_signal_name": "Operating margin change (GAAP)", "kind": "DURABLE",
        "kind_text": "A financial-institution processor", "why": why, "offshore": offshore, "cloud": cloud,
        "groups": groups, "groups_basis": basis, "group_rows": gl,
        "fcf_b": round((cfo + capex) / 1000, 3),
        "revenue_note": ("total revenues, each year from the latest filing that reports them ('Revenues' to FY2001, without customer "
                         "reimbursements; 'Total revenues' from the FY2002 statement of income, which adds the reimbursements back to 2000 "
                         "under EITF 01-14: a seam between 1999 and 2000, as published" + ("; 'Total revenue' from the FY2010 10-K)" if fy >= 2010 else ")")),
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
    ("Q4 2009", 2009, 4, "0001193125-10-019582", "2010-02-03", "2010-02-02 16:35"),
    ("Q1 2010", 2010, 1, "0001193125-10-099427", "2010-04-30", "2010-04-29 16:30"),
    ("Q2 2010", 2010, 2, "0001193125-10-167383", "2010-07-28", "2010-07-27 16:21"),
    ("Q3 2010", 2010, 3, "0001193125-10-236696", "2010-10-27", "2010-10-26 16:22"),
    ("Q4 2010", 2010, 4, "0001193125-11-023237", "2011-02-04", "2011-02-03 16:21"),
    ("Q1 2011", 2011, 1, "0001193125-11-111976", "2011-04-28", "2011-04-27 16:26"),
    ("Q2 2011", 2011, 2, "0001193125-11-197523", "2011-07-27", "2011-07-26 16:42"),
    ("Q3 2011", 2011, 3, "0001193125-11-290787", "2011-11-02", "2011-11-01 16:35"),
    ("Q4 2011", 2011, 4, "0001193125-12-036807", "2012-02-03", "2012-02-02 16:22"),
    ("Q1 2012", 2012, 1, "0001193125-12-200994", "2012-05-02", "2012-05-01 16:38"),
    ("Q2 2012", 2012, 2, "0001193125-12-322562", "2012-07-31", "2012-07-30 16:35"),
    ("Q3 2012", 2012, 3, "0001193125-12-441539", "2012-10-31", "2012-10-30 16:24"),
    ("Q4 2012", 2012, 4, "0001193125-13-038859", "2013-02-06", "2013-02-05 16:42"),
    ("Q1 2013", 2013, 1, "0001193125-13-187341", "2013-05-01", "2013-04-30 16:21"),
    ("Q2 2013", 2013, 2, "0001193125-13-310226", "2013-07-31", "2013-07-30 16:18"),
    ("Q3 2013", 2013, 3, "0001193125-13-416039", "2013-10-30", "2013-10-29 16:33"),
]
relmap = {x[0]: x for x in REL}
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
for quarter, fy, q, acc, pub, acc_t in REL:
    f = F(acc, "EX-99.1*")
    timing = f"8-K accepted {acc_t} ET, after the close: counts from {pub}"
    src = add_source(("rel", quarter), pub, timing.replace("8-K ", ""), f"Fiserv {quarter} results (8-K Item 2.02, Exhibit 99.1)", acc,
                     f"{quarter}: processing and services and total revenue, operating income, pre-tax income from continuing operations, "
                     "diluted EPS from continuing operations and shares, adjusted internal revenue growth"
                     + (", the full year" if q == 4 else "") + ", the outlook")
    i0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^Condensed Consolidated Statements of Income", ln))
    rows, v = {}, {}
    for k, r_ in {"ps": r"^Processing and services \| [\d,]+", "rev": r"^Total revenues? \| [\d,]+", "oi": r"^Operating income \| [\d,]+",
                  "pti": r"^Income from continuing operations before income taxes and income from investment in unconsolidated affiliate \| [\d,]+",
                  "eps": r"^Continuing operations[ ()\d]*\| \d+\.\d\d",
                  "sh": r"^Diluted shares used in computing earnings( \(loss\))? per share \|"}.items():
        rows[k], v[k] = f.row(r_, i0)
    ig = f.index("Adjusted Internal Revenue Growth")
    il, _ = f.row(r"^Total Company( \(\d\))? \|", ig)
    c0 = il.split("|")[1].strip()
    ival = -int(re.sub(r"\D", "", c0)) if c0.startswith("(") else int(c0.rstrip("%"))
    rows["internal"] = il
    raw = {"ps_m": v["ps"][0], "ps_prior_m": v["ps"][1], "rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "oi_m": v["oi"][0],
           "oi_prior_m": v["oi"][1], "pti_m": v["pti"][0], "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0], "internal_pct": float(ival)}
    iscope = "total company, adjusted (without postage reimbursements, deferred revenue purchase accounting adjustments and acquired revenue)"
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
    cf = (" (Open Solutions in from 2013-01-14 and Club Solutions discontinued in both columns, as published)" if fy == 2013 else "")
    p["sales_note"] = (f"total revenue ${raw['rev_m']:,.1f}M vs ${raw['rev_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%), "
                       f"processing and services ${raw['ps_m']:,.1f}M vs ${raw['ps_prior_m']:,.1f}M ({p['ps_pct']:+.1f}%){cf}")
    p["seg_note"] = f"adjusted internal revenue growth {ival:+d}% as stated ({iscope}; the release's table: '{il}')"
    p["margin_note"] = (f"operating margin {p['opm']:.2f}% of total revenue ({p['opm_bp']:+.0f}bp), pre-tax income from continuing "
                        f"operations ${raw['pti_m']:,.1f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted from continuing operations ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f} (GAAP)"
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
            "tax_note": f"FY{fy % 100:02d} income tax provision ${tax:,.1f}M / pre-tax income from continuing operations ${yr['pti']:,.1f}M ({quarter} release)",
            "sales_growth": G.g1(yp["rev"], yr["rev"]), "ps_growth": G.g1(yp["ps"], yr["ps"]),
            "note": f"the {quarter} release's full year: diluted EPS from continuing operations ${v['eps'][2]:.2f}, total revenue "
                    f"${yr['rev']:,.1f}M, {yr['sh']:,.3f}M diluted shares (GAAP; the 10-K replaces them)",
            "prior": {"fy": fy - 1, "eps": v["eps"][3], "revenue_usd_b": round(yp["rev"] / 1000, 6), "diluted_shares_m": round(yp["sh"], 3)}}
        p["rows"]["tax"] = tl
        f_["restatements"].append({"published": pub, "source": src, "doc": f"{quarter} release", "eps": {str(fy - 1): v["eps"][3]},
                                   "revenue_usd_b": {str(fy - 1): round(yp["rev"] / 1000, 6)},
                                   "diluted_shares_m": {str(fy - 1): round(yp["sh"], 3)},
                                   "why": "the year-ago column as the release publishes it"})
    f_["prints"].append(p)

# ── EPS: every range of 2010-2013 is the adjusted EPS (it removes the recurring amortization of acquisition-related intangible
# assets): display only, no field (the SPGI eps_guide_amort, SYK and TMO rule) ──
ADJ = [("Q4 2009", 2010, [3.96, 4.07], r"The company expects its 2010 adjusted earnings per share from continuing operations to be in a range "
                                       r"of \$3\.96 to \$4\.07"),
       ("Q1 2010", 2010, [3.96, 4.07], r"Fiserv continues to expect full year adjusted earnings per share from continuing operations to be in "
                                       r"a range of \$3\.96 to \$4\.07"),
       ("Q2 2010", 2010, [3.96, 4.07], r"Fiserv continues to expect full year adjusted earnings per share from continuing operations to be in "
                                       r"a range of \$3\.96 to \$4\.07"),
       ("Q3 2010", 2010, [3.96, 4.07], r"Fiserv continues to expect full year adjusted earnings per share from continuing operations to be in "
                                       r"a range of \$3\.96 to \$4\.07"),
       ("Q4 2010", 2011, [4.42, 4.54], r"The company also expects 2011 adjusted earnings per share to be in a range of \$4\.42 to \$4\.54"),
       ("Q1 2011", 2011, [4.42, 4.54], r"The company also expects 2011 adjusted earnings per share to be in a range of \$4\.42 to \$4\.54"),
       ("Q2 2011", 2011, [4.42, 4.54], r"The company also expects 2011 adjusted earnings per share to be in a range of \$4\.42 to \$4\.54"),
       ("Q3 2011", 2011, [4.54, 4.60], r"The company has raised its expectation for 2011 adjusted earnings per share from a range of \$4\.42 "
                                       r"to \$4\.54 to a range of \$4\.54 to \$4\.60"),
       ("Q4 2011", 2012, [5.04, 5.20], r"The company also expects 2012 adjusted earnings per share to be in a range of \$5\.04 to \$5\.20"),
       ("Q1 2012", 2012, [5.04, 5.20], r"The company also expects 2012 adjusted earnings per share to be in a range of \$5\.04 to \$5\.20"),
       ("Q2 2012", 2012, [5.08, 5.20], r"The company now expects 2012 adjusted earnings per share to be in a range of \$5\.08 to \$5\.20"),
       ("Q3 2012", 2012, [5.08, 5.20], r"adjusted earnings per share to be in a range of \$5\.08 to \$5\.20"),
       ("Q4 2012", 2013, [5.88, 6.07], r"The company also expects adjusted earnings per share to be in a range of \$5\.88 to \$6\.07"),
       ("Q1 2013", 2013, [5.84, 6.03], r"Adjusted earnings per share has been revised for the Club Solutions divestiture and is expected to be "
                                       r"in a range of \$5\.84 to \$6\.03"),
       ("Q2 2013", 2013, [5.84, 6.03], r"adjusted earnings per share to be in a range of \$5\.84 to \$6\.03"),
       ("Q3 2013", 2013, [5.94, 6.02], r"Fiserv expects its full year 2013 adjusted earnings per share from continuing operations to be in a "
                                       r"range of \$5\.94 to \$6\.02")]
for qtr, gfy, rng, rx in ADJ:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    assert all(f"${x:.2f}" in qt for x in rng), (qtr, qt)
    why = f.find(r"Examples of non-cash or (unusual|other) items may include, but are not limited to, [^.]*non-cash intangible asset "
                 r"amortization expense associated with acquisitions[^.]*\.")
    f_["adj_eps_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release",
                                 "eps_adj": rng, "quote": qt, "adj_why": why})

# ── revenue: the fiscal year's adjusted internal revenue growth guide (no next-quarter guide in 2010-2013) ──
BASIS = ("adjusted internal revenue growth (the company's organic measure: adjusted revenue without postage reimbursements and deferred "
         "revenue purchase accounting adjustments, excluding acquired revenue)")
RG = [("Q4 2009", 2010, [1, 3], r"Fiserv expects 2010 adjusted internal revenue growth to be in a range of 1 to 3 percent"),
      ("Q1 2010", 2010, [1, 3], r"The company also expects 2010 adjusted internal revenue growth to be in a range of 1 to 3 percent"),
      ("Q2 2010", 2010, [1, 3], r"The company also expects 2010 adjusted internal revenue growth to be in a range of 1 to 3 percent"),
      ("Q3 2010", 2010, [1, 3], r"The company also expects 2010 adjusted internal revenue growth to be in a range of 1 to 3 percent"),
      ("Q4 2010", 2011, [2, 4], r"Fiserv expects 2011 adjusted internal revenue growth to be in a range of 2 to 4 percent"),
      ("Q1 2011", 2011, [2, 4], r"Fiserv continues to expect 2011 adjusted internal revenue growth to be in a range of 2 to 4 percent"),
      ("Q2 2011", 2011, [2, 4], r"Fiserv continues to expect 2011 adjusted internal revenue growth to be in a range of 2 to 4 percent"),
      ("Q3 2011", 2011, [2, 4], r"Fiserv continues to expect 2011 adjusted internal revenue growth to be in a range of 2 to 4 percent"),
      ("Q4 2011", 2012, [3.0, 4.5], r"Fiserv expects 2012 adjusted revenue growth to be in a range of 4 to 6 percent and adjusted internal "
                                    r"revenue growth to be in a range of 3\.0 to 4\.5 percent"),
      ("Q1 2012", 2012, [3.0, 4.5], r"Fiserv continues to expect 2012 adjusted revenue growth to be in a range of 4 to 6 percent and adjusted "
                                    r"internal revenue growth to be in a range of 3\.0 to 4\.5 percent"),
      ("Q2 2012", 2012, [3.0, 4.5], r"Fiserv continues to expect 2012 adjusted revenue growth to be in a range of 4 to 6 percent and adjusted "
                                    r"internal revenue growth to be in a range of 3\.0 to 4\.5 percent"),
      ("Q3 2012", 2012, [3.0, 4.5], r"Fiserv continues to expect 2012 adjusted revenue growth to be in a range of 4 to 6 percent, adjusted "
                                    r"internal revenue growth to be in a range of 3\.0 to 4\.5 percent"),
      ("Q4 2012", 2013, [3, 4], r"Fiserv expects total adjusted revenue growth for 2013 to be in excess of 10 percent and adjusted internal "
                                r"revenue growth to be in a range of 3 to 4 percent"),
      ("Q1 2013", 2013, [3, 4], r"Fiserv continues to expect 2013 adjusted revenue growth to be in excess of 10 percent and adjusted internal "
                                r"revenue growth to be in a range of 3 to 4 percent"),
      ("Q2 2013", 2013, [3, 4], r"Fiserv continues to expect 2013 adjusted revenue growth to be in excess of 10 percent, adjusted internal "
                                r"revenue growth to be in a range of 3 to 4 percent"),
      ("Q3 2013", 2013, [3, 3], r"The company expects full year adjusted revenue growth of approximately 10 percent, and adjusted internal "
                                r"revenue growth of approximately 3 percent")]
for qtr, gfy, rng, rx in RG:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    extra = ("; the adjusted revenue growth in the same sentence, with acquisitions in, is shown only"
             if "adjusted revenue growth" in qt.replace("adjusted internal revenue growth", "") else "")
    f_["rev_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release", "kind": "fy",
                             "quarter": None, "rev_growth": rng, "quote": qt,
                             "basis": BASIS + extra + ("; 'approximately 3 percent' a point" if rng == [3, 3] else "")})

# ── the preliminary-results 8-K of 2013-01-14 (no print: no statement of income, the WM rule): 2012's adjusted internal revenue growth
# 'at 2 percent' is an estimate for the year just ended, read as that year's guide (the TMO and UPS rule); 2013's 3-4% a guide; the EPS
# growth figures are adjusted (display only, words) ──
f = F("0001193125-13-011981", "EX-99.1*")
s = add_source(("8-K", "2013-01-14"), "2013-01-15", "accepted 2013-01-14 16:47 ET, after the close: counts from 2013-01-15",
               "Fiserv 8-K: the Open Solutions acquisition and preliminary 2012 results and 2013 guidance (Items 1.01, 2.01, 2.02, 2.03; "
               "Exhibit 99.1)", "0001193125-13-011981",
               "preliminary 2012 and 2013 adjusted internal revenue growth (guides); adjusted EPS growth (words); the Open Solutions closing")
q12 = f.find(r"The company also anticipates its 2012 adjusted internal revenue growth to be at 2 percent for the full year\.")
q13 = f.find(r"On a preliminary basis for 2013, the company expects adjusted internal revenue growth of 3 to 4 percent, and 15 to 18 percent "
             r"adjusted earnings per share growth over 2012\.")
qe = f.find(r"Based on preliminary information, the company anticipates its 2012 adjusted earnings per share to increase approximately 12 "
            r"percent over 2011\.")
doc = "preliminary-results 8-K of 2013-01-14"
f_["rev_guides"].append({"fy": 2012, "published": "2013-01-15", "source": s, "doc": doc, "kind": "fy", "quarter": None, "rev_growth": [2, 2],
                         "quote": q12, "basis": BASIS + "; an estimate for the year just ended, read as its guide (the TMO and UPS rule), a "
                                                       "point"})
f_["rev_guides"].append({"fy": 2013, "published": "2013-01-15", "source": s, "doc": doc, "kind": "fy", "quarter": None, "rev_growth": [3, 4],
                         "quote": q13, "basis": BASIS + "; preliminary"})
f_["guide_words"] += [{"fy": 2012, "published": "2013-01-15", "source": s, "about": "eps", "quote": qe},
                      {"fy": 2013, "published": "2013-01-15", "source": s, "about": "eps", "quote": q13}]
f_["guide_words"].sort(key=lambda w: w["published"])
f_["rev_guides"].sort(key=lambda g: g["published"])
f_["adj_eps_guides"].sort(key=lambda g: g["published"])

# ── no dividend (each 10-K repeats it) ──
for fy in sorted(TENK):
    f_["dividends"].append({"published": TENK[fy][1], "quarterly": 0.0, "source": sid[("10-K", fy)],
                            "note": f"no dividend: '{vintages[-4 + (fy - 2009)]['no_dividend_quote']}' (the FY{fy} 10-K)"})

# ── the two-for-one split of 2013 (Yahoo's factor of 2013-12-17): the 8-K of 2013-12-03 ──
f = F("0001193125-13-460615", "8-K__*")
s = add_source(("8-K", "2013-12-03"), "2013-12-04", "accepted 2013-12-03 16:27 ET, after the close: counts from 2013-12-04",
               "Fiserv 8-K: amendment to the articles effecting a two-for-one stock split (Item 5.03)", "0001193125-13-460615",
               "the two-for-one split of the common stock")
sq = f.find(r"In connection with the two-for-one stock split, on the Record Date, each share of Common Stock outstanding or held in treasury "
            r"immediately prior to the Record Date was changed into two shares of Common Stock\.")
sq2 = f.find(r"the additional shares will be evidenced in book-entry form only, without stock certificates, on December 16, 2013 to persons "
             r"who were at the Record Date the holders of Common Stock\.")
f_["splits"].append({"effective": "2013-12-17", "ratio": 2.0, "label": "two-for-one", "published": "2013-12-04", "source": s,
                     "per_share_restated": True,
                     "note": f"'{sq}' '{sq2}' (the 8-K of 2013-12-03). Effective on Yahoo's split date, the 'effective' field (the first trading "
                             "day on the split basis; the V and MA encoding): from it every per-share fact published before it is divided by 2 and "
                             "every share count multiplied by 2 (the builder's on_basis); the price is the close as traded"})
f_["price_basis"] = ("Yahoo FISV, whose factors to 2026 are the three-for-two splits of 1991-1993, 1998-06-01, 1999-05-03 and 2001-09-04 and "
                     "the two-for-one splits of 2013-12-17 and 2018-03-20; the builder multiplies Yahoo's close by the factors after AS_OF "
                     "(the price as traded on AS_OF, every earlier day on AS_OF's share basis) and refuses a date on or after an unencoded "
                     "factor (the 2018 split, for a later range)")
f_["_doc"] = ("Point-in-time fact sheet for FISV retrospectives (retro/build_fisv.py): Fiserv, Inc. (Nasdaq: FISV, CIK 798354). Generated by "
              "retro/generators/fisv/gen_fisv.py (2008-2009) and gen_fisv_1013.py (2010-2013) from Fiserv's own SEC filings; do not edit by hand.")

# every earlier fact unchanged
for k in old:
    if k in ("_doc", "price_basis"):
        continue
    if isinstance(old[k], list):
        assert f_[k][:len(old[k])] == old[k] or k in ("guide_words", "rev_guides", "adj_eps_guides"), k
    elif isinstance(old[k], dict):
        assert all(f_[k][x] == old[k][x] for x in old[k]), k
for k in ("guide_words", "rev_guides", "adj_eps_guides"):
    assert all(x in f_[k] for x in old[k]) and [x for x in f_[k] if x["published"] <= "2009-12-31"] == old[k], k
for x in f_["sources"].values():
    assert x["published"] <= "2013-12-31", x
with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(f_, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_fisv_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(f_['prints'])} prints, {len(vintages)} vintages; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages[-4:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"])
for p in f_["prints"][-16:]:
    print(p["quarter"], {k: p[k] for k in ("sales_pct", "ps_pct", "internal_pct", "eps_q", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp",
                                          "diluted_shares_m")}, p.get("fy_actual", {}).get("eps"))
