#!/usr/bin/env python3
"""Extend retro/facts/HD.json (The Home Depot, Inc., NYSE: HD, CIK 354950) with 2010-2013 from the company's own filings.

The committed 2008-2009 sheet is the base: every fact published by 2009-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_hd.py writes, so no earlier fact can change. The new facts are only appended, with gen_hd.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_hd_2010.json. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 354950 <dir>
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/hd/gen_hd_2010.py --filings <dir> [--out retro/facts/HD.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hd_2010.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "ee0aa30c6ad23ba4184340a47fae38cb329a8f9be9fe7c0d9a83db0bef4934cb"
START, END = "2010-01-01", "2013-12-31"
with open(os.path.join(HERE, "gen_hd.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_hd.py"), "__name__": "gen_hd", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, NUM, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "NUM", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
NAME = "The Home Depot, Inc."
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = " 2010-2013 (gen_hd_2010.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "HD.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2009-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2008}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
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


# ── the vintages: the FY2009 to FY2012 10-Ks ─────────────────────────────────────────────────────────────────────────────────
K = {}
for y, sid, acc, sup in ((2009, "HD26", "0001193125-10-067178", "history vintage FY2009 (2000-2009); fiscal 2008 and 2009 excluding the charges; the 'why'; the dividend"),
                         (2010, "HD27", "0001193125-11-076501", "history vintage FY2010: 2006-2010; fiscal 2008-2010 excluding the charges; the 'why'; the dividend"),
                         (2011, "HD28", "0000354950-12-000003", "history vintage FY2011: 2007-2011; fiscal 2009 and 2010 excluding the charges; the 'why'; the dividend"),
                         (2012, "HD29", "0000354950-13-000008", "history vintage FY2012: 2008-2012; fiscal 2012 excluding the charges; the 'why'; the dividend")):
    src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))


def summary(y):
    """the 10-K's own multi-year summary: ten years in two halves in the FY2009 10-K, five years from the FY2010 10-K"""
    p = K[y][1]
    lines = [r1(x) for x in text(p)[2]]
    title = "10-Year Summary of Financial and Operating Results" if y == 2009 else "Five-Year Summary of Financial and Operating Results"
    i0 = [i for i, x in enumerate(lines) if x == title][-1]
    halves = (3, 7) if y == 2009 else (5,)
    out = {}
    for k, label in (("rev", "Net sales"), ("eps", r"Diluted earnings per share \(\$\)"), ("sh", "Diluted weighted average number of common shares"),
                     ("comps", r"Comparable store sales increase \(decrease\) \(%\)[()\d]*")):
        hits = [x for x in lines[i0:] if re.fullmatch(label, cells(x)[0])]
        assert len(hits) == len(halves), (y, label, hits)
        v = []
        for x, n in zip(hits, halves):
            CHECK.setdefault(p, []).append(x)
            v += [num(c) for c in cells(x)[1:] if NUM.match(c)][-n:]
        assert len(v) == sum(halves), (y, label, v)
        out[k] = {str(y - i): z for i, z in enumerate(v)}
    return out


SUMM = {y: summary(y) for y in K}
for y in (2010, 2011, 2012):                     # no later summary moves a figure of an earlier one
    for k, d in SUMM[y].items():
        assert all(SUMM[z][k].get(yy, v) == v for z in SUMM for yy, v in d.items()), (y, k)
v08 = OLD["history_vintages"][-1]
assert all(v08["revenue_usd_b"][yy] == round(SUMM[2009]["rev"][yy] / 1000, 3) and v08["eps_gaap"][yy] == SUMM[2009]["eps"][yy] and v08["diluted_shares_m"][yy] == SUMM[2009]["sh"][yy]
           for yy in map(str, range(2000, 2009))), "the FY2009 10-K restates a year of the FY2008 vintage"


def table(p, header, nth=0):
    """the rows of the release's or 10-K's own table without the charges: from its header to the next one, {label: figures}"""
    lines = [r1(x) for x in text(p)[2]]
    i = [k for k, x in enumerate(lines) if re.match(header, x)][nth] + 1
    out = {}
    while i < len(lines) and (not out or not re.match(r"(Three Months|Fiscal Year|Year|Fiscal \d{4}) |\(\d\)|_|—{3}|Note|THE HOME|AsReported", lines[i])):
        c = cells(lines[i])
        v = [num(z) for z in c[1:] if NUM.match(z)]
        if len(v) >= 3:
            out.setdefault(re.sub(r" from Continuing Operations$", "", c[0]).lower(), v)      # continuing operations come first
            CHECK.setdefault(p, []).append(lines[i])
        i += 1
    return out


# company figures without the one-offs: each year's from the latest 10-K whose own table gives it
ADJ = {}
for y, col in ((2009, (2009, 2008)), (2010, (2010, 2009, 2008)), (2011, (2010, 2009)), (2012, (2012,))):
    for j, yy in enumerate(col):
        t = table(K[y][1], r"AsReported \| Adjustments? \| Non-GAAPMeasures", j)
        eps = t["diluted earnings per share"]
        assert eps[0] == SUMM[max(y, yy)]["eps"][str(yy)], (y, yy, eps)
        ADJ.setdefault(yy, {})[y] = (eps[2], t)
assert {yy: {z[0] for z in d.values()} for yy, d in ADJ.items()} == {2009: {1.66}, 2008: {1.78}, 2010: {2.03}, 2012: {3.10}}
quote(K[2009][1], "Excluding the Rationalization Charges and the write-downs of our investment in HD Supply, Diluted Earnings per Share from Continuing Operations for fiscal 2009 were $1.66 compared to $1.78 for fiscal 2008")
quote(K[2010][1], "Diluted Earnings per Share from Continuing Operations for fiscal 2010 were $2.03 compared to $1.66 for fiscal 2009")
quote(K[2011][1], "Excluding the HD Supply Guarantee Extension charge from our fiscal 2010 results, Diluted Earnings per Share for fiscal 2010 were $2.03.")
quote(K[2012][1], "Excluding the charges related to the China store closings, Diluted Earnings per Share were $3.10 for fiscal 2012.")
quote(K[2009][1], "The discontinued operations in fiscal years prior to 2003 were not material.")
W08 = "2008 is the company's $1.78 excluding the rationalization charges and the write-down of its HD Supply investment ($1.37 reported)"
W09 = "2009 its $1.66 excluding the rationalization charges and the write-down of its HD Supply investment ($1.55 reported)"
W10 = "2010 its $2.03 excluding the charge for extending the guarantee of an HD Supply loan ($2.01 reported)"
W12 = "2012 its $3.10 excluding the charges for closing seven stores in China ($3.00 reported)"
OLDY = "continuing operations from 2003 (the company: discontinued operations before 2003 were not material)"
rate_txt = lambda v: next(f"${v:.{k}f}" for k in (2, 3, 5) if round(v, k) == round(v, 7))      # $0.25, $0.945, $0.23625


def vint(last, whyq, capital, repo, ends, norm_txt):
    sid, p = K[last]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    # each year from the latest 10-K published by then whose summary reports it
    frm = {k: max(z for z in SUMM if z <= last and k in SUMM[z]["rev"]) for k in ys}
    val = lambda k: {yy: SUMM[frm[yy]][k][yy] for yy in ys}
    gaap, norm = val("eps"), val("eps")
    for yy, d in ADJ.items():
        z = [x for x in d if x <= last]
        if str(yy) in norm and z:
            norm[str(yy)] = d[max(z)][0]
    rev, gp0, op0 = (dollars(p, lab, 3) for lab in ("NET SALES", "GROSS PROFIT", "OPERATING INCOME"))
    ebt, tax = dollars(p, r"EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE PROVISION FOR INCOME TAXES", 3)[0], dollars(p, "Provision for Income Taxes", 3)[0]
    ni, gp, op, mrev = dollars(p, "Interest and Other, net", 3)[0], gp0[0], op0[0], rev[0]
    assert rev[:2] == [SUMM[last]["rev"][y], SUMM[last]["rev"][y0]] and abs(op - ni - ebt) < 1.5, last
    opn, tn, nn = "operating income", "", "interest and other, net"
    t = ADJ.get(last, {}).get(last)
    if t:                                         # the year's margin, interest and tax rate as the 10-K's own table without the charges gives them
        t = t[1]
        mrev = t["net sales"][2] if "net sales" in t else rev[0]
        gp, op = t["gross profit"][2], t["operating income"][2]
        if "interest and other, net" in t:
            ni, tax = t["interest and other, net"][2], t["provision for income taxes"][2]
        ebt = op - ni
        opn = "operating income" + (" excluding the charges" if op != op0[0] else "")
        tn = ", both excluding the charges" if last != 2012 else ", pre-tax excluding the charges (no tax benefit on them)"
        nn += ", excluding the charge" if last != 2012 else ""
    cf = dollars(p, "Net Cash Provided by Operating Activities", 3)[0]
    lines = [r1(x) for x in text(p)[2]]
    cxr = next(x for x in lines if x.startswith("Capital Expenditures, net of"))
    CHECK[p].append(cxr)
    cx = -num(cells(cxr)[1])
    quote(p, "The Company’s fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31.")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    grp = [(cells(z)[0], [float(c.rstrip("%")) for c in cells(z)[1:3]], z) for z in lines
           if re.match(r"(Building materials, lumber and millwork|Plumbing, electrical and kitchen|Hardware and seasonal|Paint and flooring) \| [\d.]+%? \| [\d.]+%? \| [\d.]+%?$", z)]
    assert len(grp) == 4 and all(abs(sum(x[1][k] for x in grp) - 100) < 0.11 for k in (0, 1)), (sid, grp)
    CHECK[p] += [x[2] for x in grp]
    groups = [[n, round(rev[0] * s[0] / 1e5, 3), pct1(rev[1] * s[1], rev[0] * s[0])] for n, s, _ in grp]
    st = quote(p, re.search(rf"total store count at the end of fiscal {y} to \d,\d{{3}}|total store count of \d,\d{{3}} at the end of fiscal {y}", text(p)[0]).group(0))
    st = re.search(r"\d,\d{3}", st).group(0)
    div = row(p, r"Fourth Quarter Ended .*", 3)[2]
    older = sorted({z for z in frm.values() if z != last})
    return {"published": SOURCES[sid]["published"], "sources": [sid] + [K[z][0] for z in older], "company": NAME, "exchange": "NYSE", "fy_label": fl,
            "why": "Home Depot: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): a home improvement retailer whose demand follows housing and home improvement spending by its own "
                   "account; no disruption theme is live for it",
            "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": norm, "eps_sources": {k: K[frm[k]][0] for k in ys}, "revenue_usd_b": {k: round(v / 1000, 3) for k, v in val("rev").items()},
            "diluted_shares_m": val("sh"), "normalization": norm_txt, "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(op / mrev * 100, 2), "prev_fy_op_margin_note": f"{fl} {opn} ${op:,.0f}M / net sales ${mrev:,.0f}M ({k10})",
            "prev_fy_gross_margin": round(gp / mrev * 100, 2), "prev_fy_sales_growth": pct1(rev[1], rev[0]), "prev_fy_comps": SUMM[last]["comps"][y],
            "prev_fy_stores": f"{st} stores", "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax earnings ${ebt:,.0f}M{tn} ({k10})",
            "net_interest_b": round(ni / 1000, 3), "net_interest_note": f"{fl} {nn} ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less capital expenditures ${cx:,.0f}M", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "home improvement stores", "groups": groups, "groups_basis": f"{fl} product groups ({k10})",
            "dividend_annual": round(div * 4, 5), "dividend_note": f"{rate_txt(div * 4)} a year: {rate_txt(div)} declared in the last quarter of {fl} ({k10})"}


BIG = "The Home Depot, Inc. is the world’s largest home improvement retailer"
HSG = "Our financial performance depends significantly on the stability of the housing, residential construction and home improvement markets"
VIN = [
    vint(2009, [BIG, "The slowdown in the global economy and weakness in the U.S. residential construction, housing and home improvement markets negatively impacted our Net Sales for fiscal 2009."],
         "$213 million of shares repurchased in 2009", "We repurchased 7.7 million shares of our common stock for $213 million in fiscal 2009",
         {"2007": "2008-02-03", "2008": "2009-02-01", "2009": "2010-01-31"}, f"diluted EPS from the FY2009 10-K's 10-year summary, {OLDY}; {W08}; {W09}"),
    vint(2010, [BIG, HSG], "$2.6 billion of shares repurchased in 2010", "We repurchased 80.9 million shares of our common stock for $2.6 billion in fiscal 2010",
         {"2008": "2009-02-01", "2009": "2010-01-31", "2010": "2011-01-30"}, f"diluted EPS from the five-year summary of the FY2010 10-K and, for 2001-2005, the 10-year summary of the FY2009 10-K, {OLDY}; {W08}; {W09}; {W10}"),
    vint(2011, [BIG, HSG], "$3.5 billion of shares repurchased in 2011", "we repurchased a total of 97 million shares for $3.5 billion during fiscal 2011",
         {"2009": "2010-01-31", "2010": "2011-01-30", "2011": "2012-01-29"}, f"diluted EPS from the five-year summaries of the FY2011 and (2006) FY2010 10-Ks and, for 2002-2005, the 10-year summary of the FY2009 10-K, "
         f"{OLDY}; {W08}; {W09}; {W10}"),
    vint(2012, [BIG, HSG], "$4.0 billion of shares repurchased in 2012", "We repurchased a total of 74 million shares for $4.0 billion through ASR agreements and the open market during fiscal 2012.",
         {"2010": "2011-01-30", "2011": "2012-01-29", "2012": "2013-02-03"}, "diluted EPS from the five-year summaries of the FY2012, (2007) FY2011 and (2006) FY2010 10-Ks and, for 2003-2005, the 10-year summary of the FY2009 10-K, "
         f"continuing operations; {W08}; {W09}; {W10}; {W12}")]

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


def prt(sid, acc, q, fy, end, comps, adj=None, growth=None, capital=None, stores=None, year=None, year_txt="", margin_note=None, note=None):
    """comps: (figure, the release's sentence). adj: (this quarter's table, the year-ago quarter's), the release's own figures without the one-offs.
    growth: the release's growth without the extra week. year: the header of the full-year table without the one-offs (Q4)."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, gross profit, operating income, comparable store sales, transactions, ticket, inventories, diluted EPS, the fiscal {fy + (q == 4)} outlook"
        + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    EPSL = r"DILUTED EARNINGS PER SHARE( FROM CONTINUING OPERATIONS)?"
    rv, gp, op, e, sh = first2(p, "NET SALES"), first2(p, "GROSS PROFIT"), first2(p, "OPERATING INCOME"), first2(p, EPSL), first2(p, "Diluted Weighted Average Common Shares")
    iv, ca = first2(p, "Merchandise Inventories"), first2(p, "Cash and (Short-Term Investments|Cash Equivalents)")
    if any(cells(x)[0] == "Short-Term Investments" for x in text(p)[2]):
        ca = [a + b for a, b in zip(ca, first2(p, "Short-Term Investments"))]
    tr, tk = first2(p, "Number of Customer Transactions"), first2(p, r"Average Ticket \(actual\)")
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "margin_rev_m": rv[0], "margin_rev_prior_m": rv[1],
           "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": sh[0], "transactions_m": [tr[0], tr[1]], "ticket_usd": [tk[0], tk[1]]}
    eps, eps0, d = e[0], e[1], {}
    if adj:                                       # the company's own columns: as reported, adjustments, without them
        rep = {}
        for hdr, tail in zip(adj, ("", "_prior")):
            if hdr is None:
                continue
            t = table(p, hdr)
            for k, lab in (("gp", "gross profit"), ("op", "operating income"), ("margin_rev", "net sales")):
                key = f"{k}{tail}_m"
                if lab in t:
                    assert abs(t[lab][0] - raw[key]) < 0.5, (quarter, key, t[lab])
                    if t[lab][2] != raw[key]:
                        rep[key] = raw[key]
                        raw[key] = t[lab][2]
            assert t["diluted earnings per share"][0] == (eps0 if tail else eps), (quarter, hdr)
            if tail:
                eps0 = t["diluted earnings per share"][2]
            else:
                eps = t["diluted earnings per share"][2]
        if rep:
            raw["reported_m"] = rep
        d["margin_note"] = margin_note
        if (eps, eps0) != (e[0], e[1]):
            d["eps_note"] = f"reported ${e[0]:.2f}" + (f", against ${e[1]:.2f}" if eps0 != e[1] else "")
    if note:
        d["eps_note"] = "; ".join(x for x in (d.get("eps_note"), note[0]) if x)
        quote(p, note[1])
    if growth:                                    # a release's own growth without the extra week replaces the reported one (the 2008-2009 rule)
        raw["company_growth_pct"] = growth[0]
        d.update(growth_note=growth[1], growth_quote=quote(p, growth[2]))
    gr = raw.get("company_growth_pct", pct1(rv[1], rv[0]))
    m, m0 = raw["gp_m"] / raw["margin_rev_m"] * 100, raw["gp_prior_m"] / raw["margin_rev_prior_m"] * 100
    o, o0 = raw["op_m"] / raw["margin_rev_m"] * 100, raw["op_prior_m"] / raw["margin_rev_prior_m"] * 100
    ip = pct1(iv[1], iv[0])
    quote(p, comps[1])
    quotes = []
    if capital:
        capital, quotes = capital[0], [quote(p, s) for s in capital[1:]]
    if any(cells(x)[0] == "Repurchases of Common Stock" for x in text(p)[2]):
        bb = -first2(p, "Repurchases of Common Stock")[0]
        capital = f"${bb:,.0f} million of shares repurchased in {SPAN.get(q, 'all')} of fiscal {fy}" + (f", {capital}" if capital else "")
    tf = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0,
         "comps_pct": comps[0], "comps_note": f"comparable store sales {comps[0]:+.1f}%" + (f" ({comps[2]})" if len(comps) > 2 else ""),
         "volumes": f"customer transactions {tf(tr[0])}M ({pct1(tr[1], tr[0]):+.1f}%), average ticket ${tk[0]:.2f} ({pct1(tk[1], tk[0]):+.1f}%)",
         "eps_q": eps, "eps_q_prior": eps0, "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), **d, "rows": LAST_ROW[k0:], "quotes": quotes}
    if q == 4:
        full = {}
        for k, lab in (("rev", "NET SALES"), ("gp", "GROSS PROFIT"), ("op", "OPERATING INCOME"), ("ni", "Interest and Other, net"), ("ebt", r"EARNINGS (\(LOSS\) )?(FROM CONTINUING OPERATIONS )?BEFORE PROVISION (\(CREDIT\) )?"
                       r"FOR INCOME TAXES"), ("tax", r"Provision (\(Credit\) )?for Income Taxes"), ("eps", EPSL), ("sh", "Diluted Weighted Average Common Shares")):
            first2(p, lab)                        # quarter, year-ago, change, year, prior year, change
            x = [c for c in cells(LAST_ROW[-1])[1:] if NUM.match(c) or re.fullmatch(r"\([\d.,]+", c) or re.match(r"\(?[\d.,]+\)?%$", c) or c == "N/M"]
            assert len(x) == 6, (quarter, k, x)
            full[k] = (num(x[3]), num(x[4]))
        Y = {k: v[0] for k, v in full.items()}
        prior = {str(fy - 1): (full["rev"][1], full["eps"][1])}
        for yy, (a, b) in prior.items():          # the release restates no figure of the year before
            z = [s for s in SUMM if yy in SUMM[s]["rev"]]
            assert all(SUMM[s]["rev"][yy] == a and SUMM[s]["eps"][yy] == b for s in z), (quarter, yy)
        fl, mrev, what = f"FY{f2}", Y["rev"], "as reported"
        gaap = Y["eps"]
        if year:                                  # the release's own full-year table without the one-offs
            hdr, col = year
            t = {k: v[col:col + 3] for k, v in table(p, hdr).items()}
            assert t["diluted earnings per share"][0] == gaap and t["operating income"][0] == Y["op"], quarter
            mrev = t["net sales"][2] if "net sales" in t else mrev
            Y["gp"], Y["op"], Y["eps"] = t["gross profit"][2], t["operating income"][2], t["diluted earnings per share"][2]
            net = t.get("earnings", t.get("net earnings"))[2]
            Y["ni"] = t["interest and other, net"][2] if "interest and other, net" in t else Y["ni"]
            Y["ebt"] = Y["op"] - Y["ni"]
            Y["tax"] = Y["ebt"] - net
            what = f"{year_txt} (${gaap:.2f} reported)"
        assert abs(Y["op"] - Y["ni"] - Y["ebt"]) < 1.5, quarter
        quote(p, stores[1])
        quote(p, stores[3])
        x = " excluding the charges" if Y["op"] != full["op"][0] else ""
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"], "revenue_usd_b": round(Y["rev"] / 1000, 3), "diluted_shares_m": Y["sh"],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps']:.2f} {what}, from the {quarter} release", "op_margin": round(Y["op"] / mrev * 100, 2),
                          "op_margin_note": f"{fl} operating income{x} ${Y['op']:,.0f}M / net sales ${mrev:,.0f}M ({quarter} release)",
                          "gross_margin": round(Y["gp"] / mrev * 100, 2), "sales_growth": pct1(full["rev"][1], full["rev"][0]), "comps_pct": stores[2], "stores": f"{stores[0]} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax']:,.0f}M / pre-tax ${Y['ebt']:,.0f}M" + (", without the one-offs" if year else ""),
                          "net_interest_b": round(Y["ni"] / 1000, 3)}
        d["fy_gaap"] = {"eps": gaap, "op_margin": round(full["op"][0] / full["rev"][0] * 100, 2), "note": f"{fl} operating income ${full['op'][0]:,.0f}M / net sales ${full['rev'][0]:,.0f}M as reported ({quarter} release)"}
    PR.append(d)


BOTH = "margins and EPS are the company's adjusted figures, both years"
TH = r"Three Months Ended "
prt("HD30", "0001193125-10-036962", 4, 2009, "2010-01-31", (1.2, "Total company comparable store sales for the fourth quarter grew 1.2 percent."), adj=(TH + "1-31-10 ", TH + "2-1-09 "), margin_note=BOTH,
    capital=("'intend to use excess cash to repurchase shares' in fiscal 2010", "Share repurchases: intend to use excess cash to repurchase shares"),
    stores=("2,244", "At the end of the fourth quarter, the Company operated a total of 2,244 retail stores", -6.6, "Total company comparable store sales for the year declined 6.6 percent"), year=(TH + "1-31-10 ", 3),
    year_txt="from continuing operations, excluding the strategic charges and the write-down of the HD Supply investment", note=("the quarter's charge is a $163 million write-down of the HD Supply investment",
    "Fourth quarter 2009 earnings per diluted share from continuing operations reflect a $163 million pre-tax write-down of the Company’s investment in HD Supply."))
prt("HD31", "0001193125-10-122812", 1, 2010, "2010-05-02", (4.8, "Comparable store sales for the first quarter were positive 4.8 percent"), adj=(TH + "5-2-10$", TH + "5-3-09$"),
    margin_note=BOTH + "; net sales +5.7% without the EXPO stores closed in 2009", note=("the quarter's charge is $51 million before tax for extending the guarantee of a third-party loan",
    "First quarter of fiscal 2010 results reflect a net impact to earnings of $33 million related to the extension of the Company’s guarantee of a third-party senior secured loan."))
quote(path("0001193125-10-122812", "EX-99.1__*.rows.txt"), "On an adjusted basis, which excludes the impact of sales related to the closing of the Company’s EXPO businesses in the first quarter of fiscal 2009, sales increased 5.7 percent.")
PRI = "the year-ago margins and EPS are the company's adjusted figures"
prt("HD32", "0001193125-10-190749", 2, 2010, "2010-08-01", (1.7, "Comparable store sales for the second quarter of fiscal 2010 were positive 1.7 percent"), adj=(TH + "8-1-10 ", TH + "8-2-09 "), margin_note=PRI)
prt("HD33", "0001193125-10-261410", 3, 2010, "2010-10-31", (1.4, "Comparable store sales for the third quarter of fiscal 2010 were positive 1.4 percent"), adj=(TH + "10-31-10 ", TH + "11-1-09 "), margin_note=PRI)
prt("HD34", "0001193125-11-041286", 4, 2010, "2011-01-30", (3.9, "Comparable store sales for the fourth quarter of fiscal 2010 were positive 3.9 percent"), adj=(TH + "1-30-11 ", TH + "1-31-10 "),
    margin_note="the year-ago EPS is the company's adjusted figure", capital=("about $2.5 billion intended for fiscal 2011", "Using excess cash, the Company intends to repurchase approximately $2.5 billion of outstanding shares throughout the year."),
    stores=("2,248", "At the end of the fourth quarter, the Company operated a total of 2,248 retail stores", 2.9, "Total company comparable store sales for the year increased 2.9 percent"), year=(TH + "1-30-11 ", 3),
    year_txt="from continuing operations, excluding the charge for extending the guarantee of an HD Supply loan")
prt("HD35", "0001193125-11-142285", 1, 2011, "2011-05-01", (-0.6, "Comparable store sales for the first quarter were negative 0.6 percent"), adj=(TH + "5-1-11$", TH + "5-2-10$"), margin_note="the year-ago EPS is the company's adjusted figure")
prt("HD36", "0001193125-11-223804", 2, 2011, "2011-07-31", (4.3, "Comparable store sales for the second quarter were positive 4.3 percent"))
prt("HD37", "0001193125-11-312162", 3, 2011, "2011-10-30", (4.2, "Comparable store sales for the third quarter of fiscal 2011 were positive 4.2 percent"),
    capital=("the remaining $6.8 billion of the authorization intended by the end of fiscal 2014", "with the intent of completing the remaining $6.8 billion of share repurchases under its current authorization by the end of fiscal 2014"))
prt("HD38", "0001193125-12-069075", 4, 2011, "2012-01-29", (5.7, "Comparable store sales for the fourth quarter of fiscal 2011 were positive 5.7 percent"), capital=("about $3.5 billion planned for fiscal 2012", "Share repurchases of approximately $3.5 billion"),
    stores=("2,252", "At the end of the fourth quarter, the Company operated a total of 2,252 retail stores", 3.4, "Total company comparable store sales for the year increased 3.4 percent"))
prt("HD39", "0000354950-12-000007", 1, 2012, "2012-04-29", (5.8, "Comparable store sales for the first quarter of fiscal 2012 were positive 5.8 percent"), adj=(TH + "April 29, 2012$", TH + "May 1, 2011$"),
    margin_note="EPS is the company's adjusted figure", note=("$0.03 of it from the end of the guarantee of a senior secured loan", "First quarter of fiscal 2012 results reflect a benefit to earnings, net of tax, of $43 million, or $0.03 per diluted share, "
    "related to the termination of the Company's guarantee of a senior secured loan."), capital=("another $2.4 billion intended in the rest of the year", "the Company's intent to repurchase $2.4 billion in additional shares over the remainder of the year"))
prt("HD40", "0000354950-12-000022", 2, 2012, "2012-07-29", (2.1, "Comparable store sales for the second quarter of fiscal 2012 were positive 2.1 percent"),
    capital=("another $1.4 billion intended in the rest of the year", "the Company's intent to repurchase $1.4 billion in additional shares over the remainder of the year"))
prt("HD41", "0000354950-12-000029", 3, 2012, "2012-10-28", (4.2, "Comparable store sales for the third quarter of fiscal 2012 were positive 4.2 percent"), adj=(TH + "October 28, 2012$", TH + "October 30, 2011$"),
    margin_note="margins and EPS are the company's adjusted figures", note=("the quarter's charge is for closing seven stores in China", "These results reflect a nonrecurring charge of approximately $165 million, net of tax, or $0.11 per diluted "
    "share due to the previously announced closing of seven stores in China."), capital=("another $700 million intended in the fourth quarter", "the Company's intent to repurchase $700 million in additional shares in the fourth quarter of fiscal 2012"))
prt("HD42", "0000354950-13-000003", 4, 2012, "2013-02-03", (7.0, "Comparable store sales for the fourth quarter of fiscal 2012 increased 7.0 percent", "without the extra week"), adj=(TH + r"February 3, 2013\(1\)$", None),
    margin_note="the quarter's margins and EPS are the company's adjusted figures, about $0.07 from the 14th week included", growth=(6.3, "13 weeks against 13; +13.9% as reported with the 14th week", "Excluding the 14th week, fourth quarter sales "
    "increased by 6.3 percent compared to the fourth quarter of fiscal 2011."), capital=("a new $17.0 billion authorization, about $4.5 billion of it planned for fiscal 2013", "The board of directors also authorized a $17.0 billion share repurchase "
    "program replacing its previous authorization.", "Share repurchases of approximately $4.5 billion"), note=("a favorable adjustment to the China store closing charge", "These results reflect a favorable adjustment to a previously announced "
    "China store closing charge of approximately $20 million, net of tax, or $0.01 per diluted share. The 14th week increased earnings per diluted share by approximately $0.07 for the quarter and the year."),
    stores=("2,256", "At the end of the fourth quarter, the Company operated a total of 2,256 retail stores", 4.6, "Total company comparable store sales for the year increased 4.6 percent"),
    year=(r"Fiscal Year Ended February 3, 2013\(2\)$", 0), year_txt="excluding the charges for closing seven stores in China, about $0.07 from the 53rd week included")
prt("HD43", "0000354950-13-000011", 1, 2013, "2013-05-05", (4.3, "On a like for like basis, comparable store sales for the first quarter of fiscal 2013 were positive 4.3 percent", "like for like"),
    note=("about $574 million of the sales growth is the calendar shift after the 53-week year", "first quarter sales benefited from a seasonal timing change that added approximately $574 million to sales"),
    capital=("$6.5 billion intended for the year", "which will bring the total dollar amount of shares repurchased to $6.5 billion for the year"))
prt("HD44", "0000354950-13-000030", 2, 2013, "2013-08-04", (10.7, "On a like for like basis, comparable store sales for the second quarter of fiscal 2013 were positive 10.7 percent", "like for like"),
    note=("the calendar shift took about 120 basis points off the sales growth", "This shift reduced total sales growth by approximately $249 million or 120 basis points."),
    capital=("another $2.2 billion intended in the rest of the year", "the Company's intent to repurchase $2.2 billion of additional shares over the remainder of the year"))
prt("HD45", "0000354950-13-000043", 3, 2013, "2013-11-03", (7.4, "On a like for like basis, comparable store sales for the third quarter of fiscal 2013 were positive 7.4 percent", "like for like"),
    adj=(TH + "November 3, 2013$", TH + "October 28, 2012$"), margin_note=PRI,
    capital=("another $2.1 billion intended in the fourth quarter", "the Company’s intent to repurchase $2.1 billion of additional shares in the fourth quarter of fiscal 2013"))

# ── guides: one per release. The releases print the dollars the percent change comes to; both are kept and must agree ──
GUIDES = []
REPORTED = {2010: 1.55, 2011: 2.01, 2012: 2.47, 2013: 3.00}      # the prior year's reported EPS, the figure each percent change is measured from
for y, b in REPORTED.items():
    assert next(p for p in PR if p["quarter"] == f"Q4 FY{(y - 1) % 100:02d}")["fy_gaap"]["eps"] == b
URL = {s["url"].split("/")[-1][:-4]: i for i, s in SOURCES.items()}
ACC = {i: a for a, i in URL.items()}


def guide(sid, fy, eps, epct, sales, quotes, eps_note, rev_note, **kw):
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    pr = next(x for x in PR if x["source"] == sid)
    b = REPORTED[fy]
    assert abs(b * (1 + epct / 100) - eps) < 0.0151, (sid, eps, epct)
    q = [quote(p, s) for s in quotes]
    assert any(f"${eps:.2f}" in s for s in q) and any(f"{sales:g} percent" in s for s in q), sid
    GUIDES.append({"fy": fy, "published": pr["published"], "source": sid, "doc": f"{pr['quarter']} release", "quotes": q, "eps_guide": [eps, eps], "eps_guide_pct": [epct, epct],
                   "eps_guide_base": b, "eps_guide_note": f"about {epct:+g}% from fiscal {fy - 1}'s reported ${b:.2f}{eps_note}", "rev_guide": [sales, sales], "rev_guide_note": rev_note, **kw})


def margin(q4, how):
    """the operating margin guide's base: the prior year's reported margin, the basis the release guides on"""
    x = next(p for p in PR if p["quarter"] == q4)["fy_gaap"]
    return {"fy_margin_guide_base": x["op_margin"], "fy_margin_guide_note": x["note"], "margin_note": how}


guide("HD30", 2010, 1.79, 15.5, 2.5, ["Fiscal 2010 Guidance (based on GAAP results):", "Sales growth: approximately 2.5 percent", "Operating margin: approximately 8 percent", "EPS from continuing operations growth: approximately 15.5 percent to $1.79",
      "Does not include the impact of share repurchases"], ", on GAAP, without share repurchases", "'approximately 2.5 percent'", op_margin_guide_pct=[8, 8], **margin("Q4 FY09", "'approximately 8 percent', on GAAP"))
SOFAR = ", with the repurchases to date and none after"
guide("HD31", 2010, 1.88, 21, 3.5, ["now expects sales to be up approximately 3.5 percent for the year", "The Company expects diluted earnings per share from continuing operations as reported to increase by approximately 21 percent to $1.88 for the year."],
      ", as reported, the loan guarantee charge included; no adjusted guide", "'approximately 3.5 percent'")
for sid, eps, pc, s, pcs in (("HD32", 1.90, 22.6, 2.6, "22.6"), ("HD33", 1.94, 25, 2.2, "25")):
    guide(sid, 2010, eps, pc, s, [f"now expects sales to be up approximately {s} percent for the year", f"The Company expects diluted earnings per share from continuing operations as reported to increase by approximately {pcs} percent to ${eps:.2f} for the year.",
          "This earnings per share guidance includes the benefit of the Company’s year-to-date share repurchases, but excludes the impact of future share repurchases."], ", as reported" + SOFAR, f"'approximately {s} percent'")
guide("HD34", 2011, 2.20, 9.5, 2.5, ["now expects sales to be up approximately 2.5 percent for the year", "The Company expects diluted earnings per share from continuing operations to be up approximately 9.5 percent to $2.20, excluding the impact of future share "
      "repurchases.", "Operating margin expansion of approximately 40 basis points"], ", without future share repurchases", "'approximately 2.5 percent'", op_margin_guide_bp=[40, 40], **margin("Q4 FY10", "year-on-year change"))
C11 = "expects fiscal 2011 sales will be up approximately 2.5 percent from fiscal 2010"
guide("HD35", 2011, 2.24, 11.4, 2.5, [C11, "now expects diluted earnings per share to be up approximately 11.4 percent to $2.24 for the year"], SOFAR, "confirmed")
guide("HD36", 2011, 2.34, 16, 2.5, [C11, "now expects diluted earnings-per-share from continuing operations to be up approximately 16 percent to $2.34 for the year"], SOFAR, "confirmed")
guide("HD37", 2011, 2.38, 18, 2.5, [C11, "now expects diluted earnings-per-share to grow by approximately 18 percent to $2.38 for the year"], "", "confirmed")
guide("HD38", 2012, 2.79, 13, 4, ["The Company will have 53 weeks of operating results in fiscal 2012", "Sales growth of approximately 4 percent including the 53rd week", "53rd week projected to add approximately $1 billion to total sales",
      "Operating margin expansion of approximately 50 basis points", "53rd week expected to contribute approximately 3 cents of diluted earnings per share", "53-week diluted earnings-per-share growth before share repurchases of approximately 10 percent to $2.72",
      "53-week diluted earnings-per-share growth after anticipated share repurchases of approximately 13 percent to $2.79"], ", after the planned share repurchases ($2.72 before them), about three cents from the 53rd week",
      "with the 53rd week, which adds about $1 billion", op_margin_guide_bp=[50, 50], **margin("Q4 FY11", "year-on-year change"))
guide("HD39", 2012, 2.90, 17, 4.6, ["now expects sales to be up approximately 4.6 percent for the year on a 53-week basis", "now expects diluted earnings per share to be up approximately 17 percent to $2.90 for the year",
      "This earnings-per-share guidance includes the $0.03 per diluted share benefit related to the termination of the Company's guarantee of a senior secured loan"], ", 53 weeks, the $0.03 loan guarantee benefit and the planned share repurchases included", "on 53 weeks")
guide("HD40", 2012, 2.95, 19, 4.6, ["expects fiscal 2012 sales will be up approximately 4.6 percent from the prior year on a 53-week basis", "now expects diluted earnings per share to be up approximately 19 percent to $2.95 for the year"],
      ", 53 weeks, with the planned share repurchases", "confirmed, on 53 weeks")
guide("HD41", 2012, 3.03, 23, 5.2, ["raised its sales growth guidance to be up approximately 5.2 percent for the year on a 53-week basis", "The Company expects fiscal 2012 diluted earnings per share to be up approximately 18 percent to $2.92 for the year.",
      "On an adjusted basis, the Company raised its diluted earnings per share growth guidance to be up approximately 23 percent to $3.03 excluding the $0.11 per diluted share impact related to the closing of seven stores in China."],
      ", adjusted for the China store closings; $2.92 as reported", "on 53 weeks")
guide("HD42", 2013, 3.37, 12, 2, ["The Company provided the following guidance for fiscal 2013, a 52-week year compared to fiscal 2012, a 53-week year:", "Sales growth of approximately 2 percent", "Operating margin expansion of approximately 65 basis points",
      "Diluted earnings-per-share growth after anticipated share repurchases of approximately 12 percent to $3.37"], ", after the planned share repurchases, 52 weeks against 53", "52 weeks against 53", op_margin_guide_bp=[65, 65], **margin("Q4 FY12", "year-on-year change"))
for sid, eps, pc, s, pcs in (("HD43", 3.52, 17, 2.8, "17"), ("HD44", 3.60, 20, 4.5, "20"), ("HD45", 3.72, 24, 5.6, "24.0")):
    guide(sid, 2013, eps, pc, s, [f"now expects sales to be up approximately {s} percent", f"now expects diluted earnings per share to be up approximately {pcs} percent to ${eps:.2f} for the year"],
          ", with the planned share repurchases, 52 weeks against 53", "52 weeks against 53")

# ── dividends: each from the release that announces it (the 10-Ks' and 10-Qs' tables confirm the rate) ──
DIV = []
for sid, rate, s in (("HD30", 0.23625, "declared a 5 percent increase in its quarterly cash dividend to 23.625 cents per share"), ("HD34", 0.25, "declared a 6 percent increase in its quarterly cash dividend to 25 cents per share"),
                     ("HD37", 0.29, "declared a 16 percent increase in its quarterly dividend to 29 cents per share"), ("HD42", 0.39, "declared a 34 percent increase in its quarterly dividend to $0.39 cents per share")):
    pr = next(x for x in PR if x["source"] == sid)
    DIV.append({"published": pr["published"], "source": sid, "quarterly": rate, "note": f"{rate_txt(rate * 4)} a year: {rate_txt(rate)} declared for the quarter ({pr['quarter']} release)",
                "quote": quote(path(ACC[sid], "EX-99.1__*.rows.txt"), s)})
for acc, r in (("0001193125-10-132167", 0.23625), ("0001193125-10-203898", 0.23625), ("0001193125-10-272940", 0.23625), ("0001193125-11-157199", 0.25), ("0001193125-11-239167", 0.25), ("0000354950-11-000005", 0.29),
               ("0000354950-12-000012", 0.29), ("0000354950-12-000024", 0.29), ("0000354950-12-000035", 0.29), ("0000354950-13-000015", 0.39), ("0000354950-13-000032", 0.39), ("0000354950-13-000047", 0.39)):
    p = path(acc, "10-Q__*.rows.txt")
    x = next(r1(z) for z in text(p)[2] if cells(z)[0].lower() == "dividends declared per share" and "|" in z)
    assert num(cells(x)[1].replace(" ", "")) == r, (acc, x)

# ── Yahoo's closes against the 10-Ks' tables of quarterly high and low prices ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
QE = ["2009-02-01", "2009-05-03", "2009-08-02", "2009-11-01"] + [p["period_end"] for p in PR]
CHK = {}
for y in K:
    for j, yy in enumerate((y, y - 1)):
        if yy < 2009:
            continue
        w = []
        for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo, _ = row(K[y][1], f"{qn} Quarter Ended .*", 3, nth=j)
            a, b = QE[(yy - 2009) * 4 + k], QE[(yy - 2009) * 4 + k + 1]
            c = [CL[d] for d in CL if a < d <= b]
            w += [round(max(c) - hi, 3), round(min(c) - lo, 3)]
        CHK[f"FY{y} 10-K, FY{yy}"] = max(w, key=abs) + 0.0
print("largest gap between Yahoo's quarterly highs and lows of the close and the 10-Ks', $:", CHK)
assert max(map(abs, CHK.values())) < 0.011

for s in SOURCES:
    assert s not in OLD["sources"]
F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["history_vintages"] += VIN
F["prints"] += PR
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])
F["dividends"] += DIV
F["price_check_usd"].update(CHK)
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_hd_2010.json"), "w"), ensure_ascii=False, indent=1)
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
    print({k: x for k, x in v.items() if k not in ("why", "normalization")})
print(DIV)
