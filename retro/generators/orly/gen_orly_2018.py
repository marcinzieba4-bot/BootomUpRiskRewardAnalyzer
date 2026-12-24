#!/usr/bin/env python3
"""Extend retro/facts/ORLY.json (O'Reilly Automotive, Inc., Nasdaq: ORLY, CIK 898173) with 2018-2021 from the company's own filings.

The committed 2008-2017 sheet is the base: every fact published by 2017-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_orly_2014.py writes, so no earlier fact can change. The new facts are only appended, with gen_orly.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_orly_2018.json. No filing accepted after 2021-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 898173 <dir>
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 10-Q 10-K

    python3 -I retro/generators/orly/gen_orly_2018.py --filings <dir> [--out retro/facts/ORLY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_orly_2018.json
"""
import copy
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "41cadd6e1e35f2cbf6fc8f1edf1890dacdd502ff82032b67e69f6d79c6e2a7fe"
START, END = "2018-01-01", "2021-12-31"
with open(os.path.join(HERE, "gen_orly.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_orly.py"), "__name__": "gen_orly", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, fl, MON, PX, TDAYS, chart, retro_tool, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "fl", "MON", "PX", "TDAYS", "chart", "retro_tool", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2018-2021 (gen_orly_2018.py) only appends: 'events' holds a 10-K's own risk factor on a live theme (it puts the theme on the watch list and lapses with the next 10-K); a guide "
       "with 'withdrawn' voids every earlier figure for its year.")
NEWKEYS = ("price_check_2018_2021_usd",)
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "ORLY.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2017-12-31"""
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
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
IS = r"STATEMENTS O(F INCOME)?"                  # the release's statement of income
REL = {}
Z = "0000898173-"

# ── the ten-year tables of the FY2017 to FY2020 10-Ks ("Selected Financial Data") ────────────────────────────────────────────────
K, TAB = {}, {}
for y, sid, acc in ((2017, "OR91", "18-000077"), (2018, "OR92", "19-000060"), (2019, "OR93", "20-000007"), (2020, "OR94", "21-000012")):
    src(sid, Z + acc, f"FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y}); the 'why'")
    p = path(Z + acc, "10-K__*.rows.txt")
    K[y] = (sid, p)
    ys = [str(y - k) for k in range(10)]
    quote(p, " | ".join(["Years ended December 31,"] + ys))
    ten = lambda lab: dict(zip(ys, row(p, lab, 10, after=r"^INCOME STATEMENT DATA")))
    TAB[y] = {"sales": ten(r"Sales \(\$\)"), "gross": ten("Gross profit"), "opinc": ten("Operating income"), "eps": ten(r"Earnings per share – assuming dilution \(\$\)"),
              "shares": ten("Weighted-average common shares outstanding – assuming dilution"),
              "comps": ten(r"Percentage increase in comparable store sales [()a-i]+"), "stores": ten(r"Number of (U\.S\. )?stores at year end \([a-d]\)")}
    if y > 2018:
        TAB[y]["mexico"] = ten(r"Number of Mexico stores at year end \(e\)")
V0 = F["history_vintages"][-1]
for k, f8 in (("sales", lambda t: round(t / 1e6, 6)), ("shares", lambda t: round(t / 1000, 3)), ("eps", lambda t: t)):       # no year is restated from one 10-K to the next
    old = V0[{"sales": "revenue_usd_b", "shares": "diluted_shares_m", "eps": "eps_gaap"}[k]]
    assert all(f8(TAB[2017][k][z]) == old[z] for z in old if z in TAB[2017][k]), k
for y in (2018, 2019, 2020):
    for k in TAB[y]:
        assert all(TAB[y][k][z] == TAB[y - 1][k][z] for z in TAB[y][k] if k in TAB[y - 1] and z in TAB[y - 1][k]), (y, k)
for y, (sid, p) in K.items():                     # no 10-K publishes an adjusted EPS
    assert not re.search(r"adjusted (diluted )?earnings per|adjusted operating income", text(p)[0], re.I), y
ONE = {2017: (12.67, "2017 as reported ($12.67; it includes $0.59 from the revaluation of deferred taxes under the December 2017 tax law and $0.50 from the new accounting for share-based pay, and no filing "
                     "prints a figure without them)"),
       2018: (16.10, "2018 as reported ($16.10, no item left out)"), 2019: (17.88, "2019 as reported ($17.88, no item left out)"), 2020: (23.53, "2020 as reported ($23.53, no item left out)")}
quote(K[2017][1], "Due to the required revaluation of our deferred income tax liabilities, our diluted earnings per common share for the year ended December 31, 2017, included a one-time benefit of $0.59.")
quote(K[2017][1], "Due to the adoption of ASU 2016-09, our diluted earnings per common share for the year ended December 31, 2017, included a benefit of $0.50.")
OLDER = {int(m[1]): x for x in re.split(r"; (?=20\d\d |no year)", V0["normalization"]) for m in [re.match(r"(20\d\d) ", x)] if m}       # the words of the earlier sheets
assert sorted(OLDER) == list(range(2008, 2017)) and all(x.endswith(")") for x in OLDER.values())

# ── the themes live in the range, read on each 10-K ──
RISK = ("Online and mobile platforms may allow customers to quickly compare prices and product assortments between us and a range of competitors",
        "Some online competitors may have a lower cost structure than we do")
EVQ = ("Changes in vehicle technology used by the original equipment manufacturers (“OEM”) on future vehicles, including but not limited to electric, hybrid and internal combustion engines, may result "
       "in less frequent repairs, parts lasting longer or elimination of certain repairs.")
RIVALS = "mass merchandisers and online retailers that carry automotive replacement parts, maintenance items and accessories (such as Wal-Mart Stores, Inc. and Amazon.com, Inc.)."
ORDERS = "check the in-store availability of our products, and place orders for either delivery or in-store pickup"
SITES = "continue to grow the functionality and user-friendliness of our websites, including www.OReillyAuto.com and www.FirstCallOnline.com"


def reads(y):
    """the theme readings of a 10-K, and its risk factors on a live theme as events (the LOW rule; for electric vehicles the COST and PSX one)"""
    sid, p = K[y]
    t, k10 = text(p)[0], f"FY{y} 10-K"
    risk = t[t.index("Item 1A. Risk Factors", t.index("Item 1A. Risk Factors") + 30 if t.count("Item 1A. Risk Factors") > 1 else 0):]
    risk = risk[:risk.index("Unresolved Staff Comments")]
    assert len(risk) > 15000 and all(x in risk for x in RISK), (y, len(risk))
    quote(p, RISK[0]), quote(p, RISK[1]), quote(p, RIVALS)
    # 'cyclical' only of 2017's inventory shrinkage, never of demand
    assert not re.search(r"\bstreaming\b|\bcyclical\b|\brefining\b|crypto|bitcoin|blockchain", t.replace("inventory shrinkage was primarily cyclical in nature", ""), re.I), y
    own = quote(p, ORDERS if y < 2019 else SITES)
    F["events"].append({"published": SOURCES[sid]["published"], "source": sid, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": k10, "risk_quote": f"'{RISK[0]}' and '{RISK[1]}'",
                        "risk_short": "'Some online competitors may have a lower cost structure than we do'",
                        "offering": f"it sells online itself: customers can '{own}'" if y < 2019 else f"it sells online itself and says that it will '{own}'",
                        "offering_short": "orders on its own websites for delivery or in-store pickup" if y < 2019 else "its own websites, www.OReillyAuto.com and www.FirstCallOnline.com"})
    r = {"ECOMMERCE": f"the {k10}'s risk factor names online competitors, and its list of competitors names Amazon.com", "STREAMING": "scoped to television",
         "ENERGY_TRANSITION": "scoped to oil, gas and coal reserves and refining"}
    if y >= 2018:                                # in force on 2020-01-01 or later
        if y < 2020:
            assert not re.search(r"\belectric\b|\bhybrid\b|vehicle technology", t, re.I), y
            r["EV"] = f"the {k10} names neither electric vehicles nor a change of vehicle technology, as a risk or otherwise"
        else:
            assert EVQ in risk
            quote(p, EVQ)
            r["EV"] = f"the {k10}'s risk factor names electric vehicles"
            F["events"].append({"published": SOURCES[sid]["published"], "source": sid, "theme": "EV", "kind": "ev_company_acknowledged", "doc": k10, "risk_quote": f"'{EVQ}'"})
        r["CRYPTO"] = "scoped to payments and banks"
    return r


def vint(y, capital, cap_quotes, mix):
    sid, p = K[y]
    t, b, b0, k10 = TAB[y], str(y), str(y - 1), f"FY{y} 10-K"
    ys = [str(k) for k in range(y - 9, y + 1)]
    prev = F["history_vintages"][-1]
    pre, tax = row(p, "Income before income taxes", 3, big=True), row(p, "Provision for income taxes", 3, big=True)
    assert 0 < t["opinc"][b] - pre[0] < 160000
    cf, cx = row(p, "Net cash provided by operating activities", 3, big=True)[0], -row(p, "Purchases of property and equipment", 3, big=True)[0]
    ca = row(p, "Cash and cash equivalents", 2, big=True)[0]
    eps, s = ONE[y][0], t["sales"][b]
    norm = {z: prev["eps_normalized"].get(z) for z in ys[:-1]}
    es = {z: prev["eps_sources"][z] if norm[z] != t["eps"][z] else sid for z in ys[:-1]}
    norm[b], es[b] = eps, sid
    assert all(norm[z] == t["eps"][z] for z in ys if z not in ("2008", "2009", "2010", "2011")), y
    hc = "Both the {} and professional service provider portions of our business are highly competitive, particularly in the more densely populated areas that we serve.".format(
        "do-it-yourself (“DIY”)" if y < 2019 else "DIY")
    nd = ("Although demand for many of our products is primarily non-discretionary in nature and tend to be purchased by consumers out of necessity, rather than on an impulse basis, our sales are "
          "impacted by constraints on the economic health of our customers.")
    whytxt = "; ".join(f"'{quote(p, x)}'" for x in (hc, nd))
    quote(p, f"In {y}, we derived approximately {mix[0]}% of our sales from our DIY customers and approximately {mix[1]}% of our sales from our professional service provider customers.")
    notes = {**OLDER, **{z: ONE[z][1] for z in ONE}}
    mx = t.get("mexico", {}).get(b)
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted({v for v in es.values() if v != sid}), "company": NAME, "exchange": "Nasdaq", "fy_label": fl(y),
        "why": f"O'Reilly: {whytxt} (the {k10}'s own words): an auto parts chain that sells to vehicle owners and to repair shops; no disruption theme is live for it", "theme_reads": reads(y),
        "eps_gaap": {k: t["eps"][k] for k in ys}, "eps_normalized": norm, "eps_sources": es, "revenue_usd_b": {k: round(t["sales"][k] / 1e6, 6) for k in ys},
        "diluted_shares_m": {k: round(t["shares"][k] / 1000, 3) for k in ys},
        "normalization": "; ".join(["diluted EPS from the 10-K's ten-year table"] + [notes[z] for z in sorted(notes) if str(z) in ys]) + "; no year is excluded", "pe_window_start": None,
        "prev_fy_op_margin": round(t["opinc"][b] / s * 100, 2), "prev_fy_op_margin_note": f"{fl(y)} operating income ${t['opinc'][b] / 1000:,.1f}M / sales ${s / 1000:,.1f}M ({k10})",
        "prev_fy_gross_margin": round(t["gross"][b] / s * 100, 2), "prev_fy_sales_growth": pct1(t["sales"][b0], s), "prev_fy_comps": t["comps"][b],
        "prev_fy_stores": f"{int(t['stores'][b]):,} stores" + (f" in the U.S. and {int(mx)} in Mexico" if mx else ""), "tax_rate": round(tax[0] / pre[0], 4),
        "tax_note": f"{fl(y)} effective rate: provision ${tax[0] / 1000:,.1f}M / income before income taxes ${pre[0] / 1000:,.1f}M ({k10})",
        "other_expense_b": round((t["opinc"][b] - pre[0]) / 1e6, 5),
        "other_expense_note": f"{fl(y)} operating income less income before income taxes, as reported: interest and other items, net ({k10})",
        "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl(y), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M",
        "cash_b": round(ca / 1e6, 4), "cash_return_text": capital, "capital_quotes": [quote(p, z) for z in cap_quotes],
        "business_line": "specialty retailer of automotive aftermarket parts, tools, supplies, equipment and accessories",
        "groups": [["Do-it-yourself customers", round(s * mix[0] / 1e8, 3), f"approximately {mix[0]}% of the year's sales"],
                   ["Professional service providers", round(s * mix[1] / 1e8, 3), f"approximately {mix[1]}% of the year's sales"]],
        "groups_basis": f"{fl(y)} sales by type of customer ({k10})"})


BUY = ("The Company repurchased a total of {n} million shares of its common stock under its publicly announced share repurchase program during the year ended December 31, {y}, at an average price per "
       "share of ${px}")
NODIV = "no cash dividends have been declared since that time, and the Company does not anticipate paying any cash dividends in the foreseeable future"
for y, n, px, mix in ((2017, "9.3", "233.57", (58, 42)), (2018, "6.1", "282.80", (57, 43)), (2019, "3.9", "369.55", (56, 44)), (2020, "4.8", "431.93", (59, 41))):
    vint(y, f"no dividend; {n} million shares repurchased in {y} at an average of ${px}", [BUY.format(n=n, y=y, px=px), NODIV], mix)

# ── the quarterly prints: the earnings releases (8-K item 2.02), each figure against the year-ago quarter as the same release shows it ──
NEXT = {1: "Q2 FY{f} print (late July)", 2: "Q3 FY{f} print (late October)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (late April)"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def prt(sid, acc, q, fy, comps, prior, buy, left, day_, raised=None, more="", eps_note=None, om_note=None, comps_note=None, fy_comps=None, stores=None, mexico=None, quotes=()):
    """buy: (million shares, average price, million dollars); left: the amount left, in the release's words; raised: a further authorization in the release itself
    (amount, new total); more: a further clause on the return of cash"""
    quarter, acc = f"Q{q} FY{fy % 100:02d}", Z + acc
    p = path(acc, "EX-99.1__*.rows.txt")
    src(sid, acc, f"{quarter} results (8-K item 2.02)" if (q, fy) != (3, 2019) else f"{quarter} results (8-K item 8.01)",
        f"{quarter}: sales, gross profit, operating income, comparable store sales, inventory, diluted EPS" + (", the full year" if q == 4 else "")
        + (", the guide for sales, margins and earnings" if not (fy == 2020 and q < 4) else ", the withdrawal of the 2020 guide" if q == 1 else ""))
    REL[sid] = p
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    n = 4 if q > 1 else 2
    inc = lambda x: row(p, x + r"( ?\(\d\))*", n, after=IS)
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
    word = lambda v: "increased" if v >= 0 else "decreased"
    tail = f", on top of {prior}%" if comps >= 0 and prior >= 0 else f", versus {'an increase' if prior >= 0 else 'a decrease'} of {abs(prior)}%"
    cq = f"Comparable store sales {word(comps)} {abs(comps)}% for the {ORD[q]} quarter ended {QEND[q]}, {fy}{tail} for the same period one year ago."
    sep = "" if q == 4 and fy < 2019 else ","
    bq = (f"During the {ORD[q]} quarter ended {QEND[q]}, {fy}, the Company repurchased {buy[0]} million shares of its common stock{sep} at an average price per share of ${buy[1]}, for a total "
          f"investment of ${buy[2]} million")
    ys_ = [quote(p, cq), quote(p, bq), quote(p, f"the Company had approximately ${left} remaining under its current share repurchase authorization")]
    capital = f"no dividend; {buy[0]} million shares repurchased in the quarter for ${buy[2]} million (${buy[1]} on average), ${left} left under the authorizations on {day_}"
    if raised:
        capital += f", after a further ${raised[0]} billion"
        ys_.append(quote(p, f"by an additional ${raised[0]} billion, raising the aggregate authorization under the program to ${raised[1]} billion"))
    capital += more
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
        cf, cx = (row(p, x, 2, after=r"^Operating activities:")[0] for x in ("Net cash provided by operating activities", "Purchases of property and equipment"))
        cx = -cx
        y, (eps, note), b, t = fl(fy), ONE[fy], str(fy), TAB[fy]
        assert e[2] == eps
        quote(p, f"Comparable store sales increased {fy_comps:.1f}% for the year ended December 31, {fy}")
        st = f"{stores} stores" + (f" in the U.S. and {mexico} in Mexico" if mexico else "")
        quote(p, f"the Company operated {stores} stores in 47 " + (f"U.S. states and {mexico} stores in Mexico" if mexico else "states"))
        d["fy_actual"] = {"fy": fy, "fy_label": y, "eps_normalized": eps, "eps_gaap": e[2], "revenue_usd_b": round(sa[2] / 1e6, 6), "diluted_shares_m": round(sh[2] / 1000, 3),
                          "normalization_note": f"{note}, from the {quarter} release", "op_margin": round(oi[2] / sa[2] * 100, 2),
                          "op_margin_note": f"{y} operating income ${oi[2] / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release)",
                          "gross_margin": round(gp[2] / sa[2] * 100, 2), "sales_growth": pct1(sa[3], sa[2]), "comps_pct": fy_comps, "stores": st, "tax_rate": round(tax[2] / pre[2], 4),
                          "tax_note": f"{y} effective rate: provision ${tax[2] / 1000:,.1f}M / income before income taxes ${pre[2] / 1000:,.1f}M", "other_expense_b": round((oi[2] - pre[2]) / 1e6, 5),
                          "fcf_b": round((cf - cx) / 1e6, 3), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M"}
        assert (t["sales"][b], t["gross"][b], t["opinc"][b], t["eps"][b], t["shares"][b], t["comps"][b], f"{int(t['stores'][b]):,}") == (sa[2], gp[2], oi[2], e[2], sh[2], fy_comps, stores), quarter
        assert t.get("mexico", {}).get(b, 0) == (mexico or 0), quarter
    F["prints"].append(d)


prt("OR95", "18-000066", 4, 2017, 1.3, 4.8, ("1.3", "222.73", 279), "1.59 billion", "February 7, 2018", raised=("1.0", "10.75"), fy_comps=1.4, stores="5,019",
    eps_note="includes a one-time $0.62 from the revaluation of deferred taxes under the December 2017 tax law and $0.15 from the new accounting for the tax benefits of share-based pay",
    quotes=["diluted earnings per common share of $3.52 for the fourth quarter ended December 31, 2017, also includes a one-time $0.62 benefit from the revaluation",
            "diluted earnings per common share of $3.52 for the fourth quarter ended December 31, 2017, includes a $0.15 benefit from the adoption of the new accounting standard",
            "diluted earnings per common share of $12.67 for the year ended December 31, 2017, includes a $0.59 benefit from the revaluation of its deferred income tax liabilities and a $0.50 benefit from "
            "the adoption of the new share-based compensation accounting standard"])
prt("OR96", "18-000096", 1, 2018, 3.4, 0.8, ("2.2", "251.08", 549), "1.08 billion", "April 25, 2018")
prt("OR97", "18-000156", 2, 2018, 4.6, 1.7, ("1.6", "264.38", 416), "618 million", "July 25, 2018", om_note="a year earlier included a $9 million release of legal accruals, about 40 basis points",
    quotes=["The Company’s second quarter 2017 operating income included the benefit of a $9 million reduction in its legal accruals", "increased second quarter 2017 operating margin by 40 basis points"])
prt("OR98", "18-000196", 3, 2018, 3.9, 1.8, ("0.9", "306.22", 285), "396 million", "October 24, 2018")
prt("OR99", "19-000044", 4, 2018, 3.3, 1.3, ("1.4", "338.92", 463), "754 million", "February 6, 2019", fy_comps=3.8, stores="5,219",
    eps_note="compares with $3.52 a year earlier, which included a one-time $0.62 from the revaluation of deferred taxes",
    quotes=["our fourth quarter 2017 results included a one-time $0.62 benefit to diluted earnings per share from the revaluation of the Company’s deferred income tax liabilities"])
prt("OR100", "19-000086", 1, 2019, 3.2, 3.4, ("0.9", "347.09", 322), "680 million", "April 24, 2019")
prt("OR101", "19-000118", 2, 2019, 3.4, 4.6, ("1.6", "366.76", 599), "1.02 billion", "July 24, 2019")
prt("OR102", "19-000146", 3, 2019, 5.0, 3.9, ("1.0", "377.85", 387), "662 million", "October 23, 2019")
prt("OR103", "20-000004", 4, 2019, 4.4, 3.3, ("0.3", "427.33", 125), "1.48 billion", "February 5, 2020", raised=("1.0", "13.75"), fy_comps=4.0, stores="5,439", mexico=21)
LEAP = "as well as sales from Leap Day in the three months ended March 31, 2020"
prt("OR104", "20-000024", 1, 2020, -1.9, 3.2, ("1.5", "386.71", 574), "995 million", "April 22, 2020", more="; repurchases suspended since March 16, 2020",
    comps_note="without the leap day, which total sales include", quotes=[LEAP, "suspended its share repurchase program on March 16, 2020, to conserve liquidity in response to COVID-19",
                                                                         "for the four-week period beginning in the middle of March and through the first two weeks of April, our comparable store sales decreased 13%"])
prt("OR105", "20-000045", 2, 2020, 16.2, 3.4, ("0.2", "417.79", 77), "882 million", "July 29, 2020", more="; repurchases suspended on March 16 and resumed on May 29, 2020",
    quotes=["the Company suspended its share repurchase program on March 16, 2020", "resumed its share repurchase program on May 29, 2020"])
prt("OR106", "20-000056", 3, 2020, 16.9, 5.0, ("1.0", "458.70", 443), "1.16 billion", "October 28, 2020", raised=("1.0", "14.75"))
prt("OR107", "21-000007", 4, 2020, 11.2, 4.4, ("2.2", "451.90", 993), "1.18 billion", "February 10, 2021", raised=("1.0", "15.75"), fy_comps=10.9, stores="5,594", mexico=22)
prt("OR108", "21-000021", 1, 2021, 24.8, -1.9, ("1.5", "450.65", 665), "817 million", "April 28, 2021", comps_note="without the leap day of 2020, which last year's total sales include",
    quotes=[LEAP.replace(" in the", " for the")])
prt("OR109", "21-000042", 2, 2021, 9.9, 16.2, ("0.7", "537.25", 400), "1.80 billion", "July 28, 2021")
prt("OR110", "21-000052", 3, 2021, 6.7, 16.9, ("1.6", "595.96", 943), "786 million", "October 27, 2021")

# ── guides: total revenue in dollars, gross margin, operating margin and EPS for the year; comparable-store ranges and next-quarter figures are shown and drive nothing ──


def guide(sid, fy, doc, quotes, **kw):
    F["guides"].append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(REL[sid], s) for s in quotes], **kw})


def table(sid, fy, doc, nq):
    """the guidance table of a release: the year's column of each row (its last range); the quarter's for EPS and comparable store sales, where one is given (none in 2021)"""
    p = REL[sid]
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    i0 = next(i for i, x in enumerate(lines) if re.search(r"The table below outlines the Company['’]s (updated )?guidance for selected .* financial data", x))
    blk = lines[i0:i0 + 15]
    assert any(re.search(rf"December 31, {fy}$", x) for x in blk[:4]), (sid, blk[:4])
    RNG = re.compile(r"\$?(-?[\d.]+)(?:%| billion| million)? to \$?(-?[\d.]+)(?:%| billion| million)?")
    two = 2 if nq else 1

    def rng(lab, k=-1, n=1):
        x = next(x for x in blk if re.match(lab + r"( \(\d\))? \|", x))
        CHECK.setdefault(p, []).append(x)
        c = [m for m in (RNG.fullmatch(z.strip()) for z in x.split("|")[1:]) if m]
        assert len(c) == n, (sid, x)
        return [float(c[k][1]), float(c[k][2])]
    assert [x for x in blk if re.search("earnings per share", x, re.I)] == [x for x in blk if x.startswith("Diluted earnings per share (")], sid                 # one EPS range, as reported
    assert any(x.startswith("Total revenue | $") and x.endswith("billion") for x in blk)
    one = lambda v: f"{v:+g}%" if v else "0%"
    pc = lambda r: f"{one(r[0])} to {one(r[1])}"
    cy = rng("Comparable store sales", -1, two)
    if nq:
        eq, cq = rng("Diluted earnings per share", 0, 2), rng("Comparable store sales", 0, 2)
        note = f"{nq} ${eq[0]:.2f}-{eq[1]:.2f}; comparable store sales {pc(cq)} for the quarter and {pc(cy)} for the year"
    else:
        note = f"comparable store sales {pc(cy)} for the year; no figure for the next quarter"
    guide(sid, fy, doc, [], eps_guide=rng("Diluted earnings per share", -1, two), eps_guide_note=note, rev_guide_usd_b=rng("Total revenue"),
          op_margin_guide_pct=rng("Operating income as a percentage of sales"), gross_margin_guide_pct=rng("Gross profit as a percentage of sales"))


for sid, fy, rq, nq in (("OR95", 2018, "Q4 FY17", "Q1"), ("OR96", 2018, "Q1 FY18", "Q2"), ("OR97", 2018, "Q2 FY18", "Q3"), ("OR98", 2018, "Q3 FY18", "Q4"),
                        ("OR99", 2019, "Q4 FY18", "Q1"), ("OR100", 2019, "Q1 FY19", "Q2"), ("OR101", 2019, "Q2 FY19", "Q3"), ("OR102", 2019, "Q3 FY19", "Q4"),
                        ("OR103", 2020, "Q4 FY19", "Q1"), ("OR107", 2021, "Q4 FY20", None), ("OR108", 2021, "Q1 FY21", None), ("OR109", 2021, "Q2 FY21", None), ("OR110", 2021, "Q3 FY21", None)):
    table(sid, fy, f"{rq} release", nq)
WD = "Given the unprecedented and rapidly evolving uncertainty related to COVID-19, the Company is withdrawing all previously issued 2020 guidance."
guide("OR104", 2020, "Q1 FY20 release", [WD], withdrawn=True, fy_words=f"withdrawn: '{WD}'")
NO = ("As previously announced, the Company withdrew all previously issued 2020 guidance, and given the ongoing uncertainty related to COVID-19, the Company is not resuming {}guidance at this time.")
for sid, rq, w in (("OR105", "Q2 FY20", "2020 "), ("OR106", "Q3 FY20", "")):
    guide(sid, 2020, f"{rq} release", [NO.format(w)], withdrawn=True, fy_words=f"withdrawn by the Q1 FY20 release: '{NO.format(w)}'")
F["guides"].sort(key=lambda x: x["published"])

# ── the purchases of Bennett and Mayasa: text only, from the filings that state them ──
src("OR111", Z + "18-000201", "agreement to buy Bennett Auto Supply and additional $1 billion share repurchase authorization, November 13, 2018 (8-K)", "the agreement to buy Bennett Auto Supply; the share repurchase program")
src("OR112", Z + "19-000135", "agreement to buy Mayasa, August 20, 2019 (8-K)", "the agreement to buy Mayoreo de Autopartes y Aceites (Mayasa)")
REL["OR111"], REL["OR112"] = path(Z + "18-000201", "EX-99*.rows.txt"), path(Z + "19-000135", "EX-99*.rows.txt")
for sid, txt, qs in (("OR111", "an agreement, announced on November 13, 2018, to buy the auto parts assets of Bennett Auto Supply, 33 stores in Florida",
                      ["it has entered into a definitive agreement to purchase substantially all of the auto parts related assets of Bennett Auto Supply, Inc.", "operating 33 stores in southern Florida"]),
                     ("OR99", "the 33 Florida stores of Bennett Auto Supply, bought after the close of business on December 31, 2018, and not counted in that year's 5,219 stores",
                      ["we closed this acquisition after the close of business on December 31, 2018",
                       "Ending store count does not include the Bennett Auto Supply, Inc. stores acquired after the close of business on December 31, 2018"]),
                     ("OR112", "an agreement, announced on August 20, 2019, to buy Mayasa, a Mexican parts distributor with 20 stores and five distribution centers",
                      ["it has entered into a definitive stock purchase agreement with the shareholders of Mayoreo de Autopartes y Aceites, S.A. de C.V. (“Mayasa”)",
                       "operates five distribution centers that support 20 company owned stores"]),
                     ("OR103", "Mayasa, the Mexican parts distributor, bought on November 29, 2019", ["we closed on our acquisition of Mayasa Auto Parts on November 29, 2019"])):
    F["deal"].append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(REL[sid], s) for s in qs]})

# ── the share repurchase authorizations between the reports ──
for sid, acc, pat, d, more, tot in (("OR111", None, None, "November 13, 2018", "1 billion", "11.75"), ("OR113", "19-000106", "EX-99*.rows.txt", "May 31, 2019", "1 billion", "12.75"),
                                    ("OR114", "21-000031", "8-K__*.rows.txt", "May 27, 2021", "1.5 billion", "17.25"), ("OR115", "21-000057", "8-K__*.rows.txt", "November 17, 2021", "1.5 billion", "18.75")):
    if acc:
        src(sid, Z + acc, f"additional ${more} share repurchase authorization, {d} (8-K)", "the share repurchase program")
        REL[sid] = path(Z + acc, pat)
    F["capital"].append({"published": SOURCES[sid]["published"], "source": sid, "text": f"no dividend; share repurchase authorizations raised by ${more} to ${tot} billion on {d}",
                         "quotes": [quote(REL[sid], f"by an additional ${more}, raising the aggregate authorization under the program to ${tot} billion")]})

# ── no filing of the range says that a figure is given without the tax law's benefit, and no release but Q1 to Q3 FY20 withdraws or withholds a guide ──
for f in glob.glob(os.path.join(SP, "eightk", "*", "EX-99*.rows.txt")):
    acc = os.path.basename(os.path.dirname(f))
    if not acc.startswith(Z + "17-"):
        assert not re.search(r"adjusted (diluted )?earnings per|excluding the (impact|benefit)", text(f)[0], re.I), f
        assert bool(re.search(r"withdr(aw|ew)", text(f)[0], re.I)) == (acc[11:] in ("20-000024", "20-000045", "20-000056")), f

# ── Yahoo's prices, its one factor after the range undone, against the FY2017 10-K's quarterly high and low closing prices and the 10-Qs' and 10-Ks' average repurchase prices ──
FX = retro_tool.split_factor(chart, END)
assert abs(FX - retro_tool.split_factor(chart, "2009-12-31")) < 1e-9
CHK, W = {}, []
p = K[2017][1]
ln = text(p)[1]
hd = max(i for i, x in enumerate(ln) if re.sub(r"[\s|]+", " ", x).strip() == "High Low High Low")
for k, name in enumerate(("First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter")):
    x = next(x for x in ln[hd:hd + 8] if x.strip().startswith(name))
    CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
    c = [float(t) for t in re.findall(r"\d+\.\d+", x)]
    assert len(c) == 4, x
    for j, yy in enumerate((2017, 2016)):
        q = [PX[d][2] * FX for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == k]
        for lab, got, want in (("high", max(q), c[2 * j]), ("low", min(q), c[2 * j + 1])):
            W.append((round(abs(got - want), 3), f"{yy} Q{k + 1} {lab}", round(got, 2), want))
off_ = [w for w in W if w[0] > 0.011]
print(len(W), "quarterly highs and lows of the close, 2016-2017; off by more than a cent:", off_)
M, NONE = [], []
for f in sorted(glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt"))):
    for x in text(f)[1]:
        x = re.sub(r"\s+", " ", x.replace("\u200b", " "))
        m = re.match(r"(\w+) 1, (20\d\d),? (?:through|to) \1 \d+, \2 \|([ |]*[\d,]+|[ |]*—) \|([ |]*)([\d.]+|—) \|", x)
        if m and "2018" <= m[2] <= "2021":
            mo = f"{m[2]}-{MON.index(m[1]) + 1:02d}"
            if m[5] == "—":
                NONE.append(mo)
                continue
            q = [PX[d] for d in TDAYS if d[:7] == mo]
            assert min(z[1] for z in q) * FX <= float(m[5]) <= max(z[0] for z in q) * FX, x
            M.append(mo)
print(len(M), "months of 2018-2021 with an average repurchase price, each inside the month's range; none bought in", sorted(NONE))
assert not off_ and len(W) == 16 and len(set(M)) == len(M) == 43 and sorted(NONE) == ["2020-04", "2021-04"]
CHK["quarterly high and low prices, 2016-2017 (FY2017 10-K), against the closes"] = f"{len(W)} of {len(W)} within a cent"
CHK["average repurchase prices by month, January 2018 to September 2021 without April 2020 and April 2021, when none was bought (10-Qs and 10-Ks)"] = f"{len(M)} of {len(M)} inside the month's range"
F["price_check_2018_2021_usd"] = CHK

F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["_doc"] += DOC
for k in ("deal", "capital"):
    F[k].sort(key=lambda x: x["published"])
for k in ("prints", "guides", "deal", "history_vintages", "capital", "events"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert dump(cut_back(F)) == dump(OLD)
js = dump(F)
with open(os.path.join(SP, "checklist_orly_2018.json"), "w", encoding="utf-8") as fh:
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
    print({k: x for k, x in v.items() if k in ("published", "eps_normalized", "prev_fy_op_margin", "tax_rate", "other_expense_b", "fcf_b", "prev_fy_comps", "prev_fy_stores")})
for x in F["guides"] + F["deal"] + F["capital"] + F["events"]:
    if x["published"] >= START:
        print(x["published"], x.get("doc", ""), x.get("theme", ""), x.get("eps_guide") or x.get("text") or x.get("fy_words"), x.get("rev_guide_usd_b"), x.get("op_margin_guide_pct"), x.get("eps_guide_note", ""))
