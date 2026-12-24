#!/usr/bin/env python3
"""Extend retro/facts/ORLY.json (O'Reilly Automotive, Inc., Nasdaq: ORLY, CIK 898173) with 2014-2017 from the company's own filings.

The committed 2008-2013 sheet is the base: every fact published by 2013-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_orly_2010.py writes, so no earlier fact can change. The new facts are only appended, with gen_orly.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_orly_2014.json. No filing accepted after 2017-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 898173 <dir>
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-Q 10-Q/A 10-K

    python3 -I retro/generators/orly/gen_orly_2014.py --filings <dir> [--out retro/facts/ORLY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_orly_2014.json
"""
import copy
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "f9ef97707650924d60605493e4f55eca56adf6c31dc48e2586eafd974d5beee2"
START, END = "2014-01-01", "2017-12-31"
with open(os.path.join(HERE, "gen_orly.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_orly.py"), "__name__": "gen_orly", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, fl, MON, PX, TDAYS, chart, retro_tool, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "fl", "MON", "PX", "TDAYS", "chart", "retro_tool", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2014-2017 (gen_orly_2014.py) only appends: a vintage's 'theme_reads' holds the reading of each theme of retro/taxonomy_eras.json that goes live in the range, on that 10-K's words.")
NEWKEYS = ("price_check_2014_2017_usd",)
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "ORLY.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2013-12-31"""
    o = {}
    for k, x in f.items():
        if k in NEWKEYS:
            continue
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
IS = r"STATEMENTS O(F INCOME)?"                  # the release's statement of income
REL = {}

# ── the ten-year tables of the FY2013 to FY2016 10-Ks ("Selected Financial Data") ────────────────────────────────────────────────
K, TAB = {}, {}
for y, sid, acc in ((2013, "OR64", "0000898173-14-000064"), (2014, "OR65", "0000898173-15-000076"), (2015, "OR66", "0000898173-16-000276"), (2016, "OR67", "0000898173-17-000091")):
    src(sid, acc, f"FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y}); the 'why'")
    p = path(acc, "10-K__*.rows.txt")
    K[y] = (sid, p)
    ys = [str(y - k) for k in range(10)]
    quote(p, " | ".join(["Years ended December 31,"] + ys))
    ten = lambda lab, nth=0: dict(zip(ys, row(p, lab, 10, after=r"^INCOME STATEMENT DATA", nth=nth)))
    TAB[y] = {"sales": ten(r"Sales \(\$\)"), "gross": ten("Gross profit"), "opinc": ten("Operating income"),
              "eps": ten(r"Income before cumulative effect of accounting change \(\$\)", 1) if y == 2013 else ten(r"Earnings per share – assuming dilution \(\$\)"),
              "shares": ten("Weighted-average common shares outstanding – assuming dilution"),
              "comps": ten(r"Percentage increase in (same|comparable) store sales [()a-e]+(\(f\))?"), "stores": ten(r"Number of stores at year end \([a-c]\)")}
V0 = F["history_vintages"][-1]
for k, f8 in (("sales", lambda t: round(t / 1e6, 6)), ("shares", lambda t: round(t / 1000, 3)), ("eps", lambda t: t)):       # no year is restated from one 10-K to the next
    old = V0[{"sales": "revenue_usd_b", "shares": "diluted_shares_m", "eps": "eps_gaap"}[k]]
    assert all(f8(TAB[2013][k][z]) == old[z] for z in old if z in TAB[2013][k]), k
RESTATED = []
for y in (2014, 2015, 2016):
    for k in TAB[y]:
        d = [(y, z, TAB[y - 1][k][z], TAB[y][k][z]) for z in TAB[y][k] if z in TAB[y - 1][k] and TAB[y][k][z] != TAB[y - 1][k][z]]
        assert k == "comps" or not d, (y, k, d)
        RESTATED += d
# the FY2015 10-K redefines comparable store sales and restates four earlier years; no vintage uses an earlier year's figure
assert RESTATED == [(2015, "2013", 4.3, 4.6), (2015, "2012", 3.8, 3.5), (2015, "2009", 4.6, 4.8), (2015, "2008", 1.5, 1.3)], RESTATED
for y, (sid, p) in K.items():                     # no 10-K publishes an adjusted EPS for its own year
    assert not re.search(r"adjusted (diluted )?earnings per|adjusted operating income \|", text(p)[0], re.I) or y == 2013, y
ONE = {2013: (6.03, "2013 as reported ($6.03, no item left out)"),
       2014: (7.34, "2014 as reported ($7.34, no item left out)"),
       2015: (9.17, "2015 as reported ($9.17; a third-quarter tax benefit of about $0.11 stays in, as no filing gives the year without it)"),
       2016: (10.73, "2016 as reported ($10.73, no item left out)")}
OLDER = {2004: "2004 at the company's $1.09 without one-off items (reported $1.05)", 2005: "2005 at the company's $1.41 without one-off items (reported $1.45)",
         2008: "2008 at the company's $1.64 without the charges of the CSK acquisition (reported $1.48)"}
for z in (2009, 2010, 2011, 2012):               # the words of the 2010-2013 sheet
    OLDER[z] = next(x for x in V0["normalization"].split("; ") if x.startswith(str(z)))

# ── the themes that go live in the range, read on each 10-K ──
SITE = "place orders for either home delivery or in-store pickup"
RIVALS = "mass merchandisers and online retailers that carry automotive replacement parts, maintenance items and accessories"


def reads(y):
    p, t = K[y][1], text(K[y][1])[0]
    k10 = f"FY{y} 10-K"
    risk = t[t.index("Item 1A. Risk Factors", t.index("Item 1A. Risk Factors") + 30 if t.count("Item 1A. Risk Factors") > 1 else 0):]
    risk = risk[:risk.index("Unresolved Staff Comments")]
    assert len(risk) > 15000, (y, len(risk))
    assert not re.search(r"\bonline|e-?commerce|\binternet\b|\bAmazon\b", risk, re.I), y         # no risk factor names an online rival
    assert not re.search(r"\bAmazon\b|\bstreaming\b|\bcloud\b|\bcyclical\b|electric vehicle|\brefining\b", t, re.I), y
    quote(p, "Continually Enhance the Growth and Functionality of Our E-Commerce Website:")
    quote(p, SITE)
    if y == 2016:
        quote(p, RIVALS)
        e = (f"the {k10} lists 'mass merchandisers and online retailers' last among its competitors, but no risk factor names online competition, and its own web shop takes orders "
             "'for either home delivery or in-store pickup'")
    else:
        assert "online retailers" not in t, y
        e = (f"the {k10} names no online rival, neither in its list of competitors nor in a risk factor, and speaks of e-commerce as its own web shop, which takes orders "
             "'for either home delivery or in-store pickup'")
    return {"ECOMMERCE": e, "STREAMING": "scoped to television", "ENERGY_TRANSITION": "scoped to oil, gas and coal reserves and refining"}


def vint(y, whyq, capital, cap_quotes, mix):
    sid, p = K[y]
    t, b, b0, k10 = TAB[y], str(y), str(y - 1), f"FY{y} 10-K"
    ys = [str(k) for k in range(y - 9, y + 1)]
    prev = F["history_vintages"][-1]
    pre, tax = row(p, "Income before income taxes", 3, big=True), row(p, "Provision for income taxes", 3, big=True)
    assert 0 < t["opinc"][b] - pre[0] < 70000
    cf, cx = row(p, "Net cash provided by operating activities", 3, big=True)[0], -row(p, "Purchases of property and equipment", 3, big=True)[0]
    ca = row(p, "Cash and cash equivalents", 2, big=True)[0]
    eps, s = ONE[y][0], t["sales"][b]
    norm = {z: prev["eps_normalized"].get(z) for z in ys[:-1]}
    es = {z: prev["eps_sources"][z] if norm[z] != t["eps"][z] else sid for z in ys[:-1]}
    norm[b], es[b] = eps, sid
    assert all(norm[z] == t["eps"][z] for z in ys if z not in ("2004", "2005", "2008", "2009", "2010", "2011")), y
    whytxt = "; ".join(f"'{quote(p, x)}'" for x in whyq)
    quote(p, f"In {y}, we derived approximately {mix[0]}% of our sales from our DIY customers and approximately {mix[1]}% of our sales from our professional service provider customers.")
    notes = {**OLDER, **{z: ONE[z][1] for z in ONE}}
    head = "diluted EPS before the cumulative effect of an accounting change (2004), from the 10-K's ten-year table" if y == 2013 else "diluted EPS from the 10-K's ten-year table"
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted({v for v in es.values() if v != sid}), "company": NAME, "exchange": "Nasdaq", "fy_label": fl(y),
        "why": f"O'Reilly: {whytxt} (the {k10}'s own words): an auto parts chain that sells to vehicle owners and to repair shops; no disruption theme is live for it", "theme_reads": reads(y),
        "eps_gaap": {k: t["eps"][k] for k in ys}, "eps_normalized": norm, "eps_sources": es, "revenue_usd_b": {k: round(t["sales"][k] / 1e6, 6) for k in ys},
        "diluted_shares_m": {k: round(t["shares"][k] / 1000, 3) for k in ys},
        "normalization": "; ".join([head] + [notes[z] for z in sorted(notes) if str(z) in ys]) + "; no year is excluded", "pe_window_start": None,
        "prev_fy_op_margin": round(t["opinc"][b] / s * 100, 2), "prev_fy_op_margin_note": f"{fl(y)} operating income ${t['opinc'][b] / 1000:,.1f}M / sales ${s / 1000:,.1f}M ({k10})",
        "prev_fy_gross_margin": round(t["gross"][b] / s * 100, 2), "prev_fy_sales_growth": pct1(t["sales"][b0], s), "prev_fy_comps": t["comps"][b],
        "prev_fy_stores": f"{int(t['stores'][b]):,} stores", "tax_rate": round(tax[0] / pre[0], 4),
        "tax_note": f"{fl(y)} effective rate: provision ${tax[0] / 1000:,.1f}M / income before income taxes ${pre[0] / 1000:,.1f}M ({k10})",
        "other_expense_b": round((t["opinc"][b] - pre[0]) / 1e6, 5),
        "other_expense_note": f"{fl(y)} operating income less income before income taxes, as reported: interest and other items, net ({k10})",
        "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl(y), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M",
        "cash_b": round(ca / 1e6, 4), "cash_return_text": capital, "capital_quotes": [quote(p, z) for z in cap_quotes],
        "business_line": "specialty retailer of automotive aftermarket parts, tools, supplies, equipment and accessories",
        "groups": [["Do-it-yourself customers", round(s * mix[0] / 1e8, 3), f"approximately {mix[0]}% of the year's sales"],
                   ["Professional service providers", round(s * mix[1] / 1e8, 3), f"approximately {mix[1]}% of the year's sales"]],
        "groups_basis": f"{fl(y)} sales by type of customer ({k10})"})


HC = "Both the DIY and professional service provider portions of our business are highly competitive, particularly in the more densely populated areas that we serve."
HC5 = HC.replace("the DIY", 'the do-it-yourself ("DIY")')
HC6 = HC.replace("the DIY", "the do-it-yourself (“DIY”)")
ND = ("Although demand for many of our products is primarily non-discretionary in nature and tend to be purchased by consumers out of necessity, rather than on an impulse basis, our sales are "
      "impacted by constraints on the economic health of our customers.")
BUY = ("The Company repurchased a total of {n} million shares of its common stock under its publicly announced share repurchase program during the year ended December 31, {y}, at an average price per "
       "share of ${px}")
for y, hc, n, px, nodiv in ((2013, HC, "8.5", "109.38", "no cash dividends have been declared since that time, and we do not anticipate paying any cash dividends in the foreseeable future"),
                            *((y, hc, n, px, "no cash dividends have been declared since that time, and the Company does not anticipate paying any cash dividends in the foreseeable future")
                              for y, hc, n, px in ((2014, HC, "5.7", "150.86"), (2015, HC5, "4.9", "231.81"), (2016, HC6, "5.7", "264.21")))):
    vint(y, [hc, ND], f"no dividend; {n} million shares repurchased in {y} at an average of ${px}", [BUY.format(n=n, y=y, px=px), nodiv], (58, 42))

# ── the quarterly prints: the earnings releases (8-K item 2.02), each figure against the year-ago quarter as the same release shows it ──
NEXT = {1: "Q2 FY{f} print (late July)", 2: "Q3 FY{f} print (late October)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (late April)"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def prt(sid, acc, q, fy, comps, prior, buy, left, day_, raised=None, eps_note=None, om_note=None, comps_note=None, fy_comps=None, stores=None, quotes=()):
    """buy: (million shares, average price, million dollars); left: million dollars; raised: a further authorization in the release itself (words, quoted total)"""
    quarter = f"Q{q} FY{fy % 100:02d}"
    p = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"{quarter} results (8-K item 2.02)", f"{quarter}: sales, gross profit, operating income, comparable store sales, inventory, diluted EPS"
        + (", the full year" if q == 4 else "") + ", the guide for sales, margins and earnings")
    REL[sid] = p
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    n = 4 if q > 1 else 2
    inc = lambda x: row(p, x + r"( \(1\))?", n, after=IS)
    sa, cg, gp, oi = inc("Sales"), inc("Cost of goods sold, including warehouse and distribution expenses"), inc("Gross profit"), inc("Operating income")
    e = row(p, "Earnings per share", n, after=r"^Earnings per share\s?-\s?assuming dilution")
    sh = inc("Weighted-average common shares outstanding – assuming dilution")
    iv, ca = row(p, "Inventory", after=r"^Current assets"), row(p, "Cash and cash equivalents", after=r"^Current assets")
    ln = text(p)[1]
    hd = next(i for i, x in enumerate(ln) if x.startswith("Current assets"))
    dates = re.findall(r"((?:March|June|September|December) \d\d), ?(\d{4})", " ".join(x for x in ln[max(0, hd - 8):hd] if "|" in x))
    assert dates[:2] == [(QEND[q], str(fy)), (QEND[q], str(fy - 1))], (quarter, dates)      # the balance sheet's columns: this quarter's end, a year earlier
    for z in range(n):
        assert abs(sa[z] - cg[z] - gp[z]) < 1.5, (quarter, "gross profit")
    cur = any(x.startswith("Current portion of long-term debt |") for x in ln)
    debt = (row(p, "Current portion of long-term debt")[0] if cur else 0) + row(p, r"Long-term debt(, less current portion)?( \(1\))?")[0]
    on = ", versus" if fy < 2016 else ", on top of"
    cq = (f"Comparable store sales increased {comps}% for the {ORD[q]} quarter ended {QEND[q]}, {fy}{', versus' if (fy, q) == (2016, 1) else on} {prior}% for the "
          + (f"first quarter ended March 31, {fy - 1}." if (fy, q) == (2014, 1) else "same period one year ago."))
    sep = "" if q == 4 else ","
    bq = (f"During the {ORD[q]} quarter ended {QEND[q]}, {fy}, the Company repurchased {buy[0]} million shares of its common stock{sep} at an average price per share of ${buy[1]}, for a total "
          f"investment of ${buy[2]} million")
    ys_ = [quote(p, cq), quote(p, bq), quote(p, f"the Company had approximately ${left} million remaining under its current share repurchase authorization")]
    capital = f"no dividend; {buy[0]} million shares repurchased in the quarter for ${buy[2]} million (${buy[1]} on average), ${left} million left under the authorizations on {day_}"
    if raised:
        capital += f", after a further ${raised[0]} million"
        ys_.append(quote(p, f"by an additional ${raised[0]} million, raising the aggregate authorization under the program to ${raised[1]} billion"))
    ys_ += [quote(p, x) for x in quotes]
    raw = {"sales_k": sa[0], "sales_prior_k": sa[1], "gross_k": gp[0], "gross_prior_k": gp[1], "opinc_k": oi[0], "opinc_prior_k": oi[1], "inv_k": iv[0], "inv_prior_k": iv[1], "diluted_shares_k": sh[0]}
    gr, ip = pct1(sa[1], sa[0]), pct1(iv[1], iv[0])
    m, m0, o, o0 = gp[0] / sa[0] * 100, gp[1] / sa[1] * 100, oi[0] / sa[0] * 100, oi[1] / sa[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}", "raw": raw, "sales_b": round(sa[0] / 1e6, 3), "sales_pct": gr, "gross_margin": round(m, 2),
         "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip,
         "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3), "cash_b": round(ca[0] / 1e6, 4),
         "debt_b": round(debt / 1e6, 4), "cash_return_text": capital, "next_print": NEXT[q].format(f=f"{fy % 100:02d}", g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": ys_}
    for k, v in (("eps_note", eps_note), ("op_margin_note", om_note), ("comps_note", comps_note)):
        if v:
            d[k] = v
    if q == 4:
        pre, tax = inc("Income before income taxes"), inc("Provision for income taxes")
        cf, cx = row(p, "Net cash provided by operating activities")[0], -row(p, "Purchases of property and equipment")[0]
        y, (eps, note), b, t = fl(fy), ONE[fy], str(fy), TAB[fy]
        assert e[2] == eps
        quote(p, f"Comparable store sales increased {fy_comps:.1f}% for the year ended December 31, {fy}")
        quote(p, f"the Company operated {stores} stores in")
        d["fy_actual"] = {"fy": fy, "fy_label": y, "eps_normalized": eps, "eps_gaap": e[2], "revenue_usd_b": round(sa[2] / 1e6, 6), "diluted_shares_m": round(sh[2] / 1000, 3),
                          "normalization_note": f"{note}, from the {quarter} release", "op_margin": round(oi[2] / sa[2] * 100, 2),
                          "op_margin_note": f"{y} operating income ${oi[2] / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release)",
                          "gross_margin": round(gp[2] / sa[2] * 100, 2), "sales_growth": pct1(sa[3], sa[2]), "comps_pct": fy_comps, "stores": f"{stores} stores", "tax_rate": round(tax[2] / pre[2], 4),
                          "tax_note": f"{y} effective rate: provision ${tax[2] / 1000:,.1f}M / income before income taxes ${pre[2] / 1000:,.1f}M", "other_expense_b": round((oi[2] - pre[2]) / 1e6, 5),
                          "fcf_b": round((cf - cx) / 1e6, 3), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M"}
        assert (t["sales"][b], t["gross"][b], t["opinc"][b], t["eps"][b], t["shares"][b], t["comps"][b], f"{int(t['stores'][b]):,}") == (sa[2], gp[2], oi[2], e[2], sh[2], fy_comps, stores), quarter
    F["prints"].append(d)


Z = "0000898173-"
prt("OR68", Z + "14-000038", 4, 2013, 5.4, 4.2, ("2.0", "124.11", 246), 645, "February 5, 2014", raised=(500, "4.0"), comps_note="without the acquired VIP stores", fy_comps=4.3, stores="4,166",
    quotes=["sales from the acquired VIP stores"])
prt("OR69", Z + "14-000081", 1, 2014, 6.3, 0.6, ("0.1", "148.18", 22), 590, "April 23, 2014")
prt("OR70", Z + "14-000122", 2, 2014, 5.1, 6.5, ("1.9", "148.21", 278), 257, "July 23, 2014")
prt("OR71", Z + "14-000148", 3, 2014, 6.2, 4.6, ("2.5", "152.42", 387), 303, "October 22, 2014")
prt("OR72", Z + "15-000042", 4, 2014, 6.3, 5.4, ("1.2", "152.05", 179), 770, "February 4, 2015", raised=(500, "5.0"), fy_comps=6.0, stores="4,366")
prt("OR73", Z + "15-000103", 1, 2015, 7.2, 6.3, ("0.6", "207.50", 135), 570, "April 22, 2015")
prt("OR74", Z + "15-000153", 2, 2015, 7.2, 5.1, ("2.0", "221.50", 440), 649, "July 29, 2015")
prt("OR75", Z + "15-000185", 3, 2015, 7.9, 6.2, ("1.1", "238.97", 274), 400, "October 28, 2015", eps_note="includes about $0.11 from the resolution of certain historical tax positions",
    quotes=["Our third quarter earnings per share results included a benefit of approximately $0.11 as the result of the resolution of certain historical tax positions"])
prt("OR76", Z + "16-000251", 4, 2015, 7.7, 6.3, ("1.1", "256.93", 287), 750, "February 10, 2016", raised=(750, "6.25"), fy_comps=7.5, stores="4,571")
LEAP = "as well as the sales from Leap Day in the three months ended March 31, 2016"
prt("OR77", Z + "16-000296", 1, 2016, 6.1, 7.2, ("1.2", "254.02", 313), 509, "April 27, 2016", comps_note="without the leap day, which total sales include", quotes=[LEAP])
prt("OR78", Z + "16-000355", 2, 2016, 4.3, 7.2, ("2.1", "262.17", 544), 782, "July 27, 2016")
prt("OR79", Z + "16-000381", 3, 2016, 4.2, 7.9, ("0.4", "281.04", 103), 613, "October 26, 2016", eps_note="compares with $2.64 a year earlier, which included a tax benefit of about $0.11",
    quotes=["our third quarter 2015 diluted earnings per share results of $2.64 included a larger than typical tax benefit of approximately $0.11 from the resolution of certain historical tax positions"])
prt("OR80", Z + "17-000048", 4, 2016, 4.8, 7.7, ("2.0", "269.45", 546), 634, "February 7, 2017", fy_comps=4.8, stores="4,829")
NEW = "includes ${x} from the new accounting for the tax benefits of share-based pay"
prt("OR81", Z + "17-000107", 1, 2017, 0.8, 6.1, ("1.8", "268.09", 490), 322, "April 26, 2017", eps_note=NEW.format(x="0.23"), comps_note="without the leap day of 2016, which last year's total sales include",
    quotes=[LEAP, "the Company’s first quarter diluted earnings per common share of $2.83 includes a $0.23 benefit from the adoption of this new accounting standard"])
prt("OR82", Z + "17-000148", 2, 2017, 1.7, 4.3, ("3.5", "245.26", 852), 545, "July 26, 2017", eps_note=NEW.format(x="0.09") + " and $0.06 from a release of legal accruals",
    om_note="includes a $9 million release of legal accruals, about 40 basis points",
    quotes=["diluted earnings per common share of $3.10 includes a $0.09 benefit from the adoption of the new accounting standard and a $0.06 benefit from the reduction in legal accruals",
            "included the benefit of a $9 million reduction in its legal accruals following the expiration of the statute of limitations related to a legacy claim, which increased second quarter operating margin by 40 basis points"])
prt("OR83", Z + "17-000170", 3, 2017, 1.8, 4.2, ("2.7", "200.70", 551), 941, "October 25, 2017", eps_note=NEW.format(x="0.02"),
    quotes=["diluted earnings per common share of $3.22 for the third quarter ended September 30, 2017, includes a $0.02 benefit from the adoption of the new accounting standard"])

# ── guides: total revenue in dollars, gross margin, operating margin and EPS for the year; comparable-store ranges and next-quarter figures are shown and drive nothing ──


def guide(sid, fy, doc, quotes, p=None, **kw):
    F["guides"].append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p or REL[sid], s) for s in quotes], **kw})


def table(sid, fy, doc, nq, more=""):
    """the guidance table of a release: the year's column of each row (its last range); the quarter's for EPS and comparable store sales"""
    p = REL[sid]
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    i0 = next(i for i, x in enumerate(lines) if re.match(r"The table below outlines the Company['’]s guidance for selected .* financial data", x))
    blk = lines[i0:i0 + 12]
    assert any(re.search(rf"December 31, {fy}$", x) for x in blk[:4]), (sid, blk[:4])
    RNG = re.compile(r"\$?([\d.]+)(?:%| billion| million)? to \$?([\d.]+)(?:%| billion| million)?")

    def rng(lab, k=-1, n=1):
        x = next(x for x in blk if re.match(lab + r"( \(1\))? \|", x))
        CHECK.setdefault(p, []).append(x)
        c = [m for m in (RNG.fullmatch(z.strip()) for z in x.split("|")[1:]) if m]
        assert len(c) == n, (sid, x)
        return [float(c[k][1]), float(c[k][2])]
    assert not any("djusted" in x for x in blk[:10]), sid            # one EPS range, as reported
    assert any(x.startswith("Total revenue | $") and x.endswith("billion") for x in blk)
    eq, cq, cy = rng("Diluted earnings per share", 0, 2), rng("Comparable store sales", 0, 2), rng("Comparable store sales", 1, 2)
    pc = lambda r: f"{r[0]:+g}% to {r[1]:+g}%" if r[0] else f"0% to {r[1]:+g}%"
    guide(sid, fy, doc, [], eps_guide=rng("Diluted earnings per share", 1, 2),
          eps_guide_note=f"{nq} ${eq[0]:.2f}-{eq[1]:.2f}; comparable store sales {pc(cq)} for the quarter and {pc(cy)} for the year{more}",
          rev_guide_usd_b=rng("Total revenue"), op_margin_guide_pct=rng("Operating income as a percentage of sales"), gross_margin_guide_pct=rng("Gross profit as a percentage of sales"))


for sid, fy, rq, nq in (("OR68", 2014, "Q4 FY13", "Q1"), ("OR69", 2014, "Q1 FY14", "Q2"), ("OR70", 2014, "Q2 FY14", "Q3"), ("OR71", 2014, "Q3 FY14", "Q4"),
                        ("OR72", 2015, "Q4 FY14", "Q1"), ("OR73", 2015, "Q1 FY15", "Q2"), ("OR74", 2015, "Q2 FY15", "Q3"), ("OR75", 2015, "Q3 FY15", "Q4"),
                        ("OR76", 2016, "Q4 FY15", "Q1"), ("OR77", 2016, "Q1 FY16", "Q2"), ("OR78", 2016, "Q2 FY16", "Q3"), ("OR79", 2016, "Q3 FY16", "Q4"),
                        ("OR80", 2017, "Q4 FY16", "Q1"), ("OR81", 2017, "Q1 FY17", "Q2"), ("OR82", 2017, "Q2 FY17", "Q3"), ("OR83", 2017, "Q3 FY17", "Q4")):
    table(sid, fy, f"{rq} release", nq, "; without the agreed purchase of Bond Auto Parts" if sid == "OR79" else "")
quote(REL["OR79"], "and excludes potential impact from the definitive agreement to purchase Bond Auto Parts")
src("OR84", Z + "17-000142", "second-quarter 2017 comparable store sales (8-K items 2.02 and 7.01)", "second-quarter 2017 comparable store sales, below the guided range")
WIN = "due to what we believe were continued headwinds from a second consecutive mild winter and overall weak consumer demand"
OPP = "The comparable store sales shortfall will also have a consequent impact on our operating profitability"
guide("OR84", 2017, "comparable store sales release of July 5, 2017",
      ["today announced its 2017 second quarter comparable store sales results of 1.7%, which fell short of previously issued second quarter comparable store sales guidance of 3% to 5%", WIN, OPP],
      p=path(Z + "17-000142", "EX-99*.rows.txt"),
      fy_words=f"second-quarter comparable store sales +1.7%, against a guide of 3% to 5%, '{WIN}'; '{OPP}', no new figure for the year")
F["guides"].sort(key=lambda x: x["published"])

# ── the purchase of the Bond stores: text only, from the filings that state it ──
for sid, txt, qs in (("OR79", "an agreement, announced on October 26, 2016, to buy the assets of Bond Auto Parts, 48 stores in Vermont, New Hampshire, Massachusetts and New York",
                      ["we have entered into a definitive agreement to purchase substantially all of the assets of Bond Auto Parts, a privately held automotive parts supplier, which operates 48 stores in Vermont, New Hampshire, "
                       "Massachusetts and New York."]),
                     ("OR80", "the 48 stores of Bond Auto Parts, whose purchase was agreed in October 2016: the Q4 FY16 release counts 48 acquired stores", ["Stores acquired | 48 | — | 48 | —"])):
    F["deal"].append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(REL[sid], s) for s in qs]})

# ── the share repurchase authorizations between the reports ──
for sid, acc, d, more, tot in (("OR85", "14-000130", "August 13, 2014", "500 million", "4.5"), ("OR86", "15-000141", "May 29, 2015", "500 million", "5.5"), ("OR87", "16-000339", "May 27, 2016", "750 million", "7.0"),
                               ("OR88", "16-000389", "November 16, 2016", "750 million", "7.75"), ("OR89", "17-000115", "May 10, 2017", "1 billion", "8.75"), ("OR90", "17-000160", "September 1, 2017", "1 billion", "9.75")):
    src(sid, Z + acc, f"additional ${more} share repurchase authorization, {d} (8-K)", "the share repurchase program")
    F["capital"].append({"published": SOURCES[sid]["published"], "source": sid, "text": f"no dividend; share repurchase authorizations raised by ${more} to ${tot} billion on {d}",
                         "quotes": [quote(path(Z + acc, "EX-99*.rows.txt"), f"by an additional ${more}, raising the aggregate authorization under the program to ${tot} billion")]})

# ── the last filings of 2017 put no figure on the tax law of December 2017: none of the range's filings names it ──
import glob  # noqa: E402
for f in glob.glob(os.path.join(SP, "*", Z + "17-*", "*.rows.txt")):
    assert not re.search(r"Tax Cuts and Jobs|tax reform", text(f)[0], re.I), f

# ── Yahoo's prices, its one factor after the range undone, against the 10-Ks' quarterly high and low closing prices and, for 2017, the 10-Qs' average repurchase prices ──
FX = retro_tool.split_factor(chart, END)
assert abs(FX - retro_tool.split_factor(chart, "2009-12-31")) < 1e-9
CHK, W = {}, []
for y in (2014, 2016):
    p = K[y][1]
    ln = text(p)[1]
    hd = max(i for i, x in enumerate(ln) if re.sub(r"[\s|]+", " ", x).strip() == "High Low High Low")
    for k, name in enumerate(("First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter")):
        x = next(x for x in ln[hd:hd + 8] if x.strip().startswith(name))
        CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
        c = [float(t) for t in re.findall(r"\d+\.\d+", x)]
        assert len(c) == 4, x
        for j, yy in enumerate((y, y - 1)):
            q = [PX[d][2] * FX for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == k]
            for lab, got, want in (("high", max(q), c[2 * j]), ("low", min(q), c[2 * j + 1])):
                W.append((round(abs(got - want), 3), f"{yy} Q{k + 1} {lab}", round(got, 2), want))
off_ = [w for w in W if w[0] > 0.011]
print(len(W), "quarterly highs and lows of the close, 2013-2016; off by more than a cent:", off_)
CHK["quarterly high and low prices, 2013-2016 (10-Ks), against the closes"] = f"{len(W) - len(off_)} of {len(W)} within a cent"
M = []
for acc in ("17-000113", "17-000154", "17-000178"):
    p = path(Z + acc, "10-Q__*.rows.txt")
    for x in text(p)[1]:
        m = re.match(r"(\w+) 1, 2017, through \w+ \d+, 2017 \| [\d,]+ \| ([\d.]+) \|", re.sub(r"\s+", " ", x))
        if m:
            CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
            q = [PX[d] for d in TDAYS if d[:7] == f"2017-{MON.index(m[1]) + 1:02d}"]
            assert min(z[1] for z in q) * FX <= float(m[2]) <= max(z[0] for z in q) * FX, x
            M.append(m[1])
assert not off_ and len(W) == 32 and len(M) == 8                  # none was bought in July 2017
print("months of 2017 with an average repurchase price, each inside the month's range:", M)
CHK["average repurchase prices by month, January to September 2017 without July, when none was bought (10-Qs)"] = f"{len(M)} of {len(M)} inside the month's range"
F["price_check_2014_2017_usd"] = CHK

F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["_doc"] += DOC
for k in ("prints", "guides", "deal", "history_vintages", "capital"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert dump(cut_back(F)) == dump(OLD)
js = dump(F)
with open(os.path.join(SP, "checklist_orly_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"]:
    if p["published"] >= START:
        print(p["quarter"], p["published"], p["release_time"][9:26], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
              "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["debt_b"])
        if "fy_actual" in p:
            print("   ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in F["history_vintages"][-4:]:
    print({k: x for k, x in v.items() if k in ("published", "eps_normalized", "eps_sources", "prev_fy_op_margin", "tax_rate", "other_expense_b", "fcf_b", "groups", "prev_fy_comps", "prev_fy_stores")})
for x in F["guides"] + F["deal"] + F["capital"]:
    if x["published"] >= START:
        print(x["published"], x.get("doc", ""), x.get("eps_guide") or x.get("text") or x.get("fy_words"), x.get("rev_guide_usd_b"), x.get("op_margin_guide_pct"), x.get("gross_margin_guide_pct"), x.get("eps_guide_note", ""))
