#!/usr/bin/env python3
"""Extend retro/facts/ORLY.json (O'Reilly Automotive, Inc., Nasdaq: ORLY, CIK 898173) with 2022-2026 from the company's own filings.

The committed 2008-2021 sheet is the base: every fact published by 2021-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_orly_2018.py writes, so no earlier fact can change. The new facts are only appended, with gen_orly.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_orly_2022.json. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 898173 <dir>
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 10-Q 10-K

    python3 -I retro/generators/orly/gen_orly_2022.py --filings <dir> [--out retro/facts/ORLY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_orly_2022.json

Every per-share figure stays as its filing prints it: before the 15-for-1 split of June 2025 in filings published before it, after it in the
later ones. The 'splits' record lets the builder put each model on the share basis of its own day.
"""
import copy
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "f856b781672211a4dc7f264009a3a279bb36bdd01ad02fae7ed7da246b77a479"
START, END = "2022-01-01", "2026-12-18"
with open(os.path.join(HERE, "gen_orly.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_orly.py"), "__name__": "gen_orly", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, fl, MON, PX, TDAYS, chart, retro_tool, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "fl", "MON", "PX", "TDAYS", "chart", "retro_tool", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2022-2026 (gen_orly_2022.py) only appends: 'splits' holds the 15-for-1 split of June 2025; each per-share figure and share count stays on the basis its filing prints, and the builder restates "
       "it from the split's effective day; a vintage's 'shares_sources' names the 10-K each year's diluted shares come from.")
NEWKEYS = ("price_check_2022_2026_usd", "splits")
SPLIT = {"effective": "2025-06-10", "ratio": 15}
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "ORLY.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2021-12-31"""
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
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
IS = r"STATEMENTS O(F INCOME)?"                  # the release's statement of income
REL = {}
Z = "0000898173-"

# ── the ten-year tables of the FY2021 to FY2025 10-Ks (now without the share counts, which come from the three-year statements of income) ──
K, TAB = {}, {}
for y, sid, acc in ((2021, "OR116", "22-000012"), (2022, "OR117", "23-000011"), (2023, "OR118", "24-000009"), (2024, "OR119", "25-000008"), (2025, "OR120", "26-000009")):
    src(sid, Z + acc, f"FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y}); the 'why'")
    p = path(Z + acc, "10-K__*.rows.txt")
    K[y] = (sid, p)
    ys = [str(y - k) for k in range(10)]
    assert any(re.sub(r"[\s|\u200b]+", " ", x).strip() == " ".join(["Year ended December 31,"] + ys) for x in text(p)[1]), y
    ten = lambda lab: dict(zip(ys, row(p, lab, 10, after=r"^SELECT INCOME STATEMENT RELATED DATA")))
    TAB[y] = {"sales": ten(r"Sales \(\$\)"), "gross": ten("Gross profit"), "opinc": ten("Operating income"), "eps": ten(r"Earnings per share – assuming dilution \(\$\)( \([a-z]\))*( ?\([a-z]\))*"),
              "comps": ten(r"Percentage increase in comparable store sales [()a-i]+"), "total": ten(r"Total (number of stores at year end|store count) [()a-k]+"),
              "stores": ten(r"(Number of (U\.S\.|domestic) stores at year end|Domestic store count) \([a-k]\)"), "mexico": ten(r"(Number of Mexico stores at year end|Mexico store count) \([a-k]\)"),
              "shares": dict(zip(ys, row(p, "Weighted-average common shares outstanding – assuming dilution", 3)))}
    TAB[y]["canada"] = ten(r"(Number of Canada stores at year end|Canada store count) \([a-k]\)") if y > 2023 else {z: 0.0 for z in ys}
    assert all(TAB[y]["total"][z] == TAB[y]["stores"][z] + TAB[y]["mexico"][z] + TAB[y]["canada"][z] for z in ys), y
V0 = F["history_vintages"][-1]
for k, f8 in (("sales", lambda t: round(t / 1e6, 6)), ("shares", lambda t: round(t / 1000, 3)), ("eps", lambda t: t)):       # no year is restated from one 10-K to the next ...
    old = V0[{"sales": "revenue_usd_b", "shares": "diluted_shares_m", "eps": "eps_gaap"}[k]]
    assert all(f8(TAB[2021][k][z]) == old[z] for z in old if z in TAB[2021][k]), k
for y in (2022, 2023, 2024, 2025):
    for k in TAB[y]:
        for z in TAB[y][k]:
            if z in TAB[y - 1][k]:
                a, b = TAB[y][k][z], TAB[y - 1][k][z]
                if y == 2025 and k == "eps":     # ... but for the split: FY2025's table prints every year after it
                    assert abs(a - b / SPLIT["ratio"]) <= 0.00501, (z, a, b)
                elif y == 2025 and k == "shares":
                    assert abs(a - b * SPLIT["ratio"]) <= 10, (z, a, b)
                else:
                    assert a == b, (y, k, z)
for y, (sid, p) in K.items():                     # no 10-K publishes an adjusted EPS
    assert not re.search(r"adjusted (diluted )?earnings per|adjusted operating income", text(p)[0], re.I), y
CH22 = "a $28 million fourth-quarter charge for a new paid time-off program stays in, as no filing gives the year without it"
CH24 = "a $35 million fourth-quarter charge to self-insurance reserves stays in, as no filing gives the year without it"
ONE = {2021: (31.10, "2021 as reported ($31.10, no item left out)"), 2022: (33.44, f"2022 as reported ($33.44; {CH22})"), 2023: (38.47, "2023 as reported ($38.47, no item left out)"),
       2024: (40.66, f"2024 as reported ($40.66; {CH24})"), 2025: (2.97, "2025 as reported ($2.97, no item left out)")}
OLDER = {int(m[1]): x for x in re.split(r"; (?=20\d\d |no year)", V0["normalization"]) for m in [re.match(r"(20\d\d) ", x)] if m}       # the words of the earlier sheets
assert sorted(OLDER) == list(range(2011, 2021)) and all(x.endswith(")") for x in OLDER.values())
AFTER = {int(z): f"{z} as reported (${v:.2f}, no item left out)" for z, v in TAB[2025]["eps"].items()}            # the FY2025 10-K's own figures, all after the split
AFTER[2017] = (f"2017 as reported (${TAB[2025]['eps']['2017']:.2f}; it includes benefits from the revaluation of deferred taxes under the December 2017 tax law and from the new accounting for share-based pay, "
               "and no filing prints a figure without them)")
AFTER[2022], AFTER[2024] = f"2022 as reported (${TAB[2025]['eps']['2022']:.2f}; {CH22})", f"2024 as reported (${TAB[2025]['eps']['2024']:.2f}; {CH24})"

# ── the themes live in the range, read on each 10-K ──
EVA = "Changes in vehicle technology used by the original equipment manufacturers (“OEM”) on future vehicles, including but not limited to electric, hybrid"
AI25 = ("the increased adoption of artificial intelligence could heighten certain of these risks",
        "designing or acquiring new systems or functionality, including artificial intelligence")


def reads(y):
    """the theme readings of a 10-K, and its risk factors on a live theme as events (the LOW rule; for electric vehicles the COST and PSX one)"""
    sid, p = K[y]
    t, k10 = text(p)[0], f"FY{y} 10-K"
    risk = t[[m.start() for m in re.finditer(r"Item 1A\. Risk Factors", t)][-1]:]
    risk = risk[:risk.index("Unresolved Staff Comments")]
    c = "," if y > 2022 else ""
    comp = ("Online and mobile platforms may allow customers to quickly compare prices and product " + ("assortments" if y == 2021 else "assortment and availability") + " between us and a range of competitors",
            "Some online competitors may have a lower cost structure than we do")
    evq = EVA + f"{c} and internal combustion engines, may result in less frequent repairs, parts lasting longer{c} or elimination of certain repairs."
    assert len(risk) > 15000 and all(x in risk for x in (*comp, evq)), (y, len(risk))
    quote(p, comp[0]), quote(p, comp[1]), quote(p, evq)
    quote(p, f"{'M' if y == 2025 else 'm'}ass merchandisers and online retailers that carry automotive replacement parts, maintenance items{c} and accessories (such as Wal-Mart Stores, Inc. and Amazon.com, Inc.).")
    assert not re.search(r"\bstreaming\b|\bcyclical\b|\brefining\b|crypto|bitcoin|blockchain|GLP-1|obesity|semaglutide|weight-loss", t, re.I), y
    own = quote(p, "continue to grow the functionality and user-friendliness of our digital platforms, including www.OReillyAuto.com" +
                (" and www.FirstCallOnline.com" if y < 2024 else ", www.OReillyPro.com, and our O’Reilly Pro mobile application"))
    F["events"].append({"published": SOURCES[sid]["published"], "source": sid, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": k10, "risk_quote": f"'{comp[0]}' and '{comp[1]}'",
                        "risk_short": f"'{comp[1]}'", "offering": f"it sells online itself and says that it will '{own}'",
                        "offering_short": "its own websites, www.OReillyAuto.com and " + ("www.FirstCallOnline.com" if y < 2024 else "www.OReillyPro.com")})
    F["events"].append({"published": SOURCES[sid]["published"], "source": sid, "theme": "EV", "kind": "ev_company_acknowledged", "doc": k10, "risk_quote": f"'{evq}'"})
    named = len(re.findall(r"artificial intelligence|machine learning|\bAI\b|\bgenerative\b", t))
    assert named == (2 if y == 2025 else 0), (y, named)
    if y == 2025:
        assert all(x in risk for x in map(lambda x: quote(p, x), AI25))
    return {"ECOMMERCE": f"the {k10}'s risk factor names online competitors, and its list of competitors names Amazon.com", "STREAMING": "scoped to television",
            "ENERGY_TRANSITION": "scoped to oil, gas and coal reserves and refining", "EV": f"the {k10}'s risk factor names electric vehicles", "CRYPTO": "scoped to payments and banks",
            "GENAI": "scoped to software, IT services, information and education (the " + k10 +
                     (" names artificial intelligence only in the risks of its own information systems)" if y == 2025 else " does not name artificial intelligence)"),
            "GLP1": f"scoped to food, drink and medical devices (the {k10} names no such drug)"}


def where(us, mx, ca, y):
    """the store count in our words, from the ten-year table"""
    if ca:
        return f"{int(us):,} stores in the U.S. and Puerto Rico, {int(mx)} in Mexico and {int(ca)} in Canada"
    return f"{int(us):,} stores in the U.S.{' and Puerto Rico,' if y > 2022 else ' and'} {int(mx)} in Mexico"


def vint(y, n, px, mix):
    sid, p = K[y]
    t, b, b0, k10 = TAB[y], str(y), str(y - 1), f"FY{y} 10-K"
    ys = [str(k) for k in range(y - 9, y + 1)]
    pre, tax = row(p, "Income before income taxes", 3, big=True), row(p, "Provision for income taxes", 3, big=True)
    assert 0 < t["opinc"][b] - pre[0] < 230000
    cf, cx = row(p, "Net cash provided by operating activities", 3, big=True)[0], -row(p, "Purchases of property and equipment", 3, big=True)[0]
    ca = row(p, "Cash and cash equivalents", 2, big=True)[0]
    s = t["sales"][b]
    assert t["eps"][b] == ONE[y][0]
    # diluted shares: the table no longer prints them, so each year comes from the latest 10-K whose statement of income reports it, on that 10-K's share basis
    prev = F["history_vintages"][-1]
    sh, ss = {}, {}
    for z in ys:
        if z in t["shares"]:
            sh[z], ss[z] = round(t["shares"][z] / 1000, 3), sid
        else:
            sh[z], ss[z] = prev["diluted_shares_m"][z], prev.get("shares_sources", {}).get(z, prev["sources"][0])
    assert set(ss.values()) <= {"OR94", *(K[z][0] for z in K if z <= y)}, ss
    hc = "Both the DIY and professional service provider portions of our business are highly competitive, particularly in the more densely populated areas that we serve."
    nd = ("Although demand for many of our products is primarily non-discretionary in nature and tend to be purchased by consumers out of necessity, our sales are impacted by constraints on the economic "
          "health of our customers.")
    whytxt = "; ".join(f"'{quote(p, x)}'" for x in (hc, nd))
    quote(p, f"In {y}, we derived approximately {mix[0]}% of our sales from our DIY customers and approximately {mix[1]}% of our sales from our professional service provider customers.")
    c = "," if y > 2022 else ""
    assert re.search(f"specialty retailers? of automotive aftermarket parts, tools, supplies, equipment{c} and accessories", text(p)[0]), y
    a_, b_ = row(p, "Shares repurchased", 2), row(p, "Average price per share", 2)
    assert (f"{a_[0] / 1000:.1f}", f"{b_[0]:,.2f}") == (n, px), (y, a_, b_)
    notes = AFTER if y == 2025 else {**OLDER, **{z: ONE[z][1] for z in ONE}}
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted({v for v in ss.values() if v != sid}, key=lambda i: int(i[2:])), "company": NAME, "exchange": "Nasdaq", "fy_label": fl(y),
        "why": f"O'Reilly: {whytxt} (the {k10}'s own words): an auto parts chain that sells to vehicle owners and to repair shops; no disruption theme is live for it", "theme_reads": reads(y),
        "eps_gaap": {k: t["eps"][k] for k in ys}, "eps_normalized": {k: t["eps"][k] for k in ys}, "eps_sources": {k: sid for k in ys}, "revenue_usd_b": {k: round(t["sales"][k] / 1e6, 6) for k in ys},
        "diluted_shares_m": sh, "shares_sources": ss,
        "normalization": "; ".join(["diluted EPS from the 10-K's ten-year table" + (", every year after the 15-for-1 split of June 2025" if y == 2025 else "")] +
                                   [notes[z] for z in sorted(notes) if str(z) in ys]) + "; no year is excluded", "pe_window_start": None,
        "prev_fy_op_margin": round(t["opinc"][b] / s * 100, 2), "prev_fy_op_margin_note": f"{fl(y)} operating income ${t['opinc'][b] / 1000:,.1f}M / sales ${s / 1000:,.1f}M ({k10})",
        "prev_fy_gross_margin": round(t["gross"][b] / s * 100, 2), "prev_fy_sales_growth": pct1(t["sales"][b0], s), "prev_fy_comps": t["comps"][b],
        "prev_fy_stores": where(t["stores"][b], t["mexico"][b], t["canada"][b], y), "tax_rate": round(tax[0] / pre[0], 4),
        "tax_note": f"{fl(y)} effective rate: provision ${tax[0] / 1000:,.1f}M / income before income taxes ${pre[0] / 1000:,.1f}M ({k10})",
        "other_expense_b": round((t["opinc"][b] - pre[0]) / 1e6, 5),
        "other_expense_note": f"{fl(y)} operating income less income before income taxes, as reported: interest and other items, net ({k10})",
        "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl(y), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M",
        "cash_b": round(ca / 1e6, 4), "cash_return_text": f"no dividend; {n} million shares repurchased in {y} at an average of ${px}", "capital_quotes": [quote(p, NODIV)],
        "business_line": "specialty retailer of automotive aftermarket parts, tools, supplies, equipment and accessories",
        "groups": [["Do-it-yourself customers", round(s * mix[0] / 1e8, 3), f"approximately {mix[0]}% of the year's sales"],
                   ["Professional service providers", round(s * mix[1] / 1e8, 3), f"approximately {mix[1]}% of the year's sales"]],
        "groups_basis": f"{fl(y)} sales by type of customer ({k10})"})


NODIV = "no cash dividends have been declared since that time, and the Company does not anticipate paying any cash dividends in the foreseeable future"
for y, n, px, mix in ((2021, "4.5", "545.78", (59, 41)), (2022, "5.0", "661.66", (56, 44)), (2023, "3.6", "883.13", (53, 47)), (2024, "1.9", "1,072.47", (52, 48)), (2025, "22.7", "92.26", (50, 50))):
    vint(y, n, px, mix)

# ── the quarterly prints: the earnings releases (8-K item 2.02), each figure against the year-ago quarter as the same release shows it ──
NEXT = {1: "Q2 FY{f} print (late July)", 2: "Q3 FY{f} print (late October)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (late April)"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def prt(sid, acc, q, fy, comps, prior, buy, left, day_, eps_note=None, om_note=None, comps_note=None, fy_comps=None, stores=None, quotes=()):
    """buy: (million shares, average price, dollars in the release's words); left: the amount left, in the release's words; stores: (the release's words, ours)"""
    quarter, acc = f"Q{q} FY{fy % 100:02d}", Z + acc
    p = path(acc, "EX-99.2__*.rows.txt" if (q, fy) == (2, 2023) else "EX-99*.rows.txt")
    src(sid, acc, f"{quarter} results (8-K item 2.02)",
        f"{quarter}: sales, gross profit, operating income, comparable store sales, inventory, diluted EPS" + (", the full year" if q == 4 else "")
        + ", the guide for sales, margins and earnings")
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
    bq = (f"During the {ORD[q]} quarter ended {QEND[q]}, {fy}, the Company repurchased {buy[0]} million shares of its common stock, at an average price per share of ${buy[1]}, for a total "
          f"investment of ${buy[2]}")
    ys_ = [quote(p, cq), quote(p, bq), quote(p, f"the Company had approximately ${left} remaining under its current share repurchase authorization")]
    capital = f"no dividend; {buy[0]} million shares repurchased in the quarter for ${buy[2]} (${buy[1]} on average), ${left} left under the authorizations on {day_}"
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
        quote(p, f"Comparable store{'s' if fy == 2021 else ''} sales increased {fy_comps:.1f}% for the year ended December 31, {fy}")
        quote(p, f"the Company operated {stores[0]}")
        st = stores[1]
        d["fy_actual"] = {"fy": fy, "fy_label": y, "eps_normalized": eps, "eps_gaap": e[2], "revenue_usd_b": round(sa[2] / 1e6, 6), "diluted_shares_m": round(sh[2] / 1000, 3),
                          "normalization_note": f"{note}, from the {quarter} release", "op_margin": round(oi[2] / sa[2] * 100, 2),
                          "op_margin_note": f"{y} operating income ${oi[2] / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release)",
                          "gross_margin": round(gp[2] / sa[2] * 100, 2), "sales_growth": pct1(sa[3], sa[2]), "comps_pct": fy_comps, "stores": st, "tax_rate": round(tax[2] / pre[2], 4),
                          "tax_note": f"{y} effective rate: provision ${tax[2] / 1000:,.1f}M / income before income taxes ${pre[2] / 1000:,.1f}M", "other_expense_b": round((oi[2] - pre[2]) / 1e6, 5),
                          "fcf_b": round((cf - cx) / 1e6, 3), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M"}
        assert (t["sales"][b], t["gross"][b], t["opinc"][b], t["eps"][b], t["shares"][b], t["comps"][b]) == (sa[2], gp[2], oi[2], e[2], sh[2], fy_comps), quarter
        assert f"{int(t['total'][b]):,} stores" in st or f"{int(t['stores'][b]):,} stores" in st, quarter
    F["prints"].append(d)


L21 = "as well as sales from Leap Day for the year ended December 31, 2020"
L24 = "as well as sales from Leap Day in the {} months ended {}, 2024"
SPQ = "The Company completed a 15-for-1 forward stock split on June 10, 2025"
prt("OR121", "22-000008", 4, 2021, 14.5, 11.2, ("0.7", "637.15", "469 million"), "1.79 billion", "February 9, 2022", fy_comps=13.3,
    stores=("5,759 stores in 47 U.S. states and 25 stores in Mexico", "5,759 stores in the U.S. and 25 in Mexico"), quotes=[L21])
prt("OR122", "22-000020", 1, 2022, 4.8, 24.8, ("1.2", "664.15", "775 million"), "1.12 billion", "April 27, 2022")
prt("OR123", "22-000034", 2, 2022, 4.3, 9.9, ("2.2", "620.27", "1.38 billion"), "1.09 billion", "July 27, 2022")
prt("OR124", "22-000046", 3, 2022, 7.6, 6.7, ("1.0", "683.09", "710 million"), "483 million", "October 26, 2022")
prt("OR125", "23-000008", 4, 2022, 9.0, 14.5, ("0.5", "786.19", "421 million"), "1.37 billion", "February 8, 2023", fy_comps=6.4,
    stores=("5,929 stores in 47 U.S. states and 42 stores in Mexico", "5,929 stores in the U.S. and 42 in Mexico"),
    om_note="includes a $28 million charge for a new paid time-off program, about 77 basis points",
    quotes=["we recognized a $28 million SG&A charge in the fourth quarter, resulting from our transition to an enhanced paid time-off program"])
prt("OR126", "23-000025", 1, 2023, 10.8, 4.8, ("1.4", "819.06", "1.11 billion"), "475 million", "April 26, 2023")
prt("OR127", "23-000041", 2, 2023, 9.0, 4.3, ("0.8", "904.37", "680 million"), "1.81 billion", "July 26, 2023")
prt("OR128", "23-000055", 3, 2023, 8.7, 7.6, ("0.9", "938.11", "800 million"), "712 million", "October 25, 2023")
prt("OR129", "24-000006", 4, 2023, 3.4, 9.0, ("0.6", "922.86", "560 million"), "2.47 billion", "February 7, 2024", fy_comps=7.9,
    stores=("6,157 stores across 48 U.S. states, Puerto Rico, and Mexico", "6,157 stores in the U.S., Puerto Rico and Mexico"))
prt("OR130", "24-000019", 1, 2024, 3.4, 10.8, ("0.3", "1,029.24", "270 million"), "2.22 billion", "April 24, 2024", comps_note="without the leap day, which total sales include", quotes=[L24.format("three", "March 31")])
prt("OR131", "24-000032", 2, 2024, 2.3, 9.0, ("0.8", "1,012.14", "794 million"), "1.28 billion", "July 24, 2024")
prt("OR132", "24-000040", 3, 2024, 1.5, 8.7, ("0.5", "1,084.28", "541 million"), "898 million", "October 23, 2024")
prt("OR133", "25-000005", 4, 2024, 4.4, 3.4, ("0.4", "1,207.43", "472 million"), "2.31 billion", "February 5, 2025", fy_comps=2.9,
    stores=("6,378 stores across 48 U.S. states, Puerto Rico, Mexico, and Canada", "6,378 stores in the U.S., Puerto Rico, Mexico and Canada"),
    om_note="includes a $35 million charge to self-insurance reserves, about 85 basis points",
    quotes=["SG&A expenses for the fourth quarter included a charge of $35 million to adjust reserves relating to our self-insurance liabilities for historic auto liability claims"])
prt("OR134", "25-000026", 1, 2025, 3.6, 3.4, ("0.4", "1,297.15", "559 million"), "1.81 billion", "April 23, 2025", comps_note="without the leap day of 2024, which last year's total sales include")
prt("OR135", "25-000046", 2, 2025, 4.1, 2.3, ("6.8", "90.71", "617 million"), "1.16 billion", "July 23, 2025", quotes=[SPQ])
prt("OR136", "25-000055", 3, 2025, 5.6, 1.5, ("4.3", "98.08", "420 million"), "820 million", "October 22, 2025", quotes=[SPQ])
prt("OR137", "26-000006", 4, 2025, 5.6, 4.4, ("5.2", "96.69", "500 million"), "2.26 billion", "February 4, 2026", fy_comps=4.7,
    stores=("6,585 stores across 48 U.S. states, Puerto Rico, Mexico, and Canada", "6,585 stores in the U.S., Puerto Rico, Mexico and Canada"), quotes=[SPQ])
prt("OR138", "26-000024", 1, 2026, 8.1, 3.6, ("10.0", "92.45", "923 million"), "1.14 billion", "April 29, 2026")
prt("OR139", "26-000042", 2, 2026, 6.0, 4.1, ("16.7", "90.40", "1.51 billion"), "1.33 billion", "July 29, 2026")
prt("OR140", "26-000050", 3, 2026, 7.2, 5.6, ("11.8", "87.34", "1.03 billion"), "727 million", "October 28, 2026",
    om_note="includes a $39 million benefit from tariff refunds, about 76 basis points", quotes=["coupled with a $39 million benefit from tariff refunds received during the third quarter"])
for q, usd in (("Q4 FY22", 28), ("Q4 FY24", 35), ("Q3 FY26", 39)):                  # the basis points named in the notes, from the raw sales
    d = next(x for x in F["prints"] if x["quarter"] == q)
    assert f"about {usd * 1e3 / d['raw']['sales_k'] * 1e4:.0f} basis points" in d["op_margin_note"], q

# ── guides: total revenue in dollars, gross margin, operating margin and EPS for the year; comparable-store ranges and next-quarter figures are shown and drive nothing ──


def guide(sid, fy, doc, quotes, **kw):
    F["guides"].append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(REL[sid], s) for s in quotes], **kw})


def table(sid, fy, doc, nq):
    """the guidance table of a release: the year's column of each row (its last range); the quarter's for EPS and comparable store sales, where one is given (none from 2021 on)"""
    p = REL[sid]
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    i0 = next(i for i, x in enumerate(lines) if re.search(r"The table below outlines the Company['’]s (updated |unchanged )?guidance for selected .* financial data", x))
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


RQ = [(f"OR{121 + i}", (2021 + (i + 3) // 4, (i + 3) % 4 + 1)) for i in range(20)]                              # OR121 = Q4 FY21 ... OR140 = Q3 FY26
for sid, (fy, q) in RQ:
    assert next(x for x in F["prints"] if x["source"] == sid)["quarter"] == f"Q{q} {fl(fy)}", sid
    table(sid, fy + (q == 4), f"Q{q} {fl(fy)} release", None)
F["guides"].sort(key=lambda x: x["published"])

# ── the purchase of Groupe Del Vasto and the stock split: text only, from the filings that state them; the split also restates per-share figures from its effective day ──
src("OR141", Z + "23-000067", "agreement to buy Groupe Del Vasto, December 18, 2023 (8-K)", "the agreement to buy Groupe Del Vasto (Vast-Auto)")
src("OR142", Z + "25-000010", "15-for-1 stock split approved by the board, March 13, 2025 (8-K)", "the 15-for-1 split of June 10, 2025: ratio, record date, first day of trading after it")
src("OR143", Z + "25-000033", "annual meeting of May 15, 2025 (8-K)", "the shareholders' approval of the additional shares for the 15-for-1 split")
REL["OR141"], REL["OR142"], REL["OR143"] = path(Z + "23-000067", "EX-99*.rows.txt"), path(Z + "25-000010", "8-K__*.rows.txt"), path(Z + "25-000033", "8-K__*.rows.txt")
for sid, txt, qs in (("OR141", "an agreement, announced on December 18, 2023, to buy Groupe Del Vasto (Vast-Auto), a parts supplier in Eastern Canada with 23 stores and two distribution centers",
                      ["it has entered into a definitive stock purchase agreement with the shareholders of Groupe Del Vasto, headquartered in Montreal, Quebec, Canada",
                       "Vast-Auto operates two distribution centers and six satellite warehouses that support a network of 23 company-owned stores"]),
                     ("OR129", "Groupe Del Vasto (Vast-Auto), the Canadian parts supplier, bought in January 2024; the guide includes it and puts its dilution of the operating margin at about 15 basis points",
                      ["The Company closed on its previously announced Canadian acquisition of Groupe Del Vasto in January of 2024.", "an estimated 15 basis point dilution to operating income as a percentage of sales"]),
                     ("OR142", "a 15-for-1 stock split, approved by the board on March 12, 2025, that still needs the shareholders' approval of more authorized shares",
                      ["approved a 15-for-1 split of the Company’s common stock to be effected in the form of a one-time special stock dividend", "Shares of common stock are expected to begin trading on a "
                       "post-split basis at the market open on June 10, 2025."]),
                     ("OR143", "the 15-for-1 stock split, for which shareholders approved the additional shares on May 15, 2025, with trading on the new basis from June 10, 2025",
                      ["shareholders approved and adopted an amendment", "Shares of the Company’s common stock are expected to begin trading on a post-split basis at the market open on June 10, 2025."]),
                     ("OR135", "the 15-for-1 stock split completed on June 10, 2025", [SPQ])):
    F["deal"].append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(REL[sid], s) for s in qs]})
F["splits"] = [{"published": SOURCES["OR142"]["published"], "source": "OR142", **SPLIT, "label": "15-for-1", "quote": quote(REL["OR142"], "approved a 15-for-1 split of the Company’s common stock")}]

# ── the share repurchase authorizations between the reports ──
for sid, acc, d, more, tot in (("OR144", "22-000024", "May 16, 2022", "1.5 billion", "20.25"), ("OR145", "22-000051", "November 15, 2022", "1.5 billion", "21.75"),
                               ("OR146", "23-000031", "May 23, 2023", "2.0 billion", "23.75"), ("OR147", "23-000061", "November 16, 2023", "2.0 billion", "25.75"),
                               ("OR148", "24-000046", "November 22, 2024", "2.0 billion", "27.75"), ("OR149", "25-000060", "November 18, 2025", "2.0 billion", "29.75"),
                               ("OR150", "26-000033", "June 1, 2026", "2.0 billion", "31.75")):
    src(sid, Z + acc, f"additional ${more} share repurchase authorization, {d} (8-K)", "the share repurchase program")
    REL[sid] = path(Z + acc, "8-K__*.rows.txt")
    F["capital"].append({"published": SOURCES[sid]["published"], "source": sid, "text": f"no dividend; share repurchase authorizations raised by ${more} to ${tot} billion on {d}",
                         "quotes": [quote(REL[sid], f"by an additional ${more}, raising the aggregate authorization under the program to ${tot} billion")]})

# ── no release of the range gives an adjusted EPS, and none withdraws or withholds a guide ──
for f in glob.glob(os.path.join(SP, "eightk", "*", "EX-99*.rows.txt")):
    assert not re.search(r"adjusted (diluted )?earnings per|excluding the (impact|benefit)|withdr(aw|ew)", text(f)[0], re.I), f

# ── Yahoo's prices against the 10-Qs' and 10-Ks' monthly average repurchase prices, on the share basis of each filing's day: times 15 before the split, as they are after it ──
FX = retro_tool.split_factor(chart, "2025-06-09")
assert FX == SPLIT["ratio"] and retro_tool.split_factor(chart, SPLIT["effective"]) == 1
CHK, M, NONE = {}, {}, []
for f in sorted(glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt"))):
    day = g["pub"](os.path.basename(os.path.dirname(f)))[0]
    fx = FX if day < SPLIT["effective"] else 1
    for x in text(f)[1]:
        x = re.sub(r"\s+", " ", x.replace("\u200b", " "))
        m = re.match(r"(\w+) 1, (20\d\d),? (?:through|to) \1 \d+, \2,? \|([ |]*[\d,]+|[ |]*—) \|([ |$]*)([\d.,]+|—) \|", x)
        if m:
            mo = f"{m[2]}-{MON.index(m[1]) + 1:02d}"
            if m[5] == "—":
                NONE.append(mo)
                continue
            q, v = [PX[d] for d in TDAYS if d[:7] == mo], float(m[5].replace(",", ""))
            assert min(z[1] for z in q) * fx <= v <= max(z[0] for z in q) * fx, (x, min(z[1] for z in q) * fx, max(z[0] for z in q) * fx)
            assert mo not in M, mo
            M[mo] = (fx, v)
print(len(M), "months with an average repurchase price, each inside the month's range:", min(M), "to", max(M), "none bought in", sorted(NONE))
print({m: M[m] for m in sorted(M) if "2025-02" < m < "2025-08"})
for sid, a, b, fx in (("OR134", "2025-04-01", "2025-04-23", FX), ("OR135", "2025-07-01", "2025-07-23", 1)):        # the purchases after the quarter, on each release's own basis: both sides of the split
    v = float(re.search(r"through the date of this release, the Company repurchased an additional [\d.]+ million shares of its common stock, at an average price per share of \$([\d,.]+),", text(REL[sid])[0])[1].replace(",", ""))
    q = [PX[d] for d in TDAYS if a <= d <= b]
    assert min(z[1] for z in q) * fx <= v <= max(z[0] for z in q) * fx, (sid, v)
want = {f"{y}-{m:02d}" for y in range(2021, 2027) for m in range(1, 13) if "2021-10" <= f"{y}-{m:02d}" <= "2026-09"}
assert set(M) | set(NONE) == want and not set(M) & set(NONE), sorted(want - set(M) - set(NONE))
CHK["average repurchase prices by month, October 2021 to September 2026 (10-Qs and 10-Ks), before the split of 2025-06-10 against Yahoo's series times 15"] = f"{len(M)} of {len(M)} inside the month's range"
F["price_check_2022_2026_usd"] = CHK

F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["_doc"] += DOC
for k in ("deal", "capital"):
    F[k].sort(key=lambda x: x["published"])
for k in ("prints", "guides", "deal", "history_vintages", "capital", "events"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert dump(cut_back(F)) == dump(OLD)
js = dump(F)
with open(os.path.join(SP, "checklist_orly_2022.json"), "w", encoding="utf-8") as fh:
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
for v in F["history_vintages"][-5:]:
    print({k: x for k, x in v.items() if k in ("published", "eps_normalized", "prev_fy_op_margin", "tax_rate", "other_expense_b", "fcf_b", "prev_fy_comps", "prev_fy_stores")})
for x in F["guides"] + F["deal"] + F["capital"] + F["events"]:
    if x["published"] >= START:
        print(x["published"], x.get("doc", ""), x.get("theme", ""), x.get("eps_guide") or x.get("text") or x.get("fy_words"), x.get("rev_guide_usd_b"), x.get("op_margin_guide_pct"), x.get("eps_guide_note", ""))
