#!/usr/bin/env python3
"""Extend retro/facts/HD.json (The Home Depot, Inc., NYSE: HD, CIK 354950) with 2014-2017 from the company's own filings.

The committed 2008-2013 sheet is the base: every fact published by 2013-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_hd_2010.py writes, so no earlier fact can change. The new facts are only appended, with gen_hd.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_hd_2014.json. No filing accepted after 2017-12-31 is read. New here: 'events' (each 10-K's own words on online
retailers, kind ecommerce_company_acknowledged), a vintage from a recast 8-K ('events_from': it keeps the words of the 10-K it recasts) and
EPS and sales guides given as ranges. The sheet's '_doc' is left alone, so gen_hd_2010.py still recognizes its own base. The downloads (keep
them outside the repository):

    python3 retro/tools/edgar.py index 354950 <dir>
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/hd/gen_hd_2014.py --filings <dir> [--out retro/facts/HD.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hd_2014.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "a4511d18485cad7f79e61dc94a42528248b76cfa4973e4951cfe2fd57d627c5e"
START, END = "2014-01-01", "2017-12-31"
with open(os.path.join(HERE, "gen_hd.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_hd.py"), "__name__": "gen_hd", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, NUM, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "NUM", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
NAME = "The Home Depot, Inc."
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "HD.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2013-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2012}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
V12 = OLD["history_vintages"][-1]                # the FY2012 vintage: the older years, each from the last 10-K that reports it
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
cells = lambda x: [c.strip() for c in x.split("|")]


def dollars(p, label, n):
    """the first row of the filing with this label and exactly n figures, all of them dollars (the percent-of-sales table comes first)"""
    for x in map(r1, text(p)[2]):
        c = cells(x)
        if re.fullmatch(label, c[0]) and "%" not in x and len(c) == n + 1 and all(NUM.match(z) for z in c[1:]) and max(abs(num(z)) for z in c[1:]) > 100:
            CHECK.setdefault(p, []).append(x)
            return [num(z) for z in c[1:]]
    raise AssertionError((os.path.basename(p), label, n))


# ── the vintages: the FY2013 to FY2016 10-Ks and the August 2015 8-K that recasts the FY2014 10-K's statements ───────────────
K = {}
for y, sid, acc, sup in ((2013, "HD46", "0000354950-14-000008", "history vintage FY2013: 2009-2013; the 'why'; the dividend; online competition"),
                         (2014, "HD47", "0000354950-15-000008", "history vintage FY2014: 2010-2014; the 'why'; the dividend; online competition"),
                         (2015, "HD48", "0000354950-16-000060", "history vintage FY2015: 2011-2015; the 'why'; the dividend; online competition"),
                         (2016, "HD49", "0000354950-17-000005", "history vintage FY2016: 2012-2016; the 'why'; the dividend; online competition")):
    src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
RC = src("HD50", "0000354950-15-000035", f"{NAME} 8-K, fiscal 2014 statements under the new shipping and handling policy (exhibit 99.1)",
         "gross profit of fiscal 2012-2014 with store delivery and online fulfillment costs in cost of sales")
BR = src("HD51", "0000354950-14-000036", f"{NAME} 8-K, update on the data breach and fiscal 2014 guidance (item 7.01)", "the fiscal 2014 EPS and sales guide of September 18, 2014")


def summary(y):
    """the 10-K's own five-year summary"""
    p = K[y][1]
    lines = [r1(x) for x in text(p)[2]]
    i0 = [i for i, x in enumerate(lines) if x == "Five-Year Summary of Financial and Operating Results"][-1]
    out = {}
    for k, label in (("rev", "Net sales"), ("eps", r"Diluted earnings per share \(\$\)"), ("sh", "Diluted weighted average number of common shares"),
                     ("comps", r"Comparable store sales increase (\(decrease\) )?\(%\)[()\d]*")):
        hits = [x for x in lines[i0:] if re.fullmatch(label, cells(x)[0])]
        assert len(hits) == 1, (y, label, hits)
        CHECK.setdefault(p, []).append(hits[0])
        v = [num(c) for c in cells(hits[0])[1:] if NUM.match(c)]
        assert len(v) == 5, (y, label, v)
        out[k] = {str(y - i): z for i, z in enumerate(v)}
    return out


SUMM = {y: summary(y) for y in K}
KEYS = {"rev": "revenue_usd_b", "eps": "eps_gaap", "sh": "diluted_shares_m"}
for y in K:                                      # no later summary moves a figure of an earlier one, or of the FY2012 vintage
    for k, d in SUMM[y].items():
        assert all(SUMM[z][k].get(yy, v) == v for z in SUMM for yy, v in d.items()), (y, k)
        if k in KEYS:
            assert all(V12[KEYS[k]].get(yy, w) == w for yy, v in d.items() for w in [round(v / 1000, 3) if k == "rev" else v]), (y, k)
quote(K[2013][1], "Excluding the charge related to the China store closings, Diluted Earnings per Share were $3.10 for fiscal 2012.")
quote(K[2013][1], "There were no adjustments for fiscal 2013 or 2011 for events of unusual nature or frequency.")
quote(K[2014][1], "Diluted Earnings per Share for fiscal 2014 reflect $0.15 of benefit from the gain related to the sale of a portion of our equity ownership in HD Supply and a negative impact of $0.02 for expenses "
      "incurred in connection with the Data Breach.")
quote(K[2015][1], "Expenses related to the Data Breach had a negative impact of $0.06 to Diluted Earnings per Share for fiscal 2015 compared to a negative impact of $0.02 for fiscal 2014.")
quote(K[2015][1], "The gains on the sales of our equity ownership in HD Supply contributed a benefit of $0.07 to Diluted Earnings per Share for fiscal 2015 compared to a benefit of $0.15 for fiscal 2014.")
quote(K[2016][1], "Expenses related to the Data Breach resulted in decreases of $0.02 and $0.06 to Diluted Earnings per Share for fiscal 2016 and 2015, respectively.")
W08 = "2008 is the company's $1.78 excluding the rationalization charges and the write-down of its HD Supply investment ($1.37 reported)"
W09 = "2009 its $1.66 excluding the rationalization charges and the write-down of its HD Supply investment ($1.55 reported)"
W10 = "2010 its $2.03 excluding the charge for extending the guarantee of an HD Supply loan ($2.01 reported)"
W12 = "2012 its $3.10 excluding the charges for closing seven stores in China ($3.00 reported)"
W14 = "2014 is as reported, $0.15 from selling HD Supply shares and $0.02 of data breach costs included (the company gives their size, not a figure without them)"
W15 = "2015 as reported, $0.07 from selling HD Supply shares and $0.06 of data breach costs included"
W16 = "2016 as reported, $0.02 of data breach costs included"
rate_txt = lambda v: next(f"${v:.{k}f}" for k in (2, 3, 5) if round(v, k) == round(v, 7))


def vint(last, whyq, capital, repo, ends, norm_txt):
    sid, p = K[last]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    # each year from the latest 10-K published by then whose summary reports it: a 10-K of this range, else the FY2012 vintage's own source
    frm = {k: max((z for z in SUMM if z <= last and k in SUMM[z]["rev"]), default=None) for k in ys}
    ids = {k: K[frm[k]][0] if frm[k] else V12["eps_sources"][k] for k in ys}
    val = lambda k: {yy: SUMM[frm[yy]][k][yy] if frm[yy] else V12[KEYS[k]][yy] for yy in ys}
    gaap = val("eps")
    norm = {yy: V12["eps_normalized"].get(yy, gaap[yy]) for yy in ys}     # 2008-2010 and 2012 keep the company's figure without the one-offs
    rev, gp0, op0 = (dollars(p, lab, 3) for lab in ("NET SALES", "GROSS PROFIT", "OPERATING INCOME"))
    ebt, tax = dollars(p, "EARNINGS BEFORE PROVISION FOR INCOME TAXES", 3)[0], dollars(p, "Provision for Income Taxes", 3)[0]
    ni, gp, op = dollars(p, "Interest and Other, net", 3)[0], gp0[0], op0[0]
    assert rev[:2] == [SUMM[last]["rev"][y], SUMM[last]["rev"][y0]] and abs(op - ni - ebt) < 1.5, last
    cf = dollars(p, "Net Cash Provided by Operating Activities", 3)[0]
    lines = [r1(x) for x in text(p)[2]]
    cxr = next(x for x in lines if x.startswith("Capital Expenditures, net of"))
    CHECK[p].append(cxr)
    cx = -num(cells(cxr)[1])
    quote(p, "The Company’s fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31.")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    # the net sales of the product categories, in dollars from the FY2013 10-K (the four product groups end with the FY2012 10-K)
    i0 = next(i for i, x in enumerate(lines) if x.startswith("Product Category |"))
    i1 = next(i for i, x in enumerate(lines) if i > i0 and x.startswith("Total | "))
    grp = [(c[0], num(c[1]), num(c[3]), x) for x in lines[i0 + 3:i1] for c in [cells(x)] if len(c) == 7]
    assert len(grp) == 15 and [sum(z[k] for z in grp) for k in (1, 2)] == rev[:2], (sid, len(grp), [sum(z[k] for z in grp) for k in (1, 2)], rev)
    CHECK[p] += [z[3] for z in grp]
    st = re.search(r"\d,\d{3}", quote(p, re.search(rf"total store count of \d,\d{{3}} at the end of fiscal {y}", text(p)[0]).group(0))).group(0)
    div = row(p, r"Fourth Quarter Ended .*", 3)[2]
    older = [i for i in dict.fromkeys(ids[k] for k in ys) if i != sid]
    return {"published": SOURCES[sid]["published"], "sources": [sid] + older, "company": NAME, "exchange": "NYSE", "fy_label": fl,
            # the theme clause follows the theme's status on the date (the builder adds it)
            "why": "Home Depot: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): a home improvement retailer whose demand follows housing and home improvement spending by its own account",
            "why_theme_tail": True,
            "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": norm, "eps_sources": ids, "revenue_usd_b": {k: v if v < 1000 else round(v / 1000, 3) for k, v in val("rev").items()},
            "diluted_shares_m": val("sh"), "normalization": norm_txt, "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(op / rev[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} operating income ${op:,.0f}M / net sales ${rev[0]:,.0f}M ({k10})",
            "prev_fy_gross_margin": round(gp / rev[0] * 100, 2), "prev_fy_sales_growth": pct1(rev[1], rev[0]), "prev_fy_comps": SUMM[last]["comps"][y],
            "prev_fy_stores": f"{st} stores", "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax earnings ${ebt:,.0f}M ({k10})",
            "net_interest_b": round(ni / 1000, 3), "net_interest_note": f"{fl} interest and other, net" + (", after a $323M gain on HD Supply shares" if last == 2014 else ", after a $144M gain on HD Supply shares" if last == 2015 else "")
            + f" ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less capital expenditures ${cx:,.0f}M", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "home improvement stores", "groups": [[n, round(a / 1000, 3), pct1(b, a)] for n, a, b, _ in grp], "groups_basis": f"{fl} product categories ({k10})",
            "dividend_annual": round(div * 4, 5), "dividend_note": f"{rate_txt(div * 4)} a year: {rate_txt(div)} declared in the last quarter of {fl} ({k10})"}


BIG = "The Home Depot, Inc. is the world’s largest home improvement retailer"
HSG = "Our financial performance depends significantly on the stability of the housing, residential construction and home improvement markets"
TEN = "the 10-year summary of the FY2009 10-K, continuing operations"
VIN = [
    vint(2013, [BIG, HSG], "$8.5 billion of shares repurchased in 2013", "We repurchased a total of 111 million shares for $8.5 billion through Accelerated Share Repurchase agreements and the open market during fiscal 2013.",
         {"2011": "2012-01-29", "2012": "2013-02-03", "2013": "2014-02-02"}, "diluted EPS from the five-year summaries of the FY2013, (2008) FY2012, (2007) FY2011 and (2006) FY2010 10-Ks and, for 2004-2005, "
         f"{TEN}; {W08}; {W09}; {W10}; {W12}"),
    vint(2014, [BIG, HSG], "$7.0 billion of shares repurchased in 2014", "We repurchased a total of 80 million shares for $7.0 billion",
         {"2012": "2013-02-03", "2013": "2014-02-02", "2014": "2015-02-01"}, "diluted EPS from the five-year summaries of the FY2014, (2009) FY2013, (2008) FY2012, (2007) FY2011 and (2006) FY2010 10-Ks and, for 2005, "
         f"{TEN}; {W08}; {W09}; {W10}; {W12}; {W14}"),
    vint(2015, [BIG, HSG], "$7.0 billion of shares repurchased in 2015", "We repurchased a total of 59 million shares of our common stock for $7.0 billion",
         {"2013": "2014-02-02", "2014": "2015-02-01", "2015": "2016-01-31"}, "diluted EPS from the five-year summaries of the FY2015, (2010) FY2014, (2009) FY2013, (2008) FY2012, (2007) FY2011 and (2006) FY2010 10-Ks, "
         f"continuing operations; {W08}; {W09}; {W10}; {W12}; {W14}; {W15}"),
    vint(2016, [BIG, HSG], "$7.0 billion of shares repurchased in 2016", "We repurchased a total of 53 million shares of our common stock for $7.0 billion",
         {"2014": "2015-02-01", "2015": "2016-01-31", "2016": "2017-01-29"}, "diluted EPS from the five-year summaries of the FY2016, (2011) FY2015, (2010) FY2014, (2009) FY2013, (2008) FY2012 and (2007) FY2011 10-Ks, "
         f"continuing operations; {W08}; {W09}; {W10}; {W12}; {W14}; {W15}; {W16}")]
# the recast 8-K: the FY2014 vintage with the gross margin under the new policy; every other consolidated figure must be the 10-K's
q8 = path("0000354950-15-000035", "EX-99.1__*.rows.txt")
rv8, gp8, op8 = (dollars(q8, lab, 3) for lab in ("NET SALES", "GROSS PROFIT", "OPERATING INCOME"))
assert rv8[0] == SUMM[2014]["rev"]["2014"] and op8[:2] == [10469, 9166] and round(op8[0] / rv8[0] * 100, 2) == VIN[1]["prev_fy_op_margin"]
assert num(cells(next(r1(x) for x in text(q8)[2] if x.startswith("DILUTED EARNINGS PER SHARE")))[1]) == SUMM[2014]["eps"]["2014"]
assert all(any(x == z for z in map(r1, text(q8)[2])) for x in [r1(z) for z in text(K[2014][1])[2] if re.match(r"(Kitchen|Indoor Garden|Lighting) \| [\d,]{4,}", r1(z))]), "the 8-K moves the product categories"
quote(path("0000354950-15-000035", "8-K__*.rows.txt"), "This reclassification had no impact on Net Sales, Operating Income, Net Earnings or Earnings per Share.")
VR = copy.deepcopy(VIN[1])
VR.update(published=SOURCES[RC]["published"], sources=[RC] + VR["sources"], events_from=VIN[1]["published"], dividend_published=VIN[1]["published"], prev_fy_gross_margin=round(gp8[0] / rv8[0] * 100, 2),
          normalization=VR["normalization"] + "; the 8-K of 2015-08-25 moves delivery and online fulfillment costs into cost of sales and leaves sales, operating income and EPS as they were")
VIN.insert(2, VR)

# ── e-commerce: each 10-K's own competition risk factor (the LOW and WMT encoding; the theme is live from 2015-01-01, the builder's gate) ──
EVENTS = []
for y, tail in ((2013, " as our customers increasingly use computers, tablets, smart phones and other mobile devices to shop online and compare prices and products in real time."),
                (2014, ", some of whom have a lower cost structure than ours, as our customers increasingly use computers, tablets, smart phones and other mobile devices to shop online and compare prices and products in real time."),
                (2015, ", some of whom may have a lower cost structure than ours, as our customers increasingly use computers, tablets, smartphones and other mobile devices to shop online and compare prices and products in real time."),
                (2016, ", some of whom may have a lower cost structure than ours, as our customers now routinely use computers, tablets, smartphones and other mobile devices to shop online and compare prices and products in real time.")):
    sid, p = K[y]
    x = next(z for z in map(r1, text(p)[2]) if z.startswith("Online Sales (% of Net Sales)"))
    CHECK[p].append(x)
    sh, gr = cells(x)[1], cells(x)[4]
    EVENTS.append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                   "risk_quote": quote(p, "In addition, we face growing competition from online and multichannel retailers" + tail), "risk_short": "'growing competition from online and multichannel retailers'",
                   "offering": f"it sells online itself: online sales were {sh} of fiscal {y} net sales, up {gr}", "offering_short": f"online sales were {sh} of fiscal {y} net sales, up {gr}"})
    assert not re.search(r"\b([Cc]loud|[Ss]treaming)\b", text(p)[0]), y       # the CLOUD and STREAMING readings: neither word is in the 10-K

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-to-late May)"}
MON = "January February March April May June July August September October November December".split()
SPAN = {1: "the first quarter", 2: "the first six months", 3: "the first nine months"}


def first2(p, label, nth=0):
    x = [r1(z) for z in text(p)[2] if "|" in z and re.fullmatch(label, cells(z)[0])][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in cells(x)[1:] if NUM.match(c)]


def prt(sid, acc, q, fy, end, comps, prior=None, growth=None, capital=None, stores=None, eps_adj=None, year_txt="as reported", margin_note=None, note=None, quotes=()):
    """comps: (figure, the release's sentence, a note). prior: the header of the release's table of the year-ago quarter without the one-offs.
    growth: the release's growth without the extra week. eps_adj: (the release's EPS without the one-offs, its sentence, what is left out)."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, gross profit, operating income, comparable store sales, transactions, ticket, inventories, diluted EPS, the fiscal {fy + (q == 4)} outlook"
        + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    rv, gp, op, e, sh = first2(p, "NET SALES"), first2(p, "GROSS PROFIT"), first2(p, "OPERATING INCOME"), first2(p, "DILUTED EARNINGS PER SHARE"), first2(p, "Diluted Weighted Average Common Shares")
    iv, ca = first2(p, "Merchandise Inventories"), first2(p, "Cash and Cash Equivalents")
    assert not any(cells(x)[0] == "Short-Term Investments" for x in text(p)[2]), quarter
    tr, tk = first2(p, "Number of Customer Transactions"), first2(p, r"Average Ticket \(actual\)")
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "margin_rev_m": rv[0], "margin_rev_prior_m": rv[1],
           "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": sh[0], "transactions_m": [tr[0], tr[1]], "ticket_usd": [tk[0], tk[1]]}
    eps, eps0, d = e[0], e[1], {}
    if prior:                                     # the company's own columns for the year-ago quarter: as reported, adjustments, without them
        lines = [r1(x) for x in text(p)[2]]
        i = next(k for k, x in enumerate(lines) if re.match(prior, x))
        t = {}
        for x in lines[i + 1:i + 8]:
            v = [num(z) for z in cells(x)[1:] if NUM.match(z)]
            if len(v) == 3:
                t.setdefault(cells(x)[0].lower(), v)
                CHECK[p].append(x)
        assert (t["gross profit"][0], t["operating income"][0], t["diluted earnings per share"][0]) == (gp[1], op[1], e[1]), quarter
        assert t["gross profit"][2] == gp[1], quarter
        raw["reported_m"] = {"op_prior_m": op[1]}
        raw["op_prior_m"], eps0 = t["operating income"][2], t["diluted earnings per share"][2]
        d["eps_note"] = f"reported ${e[0]:.2f}, against ${e[1]:.2f}"
    if eps_adj:
        eps = eps_adj[0]
        assert f"${eps:.2f}" in quote(p, eps_adj[1]), quarter
        d["eps_note"] = f"reported ${e[0]:.2f}; the company's figure without {eps_adj[2]}"
    if margin_note:
        d["margin_note"] = margin_note
    if note:
        d["eps_note"] = "; ".join(x for x in (d.get("eps_note"), note[0]) if x)
        quote(p, note[1])
    if growth:                                    # a release's own growth without the extra week replaces the reported one (the 2008-2009 rule)
        raw["company_growth_pct"] = growth[0]
        d.update(growth_note=growth[1], growth_quote=quote(p, growth[2]))
    for s in quotes:
        quote(p, s)
    gr = raw.get("company_growth_pct", pct1(rv[1], rv[0]))
    m, m0 = raw["gp_m"] / raw["margin_rev_m"] * 100, raw["gp_prior_m"] / raw["margin_rev_prior_m"] * 100
    o, o0 = raw["op_m"] / raw["margin_rev_m"] * 100, raw["op_prior_m"] / raw["margin_rev_prior_m"] * 100
    ip = pct1(iv[1], iv[0])
    quote(p, comps[1])
    assert f"{abs(comps[0])} percent" in comps[1], quarter
    qs = []
    if capital:
        capital, qs = capital[0], [quote(p, s) for s in capital[1:]]
    bb = -first2(p, "Repurchases of Common Stock")[0]
    capital = f"${bb:,.0f} million of shares repurchased in {SPAN.get(q, 'all')} of fiscal {fy}" + (f", {capital}" if capital else "")
    tf = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0,
         "comps_pct": comps[0], "comps_note": f"comparable store sales {comps[0]:+.1f}%" + (f" ({comps[2]})" if len(comps) > 2 else ""),
         "volumes": f"customer transactions {tf(tr[0])}M ({pct1(tr[1], tr[0]):+.1f}%), average ticket ${tk[0]:.2f} ({pct1(tk[1], tk[0]):+.1f}%)",
         "eps_q": eps, "eps_q_prior": eps0, "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), **d, "rows": LAST_ROW[k0:], "quotes": qs}
    if q == 4:
        full = {}
        for k, lab in (("rev", "NET SALES"), ("gp", "GROSS PROFIT"), ("op", "OPERATING INCOME"), ("ni", "Interest and Other, net"), ("ebt", "EARNINGS BEFORE PROVISION FOR INCOME TAXES"),
                       ("tax", "Provision for Income Taxes"), ("eps", "DILUTED EARNINGS PER SHARE"), ("sh", "Diluted Weighted Average Common Shares")):
            first2(p, lab)                        # quarter, year-ago, change, year, prior year, change
            x = [c for c in cells(LAST_ROW[-1])[1:] if NUM.match(c) or re.fullmatch(r"\([\d.,]+", c) or re.match(r"\(?[\d.,]+\)?%$", c) or c == "N/M"]
            assert len(x) == 6, (quarter, k, x)
            full[k] = (num(x[3]), num(x[4]))
        Y, yy = {k: v[0] for k, v in full.items()}, str(fy - 1)
        # the release restates no sales or EPS of the year before, and the 10-K repeats the year
        ref = (V12["revenue_usd_b"][yy], V12["eps_gaap"][yy]) if yy in V12["eps_gaap"] else (round(SUMM[fy - 1]["rev"][yy] / 1000, 3), SUMM[fy - 1]["eps"][yy])
        assert (round(full["rev"][1] / 1000, 3), full["eps"][1]) == ref and (Y["rev"], Y["eps"], Y["sh"]) == tuple(SUMM[fy][k][str(fy)] for k in ("rev", "eps", "sh")), quarter
        assert abs(Y["op"] - Y["ni"] - Y["ebt"]) < 1.5, quarter
        quote(p, f"At the end of the fourth quarter, the Company operated a total of {stores[0]} retail stores")
        quote(p, stores[2])
        fl = f"FY{f2}"
        assert stores[1] == SUMM[fy]["comps"][str(fy)] and f"{stores[1]} percent" in stores[2], quarter
        om = {"op_margin": round(Y["op"] / Y["rev"] * 100, 2)}
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"], "revenue_usd_b": round(Y["rev"] / 1000, 3), "diluted_shares_m": Y["sh"],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps']:.2f} {year_txt}, from the {quarter} release", **om,
                          "op_margin_note": f"{fl} operating income ${Y['op']:,.0f}M / net sales ${Y['rev']:,.0f}M ({quarter} release)",
                          "gross_margin": round(Y["gp"] / Y["rev"] * 100, 2), "sales_growth": pct1(full["rev"][1], full["rev"][0]), "comps_pct": stores[1], "stores": f"{stores[0]} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax']:,.0f}M / pre-tax ${Y['ebt']:,.0f}M", "net_interest_b": round(Y["ni"] / 1000, 3)}
        d["fy_gaap"] = {"eps": Y["eps"], **om, "note": f"{fl} operating income ${Y['op']:,.0f}M / net sales ${Y['rev']:,.0f}M as reported ({quarter} release)"}
    PR.append(d)


CS = lambda q, y, v: f"omparable store sales for the {q} quarter of fiscal {y} were positive {v} percent"
YC = lambda y, v: f"otal company comparable store sales for fiscal year {y} increased {v} percent"
SHIP = "gross margins count store delivery and online fulfillment costs in cost of sales, the year-ago quarter reclassified"
ILN = "net sales include Interline Brands, acquired in the third quarter of fiscal 2015; comparable store sales don't"
prt("HD52", "0000354950-14-000003", 4, 2013, "2014-02-02", (4.4, "comparable store sales for the fourth quarter of fiscal 2013 increased 4.4 percent"), prior=r"Three Months Ended February 3, 2013\(1\)$",
    margin_note="the year-ago operating margin and EPS are the company's adjusted figures, about $0.07 from the 14th week included", growth=(3.9, "13 weeks against 13; -3.0% as reported against a 14-week quarter",
    "Excluding the additional week in 2012, sales for the fourth quarter were up 3.9 percent from the prior year."), capital=("about $5 billion planned for fiscal 2014", "Share repurchases of approximately $5 billion"),
    stores=("2,263", 6.8, "T" + YC(2013, 6.8)))
prt("HD53", "0000354950-14-000011", 1, 2014, "2014-05-04", (2.6, "C" + CS("first", 2014, 2.6)), note=("$0.04 of it from selling part of the stake in HD Supply", "First quarter of fiscal 2014 results reflect a benefit to earnings, net of tax, of "
    "$61 million, or $0.04 per diluted share, related to the sale of a portion of the company’s equity ownership in HD Supply Holdings, Inc."),
    capital=("another $3.75 billion intended in the rest of the year", "the Company’s intent to repurchase $3.75 billion in additional shares over the remainder of the year"))
prt("HD54", "0000354950-14-000028", 2, 2014, "2014-08-03", (5.8, "C" + CS("second", 2014, 5.8)),
    capital=("another $3.5 billion intended in the rest of the year", "the Company’s intent to repurchase an additional $3.5 billion of shares over the remainder of the year"))
prt("HD55", "0000354950-14-000045", 3, 2014, "2014-11-02", (5.2, "C" + CS("third", 2014, 5.2)), note=("with a $100 million pre-tax gain on HD Supply shares and $28 million of data breach costs in it", "Third quarter of fiscal 2014 results reflect a "
    "pretax gain on sale of $100 million related to the sale of a portion of the Company’s equity ownership in HD Supply Holdings, Inc. and pretax net expenses of $28 million related to the Company’s data breach."),
    capital=("another $1.26 billion intended in the fourth quarter", "the Company’s intent to repurchase an additional $1.26 billion of shares in the fourth quarter"))
prt("HD56", "0000354950-15-000006", 4, 2014, "2015-02-01", (7.9, "C" + CS("fourth", 2014, 7.9)), eps_adj=(1.00, "Adjusting for the gain on sale, diluted earnings per share were $1.00 for the fourth quarter of fiscal 2014, up 37.0 percent from the "
    "same period in the prior year.", "the $0.05 gain on HD Supply shares"), year_txt="as reported, $0.15 from selling HD Supply shares and $0.02 of data breach costs included",
    capital=("a new $18.0 billion authorization, about $4.5 billion of it planned for fiscal 2015", "The board of directors also authorized an $18.0 billion share repurchase program, replacing its previous authorization.",
    "Share repurchases of approximately $4.5 billion"), stores=("2,269", 5.3, "T" + YC(2014, 5.3)),
    quotes=["Fiscal 2014 results reflect a pretax gain on sale of $323 million, or $0.15 per diluted share, related to the sale of a portion of the Company’s equity ownership in HD Supply Holdings, Inc.",
            "Fiscal 2014 results also reflect a pretax net expense of $33 million, or $0.02 per diluted share, related to the Company’s 2014 data breach"])
prt("HD57", "0000354950-15-000013", 1, 2015, "2015-05-03", (6.1, "C" + CS("first", 2015, 6.1)), margin_note=SHIP, note=("$0.05 of it mostly from the settlement of a tax audit", "First quarter of fiscal 2015 results reflect a benefit to earnings of "
    "$71 million, or $0.05 per diluted share, primarily attributable to the settlement of a tax audit."), capital=("another $3.4 billion intended in the rest of the year", "the Company’s intent to repurchase $3.4 billion in additional shares over the "
    "remainder of the fiscal year"), quotes=["The impact of this reclassification was an increase of $128 million to cost of sales and a corresponding decrease of $128 million to operating expenses for the first quarter of fiscal 2014."])
prt("HD58", "0000354950-15-000029", 2, 2015, "2015-08-02", (4.2, "C" + CS("second", 2015, 4.2)), eps_adj=(1.71, "Adjusting for these two items, diluted earnings per share for the second quarter of fiscal 2015 were $1.71.",
    "a $0.07 gain on HD Supply shares and $0.05 of data breach costs"), margin_note=SHIP + "; the $92 million of data breach costs stay in the operating margin (no company figure without them)",
    capital=("another $3.9 billion intended in the rest of the year", "the Company's intent to repurchase an additional $3.9 billion of shares during the remainder of the year"),
    quotes=["Second quarter of fiscal 2015 results include a pretax net expense of $92 million, or $0.05 per diluted share, related to the Company’s 2014 data breach.",
            "a pretax gain on sale of $144 million, or $0.07 per diluted share, related to the sale of the remaining portion of the Company's equity ownership in HD Supply Holdings, Inc."])
prt("HD59", "0000354950-15-000045", 3, 2015, "2015-11-01", (5.1, "C" + CS("third", 2015, 5.1), ILN), margin_note=SHIP, note=("with $0.01 of data breach costs in it", "Third quarter of fiscal 2015 results include a pretax expense of $20 million, "
    "or $0.01 per diluted share, related to the Company’s 2014 data breach."), capital=("another $2 billion intended in the fourth quarter", "its intent to repurchase an additional $2 billion of shares in the fourth quarter"))
prt("HD60", "0000354950-16-000056", 4, 2015, "2016-01-31", (7.1, "C" + CS("fourth", 2015, 7.1), ILN), margin_note=SHIP, capital=("about $5.0 billion planned for fiscal 2016", "Share repurchases of approximately $5.0 billion"),
    year_txt="as reported, $0.06 of data breach costs included", stores=("2,274", 5.6, "Total company comparable store sales for fiscal 2015 increased 5.6 percent"),
    quotes=["Fiscal 2015 results include a pretax net expense of $128 million, or $0.06 per diluted share, related to the Company’s 2014 data breach"])
prt("HD61", "0000354950-16-000063", 1, 2016, "2016-05-01", (6.5, "C" + CS("first", 2016, 6.5), ILN))
prt("HD62", "0000354950-16-000079", 2, 2016, "2016-07-31", (4.7, "C" + CS("second", 2016, 4.7), ILN))
prt("HD63", "0000354950-16-000092", 3, 2016, "2016-10-30", (5.5, "C" + CS("third", 2016, 5.5)))
prt("HD64", "0000354950-17-000002", 4, 2016, "2017-01-29", (5.8, "C" + CS("fourth", 2016, 5.8)), capital=("a new $15.0 billion authorization, about $5.0 billion of it planned for fiscal 2017",
    "The board of directors has authorized a $15.0 billion share repurchase program, replacing its previous authorization.", "Share repurchases of approximately $5.0 billion"),
    stores=("2,278", 5.6, "Total company comparable store sales for fiscal 2016 increased 5.6 percent"))
prt("HD65", "0000354950-17-000009", 1, 2017, "2017-04-30", (5.5, "C" + CS("first", 2017, 5.5)))
prt("HD66", "0000354950-17-000029", 2, 2017, "2017-07-30", (6.3, "C" + CS("second", 2017, 6.3)), capital=("$7 billion planned for the year", "includes the impact of $7 billion of share repurchases for fiscal 2017"))
prt("HD67", "0000354950-17-000042", 3, 2017, "2017-10-29", (7.9, "C" + CS("third", 2017, 7.9), "about $282 million of it hurricane-related sales"), margin_note="the hurricanes took about $51 million off operating profit",
    capital=("$8 billion planned for the year", "includes the impact of $8 billion of share repurchases for fiscal 2017"),
    quotes=["The Company estimates that hurricane-related sales positively impacted comparable store sales growth by approximately $282 million in the fiscal third quarter.",
            "As a result of the hurricanes, the Company’s operating profit was negatively impacted by approximately $51 million in the fiscal third quarter."])
assert [p["quarter"] for p in PR] == [f"Q{q} FY{y}" for y in range(13, 18) for q in (1, 2, 3, 4) if (y, q) >= (13, 4) and (y, q) <= (17, 3)]
assert next(r1(x) for x in text(path("0000354950-17-000042", "EX-99.1__*.rows.txt"))[2] if "Selected Sales Data does not include" in x).endswith("Interline Brands, Inc., which was acquired in the third quarter of fiscal 2015.")

# ── guides: one per release, and the 8-K of September 18, 2014. The percent change and the dollars are both kept and must agree ──
GUIDES = []
REPORTED = {y: next(p for p in PR if p["quarter"] == f"Q4 FY{(y - 1) % 100:02d}")["fy_gaap"]["eps"] for y in (2014, 2015, 2016, 2017)}   # the prior year's reported EPS
ACC = {i: s["url"].split("/")[-1][:-4] for i, s in SOURCES.items()}
two = lambda x: list(x) if isinstance(x, tuple) else [x, x]


def guide(sid, fy, eps, epct, sales, quotes, eps_note, rev_note, **kw):
    """eps, epct, sales: a figure, or (low, high) as the release gives them"""
    pr = next((x for x in PR if x["source"] == sid), None)
    p = path(ACC[sid], "EX-99.1__*.rows.txt" if pr else "8-K__*.rows.txt")
    b, eps, epct, sales = REPORTED[fy], two(eps), two(epct), two(sales)
    assert all(abs(b * (1 + c / 100) - x) < 0.0151 for x, c in zip(eps, epct)), (sid, eps, epct)
    q = " ".join(quote(p, s) for s in quotes)
    assert all(f"${x:.2f}" in q for x in eps) and all(re.search(rf"\b({re.escape(f'{x:.1f}')}|{re.escape(f'{x:g}')}) (percent|to) ?", q) for x in sales + epct), (sid, q)
    pcs = f"{epct[0]:+g}%" if epct[0] == epct[1] else f"{epct[0]:+g}% to {epct[1]:+g}%"
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{pr['quarter']} release" if pr else "8-K of 2014-09-18", "quotes": list(quotes), "eps_guide": eps, "eps_guide_pct": epct,
                   "eps_guide_base": b, "eps_guide_note": f"about {pcs} from fiscal {fy - 1}'s reported ${b:.2f}{eps_note}", "rev_guide": sales, "rev_guide_note": rev_note, **kw})


def margin(q4, bp):
    """a guided change of the operating margin, from the prior year's reported margin"""
    x = next(p for p in PR if p["quarter"] == q4)["fy_gaap"]
    return {"op_margin_guide_bp": [bp, bp], "fy_margin_guide_base": x["op_margin"], "fy_margin_guide_note": x["note"], "margin_note": "year-on-year change"}


PLAN, REST = ", after the planned share repurchases", ", with the planned share repurchases"
FXN = "the low end at current exchange rates"
guide("HD52", 2014, 4.38, 16.5, 4.8, ["Sales growth of approximately 4.8 percent", "Operating margin expansion of approximately 70 basis points", "Diluted earnings-per-share growth after anticipated share repurchases of approximately 16.5 percent to $4.38"],
      PLAN, "'approximately 4.8 percent'", **margin("Q4 FY13", 70))
guide("HD53", 2014, 4.42, 17.6, 4.8, ["The Company reaffirmed that it expects fiscal 2014 sales will be up approximately 4.8 percent from fiscal 2013.", "now expects diluted earnings per share to be up approximately 17.6 percent to $4.42 for the year",
      "This earnings-per-share guidance includes the $0.04 per diluted share benefit related to the sale of HD Supply common stock"], REST + ", the $0.04 gain on HD Supply shares included", "reaffirmed")
guide("HD54", 2014, 4.52, 20.2, 4.8, ["The Company confirmed that it expects fiscal 2014 sales will be up approximately 4.8 percent from fiscal 2013.", "now expects diluted earnings per share to be up approximately 20.2 percent to $4.52 for the year"], REST, "confirmed")
guide(BR, 2014, 4.54, 21, 4.8, ["the Company confirmed its previous fiscal 2014 sales growth guidance of approximately 4.8 percent", "expects that fiscal 2014 diluted earnings per share will grow by 21 percent to approximately $4.54, versus the Company's prior "
      "guidance of $4.52", "includes a pre-tax gain of approximately $100 million related to the sale of 3.6 million shares of the common stock of HD Supply Holdings, Inc.", "The Company's fiscal 2014 diluted earnings-per-share guidance does not include an "
      "accrual for other yet-to-be determined estimated probable losses related to the breach."], ", a $100 million pre-tax gain on HD Supply shares and the first data breach costs included, further breach losses not", "confirmed")
guide("HD55", 2014, 4.54, 21, 4.8, ["The Company confirmed that it expects fiscal 2014 sales growth of approximately 4.8 percent.", "it expects fiscal 2014 diluted earnings per share to grow by 21 percent to approximately $4.54",
      "The earnings-per-share guidance also includes an estimate of net breach-related costs of approximately $34 million for the year."], REST + ", about $34 million of data breach costs included, further breach losses not", "confirmed")
LOWE = "The low-end of the Company’s sales and diluted earnings-per-share growth guidance reflects this currency impact."
guide("HD56", 2015, (5.11, 5.17), (8.5, 10), (3.5, 4.7), ["Sales growth of approximately 3.5 to 4.7 percent", "Operating margin expansion of approximately 60 basis points",
      "Diluted earnings-per-share growth after anticipated share repurchases of approximately 8.5 percent to 10 percent, or $5.11 to $5.17", LOWE], f"{PLAN}; {FXN}", FXN, **margin("Q4 FY14", 60))
LOW2 = "The low-end of the Company’s sales, comp sales and diluted earnings-per-share growth guidance reflects the U.S. dollar remaining at current foreign exchange rates."
guide("HD57", 2015, (5.24, 5.27), (11, 12), (4.2, 4.8), ["now expects sales will be up approximately 4.2 percent to 4.8 percent", "now expects diluted earnings per share to grow approximately 11 to 12 percent from fiscal 2014 to $5.24 to $5.27", LOW2,
      "This earnings-per-share guidance includes the benefit of a favorable settlement of a tax audit"], f"{REST}, the tax audit settlement included; {FXN}", FXN)
guide("HD58", 2015, (5.31, 5.36), (13, 14), (5.2, 6.0), ["to reflect the planned completion of the acquisition of Interline Brands, Inc., the Company raised its fiscal 2015 sales guidance and now expects sales will grow in a range of approximately 5.2 percent to 6.0 percent",
      "now expects diluted earnings per share to grow in a range of approximately 13 percent to 14 percent from fiscal 2014 to $5.31 to $5.36", LOW2], f"{REST}; {FXN}", f"with the planned purchase of Interline Brands; {FXN}")
guide("HD59", 2015, 5.36, 14, 5.7, ["the Company expects fiscal 2015 sales growth of approximately 5.7 percent", "The Company also expects fiscal 2015 diluted earnings per share to grow by approximately 14 percent to $5.36.",
      "This guidance assumes foreign exchange rates remain at current levels through the fourth quarter."], f"{REST}, at current exchange rates", "at current exchange rates")
guide("HD60", 2016, (6.12, 6.18), (12, 13), (5.1, 6.0), ["Sales growth of approximately 5.1 to 6.0 percent", "Operating margin rate expansion of approximately 70 basis points",
      "Diluted earnings-per-share growth after anticipated share repurchases of approximately 12 percent to 13 percent, or $6.12 to $6.18", LOWE], f"{PLAN}; {FXN}", FXN, **margin("Q4 FY15", 70))
guide("HD61", 2016, 6.27, 14.8, 6.3, ["now expects sales will be up approximately 6.3 percent", "now expects diluted earnings per share to grow approximately 14.8 percent from fiscal 2015 to $6.27"], "", "'approximately 6.3 percent'")
for sid, eps, pc in (("HD62", 6.31, 15.6), ("HD63", 6.33, 15.9)):
    guide(sid, 2016, eps, pc, 6.3, ["The Company reaffirmed its fiscal 2016 sales guidance and expects sales will be up approximately 6.3 percent", f"now expects diluted earnings per share to grow approximately {pc} percent from fiscal 2015 to ${eps:.2f}"], "", "reaffirmed")
guide("HD64", 2017, 7.13, 10.5, 4.6, ["Sales growth of approximately 4.6 percent", "Operating margin expansion of approximately 30 basis points",
      "Diluted earnings-per-share growth after anticipated share repurchases of approximately 10.5 percent, or $7.13"], PLAN, "'approximately 4.6 percent'", **margin("Q4 FY16", 30))
guide("HD65", 2017, 7.15, 11, 4.6, ["the Company reaffirmed its fiscal 2017 sales growth guidance and expects sales will be up approximately 4.6 percent",
      "now expects diluted earnings-per-share growth after anticipated share repurchases of approximately 11.0 percent from fiscal 2016 to $7.15"], PLAN, "reaffirmed")
guide("HD66", 2017, 7.29, 13, 5.3, ["now expects sales will be up approximately 5.3 percent", "now expects diluted earnings-per-share growth of approximately 13.0 percent from fiscal 2016 to $7.29"], REST, "'approximately 5.3 percent'")
guide("HD67", 2017, 7.36, 14, 6.3, ["Based on its year-to-date performance, underlying strength of the core business, and projected hurricane recovery sales, the Company lifted its fiscal 2017 sales growth guidance and now expects sales will be up approximately 6.3 percent",
      "now expects diluted earnings-per-share growth of approximately 14.0 percent from fiscal 2016 to $7.36"], REST, "with projected hurricane recovery sales")

# ── dividends: each from the release that announces it (the 10-Ks' and 10-Qs' tables confirm the rate) ──
DIV = []
for sid, rate, s in (("HD52", 0.47, "declared a 21 percent increase in its quarterly dividend to $0.47 cents per share"), ("HD56", 0.59, "declared a 26 percent increase in its quarterly dividend to $0.59 cents per share"),
                     ("HD60", 0.69, "declared a 17 percent increase in its quarterly dividend to $0.69 per share"), ("HD64", 0.89, "The board of directors declared a 29 percent increase in the quarterly dividend to $0.89 per share.")):
    pr = next(x for x in PR if x["source"] == sid)
    DIV.append({"published": pr["published"], "source": sid, "quarterly": rate, "note": f"{rate_txt(rate * 4)} a year: {rate_txt(rate)} declared for the quarter ({pr['quarter']} release)",
                "quote": quote(path(ACC[sid], "EX-99.1__*.rows.txt"), s)})
for acc, r in (("14-000017", 0.47), ("14-000032", 0.47), ("14-000047", 0.47), ("15-000018", 0.59), ("15-000033", 0.59), ("15-000049", 0.59), ("16-000065", 0.69), ("16-000082", 0.69), ("16-000094", 0.69),
               ("17-000014", 0.89), ("17-000032", 0.89), ("17-000046", 0.89)):
    p = path("0000354950-" + acc, "10-Q__*.rows.txt")
    x = next(r1(z) for z in text(p)[2] if cells(z)[0].lower() == "dividends declared per share" and "|" in z)
    assert num(cells(x)[1].replace(" ", "")) == r, (acc, x)

# ── Yahoo's closes against the 10-Ks' tables of quarterly high and low prices ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
QE = ["2013-02-03", "2013-05-05", "2013-08-04", "2013-11-03"] + [p["period_end"] for p in PR]
CHK = {}
for y in K:
    for j, yy in enumerate((y, y - 1)):
        if yy < 2013:
            continue
        w = []
        for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo, _ = row(K[y][1], f"{qn} Quarter Ended .*", 3, nth=j)
            a, b = QE[(yy - 2013) * 4 + k], QE[(yy - 2013) * 4 + k + 1]
            c = [CL[d] for d in CL if a < d <= b]
            w += [round(max(c) - hi, 3), round(min(c) - lo, 3)]
        CHK[f"FY{y} 10-K, FY{yy}"] = max(w, key=abs) + 0.0
print("largest gap between Yahoo's quarterly highs and lows of the close and the 10-Ks', $:", CHK)
assert max(map(abs, CHK.values())) < 0.011

for s in SOURCES:
    assert s not in OLD["sources"]
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["history_vintages"] += VIN
F["prints"] += PR
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])
F["dividends"] += DIV
F["events"] += EVENTS
F["price_check_usd"].update(CHK)
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_hd_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-16:], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"], "inv", p["inventory_pct"],
          p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["volumes"], "|", p["cash_return_text"], "|", p.get("margin_note"), "|", p.get("eps_note"))
    if "fy_actual" in p:
        print("   ", p["fy_actual"], p["fy_gaap"])
for x in F["guides"][-len(GUIDES):]:
    print(x["fy"], x["published"], x["doc"], {k: v for k, v in x.items() if k not in ("quotes", "fy", "published", "doc", "source")})
for v in VIN:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "groups")})
print(DIV)
