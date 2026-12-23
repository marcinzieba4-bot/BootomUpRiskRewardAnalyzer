#!/usr/bin/env python3
"""Extend retro/facts/HD.json (The Home Depot, Inc., NYSE: HD, CIK 354950) with 2018-2021 from the company's own filings.

The committed 2008-2017 sheet is the base: every fact published by 2017-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_hd_2014.py writes, so no earlier fact can change. The new facts are only appended, with gen_hd.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_hd_2018.json. No filing accepted after 2021-12-31 is read. New here: a guide that withdraws the year's figures
('withdrawn', a rule the builder already had), a year guided in words only, year-ago margins on the new revenue standard (the releases' own pro
forma columns) and 'extra_sources' (a second filing a print's text rests on). The sheet's '_doc' is left alone, so the older generators still
recognize their own base. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 354950 <dir>
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/hd/gen_hd_2018.py --filings <dir> [--out retro/facts/HD.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hd_2018.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "a75a2fc4d4bf3f4a2a0e49eff029a0c848f66bb835fb7b71c1c6b0b6c2568005"
START, END = "2018-01-01", "2021-12-31"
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
    """the sheet as it stood before this range: every fact published by 2017-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2016}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
V16 = OLD["history_vintages"][-1]                # the FY2016 vintage: the older years, each from the last 10-K that reports it
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
cells = lambda x: [c.strip() for c in x.split("|")]


def dollars(p, label, n):
    """the first row of the filing with this label and exactly n figures, all of them dollars (the percent-of-sales table has more cells)"""
    for x in map(r1, text(p)[2]):
        c = cells(x)
        if re.fullmatch(label, c[0]) and "%" not in x and len(c) == n + 1 and all(NUM.match(z) for z in c[1:]) and max(abs(num(z)) for z in c[1:]) > 100:
            CHECK.setdefault(p, []).append(x)
            return [num(z) for z in c[1:]]
    raise AssertionError((os.path.basename(p), label, n))


# ── the vintages: the FY2017 to FY2020 10-Ks, each with its own five-year summary ──
K = {}
for y, sid, acc in ((2017, "HD68", "0000354950-18-000019"), (2018, "HD69", "0000354950-19-000010"), (2019, "HD70", "0000354950-20-000015"), (2020, "HD71", "0000354950-21-000089")):
    src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y}: {y - 4}-{y}; the 'why'; the dividend; online competition")
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))


def summary(y):
    """the 10-K's own five-year summary"""
    p = K[y][1]
    lines = [r1(x) for x in text(p)[2]]
    i0 = [i for i, x in enumerate(lines) if x == "SELECTED FINANCIAL DATA"][-1]
    assert cells(lines[i0 + 2])[1:] == [str(y - i) for i in range(5)], y
    out = {}
    for k, label in (("rev", r"Net sales( \(\$\))?"), ("eps", r"Diluted earnings per share \(\$\)"), ("sh", "Diluted weighted average number of common shares"),
                     ("comps", r"Comparable sales increase \(%\)[()\d ]*")):
        hits = [x for x in lines[i0:] if re.fullmatch(label, cells(x)[0])]
        assert len(hits) == 1, (y, label, hits)
        CHECK.setdefault(p, []).append(hits[0])
        v = [num(c) for c in cells(hits[0])[1:] if NUM.match(c)]
        assert len(v) == 5, (y, label, v)
        out[k] = {str(y - i): z for i, z in enumerate(v)}
    return out


SUMM = {y: summary(y) for y in K}
KEYS = {"rev": "revenue_usd_b", "eps": "eps_gaap", "sh": "diluted_shares_m"}
for y in K:                                      # no later summary moves a figure of an earlier one, or of the FY2016 vintage
    for k, d in SUMM[y].items():
        assert all(SUMM[z][k].get(yy, v) == v for z in SUMM for yy, v in d.items()), (y, k)
        if k in KEYS:
            assert all(V16[KEYS[k]].get(yy, w) == w for yy, v in d.items() for w in [round(v / 1000, 3) if k == "rev" else v]), (y, k)
# the one-off items the 10-Ks size, none of them with a figure of the year without it
quote(K[2017][1], "Diluted earnings per share for fiscal 2017 included a benefit of $0.09 per share as a result of the adoption of ASU No. 2016-09, as well as decreases of $0.11 per share due to the net tax charge recorded in connection with "
      "the enactment of the Tax Act and $0.06 per share due to the one-time bonus payment to hourly associates made as a result of the Tax Act.")
quote(K[2018][1], "Diluted earnings per share for fiscal 2018 reflected a benefit of $1.48 per share resulting from the enactment of the Tax Act, a benefit of $0.21 per share for the 53rd week, and a decrease of $0.16 per share due to the impairment loss.")
quote(K[2019][1], "Diluted earnings per share for fiscal 2019 reflected a tax-related benefit of $0.17 per share resulting from stock-based compensation and other discrete tax items.")
W08 = "2008 is the company's $1.78 excluding the rationalization charges and the write-down of its HD Supply investment ($1.37 reported)"
W09 = "2009 its $1.66 excluding the rationalization charges and the write-down of its HD Supply investment ($1.55 reported)"
W10 = "2010 its $2.03 excluding the charge for extending the guarantee of an HD Supply loan ($2.01 reported)"
W12 = "2012 its $3.10 excluding the charges for closing seven stores in China ($3.00 reported)"
W14 = "2014 is as reported, $0.15 from selling HD Supply shares and $0.02 of data breach costs included (the company gives their size, not a figure without them)"
W15 = "2015 as reported, $0.07 from selling HD Supply shares and $0.06 of data breach costs included"
W16 = "2016 as reported, $0.02 of data breach costs included"
W17 = "2017 as reported, $0.11 of tax charge from the Tax Act and $0.06 of a one-time bonus to hourly associates included"
W18 = "2018 as reported (53 weeks), $0.21 from the 53rd week and $0.16 of trade name impairment included"
W19 = "2019 as reported, $0.17 of tax benefits included"
W20 = "2020 as reported"
assert all(w in V16["normalization"] for w in (W08, W09, W10, W12, W14, W15, W16))
rate_txt = lambda v: next(f"${v:.{k}f}" for k in (2, 3, 5) if round(v, k) == round(v, 7))


def vint(last, whyq, capital, repo, divq, ends, frames, norm_txt):
    sid, p = K[last]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    # each year from the latest 10-K published by then whose summary reports it: a 10-K of this range, else the FY2016 vintage's own source
    frm = {k: max((z for z in SUMM if z <= last and k in SUMM[z]["rev"]), default=None) for k in ys}
    ids = {k: K[frm[k]][0] if frm[k] else V16["eps_sources"][k] for k in ys}
    val = lambda k: {yy: SUMM[frm[yy]][k][yy] if frm[yy] else V16[KEYS[k]][yy] for yy in ys}
    gaap = val("eps")
    norm = {yy: V16["eps_normalized"].get(yy, gaap[yy]) for yy in ys}     # 2008-2010 and 2012 keep the company's figure without the one-offs
    rev, gp0, op0 = (dollars(p, lab, 3) for lab in ("Net sales", "Gross profit", "Operating income"))
    ebt, tax = dollars(p, "Earnings before provision for income taxes", 3)[0], dollars(p, "Provision for income taxes", 3)[0]
    ni, gp, op = dollars(p, "Interest and other, net", 3)[0], gp0[0], op0[0]
    assert rev[:2] == [SUMM[last]["rev"][y], SUMM[last]["rev"][y0]] and abs(op - ni - ebt) < 1.5, last
    cf = dollars(p, "Net cash provided by operating activities", 3)[0]
    lines = [r1(x) for x in text(p)[2]]
    cx = -dollars(p, r"Capital expenditures(, net of non-cash capital expenditures)?", 3)[0]
    quote(p, "ur fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31")
    for s in frames:
        quote(p, s)
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    # the net sales of the merchandising departments, in dollars that add up to net sales
    i0 = next(i for i, x in enumerate(lines) if x.startswith("Net sales by merchandising department"))
    i1 = next(i for i, x in enumerate(lines) if i > i0 and x.startswith("Total | "))
    grp = [(re.sub(r" \(1\)$", "", c[0]), num(c[1]), num(c[3]), x) for x in lines[i0 + 1:i1] for c in [cells(x)] if len(c) == 7 and NUM.match(c[1])]
    assert len(grp) == (15 if last < 2019 else 14) and [sum(z[k] for z in grp) for k in (1, 2)] == rev[:2], (sid, len(grp), [sum(z[k] for z in grp) for k in (1, 2)], rev)
    CHECK[p] += [z[3] for z in grp]
    st = re.search(r"\d,\d{3}", quote(p, re.search(rf"As of the end of fiscal {y}, we had \d,\d{{3}} The Home Depot stores", text(p)[0]).group(0))).group(0)
    div = float(re.search(r"to \$(\d\.\d\d) per share", quote(p, divq)).group(1))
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
            "net_interest_b": round(ni / 1000, 3), "net_interest_note": f"{fl} interest and other, net ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less capital expenditures ${cx:,.0f}M", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "home improvement stores", "groups": [[n, round(a / 1000, 3), pct1(b, a)] for n, a, b, _ in grp], "groups_basis": f"{fl} merchandising departments ({k10})",
            "dividend_annual": round(div * 4, 5), "dividend_note": f"{rate_txt(div * 4)} a year: {rate_txt(div)} a quarter, announced in February {last + 1} ({k10})"}


BIG = "The Home Depot, Inc. is the world’s largest home improvement retailer"
HSG = "Our financial performance depends significantly on the stability of the housing, residential construction and home improvement markets"
HSG2 = "Our financial performance depends significantly on the stability of the housing and home improvement markets"
FIVE = "diluted EPS from the five-year summaries of the "
VIN = [
    vint(2017, [BIG, HSG], "$8.0 billion of shares repurchased in 2017", "we repurchased a total of 49.5 million shares of our common stock for $8.0 billion",
         "In February 2018, we announced a 15.7% increase in our quarterly cash dividend to $1.03 per share.", {"2017": "2018-01-28"}, ["Fiscal 2017, 2016, and 2015 each included 52 weeks."],
         f"{FIVE}FY2017, (2012) FY2016, (2011) FY2015, (2010) FY2014, (2009) FY2013 and (2008) FY2012 10-Ks, continuing operations; {'; '.join((W08, W09, W10, W12, W14, W15, W16, W17))}"),
    vint(2018, [BIG, HSG2], "$10.0 billion of shares repurchased in 2018", "we repurchased $10.0 billion of our common stock through ASR agreements and open market transactions",
         "we announced a 32% increase in our quarterly cash dividend to $1.36 per share.", {"2017": "2018-01-28", "2018": "2019-02-03"}, ["Fiscal 2018 includes 53 weeks compared to fiscal 2017 and fiscal 2016, both of which include 52 weeks."],
         f"{FIVE}FY2018, (2013) FY2017, (2012) FY2016, (2011) FY2015, (2010) FY2014 and (2009) FY2013 10-Ks, continuing operations; {'; '.join((W09, W10, W12, W14, W15, W16, W17, W18))}"),
    vint(2019, [BIG, HSG2], "$7.0 billion of shares repurchased in 2019", "we repurchased $7.0 billion of our common stock through open market transactions and an ASR agreement",
         "In February 2020, we announced a 10% increase in our quarterly cash dividend to $1.50 per share.", {"2018": "2019-02-03", "2019": "2020-02-02"}, ["Fiscal 2019 and fiscal 2017 include 52 weeks while fiscal 2018 includes 53 weeks."],
         f"{FIVE}FY2019, (2014) FY2018, (2013) FY2017, (2012) FY2016, (2011) FY2015 and (2010) FY2014 10-Ks, continuing operations; {'; '.join((W10, W12, W14, W15, W16, W17, W18, W19))}"),
    vint(2020, [BIG, HSG2], "$0.8 billion paid for share repurchases in 2020, suspended in March 2020", "We had cash payments of $791 million for share repurchases in the first quarter of fiscal 2020, until we suspended share repurchases in March 2020",
         "In February 2021, we announced a 10% increase in our quarterly cash dividend to $1.65 per share.", {"2019": "2020-02-02", "2020": "2021-01-31"}, ["Fiscal 2020 and fiscal 2019 include 52 weeks while fiscal 2018 includes 53 weeks."],
         f"{FIVE}FY2020, (2015) FY2019, (2014) FY2018, (2013) FY2017, (2012) FY2016 and (2011) FY2015 10-Ks; {'; '.join((W12, W14, W15, W16, W17, W18, W19, W20))}")]

# ── e-commerce: each 10-K's own words on online competition (the LOW and WMT encoding); the other themes' words are read and not found ──
EVENTS = []
DELIV = "online and multichannel retailers are increasingly focusing on delivery services, with customers seeking faster, guaranteed delivery times and low-price or free shipping"
for y, rq, short, sq in (
        (2017, f"Further, {DELIV}.", "'online and multichannel retailers are increasingly focusing on delivery services'", "represented 6.7% of net sales and grew 21.5% during fiscal 2017."),
        (2018, f"Further, {DELIV}.", "'online and multichannel retailers are increasingly focusing on delivery services'", "represented 7.9% of net sales and grew 26.2% during fiscal 2018."),
        (2019, "Further, online and multichannel retailers are increasingly focusing on delivery services, with customers seeking faster and/or guaranteed delivery times, as well as low-price or free shipping.",
         "'online and multichannel retailers are increasingly focusing on delivery services'", "represented 9.3% of net sales and grew 19.4% during fiscal 2019."),
        (2020, "The internet facilitates competitive entry, price transparency, and comparison shopping, increasing the level of competition we face.", "'The internet facilitates competitive entry, price transparency, and comparison shopping'",
         "represented 14.4% of net sales and grew by approximately 86% during fiscal 2020.")):
    sid, p = K[y]
    sh, gr = re.findall(r"(\d+(?:\.\d+)?%)", quote(p, "Online sales, which consist of sales generated online through our websites for products picked up in our stores or delivered to customer locations, " + sq))
    gr = ("about " if "approximately" in sq else "") + gr
    EVENTS.append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                   "risk_quote": quote(p, rq), "risk_short": short, "offering": f"it sells online itself: online sales were {sh} of fiscal {y} net sales, up {gr}",
                   "offering_short": f"online sales were {sh} of fiscal {y} net sales, up {gr}"})
    # EV, CRYPTO and STREAMING: no word of theirs in any of the 10-Ks; 'cloud' only for the company's own systems and an accounting standard
    assert not re.search(r"\b([Ss]treaming|[Bb]itcoin|[Cc]rypto\w*|[Bb]lockchain|[Dd]igital currenc\w+|[Ee]lectric vehicles?|EVs?)\b", text(p)[0]), y
    assert all(re.match(r"[Cc]loud (platform providers|Computing Arrangement)|cloud;", text(p)[0][m.start():]) for m in re.finditer(r"\b[Cc]loud\b", text(p)[0])), y

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-to-late May)"}
MON = "January February March April May June July August September October November December".split()
SPAN = {1: "the first quarter", 2: "the first six months", 3: "the first nine months"}
HDS = src("HD72", "0000354950-20-000091", f"{NAME} 8-K, agreement to acquire HD Supply Holdings, Inc. (exhibit 99.1)", "the purchase of HD Supply, its price and its funding")


def first2(p, label, nth=0):
    x = [r1(z) for z in text(p)[2] if "|" in z and re.fullmatch(label, cells(z)[0])][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in cells(x)[1:] if NUM.match(c)]


def prt(sid, acc, q, fy, end, comps, asu=None, capital=None, stores=None, year_txt="as reported", margin_note=None, note=None, quotes=(), extra=()):
    """comps: (figure, the release's sentence, a note). asu: the year-ago quarter's heading in the release's pro forma table on the new revenue
    standard, whose margins then stand for that quarter. note: words on the quarter's reported EPS and the sentences they rest on. extra: other
    filings the print's text rests on (published by the print's own day)."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, gross profit, operating income, comparable sales, transactions, ticket, inventories, diluted EPS, the fiscal {fy + (q == 4)} outlook"
        + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, (quarter, when)
    k0 = len(LAST_ROW)
    rv, gp, op, e, sh = first2(p, "Net sales"), first2(p, "Gross profit"), first2(p, "Operating income"), first2(p, "Diluted earnings per share"), first2(p, "Diluted weighted average common shares")
    iv, ca = first2(p, "Merchandise inventories"), first2(p, "Cash and cash equivalents")
    assert not any(cells(x)[0].lower() == "short-term investments" for x in text(p)[2]), quarter
    tr, tk = first2(p, r"Customer transactions( \(in millions\))?"), first2(p, r"Average ticket( \(actual\))?")
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "margin_rev_m": rv[0], "margin_rev_prior_m": rv[1],
           "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": sh[0], "transactions_m": [tr[0], tr[1]], "ticket_usd": [tk[0], tk[1]]}
    d = {}
    if asu:                                       # the release's pro forma year-ago quarter: as reported, percent, effect, on the new standard, percent
        lines = [r1(x) for x in text(p)[2]]
        i = next(k for k, x in enumerate(lines) if x == "PRO FORMA EFFECT OF ASU NO. 2014-09")
        i = next(k for k, x in enumerate(lines) if k > i and x == asu)
        t = {}
        for x in lines[i + 1:]:
            if len(cells(x)) == 6 and NUM.match(cells(x)[1]):
                assert cells(x)[0] not in t, (quarter, x)
                t[cells(x)[0]] = (num(cells(x)[1]), num(cells(x)[4]), x)
            if x.startswith("Total operating expenses"):
                break
        CHECK[p] += [t["Net sales"][2], t["Gross profit"][2], t["Total operating expenses"][2]]
        assert (t["Net sales"][0], t["Gross profit"][0]) == (rv[1], gp[1]) and t["Gross profit"][1] - t["Total operating expenses"][1] == op[1], quarter
        raw["reported_m"] = {"gp_prior_m": gp[1], "margin_rev_prior_m": rv[1]}
        raw["gp_prior_m"], raw["margin_rev_prior_m"] = t["Gross profit"][1], t["Net sales"][1]
        margin_note = (f"the year-ago margins are the release's pro forma figures on the new revenue standard (gross margin {(gp[0] / rv[0] - gp[1] / rv[1]) * 1e4:+.1f}bp against the reported ones)"
                       + (f"; {margin_note}" if margin_note else ""))
    if margin_note:
        d["margin_note"] = margin_note
    if note:
        d["eps_note"] = note[0]
        for s in note[1:]:
            quote(p, s)
    for s in quotes:
        quote(p, s)
    if extra:
        assert all(SOURCES[i]["published"] <= day for i in extra), quarter
        d["extra_sources"] = list(extra)
    gr = pct1(rv[1], rv[0])
    m, m0 = raw["gp_m"] / raw["margin_rev_m"] * 100, raw["gp_prior_m"] / raw["margin_rev_prior_m"] * 100
    o, o0 = raw["op_m"] / raw["margin_rev_m"] * 100, raw["op_prior_m"] / raw["margin_rev_prior_m"] * 100
    ip = pct1(iv[1], iv[0])
    quote(p, comps[1])
    assert f"{abs(comps[0])} percent" in comps[1], quarter
    qs = []
    if capital:
        capital, qs = capital[0], [quote(p, s) for s in capital[1:]]
    bb = -first2(p, "Repurchases of common stock")[0]
    capital = f"${bb:,.0f} million of shares repurchased in {SPAN.get(q, 'all')} of fiscal {fy}" + (f", {capital}" if capital else "")
    tf = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0,
         "comps_pct": comps[0], "comps_note": f"comparable sales {comps[0]:+.1f}%" + (f" ({comps[2]})" if len(comps) > 2 else ""),
         "volumes": f"customer transactions {tf(tr[0])}M ({pct1(tr[1], tr[0]):+.1f}%), average ticket ${tk[0]:.2f} ({pct1(tk[1], tk[0]):+.1f}%)",
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), **d, "rows": LAST_ROW[k0:], "quotes": qs}
    if q == 4:
        full = {}
        for k, lab in (("rev", "Net sales"), ("gp", "Gross profit"), ("op", "Operating income"), ("ni", "Interest and other, net"), ("ebt", "Earnings before provision for income taxes"),
                       ("tax", "Provision for income taxes"), ("eps", "Diluted earnings per share"), ("sh", "Diluted weighted average common shares")):
            first2(p, lab)                        # quarter, year-ago, change, year, prior year, change
            x = [c for c in cells(LAST_ROW[-1])[1:] if NUM.match(c) or re.fullmatch(r"\([\d.,]+", c) or re.match(r"\(?[\d.,]+\)?%$", c)]
            assert len(x) == 6, (quarter, k, x)
            full[k] = (num(x[3]), num(x[4]))
        Y, yy = {k: v[0] for k, v in full.items()}, str(fy - 1)
        # the release restates no sales or EPS of the year before, and the 10-K repeats the year
        ref = (V16["revenue_usd_b"][yy], V16["eps_gaap"][yy]) if yy in V16["eps_gaap"] else (round(SUMM[fy - 1]["rev"][yy] / 1000, 3), SUMM[fy - 1]["eps"][yy])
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


CS = lambda q, y, v: f"Comparable sales for the {q} quarter of fiscal {y} were positive {v} percent"
CI = lambda q, y, v: f"Comparable sales for the {q} quarter of fiscal {y} increased {v} percent"
WEEK = "the 14th week added about $1.7 billion to net sales; comparable sales leave it out"
CAL = "part of the gap to net sales growth is the calendar shift after fiscal 2018's 53 weeks"
HDSN = "net sales include HD Supply, acquired on December 24, 2020; the transaction and ticket figures don't"
prt("HD73", "0000354950-18-000003", 4, 2017, "2018-01-28", (7.5, "Comparable store sales for the fourth quarter of fiscal 2017 were positive 7.5 percent"),
    note=("with about $0.17 of tax charge from the Tax Cuts and Jobs Act and a one-time bonus to hourly associates in it", "This charge, coupled with the one-time bonus payment to hourly associates that was also announced on January 25, 2018, "
    "negatively impacted fourth quarter and fiscal 2017 diluted earnings per share by approximately $0.17."), year_txt="as reported, about $0.17 of tax charge from the Tax Cuts and Jobs Act and one-time bonus included",
    capital=("about $4.0 billion planned for fiscal 2018", "Share repurchases of approximately $4.0 billion"), stores=("2,284", 6.8, "Total company comparable store sales for fiscal 2017 increased 6.8 percent"))
prt("HD74", "0000354950-18-000023", 1, 2018, "2018-04-29", (4.2, CS("first", 2018, 4.2)), asu="Three Months Ended April 30, 2017",
    quotes=["The impact of adoption was an increase of $33 million to net sales, a decrease of $98 million to cost of sales, and a corresponding increase of $131 million to operating expenses for the first quarter of fiscal 2018.",
            "There is no impact from the Company’s adoption on operating income, net earnings or earnings per share."])
prt("HD75", "0000354950-18-000047", 2, 2018, "2018-07-29", (8.0, CS("second", 2018, 8.0)), asu="Three Months Ended July 30, 2017", capital=("$6 billion planned for the year", "includes $6 billion of share repurchases for fiscal 2018"))
prt("HD76", "0000354950-18-000055", 3, 2018, "2018-10-28", (4.8, CS("third", 2018, 4.8)), asu="Three Months Ended October 29, 2017", capital=("about $8 billion planned for the year", "Fiscal 2018 share repurchases of approximately $8 billion"))
prt("HD77", "0000354950-19-000003", 4, 2018, "2019-02-03", (3.2, CS("fourth", 2018, 3.2), WEEK), asu="Three Months Ended January 28, 2018", margin_note="a $247 million impairment of Interline Brands trade names stays in the operating margin (no company figure without it)",
    note=("with about $0.21 from the 14th week and $0.16 of trade name impairment in it", "The 14th week added approximately $0.21 per diluted share for the quarter and year.", "were negatively impacted by a nonrecurring, pre-tax charge of approximately "
    "$247 million, or $184 million after tax equaling $0.16 per diluted share, due to an impairment loss related to certain trade names at Interline Brands."),
    year_txt="as reported (53 weeks), about $0.21 from the 53rd week and $0.16 of trade name impairment included", capital=("a new $15 billion authorization, about $5.0 billion of repurchases planned for fiscal 2019",
    "The board of directors also authorized a new $15 billion share repurchase program, replacing its previous authorization.", "Share repurchases of approximately $5.0 billion"),
    stores=("2,287", 5.2, "Total company comparable sales for fiscal 2018 increased 5.2 percent"),
    quotes=["The 14th week added approximately $1.7 billion in sales for the quarter and the year. The additional week is not included in comparable sales results for the quarter or the year."])
prt("HD78", "0000354950-19-000020", 1, 2019, "2019-05-05", (2.5, CS("first", 2019, 2.5), CAL), quotes=["the difference between the Company’s sales growth and comparable sales performance reflects a shift in the calendar base due to 53 weeks of sales in fiscal 2018."])
prt("HD79", "0000354950-19-000054", 2, 2019, "2019-08-04", (3.0, CS("second", 2019, 3.0), CAL), quotes=["the principal difference between the Company’s sales growth and comparable sales performance reflects a shift in the fiscal calendar base due to 53 weeks of sales in fiscal 2018."])
prt("HD80", "0000354950-19-000061", 3, 2019, "2019-11-03", (3.6, CS("third", 2019, 3.6)))
prt("HD81", "0000354950-20-000010", 4, 2019, "2020-02-02", (5.2, CI("fourth", 2019, 5.2), "the year-ago quarter had a 14th week, about $1.7 billion of net sales"),
    note=("against a year-ago quarter with about $0.21 from its 14th week", "The extra week of operations added approximately $0.21 per diluted share to the fourth quarter of fiscal 2018."), capital=("at least $5.0 billion planned for fiscal 2020", "Share repurchases of at least $5.0 billion"),
    stores=("2,291", 3.5, "Comparable sales for fiscal 2019 increased 3.5 percent"), quotes=["The extra week of operations added approximately $1.7 billion of sales to the fourth quarter of fiscal 2018."])
prt("HD82", "0000354950-20-000031", 1, 2020, "2020-05-03", (6.4, CS("first", 2020, 6.4)), margin_note="about $850 million of expanded pay and benefits for associates in the pandemic stay in the operating margin (no company figure without them)",
    note=("with $0.60 of that cost in it", "the Company incurred a total of approximately $850 million of pre-tax expense, or approximately $640 million after tax, equaling $0.60 per diluted share."))
prt("HD83", "0000354950-20-000059", 2, 2020, "2020-08-02", (23.4, CS("second", 2020, 23.4)), margin_note="about $480 million of additional benefits for associates stay in the operating margin (no company figure without them)",
    quotes=["In the second quarter, the Company invested approximately $480 million in additional benefits for associates, including weekly bonuses for hourly associates in stores and distribution centers."])
hp = path("0000354950-20-000091", "EX-99.1__*.rows.txt")
quote(hp, "for $56 per share, for a total enterprise value (including net cash) of approximately $8 billion")
quote(hp, "The transaction is expected to be funded through cash on hand and debt.")
prt("HD84", "0000354950-20-000094", 3, 2020, "2020-11-01", (24.1, CS("third", 2020, 24.1)), capital=("an agreement to buy HD Supply for about $8 billion, to be funded with cash and debt",), extra=[HDS],
    quotes=["This will result in approximately $1 billion of incremental compensation on an annualized basis."])
prt("HD85", "0000354950-21-000052", 4, 2020, "2021-01-31", (24.5, CI("fourth", 2020, 24.5), HDSN), note=("with $0.09 of costs of buying HD Supply in it", "non-recurring, pre-tax expenses related to the completion of the acquisition of HD Supply Holdings, Inc. on "
    "December 24, 2020, which totaled approximately $110 million, or $0.09 per diluted share."), year_txt="as reported, $0.09 of costs of buying HD Supply included", stores=("2,296", 19.7, "Comparable sales for fiscal 2020 increased 19.7 percent"))
prt("HD86", "0000354950-21-000121", 1, 2021, "2021-05-02", (31.0, CI("first", 2021, 31.0), HDSN))
prt("HD87", "0000354950-21-000181", 2, 2021, "2021-08-01", (4.5, CI("second", 2021, 4.5), HDSN))
prt("HD88", "0000354950-21-000216", 3, 2021, "2021-10-31", (6.1, CI("third", 2021, 6.1), HDSN))
assert [p["quarter"] for p in PR] == [f"Q{q} FY{y}" for y in range(17, 22) for q in (1, 2, 3, 4) if (17, 4) <= (y, q) <= (21, 3)]
for p in PR[-4:]:                                # the footnote of the four releases since the purchase
    assert re.search(r"Selected Sales Data does not include results for the legacy Interline Brands business.{0,70} or results for HD Supply Holdings, Inc\.", text(path(SOURCES[p["source"]]["url"].split("/")[-1][:-4], "EX-99.1__*.rows.txt"))[0]), p["quarter"]

# ── guides: one per release that gives one. The percent change and the dollars are both kept and must agree ──
GUIDES = []
REPORTED = {y: next(p for p in PR if p["quarter"] == f"Q4 FY{(y - 1) % 100:02d}")["fy_gaap"]["eps"] for y in (2018, 2019, 2020)}   # the prior year's reported EPS
ACC = {i: s["url"].split("/")[-1][:-4] for i, s in SOURCES.items()}
two = lambda x: list(x) if isinstance(x, tuple) else [x, x]
DOC = lambda sid: f"{next(x for x in PR if x['source'] == sid)['quarter']} release"


def guide(sid, fy, eps, epct, sales, quotes, eps_note, rev_note, **kw):
    """eps, epct, sales: a figure, or (low, high) as the release gives them"""
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    b, eps, epct, sales = REPORTED[fy], two(eps), two(epct), two(sales)
    assert all(abs(b * (1 + c / 100) - x) < 0.0251 for x, c in zip(eps, epct)), (sid, eps, epct)      # 'approximately 28.0 percent to $9.31' is 2.1 cents off
    q = " ".join(quote(p, s) for s in quotes)
    assert all(f"${x:.2f}" in q for x in eps) and all(re.search(rf"\b({re.escape(f'{x:.1f}')}|{re.escape(f'{x:g}')}) (percent|to) ?", q) for x in sales + epct), (sid, q)
    pcs = f"{epct[0]:+g}%" if epct[0] == epct[1] else f"{epct[0]:+g}% to {epct[1]:+g}%"
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": DOC(sid), "quotes": list(quotes), "eps_guide": eps, "eps_guide_pct": epct,
                   "eps_guide_base": b, "eps_guide_note": f"about {pcs} from fiscal {fy - 1}'s reported ${b:.2f}{eps_note}", "rev_guide": sales, "rev_guide_note": rev_note, **kw})


def margin(q4, level):
    """a guided level of the operating margin, stepped from the prior year's reported margin (the fiscal 2010 encoding)"""
    x = next(p for p in PR if p["quarter"] == q4)["fy_gaap"]
    return {"op_margin_guide_pct": [level, level], "fy_margin_guide_base": x["op_margin"], "fy_margin_guide_note": x["note"], "margin_note": f"'approximately {level:.1f} percent'"}


PLAN, REST, WK = ", after the planned share repurchases", ", with the planned share repurchases", ", the 53rd week included"
OM = "Operating margin of approximately {} percent"
guide("HD73", 2018, 9.31, 28.0, 6.5, ["Sales growth of approximately 6.5 percent including the 53rd week", "53rd week projected to add approximately $1.6 billion to total sales", OM.format("14.5"),
      "53-week diluted earnings-per-share growth, after anticipated share repurchases, of approximately 28.0 percent to $9.31", "53rd week expected to contribute approximately $0.19 of diluted earnings per share"],
      f"{PLAN}, about $0.19 from the 53rd week included", "the 53rd week, about $1.6 billion, included", **margin("Q4 FY17", 14.5))
guide("HD74", 2018, 9.31, 28.0, 6.7, ["Including the adoption of ASU No. 2014-09 discussed below, the Company expects its fiscal 2018 sales to grow by approximately 6.7 percent", "expects diluted earnings-per-share growth of approximately 28.0 percent from fiscal 2017 to $9.31."],
      WK, "the new revenue standard and the 53rd week included")
guide("HD75", 2018, 9.42, 29.2, 7.0, ["now expects sales will be up approximately 7.0 percent including the 53rd week", "now expects diluted earnings-per-share growth of approximately 29.2 percent from fiscal 2017 to $9.42."], REST + WK, "the 53rd week included")
guide("HD76", 2018, 9.75, 33.8, 7.2, ["The Company will have 53 weeks of operating results in fiscal 2018 and now expects:", "Sales growth of approximately 7.2 percent", OM.format("14.5"), "Diluted earnings-per-share growth of approximately 33.8 percent from fiscal 2017 to $9.75."],
      REST + WK, "the 53rd week included", **margin("Q4 FY17", 14.5))
guide("HD77", 2019, 10.03, 3.1, 3.3, ["guidance for fiscal 2019, a 52-week year compared to fiscal 2018, a 53-week year", "Sales growth of approximately 3.3 percent", OM.format("14.4"), "Diluted earnings-per-share growth of approximately 3.1 percent to $10.03"],
      ", 52 weeks against 53", "52 weeks against 53", **margin("Q4 FY18", 14.4))
EPS19 = "expects diluted earnings-per-share growth of approximately 3.1 percent from fiscal 2018 to $10.03."
for sid, s, word in (("HD78", 3.3, "reaffirmed, 52 weeks against 53"), ("HD79", 2.3, "52 weeks against 53"), ("HD80", 1.8, "52 weeks against 53")):
    guide(sid, 2019, 10.03, 3.1, s, [f"The Company expects its fiscal 2019 sales to grow by approximately {s} percent", EPS19], ", reaffirmed, 52 weeks against 53", word)
guide("HD81", 2020, 10.45, 2.0, (3.5, 4.0), ["Total sales growth of approximately 3.5 percent to 4.0 percent", OM.format("14.0"), "Diluted earnings-per-share growth of approximately 2.0 percent to $10.45"], "", "'approximately 3.5 percent to 4.0 percent'",
      **margin("Q4 FY19", 14.0))
p20, p21 = (path(ACC[i], "EX-99.1__*.rows.txt") for i in ("HD82", "HD85"))
GUIDES.append({"fy": 2020, "published": SOURCES["HD82"]["published"], "source": "HD82", "doc": DOC("HD82"), "withdrawn": ["eps_guide", "rev_guide", "op_margin_guide_pct", "op_margin_guide_bp"],
               "withdrawn_quote": quote(p20, "the Company is suspending its previously communicated fiscal 2020 guidance")})
IF = "if the demand environment during the back half of fiscal 2020 were to persist through fiscal 2021, it would imply flat to slightly positive comparable sales growth and operating margin of at least 14 percent"
quote(p21, IF)
GUIDES.append({"fy": 2021, "published": SOURCES["HD85"]["published"], "source": "HD85", "doc": DOC("HD85"), "quotes": [IF], "fy_words": f"'{quote(p21, 'the Company is not providing guidance for fiscal 2021')}'",
               "rev_words": "'flat to slightly positive comparable sales growth' on the same condition", "margin_words": "'at least 14 percent' if the demand of the back half of fiscal 2020 were to persist"})
for p in PR[-7:]:                                # no release after the suspension gives a figure for the year
    t = text(path(ACC[p["source"]], "EX-99.1__*.rows.txt"))[0]
    assert not re.search(r"(sales|earnings-per-share) growth (after [a-z ]+ )?of approximately|now expects|reaffirm", t), p["quarter"]

# ── dividends: each from the release that announces it (the 10-Qs' tables confirm the rate) ──
DIV = []
for sid, rate, s in (("HD73", 1.03, "its board of directors declared a 15.7 percent increase in its quarterly dividend to $1.03 per share."), ("HD77", 1.36, "its board of directors declared a 32.0 percent increase in its quarterly dividend to $1.36 per share."),
                     ("HD81", 1.50, "its board of directors approved a 10 percent increase in its quarterly dividend to $1.50 per share"), ("HD85", 1.65, "its board of directors approved an increase in its quarterly dividend by 10.0 percent to $1.65 per share")):
    pr = next(x for x in PR if x["source"] == sid)
    DIV.append({"published": pr["published"], "source": sid, "quarterly": rate, "note": f"{rate_txt(rate * 4)} a year: {rate_txt(rate)} declared for the quarter ({pr['quarter']} release)",
                "quote": quote(path(ACC[sid], "EX-99.1__*.rows.txt"), s)})
for acc, r in (("18-000034", 1.03), ("18-000051", 1.03), ("18-000065", 1.03), ("19-000024", 1.36), ("19-000057", 1.36), ("19-000066", 1.36), ("20-000041", 1.50), ("20-000068", 1.50), ("20-000103", 1.50), ("21-000147", 1.65),
               ("21-000189", 1.65), ("21-000234", 1.65)):
    p = path("0000354950-" + acc, "10-Q__*.rows.txt")
    x = next(r1(z) for z in text(p)[2] if cells(z)[0] in ("Dividends declared per share", "Cash dividends per share") and "|" in z)
    assert num(cells(x)[1]) == r, (acc, x)

# ── Yahoo's closes against the last 10-K with a table of quarterly high and low prices (FY2017) ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
QE = ["2016-01-31", "2016-05-01", "2016-07-31", "2016-10-30", "2017-01-29", "2017-04-30", "2017-07-30", "2017-10-29", "2018-01-28"]
CHK = {}
for j, yy in enumerate((2017, 2016)):
    w = []
    for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo, _ = row(K[2017][1], f"{qn} quarter ended .*", 3, nth=j)
        a, b = QE[(yy - 2016) * 4 + k], QE[(yy - 2016) * 4 + k + 1]
        c = [CL[d] for d in CL if a < d <= b]
        w += [round(max(c) - hi, 3), round(min(c) - lo, 3)]
    CHK[f"FY2017 10-K, FY{yy}"] = max(w, key=abs) + 0.0
print("largest gap between Yahoo's quarterly highs and lows of the close and the 10-K's, $:", CHK)
assert max(map(abs, CHK.values())) < 0.011
assert not any(re.match(r"(First|Fourth) quarter ended .*\|", r1(x)) for y in (2018, 2019, 2020) for x in text(K[y][1])[2])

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
json.dump(CHECK, open(os.path.join(SP, "checklist_hd_2018.json"), "w"), ensure_ascii=False, indent=1)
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
