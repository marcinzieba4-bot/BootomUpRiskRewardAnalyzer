#!/usr/bin/env python3
"""
Extend retro/facts/LRCX.json (Lam Research Corporation, Nasdaq: LRCX, CIK 707549) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "LRCX 2022-2026"). The constants and readers are gen_lrcx.py's own, the row readers gen_lrcx_2010.py's and gen_lrcx_2018.py's, taken from their source.

    python3 retro/tools/edgar.py index 707549 DIR
    python3 retro/tools/edgar.py fetch 707549 DIR --from 2021-10-01 --to 2026-12-24 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/lrcx/gen_lrcx_2022.py DIR     # -> retro/facts/LRCX.json, DIR/checklist_2022.json (--check compares only; --items prints the one-off items)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_lrcx_2018.py writes. Every figure is read
from its own row by label, every quotation is asserted word for word. Asserted: the printed margins; each year-ago and prior-quarter column against that
quarter's own release; each reconciliation item by item, for margins and for net income; each 10-Q against its release; the quarters add to the year; each
full year agrees between the release and the 10-K; the 10-Ks repeat the earlier years; regions add to revenue; the one-off test of FY2022-FY2026; the
average prices paid for shares in the 10-Ks against Yahoo's. Only filings dated to 2026-12-18 are read.

The 10-for-1 split, trading from 2024-10-03: every figure keeps the basis it was printed on, and the builder converts ('splits', on_basis). The releases from
October 2024 and the 10-Ks from FY2025 print the new basis; the comparisons across that seam are made to the cent of the new one.
Margins and EPS are under U.S. GAAP for both quarters compared, as before: the company's 'non-GAAP' figures leave out recurring amortization.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_lrcx.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_lrcx_2010.py"), encoding="utf-8").read()
_s18 = open(os.path.join(HERE, "gen_lrcx_2018.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_lrcx.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "6a1ad9466f81715c388e55eabe10c1f95db9b779c89ece8e85b06b6779febc5b"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
R8 = "results (8-K)"
VINT = "history vintage; the business, industry and dividend sentences"
SRC = {
    "LR127": ("0000707549-22-000009", REL, f"Q2 FY22 {R8}", "the Q2 FY22 print and the revenue guide for the March 2022 quarter"),
    "LR128": ("0000707549-22-000063", REL, f"Q3 FY22 {R8}", "the Q3 FY22 print and the revenue guide for the June 2022 quarter"),
    "LR129": ("0000707549-22-000079", REL, "Form 8-K of May 11, 2022", "the $5 billion repurchase authorization"),
    "LR130": ("0000707549-22-000097", REL, f"Q4 and full-year FY22 {R8}", "the Q4 FY22 print, the FY2022 figures and the revenue guide for the September 2022 quarter"),
    "LR131": ("0000707549-22-000107", TK, "FY2022 Form 10-K", f"the FY2022 {VINT}"),
    "LR132": ("0000707549-22-000119", REL, f"Q1 FY23 {R8}", "the Q1 FY23 print, the quarterly dividend of $1.725 and the revenue guide for the December 2022 quarter"),
    "LR133": ("0000707549-22-000124", TQ, "Q1 FY23 Form 10-Q", "the new U.S. rules on exports to China"),
    "LR134": ("0000707549-23-000005", REL, f"Q2 FY23 {R8}", "the Q2 FY23 print and the revenue guide for the March 2023 quarter"),
    "LR135": ("0000707549-23-000005", K8, "Form 8-K of January 25, 2023 (Item 2.05)", "the workforce reduction and its expected charges"),
    "LR136": ("0000707549-23-000077", REL, f"Q3 FY23 {R8}", "the Q3 FY23 print and the revenue guide for the June 2023 quarter"),
    "LR137": ("0000707549-23-000091", REL, f"Q4 and full-year FY23 {R8}", "the Q4 FY23 print, the FY2023 figures and the revenue guide for the September 2023 quarter"),
    "LR138": ("0000707549-23-000102", TK, "FY2023 Form 10-K", f"the FY2023 {VINT}"),
    "LR139": ("0000707549-23-000112", REL, f"Q1 FY24 {R8}", "the Q1 FY24 print, the quarterly dividend of $2.00 and the revenue guide for the December 2023 quarter"),
    "LR140": ("0000707549-24-000013", REL, f"Q2 FY24 {R8}", "the Q2 FY24 print and the revenue guide for the March 2024 quarter"),
    "LR141": ("0000707549-24-000064", REL, f"Q3 FY24 {R8}", "the Q3 FY24 print and the revenue guide for the June 2024 quarter"),
    "LR142": ("0000707549-24-000076", REL, "Form 8-K of May 21, 2024", "the $10 billion repurchase authorization and the 10-for-1 split announced"),
    "LR143": ("0000707549-24-000099", REL, f"Q4 and full-year FY24 {R8}", "the Q4 FY24 print, the FY2024 figures and the revenue guide for the September 2024 quarter"),
    "LR144": ("0000707549-24-000106", TK, "FY2024 Form 10-K", f"the FY2024 {VINT}"),
    "LR145": ("0000707549-24-000123", K8, "Form 8-K of October 2, 2024", "the 10-for-1 split in effect"),
    "LR146": ("0000707549-24-000125", REL, f"Q1 FY25 {R8}", "the Q1 FY25 print, the quarterly dividend of $0.23 and the revenue guide for the December 2024 quarter"),
    "LR147": ("0000707549-25-000009", REL, f"Q2 FY25 {R8}", "the Q2 FY25 print and the revenue guide for the March 2025 quarter"),
    "LR148": ("0000707549-25-000051", REL, f"Q3 FY25 {R8}", "the Q3 FY25 print and the revenue guide for the June 2025 quarter"),
    "LR149": ("0000707549-25-000068", REL, f"Q4 and full-year FY25 {R8}", "the Q4 FY25 print, the FY2025 figures and the revenue guide for the September 2025 quarter"),
    "LR150": ("0000707549-25-000075", TK, "FY2025 Form 10-K", f"the FY2025 {VINT}"),
    "LR151": ("0000707549-25-000082", REL, f"Q1 FY26 {R8}", "the Q1 FY26 print, the quarterly dividend of $0.26 and the revenue guide for the December 2025 quarter"),
    "LR152": ("0000707549-26-000006", REL, f"Q2 FY26 {R8}", "the Q2 FY26 print and the revenue guide for the March 2026 quarter"),
    "LR153": ("0000707549-26-000020", REL, f"Q3 FY26 {R8}", "the Q3 FY26 print and the revenue guide for the June 2026 quarter"),
    "LR154": ("0000707549-26-000033", REL, f"Q4 and full-year FY26 {R8}", "the Q4 FY26 print, the FY2026 figures and the revenue guide for the September 2026 quarter"),
    "LR155": ("0000707549-26-000037", TK, "FY2026 Form 10-K", f"the FY2026 {VINT}"),
    "LR156": ("0000707549-26-000052", REL, f"Q1 FY27 {R8}", "the Q1 FY27 print, the quarterly dividend of $0.33 and the revenue guide for the December 2026 quarter"),
    "LR157": ("0000707549-26-000057", REL, "Form 8-K of November 5, 2026", "the $25 billion repurchase authorization"),
}
# read for the checks only: the 10-Qs repeat their releases
TENQ = {"LR127": "0000707549-22-000012", "LR128": "0000707549-22-000067", "LR132": "0000707549-22-000124", "LR134": "0000707549-23-000008", "LR136": "0000707549-23-000081", "LR139": "0000707549-23-000115", "LR140": "0000707549-24-000016", "LR141": "0000707549-24-000067", "LR146": "0000707549-24-000128", "LR147": "0000707549-25-000014", "LR148": "0000707549-25-000054", "LR151": "0000707549-25-000085", "LR152": "0000707549-26-000009", "LR153": "0000707549-26-000022", "LR156": "0000707549-26-000054"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_lrcx.py (readers)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_lrcx.py (helpers)", "exec"))

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_lrcx_2018.py's sheet"
exec(compile(_part("for sid, (acc, doc, title, supports) in SRC.items():", "# ── each quarter's own figures", _s10), "gen_lrcx_2010.py (dates, rows, reconciliations)", "exec"))

# ── each quarter's own figures ──
_p18 = lambda a, b: _part(a, b, _s18)
exec(compile(_p18('L_EPS, L_NI = "Diluted"', "Q = {}\n"), "gen_lrcx_2018.py (the bridges)", "exec"))
exec(compile(_p18("NEXT = {1:", "def shares_row(s):"), "gen_lrcx_2018.py (regions, tax)", "exec"))
L_RELOI = L_RELOI + "|Operating margin"                # the label from the March 2026 quarter
L_COOI = f"(?:{L_COOI}|{OWN_} operating margin)"
SPLIT_DAY, RATIO = "2024-10-03", 10
new_basis = lambda s: PUB[s] >= SPLIT_DAY                     # a filing from the split's first trading day on prints the new basis
BOTH = "LR146"                                          # the Q1 FY25 release prints both; the second block is the new one
on = lambda v, old, new: round(v / RATIO, 2) if new and not old else v        # a per-share figure to the cent of the later filing's basis


def shares_row(s):
    """The EPS row is labelled 'Diluted' too, above the shares."""
    return ints(row(s, "Diluted", IS_, None, 3 if s == BOTH else 1))


Q = {}
for p in sheet["prints"]:
    if p.get("selected_only"):
        continue
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_gaap"], post=False)
PR, NIB = [], {}
CASH = re.compile(r"Cash,? (?:and )?cash equivalents(?P<k>, short-term investments, and restricted cash and investments|,? and restricted cash) balances "
                  r"(?:remained (?:steady|flat) at|(?:increased|decreased)(?: slightly)? to) (?P<v>\$[\d.]+ [bm]illion)")


def restructuring(sid):
    """This quarter's and the year-ago quarter's restructuring charges, in cost of goods sold and in operating expenses."""
    if not any(re.match(r"Restructuring charges, net - operating expenses \|", x) for x in lines(sid)):
        return [0, 0, 0], [0, 0, 0]
    return tuple(ints(row(sid, r"Restructuring charges, net - " + w, IS_))[:3] for w in ("cost of goods sold", "operating expenses"))


def add_print(q, s, end, quote, note=None):
    n, y = int(q[1]), 2000 + int(q[-2:])
    c = {k_: ints(row(s, lab, IS_))[:3] for k_, lab in (("sales", L_REV), ("gp", L_GM), ("oi", L_OI), ("rd", L_RD), ("sga", L_SGA), ("ni", L_NI))}
    eps3 = row(s, L_EPS, IS_, None, 2 if s == BOTH else 0)[:3]
    me = {k_: v[0] for k_, v in c.items()}
    me.update(source=s, eps=eps3[0], shares=shares_row(s)[0], inv=ints(row(s, "Inventories", BS_))[0], post=new_basis(s))
    prev, old = f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", f"Q{n} FY{(y - 1) % 100:02d}"
    # the release's own year-ago and prior-quarter columns against those quarters' own releases
    for k_ in ("sales", "gp", "oi", "rd", "sga"):
        assert c[k_][1] == Q[prev][k_], (q, prev, k_, c[k_][1], Q[prev][k_])
        assert c[k_][2] == Q[old][k_], (q, old, k_, Q[old][k_], c[k_][2])
    yago = Q[old]
    assert eps3[1:] == [on(Q[z]["eps"], Q[z]["post"], me["post"]) for z in (prev, old)], (q, eps3)
    assert abs(me["ni"] / me["shares"] - me["eps"]) < 0.0051
    rc, ro = restructuring(s)
    assert all(c["gp"][i] - c["rd"][i] - c["sga"][i] - ro[i] == c["oi"][i] for i in range(3)), (q, "operating income")
    g, o, ni = adjusted(s)
    NIB[q] = ni
    assert ni[0][1] == me["ni"] and any(re.search("mortization related to intangible assets", x[0]) for x in ni), q
    me["eps_co"] = row(s, OWN_ + r" net income per diluted share", A_NI, None, int(s == BOTH))[0]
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
    assert not any(re.match(r"Shipments \| ", x) for x in lines(s)) and not re.search(r"(?i)\bshipments of|shipments (?:were|totaled)", load(s)), (q, "shipments")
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
    if rc[0] or ro[0] or rc[2] or ro[2]:
        nil = lambda v: mil(v) if v else "none"
        mn += f"; restructuring charges in them: {nil(rc[0] + ro[0])} in the quarter, {nil(rc[2] + ro[2])} a year earlier"
    ep0 = eps3[2]                                  # the year-ago quarter's EPS on this release's basis
    en = (f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(ep0)} a year earlier; the company's non-GAAP {usd(me['eps_co'])} also leaves out the amortization "
          "of the notes' discounts and of acquired intangible assets")
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not released after the close")
    rt = f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day"
    cash = CASH.search(load(s))
    check(s, cash[0])
    kind = "cash, short-term investments and restricted cash and investments" if "short-term" in cash["k"] else "cash, cash equivalents and restricted cash"
    deferred = re.search(r"Deferred revenue at the end of[^.|]*?\$[\d,.]+ [bm]illion", load(s))     # back in the releases from the December 2021 quarter
    debt = []
    for x in lines(s):                             # the balance sheet's debt lines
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
         "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": ep0, "eps_gaap_prior": ep0, "eps_note": en, "margin_note": mn,
         "sales_note": f"{mil(me['sales'])} against {mil(yago['sales'])} a year earlier and {mil(Q[prev]['sales'])} the quarter before",
         "diluted_shares_m": round(me["shares"] / 1000, 3), "shares_note": None,
         "cash_text": f"{kind} of {cash['v']}", "debt_note": ", ".join(debt),
         "activity_note": f"the release gives no shipment figure; revenue by region: {regions(s)}; '{check(s, deferred[0])}'",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"the release: '{need(s, note)}'" if note else None,
         "outlook": need(s, quote), "margin_basis": "gaap", "shipments": False}
    PR.append(p)
    return p


for a in (
    ("Q2 FY22", "LR127", "2021-12-26", "While supply chain conditions worsened in late December and are causing near-term impacts to our results, we expect wafer fabrication equipment investments to again increase in calendar year 2022"),
    ("Q3 FY22", "LR128", "2022-03-27", "In an extraordinarily difficult supply environment, Lam reported March quarter results within guided ranges"),
    ("Q4 FY22", "LR130", "2022-06-26", "Lam delivered record levels of revenue and earnings per share in the June quarter, while continuing to operate in a supply-constrained environment"),
    ("Q1 FY23", "LR132", "2022-09-25", "While we expect weaker wafer fabrication equipment spending in 2023, our technology leadership and demonstrated track record of managing through downturns provide us a strong foundation"),
    ("Q2 FY23", "LR134", "2022-12-25", "Given the decline in wafer fabrication equipment spending expected in calendar year 2023, we are taking proactive steps to lower our cost structure and drive efficiencies across our global footprint, "
     "while preserving critical R&D"),
    ("Q3 FY23", "LR136", "2023-03-26", "With lower wafer fabrication equipment spending in 2023, we are focused on managing costs while making strategic investments for critical manufacturing inflections"),
    ("Q4 FY23", "LR137", "2023-06-25", "Lam executed well in the June quarter with profitability levels exceeding the guided ranges"),
    ("Q1 FY24", "LR139", "2023-09-24", "Lam continues to deliver strong results despite a cyclically soft year for wafer fabrication equipment spending"),
    ("Q2 FY24", "LR140", "2023-12-24", "Lam delivered solid results to close out 2023"),
    ("Q3 FY24", "LR141", "2024-03-31", "With solid revenue and earnings per share performance in the March quarter, Lam is off to a strong start in calendar 2024"),
    ("Q4 FY24", "LR143", "2024-06-30", "Lam's June quarter results came in above the midpoint of our guidance, driven by continued solid execution and growth in our customer support business group"),
    ("Q1 FY25", "LR146", "2024-09-29", "With continued strong execution, Lam delivered financial performance ahead of expectations"),
    ("Q2 FY25", "LR147", "2024-12-29", "Increasing demands on chip performance play into Lam’s strengths, with advanced deposition and etch applications set to comprise a growing share of WFE"),
    ("Q3 FY25", "LR148", "2025-03-30", "Our outlook remains strong even as we address near-term tariff-related uncertainty"),
    ("Q4 FY25", "LR149", "2025-06-29", "Lam delivered another solid quarter, highlighted by strong gross margins and record EPS"),
    ("Q1 FY26", "LR151", "2025-09-28", "Lam's innovations are helping our customers address major AI-driven semiconductor manufacturing inflections"),
    ("Q2 FY26", "LR152", "2025-12-28", "Lam delivered another strong quarter to cap a record year"),
    ("Q3 FY26", "LR153", "2026-03-29", "Lam delivered record revenue and EPS in the March quarter as AI-driven demand reshapes the semiconductor industry"),
    ("Q4 FY26", "LR154", "2026-06-28", "Lam delivered record revenue, operating margin and earnings per share in the June quarter as AI-driven demand continues to reshape the semiconductor industry"),
    ("Q1 FY27", "LR156", "2026-09-27", "With AI driving higher semiconductor demand and greater device complexity, our focus on operational execution helped Lam deliver record revenue, profit, and earnings per share in the September quarter"),
):
    add_print(*a)
sheet["prints"] += PR

# ── full years ──
FYS = {"LR131": 2022, "LR138": 2023, "LR144": 2024, "LR150": 2025, "LR155": 2026}
QREL = {2022: "LR130", 2023: "LR137", 2024: "LR143", 2025: "LR149", 2026: "LR154"}
SEL5, SH3, IS = {}, {}, {}
V0 = sheet["history_vintages"][-1]
assert V0["fy_label"] == "FY21"
Q["Q1 FY22"]["ni"] = ints(row("LR127", L_NI, IS_))[1]          # the first quarter is in the earlier sheet: its net income from the Q2 release's prior-quarter column
for s, y in FYS.items():
    need(s, "[Reserved]")                # Item 6: the three years of the statements of operations
    e, rv = row(s, "Diluted", IS_, 3), ints(row(s, "Revenue", IS_, 3))
    SEL5[s] = {y - i: (e[i], rv[i]) for i in range(3)}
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
    assert [sum(Q[z][k_] for z in qs) for k_ in ("sales", "gp", "oi", "ni")] == [x["rev"], x["gp"], x["oi"], x["ni"]], y
    # the earlier years against every other 10-K that reports them, on this one's share basis
    for yy, (e_, r_) in SEL5[s].items():
        for o in [z for z in SEL5 if z != s and yy in SEL5[z]]:
            assert (on(SEL5[o][yy][0], new_basis(o), new_basis(s)), SEL5[o][yy][1]) == (e_, r_), (s, yy)
            assert abs(SH3[o][yy] * (RATIO if new_basis(s) and not new_basis(o) else 1) - SH3[s][yy]) < 0.006, (s, yy, "diluted shares")
        if str(yy) in V0["eps_normalized"]:
            assert V0["eps_normalized"][str(yy)] == e_ and round(r_ / 1e6, 6) == V0["revenue_usd_b"][str(yy)] and V0["diluted_shares_m"][str(yy)] == SH3[s][yy], (s, yy)
    f5 = lambda lab: row(QREL[y], lab, IS_, 5)
    rl = dict(rev=int(f5(L_REV)[3]), revp=int(f5(L_REV)[4]), gp=int(f5(L_GM)[3]), oi=int(f5(L_OI)[3]), pt=int(f5(L_PT)[3]), ni=int(f5(L_NI)[3]))
    rl["tax"] = tax_of(rl["pt"], int(f5(L_TAXL)[3]), rl["ni"])
    x["rel"] = dict(rl, eps=f5(L_EPS)[3], sh=shares_row(QREL[y])[3] / 1000)
    assert all(rl[k_] == x[k_] for k_ in rl) and x["rel"]["eps"] == SEL5[s][y][0] and x["rel"]["sh"] == SH3[s][y], (y, rl, x)
    # no full-year figure without one-offs: the release's bridge is for quarters only
    assert len(row(QREL[y], OWN_ + r" net income per diluted share", A_NI)) == 2 and new_basis(QREL[y]) == new_basis(s), y

# ── the one-off test of each year (retro/README.md, method r2; the PFE measure: after tax, the release's single tax line shared pro rata, amortization aside) ──
RECUR = r"(?i)amortization related to intangible assets|amortization of (?:convertible )?note discounts?"
TAXLINE = r"(?i)net income tax (?:benefit|expense|\(benefit\) expense|expense \(benefit\)) on non-gaap items"
b0 = block("LR127", A_NI, NI0, OWN_ + " net income")
NIB["Q1 FY22"] = [(x[0], x[2], None) for x in b0]
assert NIB["Q1 FY22"][0][1] == Q["Q1 FY22"]["ni"] and sum(x[1] for x in NIB["Q1 FY22"][:-1]) == NIB["Q1 FY22"][-1][1]
exec(compile(_p18("TEST, LISTED, SRCY = {}, {}", "net = lambda v:"), "gen_lrcx_2018.py (the one-off test)", "exec"))
net = lambda v: mil(v) if v >= 0 else f"a net benefit of {mil(-v)}"
tagged = lambda y, w: sum(v for k_, v in LISTED[y].items() if re.search(w, k_))
ben = lambda y, w: f"{mil(-tagged(y, w))} of tax benefits"
LAW, DONE_, ENT = "change in tax law", "conclusion of certain tax matters", "legal entity restructuring"
W_ = {2022: "the revaluation of deferred compensation", 2023: f"restructuring charges of {mil(tagged(2023, '^Restructuring'))} above all, and {ben(2023, ENT + '|' + DONE_)} on a legal entity restructuring and on matters concluded",
      2024: f"transformational costs of {mil(tagged(2024, '^Transformational'))} and restructuring charges of {mil(tagged(2024, '^Restructuring'))} above all",
      2025: f"the revaluation of deferred compensation, and {ben(2025, LAW + '|' + DONE_)} on a change in tax law and on matters concluded",
      2026: f"workforce optimization charges of {mil(tagged(2026, '^Workforce'))} above all, and {mil(tagged(2026, LAW))} of tax expense on a change in tax law"}
core, tail = V0["normalization"].split("; revenue from FY19 on", 1)
A19 = "; revenue from FY19 on" + tail
COV = re.search(r"the company's own full-year figures \(.*?\) also leave out .*?, so they are not used", core)[0]
ITEMS = dict((2000 + int(x[2:4]), x) for x in re.split(r"; (?=FY\d\d )", core.split("before tax: ", 1)[1]))
assert sorted(ITEMS) == list(range(2012, 2022))
for y, t_ in TEST.items():
    ITEMS[y] = f"FY{y % 100} {net(t_['pre'])}, {W_[y]}"
margin = lambda a_, b_: round(a_ / b_ * 100 + 0.0, 2)
taxn = lambda y, x: f"FY{y % 100:02d} income tax expense {mil(x['tax'])} / pre-tax {mil(x['pt'])}"
for p in PR:
    if p["q"] == 4:
        y = p["fy"]
        x, yy = IS[y]["rel"], f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": yy, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
                          "normalization_note": f"{yy} GAAP {usd(x['eps'])} (Q4 {yy} release)",
                          "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": taxn(y, x)}

# ── the vintages ──
exec(compile(_p18('B_ = "is a global supplier', "A18 = "), "gen_lrcx_2018.py (the business sentences)", "exec"))
rate_ = lambda r_: f"${r_:.2f}" if round(r_, 2) == r_ else f"${r_:.3f}"
M22 = "In May 2022, the Board of Directors authorized management to repurchase up to an additional $5.0 billion of Common Stock"
M24 = "In May 2024, the Board of Directors authorized management to repurchase up to an additional $10.0 billion of Common Stock"
AUTH = {2022: M22, 2023: M22, 2024: M24, 2025: M24, 2026: M24.replace("$10.0 ", "$10.00 ")}
DIVQ = {y: (r_, f"During fiscal year {y}, our quarterly dividend declared was {rate_(r_)} per share") for y, r_ in ((2022, 1.50), (2023, 1.725), (2024, 2.00), (2025, 0.23), (2026, 0.26))}
C22 = "Demand from cloud computing (the “Cloud”), the Internet of Things (“IoT”), and other markets is driving the need for increasingly powerful and cost-efficient semiconductors"
C24 = "Demand from cloud computing (the “Cloud”), artificial intelligence, 5G, the Internet of Things (“IoT”), and other markets is driving the need for increasingly powerful and cost-efficient semiconductors"
C26 = ("Demand for electronic systems supporting artificial intelligence, cloud infrastructure, communications, automotive, industrial and other intelligent systems is driving the need for "
       "high performance, energy efficient and highly integrated semiconductor devices")
CLOUD = {2022: C22, 2023: C22, 2024: C24, 2025: C24, 2026: C26}
CLIMATE = "other laws or regulations imposed in response to climate change concerns"
A22 = "new products that take advantage of “big data” or other new technologies such as machine learning and artificial intelligence"
A25 = A22.replace("artificial intelligence", "AI")
AI_RIVAL = {2022: A22, 2023: A22, 2024: A22, 2025: A25, 2026: A25}
AI_OLD = "Future technologies, processes, or product developments, including as a result of adoption of AI, may render our current product offerings obsolete"
AI_LESS = "may adopt new technologies, including those based upon AI, that reduce their reliance on us for process development"
# how often the theme's words stand in each 10-K: every passage was read; another count means a new passage to read
COUNTS = {2022: (4, 6, 4), 2023: (4, 6, 4), 2024: (4, 6, 8), 2025: (6, 6, 9), 2026: (5, 7, 49)}
P_AI = r"(?i)artificial intelligence|\bAI\b|machine learning|generative|language model"
ENDS_ = {2021: "2021-06-27", 2022: "2022-06-26", 2023: "2023-06-25", 2024: "2024-06-30", 2025: "2025-06-29", 2026: "2026-06-28"}
DOC = {z: re.search(rf"FY\d\d(\d\d) Form 10-K", sheet["sources"][z]["title"]) for z in sheet["sources"] if "Form 10-K" in sheet["sources"][z]["title"]}
DOC = {z: f"FY20{m_[1]} 10-K" for z, m_ in DOC.items() if m_}
OTHER = {"ECOMMERCE": (r"(?i)e-commerce|\bAmazon\b|online retail", "does not name e-commerce"), "STREAMING": (r"(?i)\bstreaming\b|cord-cutting|pay-TV", "does not name streaming"),
         "EV": (r"(?i)electric vehicle|\bEVs?\b|electrif", "does not name electric vehicles"), "CRYPTO": (r"(?i)crypto|blockchain|bitcoin", "does not name crypto assets"),
         "GLP1": (r"(?i)GLP-?1|semaglutide|obesity", "does not name obesity drugs")}       # GLP1 goes live on 2023-08-08, while the FY2022 10-K stands
P_ENERGY = r"(?i)renewable|fossil|decarboni|carbon (?:emission|dioxide)|climate change|Paris Agreement"
REG7 = {"Korea", "Taiwan", "Japan", "China", "United States", "Europe", "Southeast Asia"}


def region_table(s):
    """The revenue table: the seven regions in seven rows of three amounts, not shares."""
    ls = lines(s)
    for i in range(len(ls) - 6):
        z = ls[i:i + 7]
        if {x.split(" | ")[0] for x in z} == REG7 and all(re.fullmatch(r"[A-Za-z ]+(?: \| [\d,]{7,}){3}", x) for x in z):
            return {x.split(" | ")[0]: ints([val(c_) for c_ in check(s, x).split(" | ")[1:]]) for x in z}
    raise AssertionError((s, "no revenue table"))


for s, y in FYS.items():
    doc, yy = f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [z for z in FYS if FYS[z] <= y]
    eps, rev, sh = dict(V0["eps_normalized"]), dict(V0["revenue_usd_b"]), dict(V0["diluted_shares_m"])
    es, rs, ss = dict(V0["eps_sources"]), dict(V0["revenue_sources"]), dict(V0["shares_sources"])
    for z in known:                     # each year from the latest 10-K that reports it, on the share basis that 10-K prints
        for w, (e_, r_) in SEL5[z].items():
            eps[str(w)], es[str(w)], rev[str(w)], rs[str(w)] = e_, z, round(r_ / 1e6, 6), z
        for w, v in SH3[z].items():
            sh[str(w)], ss[str(w)] = v, z
    srt = lambda d: {k_: d[k_] for k_ in sorted(d, key=int) if int(k_) > y - 10}          # the ten fiscal years to the latest
    eps, rev, sh, es, rs, ss = map(srt, (eps, rev, sh, es, rs, ss))
    assert set(rev) == set(sh) == set(eps) == {str(w) for w in range(y - 9, y + 1)}
    x = IS[y]
    g3 = region_table(s)
    assert [sum(v[i] for v in g3.values()) for i in (0, 1)] == [x["rev"], x["revp"]], (s, g3)
    rate, dq = DIVQ[y]
    for z in [B_, CYQ, DEP, COMP, dq, AUTH[y], SEG, CLOUD[y], CLIMATE, AI_RIVAL[y]] + ([AI_OLD, AI_LESS] if y == 2026 else []):
        need(s, z)
    t_ = load(s)
    assert (y == 2026) == ("render our current product offerings obsolete" in t_ and "adoption of AI, may" in t_), s
    assert not [k_ for k_, (p_, _) in OTHER.items() if re.search(p_, t_)], (s, "a theme's words: read them")
    n3 = tuple(len(re.findall(p_, t_)) for p_ in (r"(?i)cloud", P_ENERGY, P_AI))
    assert n3 == COUNTS[y], (s, n3, "a theme's words: read the passages")
    used = [s] + [z for z in sorted(set(es.values()) | set(ss.values()), key=lambda t_: int(t_[2:])) if z != s]
    listed = "; ".join(ITEMS[w] for w in range(y - 9, y + 1))
    reads = {"CLOUD": f"does not apply: the {doc} names the cloud as a source of demand ('{CLOUD[y]}') and as technology its service providers use, and Lam sells none of the products in that scope",
             "ENERGY_TRANSITION": f"does not apply: the {doc} names climate change as a risk to its operations and suppliers and as a subject of regulation ('{CLIMATE}'), and Lam sells to chipmakers"}
    reads.update({k_: f"does not apply: the {doc} {w_}, and Lam sells to chipmakers" for k_, (_, w_) in OTHER.items()})
    ai = {2022: "names artificial intelligence as a tool that chip and equipment makers use", 2023: "names artificial intelligence as a tool that chip and equipment makers use"}.get(y, "names artificial intelligence as a source of demand for chips")
    reads["GENAI"] = (f"does not apply: the {doc} {ai} and in what rivals may offer ('{AI_RIVAL[y]}')"
                      + (f", and among its risks says: '{AI_OLD}', and that customers '{AI_LESS}'" if y == 2026 else "") + "; Lam sells wafer fabrication equipment, none of the products in that scope")
    v = {
        "published": PUB[s], "sources": used, "fy_label": yy, "kind": "CYCLICAL",
        "why": f"Lam '{B_}'. CYCLICAL on its own words: '{CYQ}' and '{DEP}'. '{COMP}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {}, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): ENDS_[y], str(y - 1): ENDS_[y - 1]},
        "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(w) % 100:02d} {usd(e_)} ({DOC[es[w]]})" for w, e_ in eps.items())
                          + f"; {COV}; the items listed from FY{y % 100 - 9} on, before tax: {listed}" + A19),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{taxn(y, x)} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": yy,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures and intangible assets {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"{rate_(rate)} a quarter: '{dq}' ({doc})",
        "cash_return_text": f"a dividend of {rate_(rate)} a quarter ('{dq}', {doc}); on share repurchases: '{AUTH[y]}'" f" ({doc})", "business_line": V0["business_line"],
        "groups": [[n_, round(z[0] / 1e6, 6), r1(pct(z[1], z[0]))] for n_, z in sorted(g3.items(), key=lambda t_: -t_[1][0])],
        "groups_basis": f"{yy} revenue by region ({doc}; one operating segment)", "company": "Lam Research Corporation", "exchange": "Nasdaq", "symbol": "LRCX", "pe_window_start": "",
        "theme_reads": reads}
    sheet["history_vintages"].append(v)

# ── guides in filings: the revenue outlook of each release for the next quarter ──
MQ = {"December": 2, "March": 3, "June": 4, "September": 1}
NEW = []
for p in PR:
    s, fy, n = p["source"], p["fy"] + (p["q"] == 4), p["q"] % 4 + 1
    nq, prior = f"Q{n} FY{fy % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    ls = lines(s)
    a_ = next(i for i, x in enumerate(ls) if x == "Outlook")
    head_ = check(s, next(x for x in ls[a_:a_ + 3] if "Lam is providing the following guidance" in x))
    mo = re.search(r"the quarter end(?:ing|ed) (\w+) \d+, (\d{4})", head_)
    assert MQ[mo[1]] == n and int(mo[2]) == fy - (n < 3), (s, head_, nq)
    assert re.match(r"U\.S\. GAAP \| Reconciling Items \| Non-GAAP$", ls[a_ + 2]), ls[a_ + 2]
    T_ = {}
    for x in ls[a_ + 3:a_ + 9]:
        lab = x.split(" | ")[0]
        if lab.startswith("Diluted share"):
            break
        both = re.findall(r"\$?[\d.]+(?:%| [BM]illion)? \+/- \$?[\d.]+(?:%| Million)?", x.replace(" | +/- | ", " +/- "))
        assert len(both) == 2, (s, x, both)
        check(s, x)
        T_[lab] = both
    kg = lambda w: next(v_ for k_, v_ in T_.items() if re.match(w, k_))
    assert len(T_) == 4 and kg("Revenue")[0] == kg("Revenue")[1], (s, T_)
    gq = f"Revenue {kg('Revenue')[0]}"
    m1, m2 = re.fullmatch(r"\$([\d.]+) Billion \+/- \$([\d.]+) Million", kg("Revenue")[0]).groups()
    mid, half = int(round(float(m1) * 1e6)), int(round(float(m2) * 1000))
    ep = kg(r"Net income per diluted")
    disp = (f"under U.S. GAAP gross margin {kg('Gross')[0]}, operating margin {kg('Operating')[0]}, EPS {ep[0]}; "
            f"non-GAAP, before the amortization of acquired intangible assets, {kg('Gross')[1]}, {kg('Operating')[1]} and {ep[1]}")
    lv = [mid - half, mid + half]
    if nq in Q:                          # a sanity check only: the quarter's own print lies near its guide
        assert abs(Q[nq]["sales"] / mid - 1) < 0.11, (nq, mid)
    NEW.append({"fy": fy, "published": PUB[s], "source": s, "doc": f"{p['quarter']} release", "quarter": nq, "level_stated": True, "level_k": lv, "prior_label": prior,
                "prior_sales_k": Q[prior]["sales"], "prior_source": Q[prior]["source"], "yoy_pct": [r1(pct(Q[prior]["sales"], z)) for z in lv], "quote": gq, "quote_unit": "", "display": disp})
sheet["guides"] += NEW

# ── the split: announced on 2024-05-21, in effect after the close of 2024-10-02; the builder converts the figures printed before it ──
sheet["splits"].append({"published": PUB["LR142"], "source": "LR142", "effective": SPLIT_DAY, "ratio": RATIO, "label": "10-for-1",
                        "quote": need("LR142", "Lam Research’s common stock will begin trading on a post-split basis at the market open on Thursday, October 3, 2024"),
                        "in_effect": {"published": PUB["LR145"], "source": "LR145", "quote": need("LR145", "The Stock Split became effective at 5:00 p.m. Eastern Time on October 2, 2024")}})
assert PUB["LR145"] == SPLIT_DAY
need("LR142", "a forward split of its outstanding shares of common stock at a ratio of 10:1")
need("LR144", "Share and per share information throughout this Annual Report on Form 10-K has not been adjusted for the effects of the stock split")
need("LR150", "Share and per share information throughout this Annual Report on Form 10-K have been retroactively adjusted to reflect the stock split")

# ── dividends: each rate from the first filing that states it ──
SOURCES_DAY = {s: v["filed"].split()[1] for s, v in sheet["sources"].items() if v["filed"].startswith("accepted")}
for s, r_, t_ in (("LR132", 1.725, "1.725 | 1.50"), ("LR139", 2.00, "2.00 | 1.725"), ("LR146", 0.23, "0.23 | 0.20"), ("LR151", 0.26, "0.26 | 0.23"), ("LR156", 0.33, "0.33 | 0.26")):
    need(s, f"Cash dividend declared per common share | {t_}")
    sheet["dividends"].append({"published": PUB[s], "source": s, "quarterly": r_, "note": f"{rate_(r_)} a quarter: 'Cash dividend declared per common share | {t_.split(' | ')[0]}' (8-K of {SOURCES_DAY[s]})"})
for s in ("LR127", "LR128", "LR129", "LR130", "LR131"):         # no filing before states the next rate
    assert "1.725" not in load(s), s

# ── notes: share repurchases and company actions, each until the next 10-K ──
note = lambda s, topic, text: sheet["notes"].append({"published": PUB[s], "source": s, "topic": topic, "text": text})
SUP = "this authorization supplements the remaining balances from"
note("LR129", "buyback", f"on May 11, 2022 Lam announced that '{need('LR129', 'its Board of Directors approved a $5 billion share repurchase authorization')}'; '{need('LR129', SUP + ' any prior authorizations')}'")
note("LR133", "action", f"on exports to China the Q1 FY23 10-Q says that the U.S. '{need('LR133', 'government has enacted new rules aimed at restricting China’s ability to manufacture advanced semiconductors')}' and that its '"
     + need("LR133", "Department of Commerce has enacted new rules that have expanded export license requirements for U.S. companies to sell certain items to companies and other end-users in China") + "'")
note("LR135", "action", f"on January 23, 2023 Lam '{need('LR135', 'commenced a workforce reduction that is intended to better align the Company’s cost structure with its outlook for the current economic environment and future business opportunities')}': "
     f"'{need('LR135', 'approximately 1,300 employee positions, which is approximately 7% of the Company’s total number of employees')}', with '{need('LR135', 'total charges of approximately $80.0 million')}' expected")
note("LR142", "buyback", f"on May 21, 2024 Lam announced that '{need('LR142', 'its Board of Directors approved a $10 billion share repurchase authorization')}', '{need('LR142', 'consistent with our plan to return 75% to 100% of free cash flow to stockholders in the form of dividends and share buybacks')}'")
note("LR157", "buyback", f"on November 5, 2026 Lam announced that '{need('LR157', 'its Board of Directors approved a $25 billion share repurchase authorization')}'; '{need('LR157', SUP + ' the prior authorization')}'")

# ── prices: the average prices paid for shares, each inside Yahoo's range of its period, on the basis the 10-K prints ──
D_ = r"([A-Z][a-z]+ \d+, \d{4})"
iso = lambda t: dt.datetime.strptime(t, "%B %d, %Y").date().isoformat()
paid, far = [], []
ENDS = ["2021-06-27"] + [p["period_end"] for p in sheet["prints"] if p["period_end"] > "2021-06-27"]
FN = r"(?: \| \(\d\))?"
for s in FYS:
    for x in lines(s):
        m = re.match(rf"(?:Quarter ended {D_}|{D_} ?[-–—] ?{D_}) \| [\d,]+{FN} \| \$? ?([\d.]+) \| [\d,—]+{FN} \| [\d,]+$", x)
        if not m:
            continue
        check(s, x)
        end = iso(m[1] or m[3])
        start = iso(m[2]) if m[2] else (dt.date.fromisoformat(ENDS[ENDS.index(end) - 1]) + dt.timedelta(1)).isoformat()
        ds = [z for z in DAYS if start <= z <= end]
        k_ = lambda z: RATIO if new_basis(s) and z < SPLIT_DAY else 1
        lo, hi = min(PX[z][1] / k_(z) for z in ds), max(PX[z][0] / k_(z) for z in ds)
        (paid if lo <= float(m[4]) <= hi else far).append((s, start, end, float(m[4]), round(lo, 2), round(hi, 2)))
print(f"{len(paid)} average prices paid for shares (FY2022-FY2026 10-Ks), each inside Yahoo's range of its period; outside: {far}")
assert len(paid) == 29 and not far          # six rows in each 10-K, five in the FY2026 one
SRC["LAST"] = ("0000707549-26-000054", TQ, "", "")          # the last quarter's own average, from its 10-Q (read for this check only)
avg = re.search(r"Quarter ended September 27, 2026 \| 2,344 \| \(3\) \| ([\d.]+) \|", load("LAST"))
ds = [z for z in DAYS if "2026-06-29" <= z <= "2026-09-27"]
assert min(PX[z][1] for z in ds) <= float(avg[1]) <= max(PX[z][0] for z in ds), "the September 2026 quarter's average price"
a_, b_ = [z for z in DAYS if z < SPLIT_DAY][-1], SPLIT_DAY
print(f"the split: close {PX[a_][2]:.2f} on {a_}, {PX[b_][2]:.2f} on {b_}")
assert 8 < PX[a_][2] / PX[b_][2] < 12.5

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the new checklist")
