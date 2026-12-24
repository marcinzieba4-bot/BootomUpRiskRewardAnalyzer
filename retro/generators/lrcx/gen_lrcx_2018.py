#!/usr/bin/env python3
"""
Extend retro/facts/LRCX.json (Lam Research Corporation, Nasdaq: LRCX, CIK 707549) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "LRCX 2018-2021"). The constants and readers are gen_lrcx.py's own, the row readers gen_lrcx_2010.py's, taken from their source.

    python3 retro/tools/edgar.py index 707549 DIR
    python3 retro/tools/edgar.py fetch 707549 DIR --from 2017-10-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/lrcx/gen_lrcx_2018.py DIR     # -> retro/facts/LRCX.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_lrcx_2014.py writes. Every figure is read
from its own row by label, every quotation is asserted word for word. Asserted: the printed margins; each year-ago and prior-quarter column against that
quarter's own release; each reconciliation item by item, for margins and for net income; each 10-Q against its release; the quarters add to the year; each
full year agrees between the release and the 10-K; the 10-Ks repeat the earlier years; regions add to revenue; the one-off test of FY2018-FY2021; the
FY2018 10-K's quarterly price ranges, and the average prices paid for shares in the 10-Ks and 10-Qs after it, against Yahoo's. Only filings dated to 2021-12-31 are read.

Margins and EPS are under U.S. GAAP for both quarters compared: the company's 'non-GAAP' figures leave out the amortization of acquired intangible assets
and of the notes' discounts, which recur. Its full-year non-GAAP EPS (FY2018's is the last printed) leaves out the same, so it is not used.
Fiscal 2019 is the first year under ASC 606, adopted without restating earlier years.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_lrcx.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_lrcx_2010.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_lrcx.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "00938e9ff15ff801075020d7324b401989cde5632bc725fd167faa62fd1b76cb"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
R8 = "results (8-K)"
VINT = "history vintage; the business, industry and dividend sentences"
SRC = {
    "LR97": ("0000707549-18-000010", REL, f"Q2 FY18 {R8}", "the Q2 FY18 print and the revenue guide for the March 2018 quarter"),
    "LR98": ("0000707549-18-000058", REL, "Form 8-K of March 6, 2018", "the quarterly dividend of $1.10 and the further $2 billion repurchase authorization"),
    "LR99": ("0000707549-18-000077", REL, f"Q3 FY18 {R8}", "the Q3 FY18 print and the revenue guide for the June 2018 quarter"),
    "LR100": ("0000707549-18-000108", REL, f"Q4 and full-year FY18 {R8}", "the Q4 FY18 print, the FY2018 figures and the revenue guide for the September 2018 quarter"),
    "LR101": ("0000707549-18-000115", TK, "FY2018 Form 10-K", f"the FY2018 {VINT}"),
    "LR102": ("0000707549-18-000122", REL, f"Q1 FY19 {R8}", "the Q1 FY19 print and the revenue guide for the December 2018 quarter"),
    "LR103": ("0000707549-18-000125", TQ, "Q1 FY19 Form 10-Q", "the adoption of ASC 606 and the September 2018 quarter's revenue without it"),
    "LR104": ("0000707549-19-000004", REL, f"Q2 FY19 {R8}", "the Q2 FY19 print and the revenue guide for the March 2019 quarter"),
    "LR105": ("0000707549-19-000004", ("eightk", "EX-99.2__*"), "Form 8-K of January 23, 2019, exhibit 99.2", "the $5 billion repurchase authorization"),
    "LR106": ("0001193125-19-062282", K8, "Form 8-K of March 4, 2019", "the $2.5 billion of senior notes due 2026, 2029 and 2049"),
    "LR107": ("0000707549-19-000066", REL, f"Q3 FY19 {R8}", "the Q3 FY19 print and the revenue guide for the June 2019 quarter"),
    "LR108": ("0000707549-19-000117", REL, f"Q4 and full-year FY19 {R8}", "the Q4 FY19 print, the FY2019 figures and the revenue guide for the September 2019 quarter"),
    "LR109": ("0000707549-19-000124", TK, "FY2019 Form 10-K", f"the FY2019 {VINT}"),
    "LR110": ("0000707549-19-000153", REL, "Form 8-K of October 4, 2019", "the quarterly dividend of $1.15"),
    "LR111": ("0000707549-19-000159", REL, f"Q1 FY20 {R8}", "the Q1 FY20 print and the revenue guide for the December 2019 quarter"),
    "LR112": ("0000707549-20-000011", REL, f"Q2 FY20 {R8}", "the Q2 FY20 print and the revenue guide for the March 2020 quarter"),
    "LR113": ("0000707549-20-000065", REL, "Form 8-K of March 17, 2020 (Item 7.01)", "the withdrawn guide for the March 2020 quarter"),
    "LR114": ("0000707549-20-000066", K8, "Form 8-K of March 17, 2020 (Item 2.03)", "the $1.25 billion borrowed under the credit agreement"),
    "LR115": ("0000707549-20-000077", REL, f"Q3 FY20 {R8}", "the Q3 FY20 print"),
    "LR116": ("0001193125-20-133380", K8, "Form 8-K of May 5, 2020", "the $2 billion of senior notes due 2030, 2050 and 2060"),
    "LR117": ("0000707549-20-000119", REL, f"Q4 and full-year FY20 {R8}", "the Q4 FY20 print, the FY2020 figures and the revenue guide for the September 2020 quarter"),
    "LR118": ("0000707549-20-000138", TK, "FY2020 Form 10-K", f"the FY2020 {VINT}"),
    "LR119": ("0000707549-20-000158", REL, "Form 8-K of October 2, 2020", "the quarterly dividend of $1.30"),
    "LR120": ("0000707549-20-000167", REL, f"Q1 FY21 {R8}", "the Q1 FY21 print and the revenue guide for the December 2020 quarter"),
    "LR121": ("0000707549-20-000179", REL, "Form 8-K of November 5, 2020", "the $5 billion repurchase authorization"),
    "LR122": ("0000707549-21-000010", REL, f"Q2 FY21 {R8}", "the Q2 FY21 print and the revenue guide for the March 2021 quarter"),
    "LR123": ("0000707549-21-000085", REL, f"Q3 FY21 {R8}", "the Q3 FY21 print and the revenue guide for the June 2021 quarter"),
    "LR124": ("0000707549-21-000124", REL, f"Q4 and full-year FY21 {R8}", "the Q4 FY21 print, the FY2021 figures and the revenue guide for the September 2021 quarter"),
    "LR125": ("0000707549-21-000136", TK, "FY2021 Form 10-K", f"the FY2021 {VINT}"),
    "LR126": ("0000707549-21-000152", REL, f"Q1 FY22 {R8}", "the Q1 FY22 print, the quarterly dividend of $1.50 and the revenue guide for the December 2021 quarter"),
}
# read for the checks only: the 10-Qs repeat their releases
TENQ = {"LR97": "0000707549-18-000016", "LR99": "0000707549-18-000084", "LR102": "0000707549-18-000125", "LR104": "0000707549-19-000008", "LR107": "0000707549-19-000078", "LR111": "0000707549-19-000163", "LR112": "0000707549-20-000020", "LR115": "0000707549-20-000081", "LR120": "0000707549-20-000173", "LR122": "0000707549-21-000017", "LR123": "0000707549-21-000089", "LR126": "0000707549-21-000155"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_lrcx.py (readers)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_lrcx.py (helpers)", "exec"))

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_lrcx_2014.py's sheet"
exec(compile(_part("for sid, (acc, doc, title, supports) in SRC.items():", "# ── each quarter's own figures", _s10), "gen_lrcx_2010.py (dates, rows, reconciliations)", "exec"))

# ── each quarter's own figures ──
L_EPS, L_NI = "Diluted", r"Net (?:\(loss\) )?income(?: \(loss\))?"
A_NI, NI0 = r"^Reconciliation of U\.S\. GAAP Net (?:\(Loss\) )?Income", r"U\.S\. GAAP net (?:\(loss\) )?income(?: \(loss\))?"
L_COOI = OWN_ + r" operating (?:margin|income) as (?:a )?percent(?:age)? of revenue"


def adjusted(sid):
    """(gross margin, operating income, net income items) without the items the release lists, each bridge added up."""
    ni = block(sid, A_NI, NI0, OWN_ + " net income")
    assert sum(x[1] for x in ni[:-1]) == ni[-1][1], (sid, "net income bridge", ni)
    ox = block(sid, A_OI, r"U\.S\. GAAP operating expenses", OWN_ + " operating expenses")
    assert sum(x[1] for x in ox[:-1]) == ox[-1][1], (sid, "operating expenses bridge", ox)
    gm = block(sid, A_OI, r"U\.S\. GAAP gross margin", OWN_ + " gross margin")
    assert sum(x[1] for x in gm[:-1]) == gm[-1][1], (sid, "gross margin bridge", gm)
    o = ints(row(sid, OWN_ + " operating income", A_OI))[0]
    assert gm[-1][1] - ox[-1][1] == o, (sid, "operating income")
    return gm[-1][1], o, ni


Q = {}
for p in sheet["prints"]:
    if p.get("selected_only"):
        continue
    r = p["raw"]
    m_ = re.search(r"shipments \$([\d,]+)M", p["activity_note"])
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_gaap"],
                           ship=int(m_[1].replace(",", "")) if m_ else None, ship_src=None)
PR, NIB = [], {}
NEXT = {1: "Q2 FY{} print (the quarter ends in late December)", 2: "Q3 FY{} print (the quarter ends in late March)",
        3: "Q4 FY{} print (the quarter ends in late June)", 4: "Q1 FY{} print (the quarter ends in late September)"}
REGIONS = ("North America", "Asia Pacific", "United States", "China", "Southeast Asia", "Europe", "Japan", "Korea", "Taiwan")
L_RELOI = r"Operating income as a percent of revenue"


def regions(sid):
    """Revenue by region: the last column of the release's table (shipments stand before it to June 2018)."""
    ls = lines(sid)
    a = next(i for i, x in enumerate(ls) if re.match(r"Region \| (?:Shipments \| )?Revenue$", x))
    v = {}
    for x in ls[a + 1:]:
        c = [y.strip() for y in x.split("|")]
        if c[0] not in REGIONS:
            break
        assert len(c) == ls[a].count("|") + 1, (sid, x)
        check(sid, x)
        v[c[0]] = val(c[-1])
    assert 98 <= sum(v.values()) <= 102 and len(v) == 7, (sid, v)
    return ", ".join(f"{n} {x:.0f}%" for n, x in sorted(v.items(), key=lambda t: -t[1]))


def tax_of(pt, t, ni):
    """The tax line as an expense (the filings print it with either sign)."""
    assert ni in (pt - t, pt + t), (pt, t, ni)
    return t if pt - t == ni else -t


def shares_row(s):
    """The EPS row is labelled 'Diluted' too, above the shares."""
    return ints(row(s, "Diluted", IS_, None, 1))


def shipments(s, q, prev):
    """(this quarter in $ millions or None, the text). No release from September 2018 on gives shipments."""
    t = [x for x in lines(s) if re.match(r"Shipments \| [\d,]{7,} \| ", x)]
    pv = Q[prev]["ship"]
    if not t:
        assert not re.search(r"(?i)\bshipments of|shipments (?:were|totaled)", load(s)), (q, "shipments in another form")
        return None, "the release gives no shipments"
    now, was = [int(x.replace(",", "")) for x in t[0].split(" | ")[1:3]]
    check(s, " | ".join(t[0].split(" | ")[:3]))
    assert abs(was / 1000 - pv) < 0.51, (q, was, pv)
    return now / 1000, f"shipments ${now / 1000:,.0f}M against ${was / 1000:,.0f}M the quarter before"


def add_print(q, s, end, quote, note=None):
    n, y = int(q[1]), 2000 + int(q[-2:])
    c = {k_: ints(row(s, lab, IS_))[:3] for k_, lab in (("sales", L_REV), ("gp", L_GM), ("oi", L_OI), ("rd", L_RD), ("sga", L_SGA), ("ni", L_NI))}
    eps3 = row(s, L_EPS, IS_)[:3]
    me = {k_: v[0] for k_, v in c.items()}
    me.update(source=s, eps=eps3[0], shares=shares_row(s)[0], inv=ints(row(s, "Inventories", BS_))[0])
    prev, old = f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", f"Q{n} FY{(y - 1) % 100:02d}"
    # the release's own year-ago and prior-quarter columns against those quarters' own releases
    for k_ in ("sales", "gp", "oi", "rd", "sga"):
        assert c[k_][1] == Q[prev][k_], (q, prev, k_, c[k_][1], Q[prev][k_])
        assert c[k_][2] == Q[old][k_], (q, old, k_, Q[old][k_], c[k_][2])
    yago = Q[old]
    assert eps3[1:] == [Q[prev]["eps"], yago["eps"]], (q, eps3)
    assert abs(me["ni"] / me["shares"] - me["eps"]) < 0.0051
    g, o, ni = adjusted(s)
    NIB[q] = ni
    assert ni[0][1] == me["ni"] and any(re.search("mortization related to intangible assets", x[0]) for x in ni), q
    me["eps_co"] = row(s, OWN_ + r" net income per diluted share", A_NI)[0]
    for lab, k_ in ((r"Gross margin as a percent of revenue", "gp"), (L_RELOI, "oi")):
        assert abs(row(s, lab, IS_)[0] - me[k_] / me["sales"] * 100) < 0.051, (q, lab)
    co = (g / me["sales"] * 100, o / me["sales"] * 100)
    assert abs(row(s, L_COOI, A_OI)[0] - co[1]) < 0.051, (q, "adjusted margin")
    if s in TENQ:                                  # the 10-Q repeats the release
        fs = glob.glob(os.path.join(DIR, "tenq", TENQ[s], "10-Q__*.rows.txt"))
        assert len(fs) == 1
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        for k_, lab, a_ in (("sales", L_REV, IS_), ("gp", L_GM, IS_), ("oi", L_OI, IS_), ("rd", L_RD, IS_), ("sga", r"Selling, general,? and administrative", IS_), ("ni", L_NI, IS_), ("inv", "Inventories", BS_)):
            assert int(row("Q" + s, lab, a_)[0]) == me[k_], (q, k_, "the 10-Q differs")
        CHECK.pop(FILE.pop("Q" + s), None)
        del SRC["Q" + s]
    me["ship"], ship_text = shipments(s, q, prev)
    Q[q] = me
    r_ = dict(sales_k=me["sales"], sales_prior_k=yago["sales"], sales_prev_q_k=Q[prev]["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=yago["gp"],
              gross_adj_k=me["gp"], gross_adj_prior_k=yago["gp"], op_income_k=me["oi"], op_income_prior_k=yago["oi"], op_adj_k=me["oi"], op_adj_prior_k=yago["oi"],
              rd_k=me["rd"], rd_prior_k=c["rd"][2], sga_k=me["sga"], sga_prior_k=c["sga"][2], inventory_k=me["inv"], inventory_prior_k=yago["inv"])
    m = lambda a_, b_: a_ / b_ * 100
    ox, ox0 = me["rd"] + me["sga"], c["rd"][2] + c["sga"][2]
    gm, gm0, om, om0 = m(me["gp"], me["sales"]), m(yago["gp"], yago["sales"]), m(me["oi"], me["sales"]), m(yago["oi"], yago["sales"])
    sg = pct(yago["sales"], me["sales"])
    mn = (f"margins under U.S. GAAP for both quarters: the company's 'non-GAAP' ones (gross {co[0]:.1f}%, operating {co[1]:.1f}%) leave out the amortization of acquired "
          "intangible assets as well as the items it lists")
    en = (f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(yago['eps'])} a year earlier; the company's non-GAAP {usd(me['eps_co'])} also leaves out the amortization "
          "of the notes' discounts and of acquired intangible assets")
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    if t.hour >= 16:
        rt = f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day"
    else:
        assert (t.hour, t.minute) < (9, 30), (s, "released during the session")
        rt = f"before the open on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET"
    cash = re.search(r"ash and cash equivalents, short-term investments, and restricted cash and investments? balances (?:remained (?:steady|flat) at|(?:increased|decreased)(?: slightly)? to) (\$[\d.]+ [bm]illion)", load(s))
    check(s, cash[0])
    deferred = re.search(r"Deferred revenue (?:at|and)[^.|]*?\$[\d.]+ [bm]illion(?: and \$[\d.]+ million)?", load(s))
    assert (deferred is None) == (end >= "2020-03"), (q, "deferred revenue")          # the releases stop giving it with the March 2020 quarter
    deferred_text = f"'{check(s, deferred[0])}'" if deferred else "the release gives no deferred revenue"
    debt = []
    for x in lines(s):                             # the balance sheet's debt lines; the current portion has its own line from June 2015
        if re.match(r"(?:Current portion of|Long-term debt)[^|]* \|", x):
            lab, v_ = x.split(" | ")[0], x.split(" | ")[1]
            check(s, f"{lab} | {v_}")
            debt.append(f"{lab[0].lower() + lab[1:]} {mil(int(v_.replace(',', '')))}")
    assert len(debt) == 2, (q, debt)
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}", "release_time": rt, "period_end": end,
         "raw": r_, "extra_sources": [yago["source"]], "sales_b": round(me["sales"] / 1e6, 4), "sales_pct": r1(sg), "seq_pct": r1(pct(Q[prev]["sales"], me["sales"])),
         "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
         "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - sg), "inventory_b": round(me["inv"] / 1e6, 4), "inventory_pct": r1(pct(yago["inv"], me["inv"])),
         "inventory_gap_pp": r1(pct(yago["inv"], me["inv"]) - sg), "inventory_note": f"inventories {mil(me['inv'])} against {mil(yago['inv'])} a year earlier",
         "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": yago["eps"], "eps_gaap_prior": yago["eps"], "eps_note": en, "margin_note": mn,
         "sales_note": f"{mil(me['sales'])} against {mil(yago['sales'])} a year earlier and {mil(Q[prev]['sales'])} the quarter before",
         "diluted_shares_m": round(me["shares"] / 1000, 3), "shares_note": None,
         "cash_text": f"cash, short-term investments and restricted cash and investments of {cash[1]}", "debt_note": ", ".join(debt),
         "activity_note": f"{ship_text}; revenue by region: {regions(s)}; {deferred_text}",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"the release: '{need(s, note)}'" if note else None,
         "outlook": need(s, quote), "margin_basis": "gaap"}
    if me["ni"] < 0:                                    # the December 2017 quarter
        p["shares_note"] = f"no potential shares counted in a quarter of loss; the company's non-GAAP count is {row(s, OWN_ + r' number of shares used for per diluted share calculation')[0] / 1000:,.1f}M"
    if me["ship"] is None:
        p["shipments"] = False
    if q in ("Q2 FY19", "Q3 FY19", "Q4 FY19"):          # the year-ago quarter is under the older revenue standard (the Q1 FY19 10-Q)
        p["sales_note"] += f"; this year's revenue is under ASC 606, the year-ago quarter's under ASC 605 ('{A606}', Q1 FY19 10-Q)"
        p["extra_sources"].append("LR103")
    PR.append(p)
    return p


A606 = need("LR103", "prior period amounts are not adjusted and continue to be reported in accordance with the historic accounting under ASC 605")
for a in (
    ("Q2 FY18", "LR97", "2017-12-24", "in 2018 we expect record levels of customer equipment spending and another year of outperformance opportunity for the company"),
    ("Q3 FY18", "LR99", "2018-03-25", "Lam continues to deliver strong performance, again setting new records highlighted by shipments exceeding three billion dollars in the March quarter"),
    ("Q4 FY18", "LR100", "2018-06-24", "Lam’s June quarter results confirmed 2018 as the strongest fiscal year in our history, with over 11 billion dollars in revenues, approximately 18 dollars in non-GAAP diluted "
     "earnings per share and 2.7 billion dollars of cash generated from operations"),
    ("Q1 FY19", "LR102", "2018-09-23", "We are pleased to report September quarter results that modestly exceed expectations and forecast a stronger December quarter sequentially",
     "The deferred revenue and deferred profit at the end of September 2018 are recognized under ASC 606, while the same values as of June 2018 are recognized under ASC 605"),
    ("Q2 FY19", "LR104", "2018-12-23", "While near-term market trends reflect adjustments after a period of tremendous growth in semiconductor demand, I am confident that our focus on Deposition and Etch technology "
     "leadership as well as growth in our installed-base business positions us well for the long term"),
    ("Q3 FY19", "LR107", "2019-03-31", "Lam’s March quarter results demonstrate strong execution in a challenging near-term industry environment"),
    ("Q4 FY19", "LR108", "2019-06-30", "Lam’s June quarter results reflect our strong track record of execution"),
    ("Q1 FY20", "LR111", "2019-09-29", "Lam delivered solid results in the September quarter, highlighted by strong profitability"),
    ("Q2 FY20", "LR112", "2019-12-29", "We are executing at a high level in an improving wafer fabrication equipment environment and building a powerful pipeline of new products to fuel future growth"),
    ("Q3 FY20", "LR115", "2020-03-29", "While there is limited visibility to near-term macroeconomic conditions and industry supply chain recovery, customer demand for our equipment remains strong"),
    ("Q4 FY20", "LR117", "2020-06-28", "Lam delivered strong financial results in the June quarter despite tremendous global health, macroeconomic, and geopolitical uncertainty"),
    ("Q1 FY21", "LR120", "2020-09-27", "Lam generated outstanding results in the September quarter with record revenues and earnings per share"),
    ("Q2 FY21", "LR122", "2020-12-27", "With strong secular demand for semiconductors driving increased wafer fabrication equipment spending, Lam enters 2021 with solid momentum for continued growth and expanded "
     "leadership across our markets"),
    ("Q3 FY21", "LR123", "2021-03-28", "Lam’s growth trajectory continues with record revenue and earnings per share delivered in the March quarter"),
    ("Q4 FY21", "LR124", "2021-06-27", "Lam continued its record performance in the June quarter, capping a fiscal 2021 with more than 45% revenue growth and an increase of over 70% in earnings per share"),
    ("Q1 FY22", "LR126", "2021-09-26", "Driven by strong demand and solid execution, Lam delivered its sixth consecutive quarter of record revenue and earnings per share"),
):
    add_print(*a)
sheet["prints"] += PR

# ── full years ──
FYS = {"LR101": 2018, "LR109": 2019, "LR118": 2020, "LR125": 2021}
QREL = {2018: "LR100", 2019: "LR108", 2020: "LR117", 2021: "LR124"}
SEL5, SH3, IS = {}, {}, {}
SEL = r"^Item 6\. \| Selected Financial Data(?: \(derived.*)?$"
V0 = sheet["history_vintages"][-1]
for s, y in FYS.items():
    if y < 2021:
        e, rv = row(s, "Diluted", SEL, 5), ints(row(s, "Revenue", SEL, 5))
    else:                                # Item 6 is reserved: the three years of the statements of operations
        need(s, "[Reserved]")
        e, rv = row(s, "Diluted", IS_, 3), ints(row(s, "Revenue", IS_, 3))
    SEL5[s] = {y - i: (e[i], rv[i]) for i in range(len(e))}
    d3 = shares_row(s)
    assert len(d3) == 3
    SH3[s] = {y - i: d3[i] / 1000 for i in range(3)}
    g = lambda lab, a_=IS_: ints(row(s, lab, a_, 3))
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    L_TAXL = r"Income tax (?:expense|benefit)(?: \((?:benefit|expense)\))?|Income tax \(expense\) benefit"
    IS[y] = dict(rev=g(L_REV)[0], revp=g(L_REV)[1], gp=g(L_GM)[0], oi=g(L_OI)[0], pt=g(r"Income before income taxes")[0], ni=g(L_NI)[0],
                 ocf=g(r"Net cash provided by operating activities", cf)[0], capex=-g("Capital expenditures and intangible assets", cf)[0])
    x = IS[y]
    x["tax"] = tax_of(x["pt"], g(L_TAXL)[0], x["ni"])
    assert x["rev"] == SEL5[s][y][1] and round(x["ni"] / 1000 / SH3[s][y] + 1e-9, 2) == SEL5[s][y][0], (y, x)
    qs = [f"Q{i} FY{y % 100:02d}" for i in (1, 2, 3, 4)]
    if y == 2018:                       # the first quarter is in the earlier sheet: its net income from the Q2 release's prior-quarter column
        Q["Q1 FY18"]["ni"] = ints(row("LR97", L_NI, IS_))[1]
    assert [sum(Q[z][k_] for z in qs) for k_ in ("sales", "gp", "oi", "ni")] == [x["rev"], x["gp"], x["oi"], x["ni"]], y
    for yy, (e_, r_) in SEL5[s].items():
        for o in [z for z in SEL5 if z != s and yy in SEL5[z]]:
            assert SEL5[o][yy] == (e_, r_), (s, yy)
        if str(yy) in V0["eps_normalized"]:
            assert V0["eps_normalized"][str(yy)] == e_ and round(r_ / 1e6, 6) == V0["revenue_usd_b"][str(yy)], (s, yy)
    f5 = lambda lab: row(QREL[y], lab, IS_, 5)
    rl = dict(rev=int(f5(L_REV)[3]), revp=int(f5(L_REV)[4]), gp=int(f5(L_GM)[3]), oi=int(f5(L_OI)[3]), pt=int(f5(L_PT)[3]), ni=int(f5(L_NI)[3]))
    rl["tax"] = tax_of(rl["pt"], int(f5(L_TAXL)[3]), rl["ni"])
    x["rel"] = dict(rl, eps=f5(L_EPS)[3], sh=shares_row(QREL[y])[3] / 1000)
    assert all(rl[k_] == x[k_] for k_ in rl) and x["rel"]["eps"] == SEL5[s][y][0] and x["rel"]["sh"] == SH3[s][y], (y, rl, x)

# ── the one-off test of each year (retro/README.md, method r2; the PFE measure: after tax, the release's single tax line shared pro rata, amortization aside) ──
RECUR = r"(?i)amortization related to intangible assets|amortization of (?:convertible )?note discounts?"
TAXLINE = r"(?i)net income tax (?:benefit|expense|\(benefit\) expense|expense \(benefit\)) on non-gaap items"
b0 = block("LR97", A_NI, NI0, OWN_ + " net income")
NIB["Q1 FY18"] = [(x[0], x[2], None) for x in b0]
assert NIB["Q1 FY18"][0][1] == Q["Q1 FY18"]["ni"] and sum(x[1] for x in NIB["Q1 FY18"][:-1]) == NIB["Q1 FY18"][-1][1]
TEST, LISTED, SRCY = {}, {}, {v: k_ for k_, v in FYS.items()}
for y in FYS.values():
    pre = post = 0.0
    by = {}
    for i in (1, 2, 3, 4):
        b_all = NIB[f"Q{i} FY{y % 100:02d}"]
        its = [(a_, b_) for a_, b_, _ in b_all[1:-1] if b_]
        tax = sum(b_ for a_, b_ in its if re.fullmatch(TAXLINE, a_))
        direct = [(a_, b_) for a_, b_ in its if re.search(r"(?i)\btax\b", a_) and not re.fullmatch(TAXLINE, a_)]
        one = [(a_, b_) for a_, b_ in its if not re.search(r"(?i)\btax\b", a_) and not re.search(RECUR, a_)]
        rec = sum(b_ for a_, b_ in its if re.search(RECUR, a_))
        o1, d1 = sum(b_ for _, b_ in one), sum(b_ for _, b_ in direct)
        assert o1 + rec + tax + d1 == b_all[-1][1] - b_all[0][1], (y, i)
        for a_, b_ in one + direct:
            by[re.split(r" ?- ?(?:cost of|operating|other|selling|research)", a_)[0]] = by.get(re.split(r" ?- ?(?:cost of|operating|other|selling|research)", a_)[0], 0) + b_
        pre += o1
        post += o1 + d1 + tax * o1 / (o1 + rec)
    ni, sh, e = IS[y]["ni"], SH3[SRCY[y]][y], SEL5[SRCY[y]][y][0]
    TEST[y] = dict(pre=pre, post=post, without=(ni + post) / 1000 / sh, ratio=ni / (ni + post), eps=e)
    LISTED[y] = by
    assert 0.5 < TEST[y]["ratio"] < 2, (y, "a distorted year", TEST[y])
print("one-off test:", {y: {k_: round(v, 3) for k_, v in t.items()} for y, t in TEST.items()})
if "--items" in sys.argv:
    for y, b_ in LISTED.items():
        print(y, b_)
net = lambda v: mil(v) if v >= 0 else f"a net benefit of {mil(-v)}"
tagged = lambda y, w: sum(v for k_, v in LISTED[y].items() if re.search(w, k_))
W_ = {2018: f"the loss on investments above all, and {mil(tagged(2018, 'U.S. tax reform'))} of tax expense on the U.S. tax reform", 2019: f"restructuring, and {mil(tagged(2019, 'U.S. tax reform'))} of tax expense on the U.S. tax reform",
      2020: f"restructuring and the revaluation of deferred compensation, and {mil(tagged(2020, 'court ruling'))} of tax expense on a court ruling", 2021: "product rationalization and the revaluation of deferred compensation"}
ITEMS = dict((2000 + int(x[2:4]), x) for x in re.split(r"; (?=FY\d\d )", V0["normalization"].split("before tax: ", 1)[1]))
assert sorted(ITEMS) == list(range(2010, 2018))
for y, t_ in TEST.items():
    ITEMS[y] = f"FY{y % 100} {net(t_['pre'])}, {W_[y]}"
co18 = row("LR100", OWN_ + r" net income per diluted share", r"^Twelve Months Ended$", 2)
assert co18 == [17.87, 9.98]
CO18 = "the company's own $17.87 for the year also leaves out the amortization of acquired intangible assets and note discounts, so it is not used"
COV = "the company's own full-year figures ($9.98 for FY17 and $17.87 for FY18, in its Q4 releases) also leave out the amortization of acquired intangible assets and note discounts, so they are not used"
margin = lambda a_, b_: round(a_ / b_ * 100 + 0.0, 2)
taxn = lambda y, x: f"FY{y % 100:02d} income tax " + (f"benefit {mil(-x['tax'])}" if x["tax"] < 0 else f"expense {mil(x['tax'])}") + f" / pre-tax {mil(x['pt'])}"
for p in PR:
    if p["q"] == 4:
        y = p["fy"]
        x, yy = IS[y]["rel"], f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": yy, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
                          "normalization_note": f"{yy} GAAP {usd(x['eps'])} (Q4 {yy} release" + (f"; {CO18}" if y == 2018 else "") + ")",
                          "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": taxn(y, x)}

# ── the vintages ──
B_ = "is a global supplier of innovative wafer fabrication equipment and services to the semiconductor industry"
CYQ = "The semiconductor industry is cyclical in nature and has historically experienced periodic downturns and upturns"
DEP = "Our business depends on the capital equipment expenditures of semiconductor manufacturers"
COMP = "The semiconductor capital equipment industry is characterized by rapid change and is highly competitive throughout the world"
SEG = "The Company operates in one reportable business segment"
A18 = "In November 2018, the Board of Directors authorized management to repurchase up to an additional $5.0 billion of Common Stock"
AUTH = {2018: "In March 2018, the Board of Directors authorized the Company to repurchase up to an additional $2.0 billion of Common Stock", 2019: A18, 2020: A18,
        2021: "In November 2020, the Board of Directors authorized management to repurchase up to an additional $5.0 billion of Common Stock"}
DIVQ = {2018: (1.10, "We increased our quarterly dividend throughout the 2018 fiscal year from $0.45 per share to $1.10 per share"),
        2019: (1.10, "During fiscal year 2019, our quarterly dividend was $1.10 per share"),
        2020: (1.15, "During fiscal year 2020, our quarterly dividend was $1.15 per share"),
        2021: (1.30, "During fiscal year 2021, our quarterly dividend declared was $1.30 per share")}
CLOUD = "Demand from cloud computing (the “Cloud”), the Internet of Things (“IoT”), and other markets is driving the need for increasingly powerful and cost-efficient semiconductors"
CLIMATE = "laws or regulations relating to carbon emissions, as well as other laws or regulations imposed in response to climate change concerns"
NCLOUD = 4
ENDS_ = {2017: "2017-06-25", 2018: "2018-06-24", 2019: "2019-06-30", 2020: "2020-06-28", 2021: "2021-06-27"}
DOC = {"LR18": "FY2007 10-K", "LR24": "FY2008 10-K", "LR31": "FY2009 10-K", "LR37": "FY2010 10-K", "LR46": "FY2011 10-K", "LR54": "FY2012 10-K", "LR60": "FY2013 10-K", "LR67": "FY2014 10-K", "LR75": "FY2015 10-K",
       "LR86": "FY2016 10-K", "LR93": "FY2017 10-K", **{s: f"FY{y} 10-K" for s, y in FYS.items()}}
OTHER = {"ECOMMERCE": (r"(?i)e-commerce|\bAmazon\b|online retail", "does not name e-commerce"), "STREAMING": (r"(?i)\bstreaming\b|cord-cutting|pay-TV", "does not name streaming"),
         "ENERGY_TRANSITION": (r"(?i)renewable|fossil|decarboni|carbon (?:emission|dioxide)|climate change|Paris Agreement", "does not name the energy transition"),
         "EV": (r"(?i)electric vehicle|\bEVs?\b|electrif", "does not name electric vehicles"), "CRYPTO": (r"(?i)crypto|blockchain|bitcoin", "does not name crypto assets")}
A19 = f"; revenue from FY19 on is under ASC 606: '{need('LR109', 'prior period amounts are not adjusted and continue to be reported in accordance with the historic accounting under ASC 605')}' (FY2019 10-K)"
LIVE = {"EV": 2019, "CRYPTO": 2020}          # the first vintage that stands when the theme goes live (2020-01-01, 2020-10-21)
for s, y in FYS.items():
    doc, yy = f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [z for z in FYS if FYS[z] <= y]
    eps, rev, sh = dict(V0["eps_normalized"]), dict(V0["revenue_usd_b"]), dict(V0["diluted_shares_m"])
    es, rs, ss = dict(V0["eps_sources"]), dict(V0["revenue_sources"]), dict(V0["shares_sources"])
    for z in known:                     # each year from the latest 10-K that reports it
        for w, (e_, r_) in SEL5[z].items():
            eps[str(w)], es[str(w)], rev[str(w)], rs[str(w)] = e_, z, round(r_ / 1e6, 6), z
        for w, v in SH3[z].items():
            assert str(w) not in V0["diluted_shares_m"] or V0["diluted_shares_m"][str(w)] == v, (z, w, v)
            sh[str(w)], ss[str(w)] = v, z
    srt = lambda d: {k_: d[k_] for k_ in sorted(d, key=int) if int(k_) > y - 10}          # the ten fiscal years to the latest
    eps, rev, sh, es, rs, ss = map(srt, (eps, rev, sh, es, rs, ss))
    assert set(rev) == set(sh) == {str(w) for w in range(y - 9, y + 1)} and set(eps) == set(rev) - {"2009"} and (("2009" in rev) == (y == 2018))
    x = IS[y]
    names = ("Korea", "Taiwan", "Japan", "China", "United States", "Europe", "Southeast Asia")
    g3 = {}
    for n_ in names:                     # the revenue table: the first row of the region with three amounts, not shares
        x3 = next(z for z in lines(s) if re.fullmatch(re.escape(n_) + r"(?: \| [\d,]{7,}){3}", z))
        g3[n_] = ints([val(c_) for c_ in check(s, x3).split(" | ")[1:]])
    assert [sum(v[i] for v in g3.values()) for i in (0, 1)] == [x["rev"], x["revp"]], (s, g3)
    rate, dq = DIVQ[y]
    for z in [B_, CYQ, DEP, COMP, dq, AUTH[y], SEG, CLOUD]:
        need(s, z)
    t_ = load(s)
    named = [k_ for k_, (p_, _) in OTHER.items() if re.search(p_, t_)]
    assert len(re.findall(r"(?i)cloud", t_)) == NCLOUD and named == (["ENERGY_TRANSITION"] if y == 2021 else []), (s, named, "a theme's words: read them")
    if y == 2021:
        need(s, CLIMATE)
        assert len(re.findall(r"(?i)climate change|carbon emission", t_)) == 5, "climate change: read the passages"
    used = [s] + [z for z in sorted(set(es.values()) | set(ss.values()), key=lambda t_: int(t_[2:])) if z != s]
    listed = "; ".join(ITEMS[w] for w in range(max(2010, y - 9), y + 1))
    reads = {"CLOUD": f"does not apply: the {doc} names the cloud as a source of demand ('{CLOUD}') and as technology its service providers use, and Lam sells none of the products in that scope"}
    reads.update({k_: f"does not apply: the {doc} {w_}, and Lam sells to chipmakers" for k_, (_, w_) in OTHER.items() if y >= LIVE.get(k_, 0)})
    if y == 2021:
        reads["ENERGY_TRANSITION"] = f"does not apply: the {doc} names climate change as a risk to its operations and suppliers and as a subject of regulation ('{CLIMATE}'), and Lam sells to chipmakers"
    v = {
        "published": PUB[s], "sources": used, "fy_label": yy, "kind": "CYCLICAL",
        "why": f"Lam '{B_}'. CYCLICAL on its own words: '{CYQ}' and '{DEP}'. '{COMP}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {k_: t_ for k_, t_ in V0["eps_excluded"].items() if int(k_) > y - 10}, "eps_first_excluded": {}, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): ENDS_[y], str(y - 1): ENDS_[y - 1]},
        "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(w) % 100:02d} {usd(e_)} ({DOC[es[w]]})" for w, e_ in eps.items())
                          + (f"; {COV}; the items listed from FY{max(10, y % 100 - 9)} on, before tax: {listed}") + (A19 if y > 2018 else "")),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{taxn(y, x)} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": yy,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures and intangible assets {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter: '{dq}' ({doc})",
        "cash_return_text": f"a dividend of ${rate:.2f} a quarter ('{dq}', {doc}); on share repurchases: '{AUTH[y]}'" f" ({doc})", "business_line": V0["business_line"],
        "groups": [[n_, round(z[0] / 1e6, 6), r1(pct(z[1], z[0]))] for n_, z in sorted(g3.items(), key=lambda t_: -t_[1][0])],
        "groups_basis": f"{yy} revenue by region ({doc}; one operating segment)", "company": "Lam Research Corporation", "exchange": "Nasdaq", "symbol": "LRCX", "pe_window_start": "",
        "theme_reads": reads}
    sheet["history_vintages"].append(v)

# ── guides in filings: the revenue outlook of each release for the next quarter ──
MQ = {"December": 2, "March": 3, "June": 4, "September": 1}
AMT = r"\$?[\d.]+ [BM]illion"
NEW = []
for p in PR:
    s, fy, n = p["source"], p["fy"] + (p["q"] == 4), p["q"] % 4 + 1
    nq, prior = f"Q{n} FY{fy % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    if s == "LR115":                     # the March 2020 quarter: no outlook in the release
        assert not any(x == "Outlook" for x in lines(s)) and not re.search(r"(?i)guidance", load(s))
        continue
    ls = lines(s)
    if ls:
        a_ = next(i for i, x in enumerate(ls) if x == "Outlook")
        head_ = check(s, next(x for x in ls[a_:a_ + 3] if "Lam is providing the following guidance" in x))
        mo = re.search(r"(?:the (\w+) (\d{4}) quarter|the quarter end(?:ing|ed) (\w+) \d+, (\d{4}))", head_)
        assert MQ[mo[1] or mo[3]] == n and int(mo[2] or mo[4]) == fy - (n < 3), (s, head_, nq)
        assert re.match(r"(?:U\.S\. )?GAAP \| Reconciling ?Items \| Non-GAAP$", ls[a_ + 2]), ls[a_ + 2]
        T_ = {}
        for x in ls[a_ + 3:a_ + 9]:
            c_ = [z.strip() for z in x.split("|")]
            flat = re.sub(r" \| (\+/-) \| ", r" \1 ", x)              # 'value | +/- | range' in some releases, 'value +/- range' in others
            both = re.findall(r"\$?[\d.]+(?:%| [BM]illion)? \+/- \$?[\d.]+(?:%| Million)?", flat)
            if c_[0].startswith("Diluted share"):
                break
            assert len(both) == 2, (s, x, both)
            check(s, x)
            T_[c_[0]] = both
        kg = lambda w: next(v_ for k_, v_ in T_.items() if re.match(w, k_))
        sh_ = s in ("LR97", "LR99")           # shipments leave the outlook with the June 2018 release
        assert len(T_) == 4 + sh_ and (not sh_ or kg("Shipments")[0] == kg("Shipments")[1]) and kg("Revenue")[0] == kg("Revenue")[1], (s, T_)
        gq = f"Revenue {kg('Revenue')[0]}"
        m1, m2 = re.fullmatch(r"\$?([\d.]+) Billion \+/- \$?([\d.]+) Million", kg("Revenue")[0]).groups()
        mid, half = float(m1) * 1e6, int(float(m2) * 1000)
        ep = [z if z.startswith("$") else "$" + z.replace("+/- ", "+/- $") for z in kg(r"Earnings? per share|Net income per diluted")]
        disp = ((f"shipments {kg('Shipments')[0]}; " if sh_ else "") + f"under U.S. GAAP gross margin {kg('Gross')[0]}, operating margin {kg('Operating')[0]}, EPS {ep[0]}; "
                f"non-GAAP, before the amortization of acquired intangible assets, {kg('Gross')[1]}, {kg('Operating')[1]} and {ep[1]}")
    lv = [int(round(mid)) - half, int(round(mid)) + half]
    if nq in Q and nq != "Q3 FY20":      # (that guide was withdrawn) a sanity check only: the quarter's own print lies near its guide
        assert abs(Q[nq]["sales"] / mid - 1) < 0.05, (nq, mid)
    NEW.append({"fy": fy, "published": PUB[s], "source": s, "doc": f"{p['quarter']} release", "quarter": nq, "level_stated": True, "level_k": lv, "prior_label": prior,
                            "prior_sales_k": Q[prior]["sales"], "prior_source": Q[prior]["source"], "yoy_pct": [r1(pct(Q[prior]["sales"], z)) for z in lv], "quote": gq, "quote_unit": "", "display": disp})

WD = "the Company is withdrawing its prior financial guidance for the fiscal quarter ending March 29, 2020"
NEW.append({"fy": 2020, "published": PUB["LR113"], "source": "LR113", "doc": "8-K of March 17, 2020", "quarter": "Q3 FY20", "withdrawn": need("LR113", WD)})
sheet["guides"] += sorted(NEW, key=lambda g: g["published"])

# ── dividends: each rate from the first filing that states it ──
SOURCES_DAY = {s: v["filed"].split()[1] for s, v in sheet["sources"].items() if v["filed"].startswith("accepted")}
div = lambda s, r_, text: sheet["dividends"].append({"published": PUB[s], "source": s, "quarterly": r_, "note": f"${r_:.2f} a quarter: '{need(s, text)}' (8-K of {SOURCES_DAY[s]})"})
DECL = "board of directors has declared a quarterly cash dividend payment of ${:.2f} per share"
div("LR98", 1.10, "Increase quarterly dividend 120% to $1.10/share, with a bias to grow over time")
div("LR110", 1.15, DECL.format(1.15))
div("LR119", 1.30, DECL.format(1.30))
div("LR126", 1.50, "Cash dividend declared per common share | 1.50")

# ── notes: share repurchases, company actions and the revenue standard, each until the next 10-K ──
note = lambda s, topic, text: sheet["notes"].append({"published": PUB[s], "source": s, "topic": topic, "text": text})
note("LR98", "buyback", f"on March 6, 2018 Lam announced a '{need('LR98', 'plan to return at least 50% of free cash flow to stockholders over the next five years')}', with '{need('LR98', 'an additional $2 billion share repurchase authorization, with execution planned over the next 12 to 18 months')}'")
wo = ints(row("LR103", "Revenue", r"Without adoption of ASC 606", 3))
assert wo[0] == Q["Q1 FY19"]["sales"] and wo[0] - wo[1] == wo[2]
note("LR103", "history", f"Lam '{need('LR103', 'adopted ASC 606 on the first day of the current fiscal year, June 25, 2018, under the modified retrospective approach')}' and '{A606}' (Q1 FY19 10-Q); "
     f"without it the September 2018 quarter's revenue would be {mil(wo[1])}, not {mil(wo[0])}")
note("LR105", "buyback", f"on January 23, 2019 Lam announced that '{need('LR105', 'its Board of Directors approved a $5 billion share repurchase authorization')}'")
note("LR106", "action", f"on March 4, 2019 Lam '{need('LR106', 'completed a public offering')}' of $2.5 billion of senior notes: '{need('LR106', '$750,000,000 aggregate principal amount of the Company’s 3.750% Senior Notes due March 15, 2026')}', "
     f"'{need('LR106', '$1,000,000,000 aggregate principal amount of the Company’s 4.000% Senior Notes due March 15, 2029')}' and '{need('LR106', '$750,000,000 aggregate principal amount of the Company’s 4.875% Senior Notes due March 15, 2049')}'")
note("LR113", "action", f"on March 17, 2020, after shelter-in-place orders in California and an order in Malaysia, Lam said: '{need('LR113', 'The implementation of these orders prevents the Company from manufacturing products at its Livermore and Fremont, California facilities and receiving required parts from key suppliers')}'")
note("LR114", "action", f"in March 2020 Lam gave notice '{need('LR114', 'that the Company was requesting to borrow $1.25 billion, constituting the amount available for borrowing under the Credit Agreement')}'")
note("LR116", "action", f"on May 5, 2020 Lam '{need('LR116', 'completed a public offering')}' of $2 billion of senior notes: '{need('LR116', '$750,000,000 aggregate principal amount of the Company’s 1.900% Senior Notes due June 15, 2030')}', "
     f"'{need('LR116', '$750,000,000 aggregate principal amount of the Company’s 2.875% Senior Notes due June 15, 2050')}' and '{need('LR116', '$500,000,000 aggregate principal amount of the Company’s 3.125% Senior Notes due June 15, 2060')}'")
note("LR121", "buyback", f"on November 5, 2020 Lam announced that '{need('LR121', 'its Board of Directors approved a $5 billion share repurchase authorization')}'; '{need('LR121', 'this authorization supplements the remaining balances from any prior authorizations')}'")

# ── prices: the FY2018 10-K's quarterly highs and lows against Yahoo's, as traded; then the average prices paid for shares, each inside its period's range ──
QE = ["2016-06-26"] + [p["period_end"] for p in sheet["prints"] if "2016-06-26" < p["period_end"] <= "2018-06-24"]
assert len(QE) == 9
diffs = []
for j in (0, 1):                        # the year, then the year before
    for i, n_ in enumerate(("First", "Second", "Third", "Fourth")):
        _, hi, lo = row("LR101", n_ + " quarter", r"^High \| Low$|High \| Low", 3, j)
        b = QE.index(ENDS_[2018 - j]) - 3 + i
        ds = [z for z in DAYS if QE[b - 1] < z <= QE[b]]
        diffs += [(max(PX[z][0] for z in ds) / hi - 1, n_, j), (min(PX[z][1] for z in ds) / lo - 1, n_, j)]
print(f"price checks: {len(diffs)} quarterly highs and lows against the FY2018 10-K; largest difference {max(abs(d[0]) for d in diffs) * 100:.2f}%")
assert max(abs(d[0]) for d in diffs) < 0.02
D_ = r"([A-Z][a-z]+ \d+, \d{4})"
iso = lambda t: dt.datetime.strptime(t, "%B %d, %Y").date().isoformat()
paid = []
ENDS = ["2018-06-24"] + [p["period_end"] for p in PR]
for s in ("LR109", "LR118", "LR125"):
    for x in lines(s):
        m = re.match(rf"(?:Quarter ended {D_}|{D_} ?[-–—] ?{D_}) \| [\d,]+ \| \$? ?([\d.]+) \| [\d,—]+ \| [\d,]+$", x)
        if not m:
            continue
        check(s, x)
        end = iso(m[1] or m[3])
        start = iso(m[2]) if m[2] else (dt.date.fromisoformat(ENDS[ENDS.index(end) - 1]) + dt.timedelta(1)).isoformat()
        ds = [z for z in DAYS if start <= z <= end]
        lo, hi = min(PX[z][1] for z in ds), max(PX[z][0] for z in ds)
        assert lo <= float(m[4]) <= hi, (s, x, lo, hi)
        paid.append((s, end, float(m[4])))
print(f"{len(paid)} average prices paid for shares (FY2019-FY2021 10-Ks), each inside Yahoo's range of its period")
assert len(paid) >= 12

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the new checklist")
