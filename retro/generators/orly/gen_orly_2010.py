#!/usr/bin/env python3
"""Extend retro/facts/ORLY.json (O'Reilly Automotive, Inc., Nasdaq: ORLY, CIK 898173) with 2010-2013 from the company's own filings.

The committed 2008-2009 sheet is the base: every fact published by 2009-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_orly.py writes, so no earlier fact can change. The new facts are only appended, with gen_orly.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_orly_2010.json. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 898173 <dir>
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 10-Q 10-Q/A 10-K

    python3 -I retro/generators/orly/gen_orly_2010.py --filings <dir> [--out retro/facts/ORLY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_orly_2010.json
"""
import copy
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "8b69f6e337b2ad182e9a22fc73c54c36d59e9192cf436cf173bcb381cfabc3a2"
START, END = "2010-01-01", "2013-12-31"
with open(os.path.join(HERE, "gen_orly.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_orly.py"), "__name__": "gen_orly", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, row, src, SOURCES, CHECK, LAST_ROW, pct1, r2, fl, MON, PX, TDAYS, chart, retro_tool = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "r2", "fl", "MON", "PX", "TDAYS", "chart", "retro_tool"))
NAME = g["NAME"]
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2010-2013 (gen_orly_2010.py) only appends: 'capital' holds the share repurchase authorizations, and 'deal' also the steps of 2010-2013 that are not about CSK Auto; "
       "a print's 'opinc_k' is the company's adjusted operating income where it publishes one, 'opinc_reported_k' the reported figure.")
NEWKEYS = ("capital", "price_check_2010_2013_usd")
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "ORLY.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2009-12-31"""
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
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
IS = r"STATEMENTS O(F INCOME)?"                  # the release's statement of income
REL = {}


def release(sid, acc, quarter, sup):
    p = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"{quarter} results (8-K item 2.02)", f"{quarter}: {sup}")
    REL[sid] = p
    return p


# ── the ten-year tables of the FY2009 to FY2012 10-Ks ("Selected Financial Data") ────────────────────────────────────────────────
K = {}
for y, sid, acc in ((2009, "OR33", "0001193125-10-043016"), (2010, "OR34", "0001193125-11-049998"), (2011, "OR35", "0001193125-12-085384"), (2012, "OR36", "0000898173-13-000006")):
    src(sid, acc, f"FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y}); the 'why'")
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
TAB = {}
for y, (sid, p) in K.items():
    ys = [str(y - k) for k in range(10)]
    quote(p, " | ".join(["Years endedDecember 31," if y == 2009 else "Years ended December 31,"] + ys))
    a = r"^INCOME STATEMENT DATA"
    ten = lambda lab, nth=0: dict(zip(ys, row(p, lab, 10, after=a, nth=nth)))
    before = "Income before cumulative effect of accounting change"
    TAB[y] = {"sales": ten("Sales"), "gross": ten("Gross profit"), "opinc": ten("Operating income"), "eps": ten(before, 2),
              "shares": ten("Weighted-average common shares outstanding – (adjusted|assuming dilution)"),
              "comps": ten(r"Percentage increase in same store sales [()a-e]+"), "stores": ten(r"Number of stores at year[- ]end( \(a\))?")}
V0 = F["history_vintages"][-1]
for k, f8 in (("sales", lambda t: round(t / 1e6, 6)), ("shares", lambda t: round(t / 1000, 3)), ("eps", lambda t: t)):       # no year is restated from one 10-K to the next
    old = V0[{"sales": "revenue_usd_b", "shares": "diluted_shares_m", "eps": "eps_gaap"}[k]]
    assert all(f8(TAB[2009][k][z]) == old[z] for z in old if z in TAB[2009][k]), k
for y in (2010, 2011, 2012):
    for k in TAB[y]:
        assert all(TAB[y][k][z] == TAB[y - 1][k][z] for z in TAB[y][k] if z in TAB[y - 1][k]), (y, k)
# the company's figures without one-off items: {fy: (EPS, adjusted operating income or None, note)}
quote(K[2009][1], "Adjusted diluted earnings per share, excluding the impact of the acquisition related charges, increased 38% to $2.26 for the year ended December 31, 2009, from $1.64")
quote(K[2010][1], "Adjusted diluted earnings per common share | 2.26 | 1.64")
quote(K[2010][1], "Adjusted diluted earnings per common share | 3.05 | 2.23")
quote(K[2010][1], "Adjusted operating income | 733,676 | 13.6% | 537,619 | 11.1%")
quote(K[2011][1], "Non-GAAP adjusted operating income | 863,968 | 14.9% | 733,676 | 13.6%")
quote(K[2011][1], "Non-GAAP adjusted diluted earnings per common share | 3.81 | 3.05")
quote(K[2012][1], "Non-GAAP adjusted operating income | 977,393 | 15.8% | 863,968 | 14.9%")
quote(K[2012][1], "Non-GAAP adjusted diluted earnings per common share | 4.75 | 3.81")
ONE = {2009: (2.26, None, "2009 at the company's $2.26 excluding the amortization of the CSK trade names (reported $2.23)"),
       2010: (3.05, 733676, "2010 at the company's $3.05 excluding a charge for the investigation of CSK's old accounts and a gain on a CSK note (reported $2.95)"),
       2011: (3.81, 863968, "2011 at the company's $3.81 excluding the charges of the January 2011 refinancing and a repayment by a former CSK officer (reported $3.71)"),
       2012: (4.75, None, "2012 as reported ($4.75, no item left out)")}
BASE_NORM = ("diluted EPS before the cumulative effect of an accounting change (2004), from the 10-K's ten-year table; 2004 and 2005 at the company's figures without one-off items ($1.09 and "
             "$1.41, reported $1.05 and $1.45); 2008 at the company's figure without the charges of the CSK acquisition ($1.64, reported $1.48)")
assert (V0["eps_normalized"]["2004"], V0["eps_normalized"]["2005"], V0["eps_normalized"]["2008"]) == (1.09, 1.41, 1.64)


def vint(y, whyq, capital, cap_quotes, mix, mix_q, line, basis_note=""):
    sid, p = K[y]
    t, b, b0, k10 = TAB[y], str(y), str(y - 1), f"FY{y} 10-K"
    ys = [str(k) for k in range(y - 9, y + 1)]
    prev = F["history_vintages"][-1]
    # the statement of income's rows, not the pro forma table's of the same labels
    pre, tax = next((x, z) for x, z in ((row(p, "Income before income taxes", 3, big=True, nth=k), row(p, "Provision for income taxes", 3, big=True, nth=k)) for k in range(3)) if 0 < t["opinc"][b] - x[0] < 60000)
    cf, cx = row(p, "Net cash provided by operating activities", 3, big=True)[0], -row(p, "Purchases of property and equipment", 3, big=True)[0]
    ca = row(p, "Cash and cash equivalents", 2, big=True)[0]
    eps, adj, note = ONE[y]
    oi = adj or t["opinc"][b]
    norm = {z: prev["eps_normalized"].get(z) for z in ys[:-1]}
    es = {z: prev["eps_sources"][z] if norm[z] != t["eps"][z] else sid for z in ys[:-1]}
    norm[b], es[b] = eps, sid
    assert all(norm[z] == t["eps"][z] for z in ys if z not in ("2004", "2005", "2008", "2009", "2010", "2011")), y
    whytxt = "; ".join(f"'{quote(p, s)}'" for s in whyq)
    quote(p, mix_q)
    s = t["sales"][b]
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted({v for v in es.values() if v != sid}), "company": NAME, "exchange": "Nasdaq", "fy_label": fl(y),
        "why": f"O'Reilly: {whytxt} (the {k10}'s own words): {line}; no disruption theme is live for it",
        "eps_gaap": {k: t["eps"][k] for k in ys}, "eps_normalized": norm, "eps_sources": es, "revenue_usd_b": {k: round(t["sales"][k] / 1e6, 6) for k in ys},
        "diluted_shares_m": {k: round(t["shares"][k] / 1000, 3) for k in ys},
        "normalization": "; ".join([BASE_NORM] + [ONE[z][2] for z in range(2009, y + 1)]) + "; no year is excluded", "pe_window_start": None,
        "prev_fy_op_margin": round(oi / s * 100, 2),
        "prev_fy_op_margin_note": (f"{fl(y)} adjusted operating income ${oi / 1000:,.1f}M / sales ${s / 1000:,.1f}M ({k10}; {t['opinc'][b] / s * 100:.2f}% as reported)" if adj else
                                   f"{fl(y)} operating income ${oi / 1000:,.1f}M / sales ${s / 1000:,.1f}M ({k10})"),
        "prev_fy_gross_margin": round(t["gross"][b] / s * 100, 2), "prev_fy_sales_growth": pct1(t["sales"][b0], s), "prev_fy_comps": t["comps"][b],
        "prev_fy_stores": f"{int(t['stores'][b]):,} stores", "tax_rate": round(tax[0] / pre[0], 4),
        "tax_note": f"{fl(y)} effective rate: provision ${tax[0] / 1000:,.1f}M / income before income taxes ${pre[0] / 1000:,.1f}M ({k10})",
        "other_expense_b": round((t["opinc"][b] - pre[0]) / 1e6, 5),
        "other_expense_note": f"{fl(y)} operating income less income before income taxes, as reported: interest and other items, net ({k10})",
        "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl(y), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M",
        "cash_b": round(ca / 1e6, 4), "cash_return_text": capital, "capital_quotes": [quote(p, z) for z in cap_quotes],
        "business_line": "specialty retailer of automotive aftermarket parts, tools, supplies, equipment and accessories",
        "groups": [["Do-it-yourself customers", round(s * mix[0] / 1e8, 3), f"approximately {mix[0]}% of the year's sales{basis_note}"],
                   [mix[2], round(s * mix[1] / 1e8, 3), f"approximately {mix[1]}% of the year's sales{basis_note}"]],
        "groups_basis": f"{fl(y)} sales by type of customer ({k10})"})


RET = "an auto parts chain that sells to vehicle owners and to repair shops"
HC1 = "Both the DIY and professional installer portions of our business are highly competitive, particularly in the more densely populated areas that we serve."
HC2 = HC1.replace("professional installer portions", "professional service provider portions")
ND1 = "Although demand for many of our products is non-discretionary in nature and tend to be purchased by consumers out of necessity, rather than on an impulse basis, our sales are impacted by constraints on discretionary spending by our customers."
ND2 = "Although demand for many of our products is primarily non-discretionary in nature and tend to be purchased by consumers out of necessity, rather than on an impulse basis, our sales are impacted by constraints on the economic health of our customers."
NODIV = "no cash dividends have been declared since that time, and we do not anticipate paying any cash dividends in the foreseeable future"
MIX = "In {y}, we derived approximately {a}% of our sales from our DIY customers and approximately {b}% of our sales from our professional service provider customers."
vint(2009, [HC1, ND1], "no dividend and no share repurchase; cash goes into new stores and the conversion of the CSK stores (3,421 stores at the end of 2009)",
     ["During fiscal 2009, the Company made no purchases or repurchases of its common stock.",
      "No cash dividends have been declared since 1992, and we do not anticipate paying any cash dividends in the foreseeable future."],
     (53, 47, "Professional installers"), "In 2009, core O’Reilly stores derived approximately 53% of our sales from our DIY customers and approximately 47% from our professional installer customers.", RET,
     " in the core O'Reilly stores")
vint(2010, [HC2, ND2], "no dividend; a share repurchase program of up to $500 million since January 11, 2011, none bought in 2010",
     ["During fiscal 2010, the Company made no purchases or repurchases of its common stock.", NODIV, "that authorizes us to repurchase up to $500 million of shares of our common stock over a three-year period"],
     (62, 38, "Professional service providers"), MIX.format(y=2010, a=62, b=38), RET)
vint(2011, [HC2, ND2], "no dividend; 15.9 million shares repurchased in 2011 at an average of $61.49, under authorizations of $1.5 billion",
     ["The Company repurchased a total of 15.9 million shares of its common stock under its publicly announced share repurchase program during the year ended December 31, 2011, at an average price per share of $61.49.", NODIV,
      "raising the cumulative authorization under the repurchase program to $1.5 billion"],
     (59, 41, "Professional service providers"), MIX.format(y=2011, a=59, b=41), RET)
vint(2012, [HC2, ND2], "no dividend; 16.2 million shares repurchased in 2012 at an average of $89.20",
     ["The Company repurchased a total of 16.2 million shares of its common stock under its publicly announced share repurchase program during the year ended December 31, 2012, at an average price per share of $89.20.", NODIV],
     (59, 41, "Professional service providers"), MIX.format(y=2012, a=59, b=41), RET)

# ── the quarterly prints: the earnings releases (8-K item 2.02), each figure against the year-ago quarter as the same release shows it ──
NEXT = {1: "Q2 FY{f} print (late July)", 2: "Q3 FY{f} print (late October)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (late April)"}
GD = ", the earnings guide"


def prt(sid, acc, q, fy, comps, comps_q, capital, cap_q, adj=None, eps_adj=None, eps_note=None, om_note=None, comps_note=None, fy_kw=None):
    """adj: (label, nth) of the row of adjusted operating income to use (its non-percent figures: this quarter, the year-ago quarter, and in a Q4
    release the two years); eps_adj: (label, nth, figure) of the row that holds the company's EPS without one-off items"""
    quarter = f"Q{q} FY{fy % 100:02d}"
    p = release(sid, acc, quarter, "sales, gross profit, operating income, comparable store sales, inventory, diluted EPS" + (", the full year" if q == 4 else "")
                + (GD if fy < 2010 or (fy == 2010 and q < 4) else ", the guide for sales, margins and earnings"))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    n = 4 if q in (2, 3, 4) else 2
    inc = lambda x, nth=0: row(p, x, n, after=IS, nth=nth)
    sa, cg, gp, oi = inc("Sales"), inc("Cost of goods sold, including warehouse and distribution expenses"), inc("Gross profit"), inc("Operating income:?")
    e = (inc(r"Net income per common share – assuming dilution") if sid == "OR37" else
         row(p, r"(Net income per common share|Earnings per share)", n, after=r"^(Income|Earnings) per (common )?share\s?-\s?assuming dilution"))
    sh = inc(r"Adjusted weighted-average common shares outstanding( – assuming dilution)?|Weighted-average common shares outstanding – assuming dilution")
    iv, ca = row(p, "Inventory", after=r"^Current assets"), row(p, "Cash and cash equivalents", after=r"^Current assets")
    hd = next(i for i, x in enumerate(text(p)[1]) if x.startswith("Current assets"))
    top = " ".join(x for x in text(p)[1][max(0, hd - 8):hd] if "|" in x)
    want = [f"{MON[q * 3 - 1]} {(31, 30, 30, 31)[q - 1]},", str(fy), str(fy - 1)]      # the balance sheet's columns: this quarter's end, a year earlier
    dates = re.findall(r"((?:March|June|September|December) \d\d), ?(\d{4})", top)
    assert [x[0] + "," for x in dates[:2]] == [want[0]] * 2 and [x[1] for x in dates[:2]] == want[1:], (quarter, dates)
    for z in range(2):
        assert abs(sa[z] - cg[z] - gp[z]) < 1.5, (quarter, "gross profit")
    debt = row(p, "Current portion of long-term debt")[0] + row(p, "Long-term debt, less current portion")[0]
    oa = oi
    if adj:
        r = row(p, adj[0], nth=adj[1])
        oa = [x for x in r if x > 1000]
        assert len(oa) == n or (len(oa) == 2 and n == 4), (quarter, r)
    quote(p, comps_q)
    raw = {"sales_k": sa[0], "sales_prior_k": sa[1], "gross_k": gp[0], "gross_prior_k": gp[1], "opinc_k": oa[0], "opinc_prior_k": oa[1], "inv_k": iv[0], "inv_prior_k": iv[1], "diluted_shares_k": sh[0]}
    if oa[:2] != oi[:2]:
        raw.update(opinc_reported_k=oi[0], opinc_reported_prior_k=oi[1])
    gr = pct1(sa[1], sa[0])
    m, m0, o, o0 = gp[0] / sa[0] * 100, gp[1] / sa[1] * 100, oa[0] / sa[0] * 100, oa[1] / sa[1] * 100
    ip = pct1(iv[1], iv[0])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}", "raw": raw, "sales_b": round(sa[0] / 1e6, 3), "sales_pct": gr, "gross_margin": round(m, 2),
         "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip,
         "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3), "cash_b": round(ca[0] / 1e6, 4),
         "debt_b": round(debt / 1e6, 4), "cash_return_text": capital, "next_print": NEXT[q].format(f=f"{fy % 100:02d}", g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:],
         "quotes": [comps_q] + [quote(p, s) for s in cap_q]}
    if eps_adj:
        r = row(p, eps_adj[0], nth=eps_adj[1])
        assert r[0] == eps_adj[2] and r[:2] != e[:2], (quarter, r)
    if eps_note:
        d["eps_note"] = eps_note
    if om_note:                                   # {r}, {r0}: the reported margins, this quarter's and the year-ago quarter's
        d["op_margin_note"] = om_note.format(r=f"{oi[0] / sa[0] * 100:.2f}%", r0=f"{oi[1] / sa[1] * 100:.2f}%", o0=f"{o0:.2f}%")
    assert bool(om_note) == (oa[:2] != oi[:2]), (quarter, "an adjusted margin needs its note")
    if comps_note:
        d["comps_note"] = comps_note
    if q == 4:
        pre, tax = inc("Income before income taxes"), inc("Provision for income taxes")
        cf, cx = row(p, "Net cash provided by operating activities")[0], -row(p, "Purchases of property and equipment")[0]
        y = fl(fy)
        eps, ao, note = ONE[fy]
        fo = fy_kw.get("opinc") or oi[2]
        assert (ao or oi[2]) == fo and (not adj or oa[2] == fo), quarter
        quote(p, fy_kw["eps_q"])
        d["fy_actual"] = {"fy": fy, "fy_label": y, "eps_normalized": eps, "eps_gaap": e[2], "revenue_usd_b": round(sa[2] / 1e6, 6), "diluted_shares_m": round(sh[2] / 1000, 3),
                          "normalization_note": f"{note}, from the {quarter} release", "op_margin": round(fo / sa[2] * 100, 2),
                          "op_margin_note": (f"{y} adjusted operating income ${fo / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release; {oi[2] / sa[2] * 100:.2f}% as reported)" if fo != oi[2] else
                                             f"{y} operating income ${oi[2] / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release)"),
                          "gross_margin": round(gp[2] / sa[2] * 100, 2), "sales_growth": pct1(sa[3], sa[2]), "comps_pct": fy_kw["comps"], "stores": fy_kw["stores"], "tax_rate": round(tax[2] / pre[2], 4),
                          "tax_note": f"{y} effective rate: provision ${tax[2] / 1000:,.1f}M / income before income taxes ${pre[2] / 1000:,.1f}M", "other_expense_b": round((oi[2] - pre[2]) / 1e6, 5),
                          "fcf_b": round((cf - cx) / 1e6, 3), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M"}
        t = TAB[fy]                               # the 10-K that follows prints the same year
        b = str(fy)
        assert (t["sales"][b], t["gross"][b], t["opinc"][b], t["eps"][b], t["shares"][b], t["comps"][b]) == (sa[2], gp[2], oi[2], e[2], sh[2], fy_kw["comps"]), quarter
    F["prints"].append(d)
    return p


nd = "no dividend and no share repurchase; "
ST = "the Company operated {n} stores in {s} states as of {d}"
bought = lambda q, d_, n, px, m: f"During the {q} quarter ended {d_}, the Company repurchased {n} million shares of its common stock at an average price per share of ${px}"
left = lambda m, about=True: f"the Company had {'approximately ' if about else ''}${m} million remaining under its"


def capq(amount, n, px, rem, day):
    return f"no dividend; {n} million shares repurchased in the quarter for ${amount} million (${px} on average), ${rem} million left under the authorizations {day}"


prt("OR37", "0001193125-10-035112", 4, 2009, 2.7, "Consolidated comparable store sales for stores open at least one year increased 2.7% and 4.6% for the fourth quarter and year ended December 31, 2009, respectively.",
    nd + "3,421 stores at the end of 2009, 141 CSK stores converted since the Seattle distribution center opened in November", [ST.format(n="3,421", s=38, d="December 31, 2009"),
    "we successfully converted 141 Schuck’s stores to the O’Reilly systems following that opening"], comps_note="stores on the O'Reilly systems +2.4%, on the legacy CSK system +3.5%",
    fy_kw={"eps_q": "Adjusted diluted earnings per share, excluding the impact of the acquisition related charges, increased 38% to $2.26 for the year ended December 31, 2009", "comps": 4.6, "stores": "3,421 stores"})
quote(REL["OR37"], "Comparable store sales for stores operating on the O’Reilly systems increased 2.4% and 5.4%")
quote(REL["OR37"], "Comparable store sales for stores operating on the legacy CSK system increased 3.5% and 3.0%")
prt("OR38", "0001171843-10-000734", 1, 2010, 6.9, "Consolidated comparable store sales for stores open at least one year increased 6.9% for the quarter ended March 31, 2010.",
    nd + "49 new stores in the quarter (3,469 at its end), 358 CSK stores converted", ["With the opening of 49 new stores during the quarter", "our Teams converted 358 CSK stores to the O'Reilly systems",
    ST.format(n="3,469", s=38, d="March 31, 2010")])
ADO = "(Non-GAAP a|A)djusted operating income"
prt("OR39", "0001193125-10-174764", 2, 2010, 7.9, "Consolidated comparable store sales for stores open at least one year increased 7.9% for the second quarter of 2010 versus 4.8% for the second quarter of 2009.",
    nd + "24 new stores in the quarter (3,492 at its end), 102 CSK stores converted", ["we opened 24 stores in the second quarter", "the conversion of 102 CSK stores to the O’Reilly systems", ST.format(n="3,492", s=38, d="June 30, 2010"),
    "The charge of $15 million in the second quarter of 2010 represents an increase in the accrual for the estimated costs to resolve the DOJ investigation"],
    adj=(ADO, 0), eps_adj=("Adjusted diluted earnings per common share", 0, 0.81), eps_note="$0.81 excluding it: $15 million for the Department of Justice investigation of CSK's old accounts", om_note="excludes the charge for the CSK investigation ({r} as reported)")
prt("OR40", "0001171843-10-002221", 3, 2010, 11.1, "Consolidated comparable store sales for stores open at least one year increased 11.1% for the third quarter of 2010 versus 5.3% for the third quarter of 2009.",
    nd + "48 new stores in the quarter (3,536 at its end)", ["we opened 48 new stores during the quarter", ST.format(n="3,536", s=38, d="September 30, 2010"),
    "O'Reilly and the DOJ have now agreed in principle, subject to final documentation, to resolve the DOJ investigation of CSK's legacy accounting practices.", "paying a one-time monetary penalty of $20.9 million to the DOJ"],
    adj=(ADO, 0), eps_adj=("Adjusted diluted earnings per common share", 0, 0.86),
    eps_note="$0.86 excluding it: $5.9 million for the Department of Justice investigation of CSK's old accounts, agreed in principle for a penalty of $20.9 million", om_note="excludes the charge for the CSK investigation ({r} as reported)")
prt("OR41", "0001171843-11-000510", 4, 2010, 9.2, "Comparable store sales increased 9.2% for the fourth quarter of 2010 versus 2.7% for the same period one year ago.",
    "no dividend; no share repurchased in 2010, a program of up to $500 million since January 11, 2011; 3,570 stores at the end of 2010",
    [ST.format(n="3,570", s=38, d="December 31, 2010"), "included a nonrecurring, non-operating gain of $11.6 million ($7.2 million, net of tax) in \"Other income\" related to the settlement of a note receivable"],
    eps_adj=("Adjusted diluted earnings per common share", 0, 0.69), eps_note="$0.69 excluding a gain of $11.6 million before tax on a CSK note",
    fy_kw={"opinc": 733676, "eps_q": "increased 37% to $3.05 for the year ended December 31, 2010, from $2.23", "comps": 8.8, "stores": "3,570 stores"})
row(REL["OR41"], "Adjusted operating income")
quote(REL["OR41"], "Comparable store sales increased 8.8% for the year ended December 31, 2010")
prt("OR42", "0001171843-11-001186", 1, 2011, 5.7, "Comparable store sales increased 5.7% for the first quarter ended March 31, 2011, versus 6.9% for the same period a year ago.",
    capq(145, "2.6", "55.54", 300, "on April 27, 2011"), [bought("first", "March 31, 2011", "2.6", "55.54", 145) + ", for a total investment of $145 million", left(300, False)],
    eps_adj=("Adjusted diluted earnings per common share", 0, 0.83), eps_note="$0.83 excluding one-time charges of the January 2011 refinancing (debt issuance costs and swap terminations)")
prt("OR43", "0001171843-11-002208", 2, 2011, 4.4, "Comparable store sales increased 4.4% for the second quarter ended June 30, 2011, versus 7.9% for the same period one year ago.",
    capq(193, "3.3", "58.44", 162, "on July 27, 2011"), [bought("second", "June 30, 2011", "3.3", "58.44", 193) + ", for a total investment of $193 million", left(162)],
    adj=(ADO, 0), eps_adj=("Adjusted diluted earnings per common share", 0, 0.96), eps_note="$0.96 against $0.81 a year earlier without that charge",
    om_note="compares with {o0} a year earlier without the charge for the CSK investigation ({r0} as reported)")
prt("OR44", "0001171843-11-003163", 3, 2011, 4.8, "Comparable store sales increased 4.8% for the third quarter ended September 30, 2011, versus 11.1% for the same period one year ago.",
    capq(502, "8.2", "61.51", 141, "on October 26, 2011"), [bought("third", "September 30, 2011", "8.2", "61.51", 502) + ", for a total investment of $502 million", left(141)],
    adj=(ADO, 0), eps_adj=("Adjusted diluted earnings per common share", 0, 1.10), eps_note="$1.10 against $0.86 a year earlier without that charge",
    om_note="compares with {o0} a year earlier without the charge for the CSK investigation ({r0} as reported)")
prt("OR45", "0001171843-12-000437", 4, 2011, 3.3, "Comparable store sales increased 3.3% for the fourth quarter ended December 31, 2011, versus 9.2% for the same period one year ago.",
    capq(136, "1.8", "75.60", 514, "on February 8, 2012"), [bought("fourth", "December 31, 2011", "1.8", "75.60", 136) + ", for a total investment of $136 million", left(514)],
    adj=("Non-GAAP adjusted operating income", 0), eps_adj=("Non-GAAP adjusted diluted earnings per share", 0, 0.93), eps_note="$0.93 excluding that repayment",
    om_note="excludes $2.8 million repaid by a former CSK officer ({r} as reported)",
    fy_kw={"opinc": 863968, "eps_q": "Full-year adjusted diluted EPS increased 25% to $3.81", "comps": 4.6, "stores": "3,740 stores"})
quote(REL["OR45"], "Comparable store sales increased 4.6% for the year ended December 31, 2011")
quote(REL["OR45"], ST.format(n="3,740", s=39, d="December 31, 2011"))
prt("OR46", "0001171843-12-001542", 1, 2012, 7.4, "Comparable store sales increased 7.4% for the first quarter ended March 31, 2012, versus 5.7% for the first quarter ended March 31, 2011.",
    capq(154, "1.8", "87.01", 364, "on April 25, 2012"), ["the Company repurchased 1.8 million shares of its common stock at an average price per share of $87.01, for a total investment of $154 million during the first quarter ended March 31, 2012",
    left(364)], eps_adj=("Non-GAAP adjusted diluted earnings per share", 0, 1.14), eps_note="$1.14 against $0.83 a year earlier without the charges of the January 2011 refinancing", comps_note="+6.1% without the leap day")
quote(REL["OR46"], "as a result of Leap Day, increased 6.1% versus 5.7%")
prt("OR47", "0000898173-12-000005", 2, 2012, 2.5, "Comparable store sales increased 2.5% for the second quarter ended June 30, 2012, versus 4.4% for the same period one year ago.",
    capq(440, "4.5", "97.47", 163, "on July 25, 2012"), [bought("second", "June 30, 2012", "4.5", "97.47", 440) + " for a total investment of $440 million", left(163)])
prt("OR48", "0000898173-12-000022", 3, 2012, 1.3, "1.3% for the third quarter ended September 30, 2012, versus 4.8% for the same period one year ago.",
    capq(539, "6.4", "84.76", 263, "on October 24, 2012"), [bought("third", "September 30, 2012", "6.4", "84.76", 539) + " for a total investment of $539 million", left(263)])
prt("OR49", "0000898173-13-000004", 4, 2012, 4.2, "Comparable store sales increased 4.2% for the fourth quarter ended December 31, 2012, versus 3.3% for the same period one year ago.",
    capq(312, "3.6", "87.71", 409, "on February 6, 2013"), [bought("fourth", "December 31, 2012", "3.6", "87.71", 312) + " for a total investment of $312 million", left(409)],
    adj=("Non-GAAP adjusted operating income", 0), eps_adj=("Non-GAAP adjusted diluted earnings per share", 0, 1.14), eps_note="$1.14 against $0.93 a year earlier without that repayment",
    om_note="compares with {o0} a year earlier without the repayment by a former CSK officer ({r0} as reported)",
    fy_kw={"eps_q": "25% increase in full year adjusted diluted earnings per share to $4.75", "comps": 3.8, "stores": "3,976 stores"})
quote(REL["OR49"], "Comparable store sales increased 3.8% for the year ended December 31, 2012")
prt("OR50", "0000898173-13-000022", 1, 2013, 0.6, "Comparable store sales for the first quarter ended March 31, 2013, increased 0.6% versus 7.4% for the first quarter ended March 31, 2012.",
    capq(228, "2.5", "92.35", 285, "on April 24, 2013"), [bought("first", "March 31, 2013", "2.5", "92.35", 228) + " for a total investment of $228 million", left(285)], comps_note="+1.9% without the leap day of 2012")
quote(REL["OR50"], "as a result of Leap Day, increased 1.9% for the first quarter ended March 31, 2013")
VIP = "without the acquired VIP stores"
prt("OR51", "0000898173-13-000037", 2, 2013, 6.5, "Comparable store sales increased 6.5% for the second quarter ended June 30, 2013, versus 2.5% for the same period one year ago.",
    capq(274, "2.5", "107.61", 521, "on July 24, 2013"), [bought("second", "June 30, 2013", "2.5", "107.61", 274) + " for a total investment of $274 million", left(521)], comps_note=VIP)
prt("OR52", "0000898173-13-000047", 3, 2013, 4.6, "Comparable store sales increased 4.6% for the third quarter ended September 30, 2013, versus 1.3% for the same period one year ago.",
    capq(185, "1.5", "120.71", 360, "on October 23, 2013"), [bought("third", "September 30, 2013", "1.5", "120.71", 185) + " for a total investment of $185 million", left(360)], comps_note=VIP)
for s in ("OR51", "OR52"):
    quote(REL[s], "sales from the acquired VIP stores")

# ── guides: EPS, and from the Q4 FY10 release total revenue in dollars, gross margin and operating margin; comparable-store ranges and next-quarter figures are shown and drive nothing ──


def guide(sid, fy, doc, quotes, p=None, **kw):
    F["guides"].append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p or REL[sid], s) for s in quotes], **kw})


def words(sid, fy, doc, quotes, eps, note, gaap=None):
    for lo, hi in [r for r in (eps, gaap) if r]:
        assert any(f"${lo:.2f} to ${hi:.2f}" in q for q in quotes), sid
    guide(sid, fy, doc, quotes, eps_guide=list(eps), eps_guide_note=note, **({"eps_guide_gaap": list(gaap)} if gaap else {}))


def table(sid, fy, doc, nq, extra=None):
    """the guidance table of a release from February 2011 on: the year's column of each row (its last range)"""
    p = REL[sid]
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    i0 = next(i for i, x in enumerate(lines) if re.fullmatch(r"The table below outlines the Company['’]s guidance for selected .* financial data:", x))
    blk = lines[i0:i0 + 18]
    assert any(re.search(rf"December 31, {fy}$", x) for x in blk[:4]), (sid, blk[:4])
    RNG = re.compile(r"\$?([\d.]+)(?:%| billion| million)? to \$?([\d.]+)(?:%| billion| million)?")

    def rng(lab, k=-1):
        x = next(x for x in blk if re.match(lab + r"( \(1\)(\(2\))?)? \|", x))
        CHECK.setdefault(p, []).append(x)
        c = [m for m in (RNG.fullmatch(z.strip()) for z in x.split("|")[1:]) if m]
        return [float(c[k][1]), float(c[k][2])]
    adj = any(x.startswith("Adjusted diluted earnings per share") for x in blk)
    gaap = rng("Diluted earnings per share")
    eps = rng("Adjusted diluted earnings per share") if adj else gaap
    rv = rng("Total revenue")
    assert any(x.startswith("Total revenue | $") and x.endswith("billion") for x in blk)
    gm, om = rng("Gross profit (margin|as a percentage of sales)"), rng("Operating (margin|profit as a percentage of sales)")
    cq, cy = rng("Comparable store sales", 0), rng("Comparable store sales", 1)
    eq = rng("Adjusted diluted earnings per share", 0) if sid == "OR41" else rng("Diluted earnings per share", 0)
    pc = lambda r: f"{r[0]:+g}% to {r[1]:+g}%" if r[0] else f"0% to {r[1]:+g}%"
    note = (f"excluding one-time charges of the January 2011 refinancing, ${gaap[0]:.2f}-{gaap[1]:.2f} with them; " if adj else "") + \
        f"{nq} ${eq[0]:.2f}-{eq[1]:.2f}{' on the same basis' if sid == 'OR41' else ''}; comparable store sales {pc(cq)} for the quarter and {pc(cy)} for the year"
    guide(sid, fy, doc, [], eps_guide=eps, eps_guide_note=note, rev_guide_usd_b=rv, op_margin_guide_pct=om, gross_margin_guide_pct=gm, **({"eps_guide_gaap": gaap} if adj else {}))


words("OR37", 2010, "Q4 FY09 release", ["The Company estimates diluted earnings per share for the first quarter of 2010 to range from $0.56 to $0.60 and estimates diluted earnings per share for the year ended December 31, 2010, to range from $2.50 to $2.56.",
      "The Company estimates consolidated comparable store sales for the first quarter of 2010 to range from 2.0% to 4.0%.", "The Company estimates consolidated comparable store sales for the year ended December 31, 2010, to range from 3.0% to 5.0%"],
      (2.50, 2.56), "Q1 $0.56-0.60; comparable store sales +2% to +4% for the quarter and +3% to +5% for the year")
words("OR38", 2010, "Q1 FY10 release", ["The Company estimates diluted earnings per share for the second quarter of 2010 to range from $0.70 to $0.74 and estimates diluted earnings per share for the year ended December 31, 2010, to range from $2.65 to $2.75.",
      "The Company estimates consolidated comparable store sales for the year ended December 31, 2010, to range from 4.0% to 6.0%."],
      (2.65, 2.75), "raised from $2.50-2.56; Q2 $0.70-0.74; comparable store sales +4% to +6% for the quarter and the year")
quote(REL["OR38"], "The Company estimates consolidated comparable store sales for the second quarter of 2010 to range from 4.0% to 6.0%.")
words("OR39", 2010, "Q2 FY10 release", ["The Company estimates diluted earnings per common share for the third quarter of 2010 to range from $0.69 to $0.73 and estimates diluted earnings per common share for the year ended December 31, 2010, to range from $2.64 to $2.74.",
      "Adjusted diluted earnings per common share, which excludes the impact of the charge related to the CSK DOJ investigation of $0.11 per diluted share, is expected to range from $2.75 to $2.85 for the year ended December 31, 2010.",
      "The Company estimates consolidated comparable store sales for the third quarter of 2010 to range from 4.0% to 6.0%. The Company estimates consolidated comparable store sales for the year ended December 31, 2010, to range from 5.0% to 7.0%."],
      (2.75, 2.85), "excluding the charge for the CSK investigation, $2.64-2.74 with it; Q3 $0.69-0.73; comparable store sales +4% to +6% for the quarter and +5% to +7% for the year", (2.64, 2.74))
words("OR40", 2010, "Q3 FY10 release", ["The Company estimates diluted earnings per common share for the fourth quarter of 2010 to range from $0.56 to $0.60 and estimates diluted earnings per common share for the year ended December 31, 2010, to range from $2.79 to $2.83.",
      "Adjusted diluted earnings per common share, which excludes the impact of the charges related to the CSK DOJ investigation of $0.15 per diluted share, is expected to range from $2.94 to $2.98 for the year ended December 31, 2010.",
      "The Company estimates consolidated comparable store sales for the fourth quarter of 2010 to range from 4.0% to 6.0%. The Company estimates consolidated comparable store sales for the year ended December 31, 2010, to range from 7.0% to 8.0%."],
      (2.94, 2.98), "excluding the charges for the CSK investigation, $2.79-2.83 with them; Q4 $0.56-0.60; comparable store sales +4% to +6% for the quarter and +7% to +8% for the year", (2.79, 2.83))
for sid, fy, rq, nq in (("OR41", 2011, "Q4 FY10", "Q1"), ("OR42", 2011, "Q1 FY11", "Q2"), ("OR43", 2011, "Q2 FY11", "Q3"), ("OR44", 2011, "Q3 FY11", "Q4"),
                        ("OR45", 2012, "Q4 FY11", "Q1"), ("OR46", 2012, "Q1 FY12", "Q2"), ("OR47", 2012, "Q2 FY12", "Q3"), ("OR48", 2012, "Q3 FY12", "Q4"),
                        ("OR49", 2013, "Q4 FY12", "Q1"), ("OR50", 2013, "Q1 FY13", "Q2"), ("OR51", 2013, "Q2 FY13", "Q3"), ("OR52", 2013, "Q3 FY13", "Q4")):
    table(sid, fy, f"{rq} release", nq)
src("OR53", "0001171843-12-002377", "updated second-quarter 2012 comparable store sales guide (8-K item 7.01)", "second-quarter 2012 comparable store sales guided below the earlier range")
guide("OR53", 2012, "guidance update of June 26, 2012", ["today announced updated 2012 second quarter comparable store sales guidance of 2.0% to 2.5%, which compares to previously issued second quarter comparable store sales guidance of 3% to 5%.",
      "the Company expects earnings per share for the second quarter to be in the lower end of the previously announced range of $1.13 to $1.17", "comparable store sales in June were below our expectations"],
      p=path("0001171843-12-002377", "EX-99*.rows.txt"),
      fy_words="second-quarter comparable store sales now +2.0% to +2.5%, against a guide of 3% to 5%, and second-quarter EPS at the lower end of $1.13-1.17: 'comparable store sales in June were below our expectations'")
F["guides"].sort(key=lambda x: x["published"])

# ── the holding company, the end of the CSK investigation, the VIP purchase: text only, each from the first 8-K that states it ──


def deal(sid, acc, title, pat, txt, quotes, sup):
    src(sid, acc, title, sup)
    F["deal"].append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(path(acc, pat), s) for s in quotes]})


deal("OR54", "0001193125-10-290309", "holding company reorganization (8-K)", "8-K__*.rows.txt", "a new holding company of the same name over the old O'Reilly, announced on December 29, 2010; the registrant number and the share are unchanged",
     ["As a result of the Reorganization, the Company will become the parent holding company of Old O’Reilly, adopting the name “O’Reilly Automotive, Inc.”, and Old O’Reilly will be renamed “O’Reilly Automotive Stores, Inc.”",
      "and its Central Index Key (CIK) code (0000898173), and will continue to file reports thereunder"], "the holding company (text only)")
deal("OR55", "0001193125-11-244723", "credit agreement amendment; payment to the Department of Justice (8-K)", "8-K__*.rows.txt", "the investigation of CSK's old accounts closed: a non-prosecution agreement, and the accrued penalty of $20.9 million paid on September 9, 2011",
     ["following the finalization and execution of the contemplated Non-Prosecution Agreement among the Company, CSK Auto Corporation (“CSK”) and the Department of Justice (“DOJ”), the Company paid the previously-disclosed one-time monetary penalty of $20.9 million"],
     "the end of the CSK investigation (text only)")
deal("OR56", "0000898173-12-000030", "agreement to buy the auto parts assets of VIP Parts, Tires & Service (8-K)", "EX-99.2__*.rows.txt",
     "an agreement of December 17, 2012 to buy the auto parts assets of VIP Parts, Tires & Service, 56 stores in New England, completion expected about December 31, 2012",
     ["it has entered into a definitive agreement to purchase the auto parts related assets of VIP Parts, Tires & Service (“VIP”). The asset purchase is expected to be completed on or about December 31, 2012.",
      "VIP currently operates 56 stores located throughout Maine, New Hampshire and Massachusetts"], "the purchase of the VIP stores (text only)")

# ── the share repurchase authorizations between the reports ──
CAP = []


def cap(sid, acc, title, pat, txt, quotes):
    src(sid, acc, title, "the share repurchase program")
    CAP.append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(path(acc, pat), s) for s in quotes]})


cap("OR57", "0001193125-11-005582", "new financing plan (8-K)", "EX-99.1__*.rows.txt",
    "no dividend; a share repurchase program of up to $500 million over three years, announced on January 11, 2011 with a target of 2.0x to 2.25x rent-adjusted debt to EBITDAR",
    ["authorizing a $500 million share repurchase program to be utilized within three years; and", "establishing a target rent-adjusted debt to EBITDAR leverage ratio of 2.0x to 2.25x, using six times capitalized rent."])
for sid, acc, d, tot in (("OR58", "0001171843-11-002385", "August 5, 2011", "1 billion"), ("OR59", "0001171843-11-003528", "November 16, 2011", "1.5 billion"), ("OR60", "0001171843-12-002114", "June 1, 2012", "2 billion"),
                         ("OR61", "0001171843-12-003095", "August 10, 2012", "2.5 billion"), ("OR62", "0000898173-12-000026", "November 12, 2012", "3.0 billion"), ("OR63", "0000898173-13-000030", "May 29, 2013", "3.5 billion")):
    cap(sid, acc, f"additional $500 million share repurchase authorization, {d} (8-K)", "EX-99*.rows.txt", f"no dividend; share repurchase authorizations raised by $500 million to ${tot} on {d}",
        [f"by an additional $500 million, raising the aggregate authorization under the program to ${tot}"])
F["capital"] = CAP

# ── Yahoo's prices, its one factor after the range undone, against the 10-Ks' tables of quarterly high and low prices (closing prices from the FY2009 10-K on) and, for 2013, the 10-Qs' average repurchase prices ──
FX = retro_tool.split_factor(chart, END)
assert abs(FX - retro_tool.split_factor(chart, "2009-12-31")) < 1e-9
CHK, W = {}, []
for y in (2010, 2012):
    p = K[y][1]
    ln = text(p)[1]
    hd = max(i for i, x in enumerate(ln) if re.sub(r"[\s|]+", " ", x).strip() == "High Low High Low")
    for k, name in enumerate(("First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter")):
        x = next(x for x in ln[hd:hd + 8] if x.strip().startswith(name))
        CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
        c = [float(t) for t in re.findall(r"\d+\.\d+", x)]
        assert len(c) == 4, x
        for j, yy in enumerate((y, y - 1)):
            q = [PX[d] for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == k]
            for lab, got, want in (("high", max(z[2] for z in q) * FX, c[2 * j]), ("low", min(z[2] for z in q) * FX, c[2 * j + 1])):
                W.append((round(abs(got - want), 3), f"{yy} Q{k + 1} {lab}", round(got, 2), want))
off_ = [w for w in W if w[0] > 0.011]
print(len(W), "quarterly highs and lows of the close, 2009-2012; off by more than a cent:", off_)
assert len(W) == 32 and not off_
CHK["quarterly high and low prices, 2009-2012 (10-Ks), against the closes"] = f"{len(W)} of {len(W)} within a cent"
M = 0
for acc in ("0000898173-13-000028", "0000898173-13-000039", "0000898173-13-000049"):
    p = path(acc, "10-Q__*.rows.txt")
    for x in text(p)[1]:
        m = re.match(r"(\w+) 1, 2013, to \w+ \d+, 2013 \| [\d,]+ \| ([\d.]+) \|", re.sub(r"\s+", " ", x))
        if m:
            CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
            q = [PX[d] for d in TDAYS if d[:7] == f"2013-{MON.index(m[1]) + 1:02d}"]
            assert min(z[1] for z in q) * FX <= float(m[2]) <= max(z[0] for z in q) * FX, x
            M += 1
assert M == 9
CHK["average repurchase prices by month, January to September 2013 (10-Qs)"] = f"{M} of {M} inside the month's range"
F["price_check_2010_2013_usd"] = CHK

F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["_doc"] += DOC
for k in ("prints", "guides", "deal", "history_vintages", "capital"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert dump(cut_back(F)) == dump(OLD)
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_orly_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"]:
    if p["published"] >= START:
        print(p["quarter"], p["published"], p["release_time"][9:26], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
              "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["debt_b"], p.get("op_margin_note", ""))
        if "fy_actual" in p:
            print("   ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in F["history_vintages"][3:]:
    print({k: x for k, x in v.items() if k in ("published", "eps_normalized", "eps_sources", "prev_fy_op_margin", "tax_rate", "other_expense_b", "fcf_b", "groups", "prev_fy_comps", "prev_fy_stores")})
for x in F["guides"] + F["deal"] + CAP:
    if x["published"] >= START:
        print(x["published"], x.get("doc", ""), x.get("eps_guide") or x.get("text") or x.get("fy_words"), x.get("rev_guide_usd_b"), x.get("op_margin_guide_pct"), x.get("gross_margin_guide_pct"), x.get("eps_guide_note", ""))
