#!/usr/bin/env python3
"""
Extend retro/facts/SAP.json (SAP SE, Xetra: SAP) with 2018-2021, from its forms 20-F and 6-K (SEC CIK 1000184).

    python3 -I retro/generators/sap/gen_sap_2018.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sap_2014.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 2018-01-01 --to 2021-12-31 --forms 6-K 6-K/A 20-F
gen_sap_2014.py (and through it the two earlier ones) runs first, in memory, and its 2008-2017 facts must be byte for byte the committed ones (BASE_SHA); this
file only appends to them. Every figure comes from its own labelled row, every rate is computed and every quotation is asserted in its own filing. One release
(Q1 2020) prints its tables as page images only: IMAGE holds the rows read by eye, with checks on them. Writes DIR/checklist_sap.json for all parts. Later
ranges append to this sheet, so keep it byte-stable.
"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "0cc134e1f41ff09384d4ecf78263ae74cfea105ae2e6a11755ff9ce0c2c7fe0d"      # sha256 of the sheet gen_sap_2014.py writes
N = "0001104659-"
ADD = {     # id: (accession, form, title, main document, exhibit read: "" the form itself)
    "SA78": (N + "18-005283", "6-K", "SAP Q4 2017 quarterly statement", "a18-5006_1ex99d1.htm", "EX-99.1"),
    "SA79": (N + "18-011197", "6-K", "SAP release on the dividend for 2017", "a18-6608_1ex99d1.htm", "EX-99.1"),
    "SA80": (N + "18-013050", "20-F", "SAP FY2017 20-F", "a17-27645_420f.htm", ""),
    "SA81": (N + "18-026372", "6-K", "SAP Q1 2018 quarterly statement", "a18-11080_1ex99d1.htm", "EX-99.1"),
    "SA82": (N + "18-046635", "6-K", "SAP Q2 2018 quarterly statement", "a18-17310_1ex99d1.htm", "EX-99.1"),
    "SA83": (N + "18-062851", "6-K", "SAP Q3 2018 quarterly statement", "a18-36941_1ex99d1.htm", "EX-99.1"),
    "SA84": (N + "19-004280", "6-K", "SAP Q4 2018 quarterly statement", "a19-3658_1ex99d1.htm", "EX-99.1"),
    "SA85": (N + "19-009730", "6-K", "SAP release on the dividend for 2018", "a19-5193_1ex99d1.htm", "EX-99.1"),
    "SA86": (N + "19-011304", "20-F", "SAP FY2018 20-F", "a18-38214_120f.htm", ""),
    "SA87": (N + "19-023552", "6-K", "SAP Q1 2019 quarterly statement", "a19-8816_1ex99d1.htm", "EX-99.1"),
    "SA88": (N + "19-041503", "6-K", "SAP Q2 2019 quarterly statement", "a19-13044_1ex99d1.htm", "EX-99.1"),
    "SA89": (N + "19-053764", "6-K", "SAP release on its preliminary third quarter 2019 results", "a19-19935_2ex99d1.htm", "EX-99.1"),
    "SA90": (N + "19-055402", "6-K", "SAP Q3 2019 quarterly statement", "a19-20619_1ex99d1.htm", "EX-99.1"),
    "SA91": (N + "20-007820", "6-K", "SAP Q4 2019 quarterly statement", "a20-6013_1ex99d1.htm", "EX-99.1"),
    "SA92": (N + "20-023043", "6-K", "SAP release on the dividend for 2019", "a20-9514_1ex99d1.htm", "EX-99.1"),
    "SA93": (N + "20-025681", "20-F", "SAP FY2019 20-F", "sap-20191231x20f6ea59a.htm", ""),
    "SA94": (N + "20-044848", "6-K", "SAP release on its preliminary first quarter 2020 results", "a20-15487_1ex99d1.htm", "EX-99.1"),
    "SA95": (N + "20-049620", "6-K", "SAP Q1 2020 quarterly statement", "a20-16491_1ex99d1.htm", "EX-99.1"),
    "SA96": (N + "20-082243", "6-K", "SAP release on its preliminary second quarter 2020 results", "a20-24436_1ex99d1.htm", "EX-99.1"),
    "SA97": (N + "20-087051", "6-K", "SAP Q2 2020 quarterly statement", "a20-25763_1ex99d1.htm", "EX-99.1"),
    "SA98": (N + "20-118387", "6-K", "SAP Q3 2020 quarterly statement", "tm2034258d1_ex99-1.htm", "EX-99.1"),
    "SA99": (N + "21-004450", "6-K", "SAP release on its preliminary 2020 results", "tm213317d1_ex99-1.htm", "EX-99.1"),
    "SA100": (N + "21-009705", "6-K", "SAP Q4 2020 quarterly statement", "tm214658d1_ex99-1.htm", "EX-99.1"),
    "SA101": (N + "21-027796", "6-K", "SAP release on the dividend for 2020", "tm217959d1_ex99-1.htm", "EX-99.1"),
    "SA102": (N + "21-031847", "20-F", "SAP FY2020 20-F", "sap-20201231x20f.htm", ""),
    "SA103": (N + "21-050009", "6-K", "SAP release on its preliminary first quarter 2021 results", "tm2112966d1_ex99-1.htm", "EX-99.1"),
    "SA104": (N + "21-054106", "6-K", "SAP Q1 2021 quarterly statement", "tm2113763d1_ex99-1.htm", "EX-99.1"),
    "SA105": (N + "21-094727", "6-K", "SAP Q2 2021 quarterly statement", "tm2122797d1_ex99-1.htm", "EX-99.1"),
    "SA106": (N + "21-125659", "6-K", "SAP release on its preliminary third quarter 2021 results", "tm2129890d1_ex99-1.htm", "EX-99.1"),
    "SA107": (N + "21-129675", "6-K", "SAP Q3 2021 quarterly statement", "tm2130746d1_ex99-1.htm", "EX-99.1"),
}
if "--urls" in sys.argv:
    for sid, (acc, _, _, doc, _) in ADD.items():
        print(f"{sid:<6} https://www.sec.gov/Archives/edgar/data/1000184/{acc.replace('-', '')}/{doc}")
    sys.exit()
CHECK = "--check" in sys.argv
b = {"__name__": "gen_sap_2014", "__file__": os.path.join(HERE, "gen_sap_2014.py")}
argv, sys.argv = sys.argv, [b["__file__"], sys.argv[1], "--check"]      # --check: the earlier parts write nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(b["__file__"], encoding="utf-8").read(), b["__file__"], "exec"), b)
sys.argv = argv
assert hashlib.sha256(b["out"].encode()).hexdigest() == BASE_SHA, "gen_sap_2014.py no longer writes the 2008-2017 facts byte for byte"
g = b["g"]
FACTS = json.loads(b["out"])
D, OUT, DAYS, FIXED = g["D"], g["OUT"], g["DAYS"], g["FIXED"]
quote, row, text, norm, sentence, line_index, cells = (g[k] for k in ("quote", "row", "text", "norm", "sentence", "line_index", "cells"))
pct, yy, dated, accepted, iso, guide = g["pct"], g["yy"], g["dated"], g["accepted"], g["iso"], b["guide"]
FY, SEL, ST, DOCS, url = g["FY"], g["SEL"], g["ST"], g["DOCS"], g["url"]
DOCS.update(ADD)
SOURCES = g["SOURCES"] = b["SOURCES"] = FACTS["sources"]
for sid, (acc, form, title, doc, _) in ADD.items():
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url(sid), "supports": ""}
LINE = b["NEW_LINE"]                                                   # cloud and software revenue
SW, SUP, CLOUD, SVC = r"Software licenses", r"Software support", r"Cloud( subscriptions and support)?(\d\))?", r"Services"

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs of FY2017-FY2020: selected data, income statements, history vintages
# ══════════════════════════════════════════════════════════════════
F = {"SA80": 2017, "SA86": 2018, "SA93": 2019, "SA102": 2020}
FY.update(F)
g["RANK"].extend(F)
for sid, fy in F.items():
    lo = line_index(sid, r"^SELECTED FINANCIAL DATA: IFRS")
    years = [str(fy - i) for i in range(5)]
    get = lambda lab: row(sid, lab, 0, lo, lo + 40)[0]
    s, e, w = get("Total revenue"), get("Diluted in €"), get("Diluted")
    assert len(s) == len(e) == len(w) == (6 if fy == 2017 else 5), sid     # the FY2017 report's first figure is the convenience translation into dollars
    s, e, w = s[-5:], e[-5:], w[-5:]
    assert all(1 < x < 5 for x in e) and all(1180 < x < 1210 for x in w), (sid, s, e, w)
    SEL[sid] = {"sales": {y: v / 1000 for y, v in zip(years, s)}, "eps_printed": dict(zip(years, e)), "conv": 1, "continuing": False,
                "eps": dict(zip(years, e)), "shares": dict(zip(years, w))}


def statement(sid):
    ls = text(sid).split("\n")
    return next(i for i, l in enumerate(ls) if re.match(r"Total revenue \| \((5|A\.1)\)", l) and any(x.startswith("Total operating expenses") for x in ls[i:i + 24])) - 10


def stmt(sid):
    """{year: {software, support, services, sales, op, pretax, tax, net}} of the consolidated income statement (three years, EUR millions)"""
    lo, y0 = statement(sid), FY[sid]
    lab = {"software": SW, "support": SUP, "ssrs": "Cloud and software", "services": SVC, "sales": "Total revenue", "op": "Operating profit", "pretax": "Profit before tax",
           "tax": "Income tax expense", "net": "Profit after tax"}
    v = {k: row(sid, l, 0, lo, lo + 45)[0][-3:] for k, l in lab.items()}
    return {str(y0 - k): {n: v[n][k] for n in v} for k in range(3)}


for sid, fy in F.items():
    ST[sid] = stmt(sid)
    assert all(ST[sid][str(fy - k)]["sales"] / 1000 == SEL[sid]["sales"][str(fy - k)] for k in range(3)), (sid, ST[sid])

# ── the one-off test, year by year on each report (reported profit against the profit without the item: the lines are half and twice) ──
item = lambda sid, label: row(sid, label, 0, statement(sid), statement(sid) + 45)[0][-3]
r17, r18, r19, r20 = (item(s, "Restructuring") for s in F)
assert (r17, r18, r19, r20) == (-182, -19, -1130, 3), (r17, r18, r19, r20)
net = {fy: ST[s][str(fy)]["net"] for s, fy in F.items()}
gains = float(sentence("SA102", r"gains from disposal of equity securities and IFRS 9-related fair value adjustments, mainly of Sapphire Ventures investments, totaling €([\d,]+) million \(2019: €596 million\)")
              .group(1).replace(",", ""))
sentence("SA80", r"one-time tax benefits relating to an intra-group transfer of intellectual property rights to SAP SE and the U\.S\. tax reform")
t17 = ST["SA80"]["2017"]
rate16 = ST["SA80"]["2016"]["tax"] / ST["SA80"]["2016"]["pretax"]
gift17 = t17["tax"] - rate16 * t17["pretax"]                           # the whole fall of the tax rate, in EUR millions
up17, down19, up20 = net[2017] / (net[2017] - gift17), net[2019] / (net[2019] - r19), net[2020] / (net[2020] - gains)
assert 1 < up17 < 1.2 and net[2017] / (net[2017] - r17) > 0.95 and net[2018] / (net[2018] - r18) > 0.99 and 0.5 < down19 < 0.8 and 1 < up20 < 2
FACTS["one_off_tests"].update({
    "2017": f"restructuring charges of €{-r17:,.0f}M before tax against profit after tax of €{net[2017]:,.0f}M, and one-time tax benefits (a transfer of intellectual property, the U.S. tax reform) "
            f"without a figure of their own: the whole fall of the tax rate is worth €{gift17:,.0f}M: kept",
    "2018": f"restructuring charges of €{-r18:,.0f}M before tax against profit after tax of €{net[2018]:,.0f}M: kept",
    "2019": f"restructuring charges of €{-r19:,.0f}M before tax against profit after tax of €{net[2019]:,.0f}M: kept (reported profit is {down19 * 100:.0f}% of the profit without them; the line is "
            "50%). No report prints an EPS without only them: the non-IFRS EPS also leaves out acquired intangibles' yearly amortization and share-based pay",
    "2020": f"gains on equity investments, mainly of Sapphire Ventures, of €{gains:,.0f}M before tax against profit after tax of €{net[2020]:,.0f}M: kept (reported profit is {up20:.2f} times the "
            "profit without them; the line is twice). They stand in the non-IFRS EPS as well"})

G = {"SA80": [("Software licences", SW), ("Cloud", CLOUD), ("Software support", SUP), ("Services", SVC)]}
G["SA86"] = G["SA93"] = G["SA102"] = G["SA80"]
CORE = {"SA80": "We derive our revenue from fees charged to our customers for (a) the use of our hosted cloud offerings, (b) licenses to our on-premise software products, and (c) standardized and "
                "premium support services, consulting, customer-specific on-premise software development agreements, training, and other services."}
for sid in ("SA86", "SA93", "SA102"):
    CORE[sid] = sentence(sid, r"We derive our revenue from fees charged to our customers for the use of our hosted cloud offerings, for licenses to our on-premise software products, and for "
                              r"standardized and premium support services, consulting, customer-specific software developments?(?: agreements)?, training, and other services\.").group(0)
LOSS = "Potential loss of existing on-premise customers due to competing cloud market trends"
ENGAGE = "Inability to successfully engage with on-premise customers on their cloud transformation journey"
PRESSURE = "Price pressure, cost increases, and loss of market share through traditional, new, and especially cooperating competitors"
RISK = {"SA80": LOSS, "SA86": LOSS, "SA93": PRESSURE + " and hyperscalers", "SA102": PRESSURE + " and hyperscalers"}
EFFECT = {s: "Adverse revenue effects due to increasing cloud business and conversions from on-premise licenses to cloud subscriptions from existing SAP customers" for s in F}
EFFECT["SA102"] = EFFECT["SA80"].replace("Adverse revenue", "Adverse, near-term revenue")
OFFER = "the use of our hosted cloud offerings"
SHOP = "developing and marketing integrated product and service solutions for e-commerce"
GREEN = {"SA80": "our science-based climate targets reflect the level of decarbonization required to keep the global temperature increase below two degrees Celsius"}
GREEN.update({s: "This target reflects the level of decarbonization required to keep the global temperature increase below" for s in ("SA86", "SA93", "SA102")})
FLEET = "to increase the number of electric vehicles (battery electric vehicles and plug-in hybrid electric vehicles)"


def reads(sid):
    """The themes on the report's own words: CLOUD on the watch list; the others are scoped to businesses SAP does not run (text only)."""
    fy = FY[sid]
    doc = f"FY{fy} 20-F"
    for q in (RISK[sid], EFFECT[sid], OFFER, SHOP, GREEN[sid]):
        quote(sid, q)
    for q in (r"\bstreaming|\bpay-?TV|\bcable (TV|network|television)", r"stranded|Paris Agreement"):
        assert not re.search(q, text(sid), re.I), (sid, q, "read the words first")
    out = {"CLOUD": {"doc": doc, "risk": RISK[sid], "effect": EFFECT[sid], "offering": OFFER,
                     "risk_short": "'potential loss of existing on-premise customers due to competing cloud market trends'" if fy <= 2018 else
                     "'price pressure, cost increases, and loss of market share' through competitors 'and hyperscalers'",
                     "offering_short": "'hosted cloud offerings'"},
           "ECOMMERCE": {"doc": doc, "scope": "physical retail", "words": f"SAP runs no stores, and the report names e-commerce only as something it sells software for ('{SHOP}')"},
           "STREAMING": {"doc": doc, "scope": "linear TV and pay-TV", "words": "SAP owns no TV network or pay-TV bundle, and the report has no word on streaming or pay-TV"},
           "ENERGY_TRANSITION": {"doc": doc, "scope": "oil, gas and coal", "words": f"SAP holds no reserves, and the report's words are about its own emissions ('{GREEN[sid]} ...')"}}
    if fy >= 2019:
        quote(sid, ENGAGE)
    if fy >= 2018:                                                     # in force when the theme goes live (January 2020)
        quote(sid, FLEET)
        out["EV"] = {"doc": doc, "scope": "combustion-engine cars, their parts suppliers and fuel retail",
                     "words": f"SAP makes no cars or parts, and the report names electric vehicles for its own company cars ('{FLEET}')"}
    if fy >= 2019:                                                     # in force when the theme goes live (October 2020)
        assert re.search(r"\bblockchain\b", text(sid), re.I) and not re.search(r"crypto-?(currenc|asset)|bitcoin|stablecoin|digital currenc", text(sid), re.I), (sid, "read the words first")
        out["CRYPTO"] = {"doc": doc, "scope": "payment networks, banks, exchanges and remittance",
                         "words": "SAP runs none of these, and the report names blockchain only as a technology its software uses, with no word on cryptocurrencies"}
    return out


def vintage(sid):
    fy = FY[sid]
    eps, printed, src, sales, shs = g["history"](fy)
    assert all(int(y) >= 2006 for y in src), (sid, src, "IFRS alone")
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    lo = statement(sid)
    three = [(n, row(sid, lab, 0, lo, lo + 20)[0][-3:]) for n, lab in G[sid]]
    groups = [[n, round(v[0] / 1000, 3), pct(v[0], v[1])] for n, v in three]
    assert all(abs(x["sales"] - sum(v[k] for _, v in three)) <= 1 for k, x in enumerate((st, st0))), (sid, "the lines must add up to total revenue")
    ls = text(sid).split("\n")
    END = r"(/ )?Cash and cash equivalents at the end of the period"
    i_cf = next(i for i, l in enumerate(ls) if l.startswith("Net cash flows from operating activities |") and any(re.match(END, x) for x in ls[i:i + 45]))
    flow = lambda lab: row(sid, lab, 0, i_cf, i_cf + 45)[0][-3]
    cfo, capex = flow("Net cash flows from operating activities"), flow("Purchase of intangible assets and property, plant, and equipment")
    cash, bought = flow(END), flow("Purchase of treasury shares")
    assert cfo > 3000 and -1600 < capex < -500 and 3500 < cash < 9000 and bought == {2017: -500, 2018: 0, 2019: 0, 2020: -1492}[fy], (sid, cfo, capex, cash, bought)
    d = {2017: "1.40", 2018: "1.50", 2019: "1.58", 2020: "1.85"}[fy]
    div = float(sentence(sid, rf"the Executive Board intends to propose that a dividend of €({re.escape(d)}) per share").group(1))
    quote(sid, CORE[sid])
    assert not re.search(r"\bcyclical|\boff-?shore", text(sid), re.I), (sid, "read the wording first")
    per = lambda a, x: round(x / a * 100, 2)
    t = DOCS[sid][2]
    return {"published": SOURCES[sid]["published"], "sources": sorted({*src.values(), sid}, key=lambda s: int(s[2:])), "company": "SAP SE", "exchange": "Xetra",
            "listed_symbol": "SAP", "fy_label": f"FY{yy(fy)}", "business_line": "business software, cloud subscriptions, support and services", "eps_normalized": eps, "eps_sources": src,
            "eps_as_published": printed, "eps_basis": {y: "IFRS" for y in src}, "excluded_years": {}, "revenue_eur_b": sales,
            "revenue_label": "total revenue as the latest 20-F prints it: IFRS",
            "shares_m": shs, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": per(st["sales"], st["op"]),
            "prev_fy_op_margin_note": f"FY{yy(fy)} IFRS operating profit €{st['op']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_pretax_margin": per(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} profit before tax €{st['pretax']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_software_pct": pct(st["software"], st0["software"]),
            "prev_fy_support_pct": pct(st["support"], st0["support"]), "tax_rate": round(-st["tax"] / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income tax expense €{-st['tax']:,.0f}M / €{st['pretax']:,.0f}M ({t})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash flows from operating activities €{cfo:,.0f}M less purchases of intangible assets and property, plant and equipment €{-capex:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": f"the FY{yy(fy)} dividend the Executive Board intends to propose ({t})",
            "cash_return_text": f"SAP bought back €{-bought / 1000:.2f}B of its shares in {fy}" if bought else f"SAP bought back no shares in {fy}", "groups": groups,
            "groups_basis": f"FY{yy(fy)} revenue by line ({t})", "kind": "DURABLE", "why": f"'{CORE[sid]}' (FY{fy} 20-F); the report does not call its business cyclical",
            "services_share": round(st["services"] / st["sales"] * 100, 1), "theme_reads": reads(sid), "pe_window_start": None,
            "normalization": "diluted earnings per share, each year from the latest 20-F that prints it: IFRS", "accounts": "IFRS"}


FACTS["history_vintages"] += [vintage(s) for s in F]

# ══════════════════════════════════════════════════════════════════
# 2. The prints: IFRS, each quarter against the year-ago quarter as its own release prints it
# ══════════════════════════════════════════════════════════════════
PR = {"SA78": (2017, 4, "January 30, 2018"), "SA81": (2018, 1, "April 24, 2018"), "SA82": (2018, 2, "July 19, 2018"), "SA83": (2018, 3, "October 18, 2018"), "SA84": (2018, 4, "January 29, 2019"),
      "SA87": (2019, 1, "April 24, 2019"), "SA88": (2019, 2, "July 18, 2019"), "SA90": (2019, 3, "October 21, 2019"), "SA91": (2019, 4, "January 28, 2020"), "SA95": (2020, 1, "April 21, 2020"),
      "SA97": (2020, 2, "July 27, 2020"), "SA98": (2020, 3, "October 25, 2020"), "SA100": (2020, 4, "January 29, 2021"), "SA104": (2021, 1, "April 22, 2021"), "SA105": (2021, 2, "July 21, 2021"),
      "SA107": (2021, 3, "October 21, 2021")}


def released(sid, date):
    """The release's own dateline is its date; without evidence of its hour, one made on a weekly date counts from the next trading day."""
    md, y = date.split(", ")
    m = re.search(rf"W(?:ALLDORF|alldorf), Germany ?[—–] ?{re.escape(md)}(?:th|st|nd|rd)?, {y}\b", norm(text(sid)))
    assert m, (sid, date)
    quote(sid, m.group(0))
    day = iso(date)
    assert 0 <= (accepted(DOCS[sid][0]).date() - dt.date.fromisoformat(day)).days <= 6, (sid, "the 6-K came later")
    SOURCES[sid].update(published=day, filed=f"released {day}, before the 6-K")
    return day


PUBLIC = b["PUBLIC"]
PRESS, CALL = r"press conference [^.]{0,60}?at 10:00 AM \(CET\)", r"financial analyst conference call [^.]{0,60}?at 2:00 PM \(CES?T\)"
HOURS = {s: PRESS if q == 4 else CALL for s, (_, q, _) in PR.items()}
HOURS["SA98"] = r"extended earnings conference call .{0,170}?from 2:00 – 3:30 PM \(CET\)"
SAME_DAY = {"SA100"}                                                   # a Friday, the weekly date: that day's press conference at 10:00 shows it public before the close

# Q1 2020: the exhibit prints its tables only as page images (g164911mqi012.gif, page 12, the income statement; g164911mqi016.gif, page 16, the reconciliation). Read by eye.
IMAGE = {"software_m": [451.0, 650.0], "support_m": [2934.0, 2838.0], "ssrs_m": [5397.0, 5044.0], "services_m": [1124.0, 1048.0], "sales_m": [6521.0, 6091.0], "op_m": [1210.0, -136.0],
         "pretax_m": [1122.0, -140.0]}
IMAGE_EPS, IMAGE_CLOUD, IMAGE_CC, IMAGE_OM = [0.68, -0.10], [2011.0, 1555.0], 5.0, 18.6


def flat_rows(sid, start, end):
    """The rows of a table that the converted exhibit gives as one run of text: {label: figures}."""
    t = norm(text(sid))
    i = t.index(start)
    t = t[i:t.index(end, i) + len(end)]
    quote(sid, t)

    def get(lab, n=2):
        m = re.search(rf" {lab}((?: [–-]?[\d,]+(?:\.\d+)?)+)", t)
        return [float(x.replace("–", "-").replace(",", "")) for x in m.group(1).split()][:n] if n else [float(x.replace("–", "-").replace(",", "")) for x in m.group(1).split()]
    return get, t


PRINTS = []
for sid, (fy, q, date) in PR.items():
    d = released(sid, date)
    hour = sentence(sid, HOURS[sid]).group(0)
    lines = text(sid).split("\n")

    def shares(s):
        m = re.search(r"weighted aver ?age number of shares was ([\d,]+) million \( ?diluted:? ([\d,]+) million", s)
        n, dil = (float(x.replace(",", "")) for x in m.groups())       # the basic count, as in the earlier ranges; the diluted one is the same or a million more
        assert 0 <= dil - n <= 1, (sid, m.group(0))
        quote(sid, m.group(0))
        return n

    def block(lo):
        lo -= 4
        get = lambda lab: row(sid, lab, 0, lo, lo + 50)[0][:2]
        r = {"software_m": get(SW), "support_m": get(SUP), "ssrs_m": get("Cloud and software"), "services_m": get(SVC), "sales_m": get("Total revenue"),
             "op_m": get(r"Operating profit( \(loss\))?"), "pretax_m": get(r"Profit( \(loss\))? before tax")}
        return r, get(r"Earnings per share, diluted \(in €\)(1\)|\(1\))"), shares(" ".join(lines[lo:lo + 55])), get("Income tax expense"), get(CLOUD)

    if sid == "SA95":
        raw, eps, sh, cloud, cc, om_printed = IMAGE, IMAGE_EPS, shares(norm(text(sid))), IMAGE_CLOUD, IMAGE_CC, IMAGE_OM
        # the figures against the printed growth rates, and against what the exhibit's own text layer gives
        for k, p in (("software_m", -31), ("support_m", 3), ("ssrs_m", 7), ("services_m", 7), ("sales_m", 7)):
            assert abs(pct(*raw[k]) - p) <= 0.5, (sid, k)
        assert round((eps[0] * sh)) in range(806, 822) and raw["op_m"][1] == PRINTS[-4]["raw"]["op_m"][0] and raw["sales_m"][1] == PRINTS[-4]["raw"]["sales_m"][0], sid
        quote(sid, "Operating profit (loss) (IFRS) –136 827 1,6792,1024,473 1,210")
    elif sid == "SA105":
        get, t = flat_rows(sid, "(A.1) Consolidated Income Statements – Quarter € millions, unless otherwise stated Q2 2021 Q2 2020 ∆ in %", "1,180 million), respectively (treasury stock excluded)")
        raw = {k: get(lab) for k, lab in (("software_m", SW), ("support_m", SUP), ("ssrs_m", "Cloud and software"), ("services_m", SVC), ("sales_m", "Total revenue"),
                                          ("op_m", r"Operating profit \(loss\)"), ("pretax_m", r"Profit \(loss\) before tax"))}
        eps, sh, cloud = get(r"Earnings per share, diluted \(in €\)1\)"), shares(t), get("Cloud")
        rec, _ = flat_rows(sid, "(E.1) Reconciliation from Non-IFRS Numbers to IFRS Numbers – Quarter € millions", "Operating Expense Numbers")
        v = rec("Cloud and software", 0)
        assert len(v) == 11 and [v[0], v[5]] == raw["ssrs_m"], (sid, v)
        cc = v[-1]
        om_printed = float(sentence(sid, r"Operating margin \(in %\) (14\.8) 28\.8").group(1))
    else:
        # the consolidated income statements: the first licence line with the quarter's expenses and at most three figures a row; the year's or the half's comes second
        starts = [i for i, l in enumerate(lines) if re.match(rf"{SW} \|", l) and len(cells(l)) <= 3 and any(x.startswith("Research and development") for x in lines[i:i + 25])]
        lo = starts[0]
        assert re.search(rf"\| Q{q} {fy} \| Q{q} {fy - 1} \| \S+ in ?%", " ".join(lines[lo - 6:lo])), (sid, lines[lo - 6:lo])
        raw, eps, sh, _, cloud = block(lo)
        # the line's growth at constant currencies: the last figure of the same quarter's reconciliation row
        l = next(x for x in lines[lo + 60:] if re.match(r"Cloud and software \|", x) and len(cells(x)) == 11 and cells(x)[0] == raw["ssrs_m"][0] and abs(cells(x)[5] - raw["ssrs_m"][1]) <= 1)
        quote(sid, l)
        cc = cells(l)[-1]
        om_printed = next(cells(x)[0] for x in lines[lo:] if re.match(r"Operating margin \(in %\) \|", x))
    assert 1175 < sh < 1200 and -0.2 < eps[0] < 4, (sid, sh, eps)
    assert all(abs(raw["ssrs_m"][k] + raw["services_m"][k] - raw["sales_m"][k]) <= 1 and abs(raw["software_m"][k] + raw["support_m"][k] + cloud[k] - raw["ssrs_m"][k]) <= 1 for k in (0, 1)), (sid, raw)
    gr = lambda k: pct(*raw[k])
    om = [raw["op_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    pm = [raw["pretax_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    assert abs(om_printed - om[0]) < 0.06, (sid, om_printed, om)
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    two = lambda n, v: f"{n} €{v[0]:,.0f}M against €{v[1]:,.0f}M"
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}",
          "release_time": f"hour of the release not stated; {PUBLIC + ': ' if sid in SAME_DAY else ''}{hour}",
          "raw": raw, "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr("sales_m"), "software_pct": gr("software_m"), "support_pct": gr("support_m"),
          "services_pct": gr("services_m"), "ssrs_pct": gr("ssrs_m"), "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "pretax_margin": round(pm[0], 2),
          "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": "diluted, IFRS", "shares_m": sh,
          "shares_basis": f"weighted average of the quarter, treasury stock excluded ({DOCS[sid][2]})", "ssrs_cc_pct": cc,
          "ssrs_note": f"{LINE} {cc:+g}% (non-IFRS, at constant currencies), as the release prints it ({gr('ssrs_m'):+.1f}% as reported)",
          "factors_note": ", ".join([two("software licences", raw["software_m"]), two("cloud subscriptions and support" if fy < 2019 else "cloud", cloud),
                                     two("software support", raw["support_m"]), two("services", raw["services_m"])]),
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)", "line": LINE}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        y2 = starts[1]
        assert re.search(rf"Q1–Q4 {fy} \| Q1–Q4 {fy - 1} \|", " ".join(lines[y2 - 6:y2])), sid
        yr, ye, yn, yt, _ = block(y2)
        t = DOCS[sid][2]
        ys, yo, yp = yr["sales_m"], yr["op_m"], yr["pretax_m"]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": None,
                           "normalization_note": f"FY{yy(fy)} €{ye[0]:.2f} diluted, IFRS, as the release prints it",
                           "revenue_eur_b": round(ys[0] / 1000, 3), "shares_m": round(yn, 3), "op_margin": round(yo[0] / ys[0] * 100, 2),
                           "op_margin_note": f"FY{yy(fy)} IFRS operating profit €{yo[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} profit before tax €{yp[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "sales_growth": pct(*ys), "software_pct": pct(*yr["software_m"]), "support_pct": pct(*yr["support_m"]), "tax_rate": round(-yt[0] / yp[0], 4),
                           "tax_note": f"FY{yy(fy)} income tax expense €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M"}
    PRINTS.append(pr)
FACTS["prints"] += PRINTS

# a check of the page images' reading only (nothing is stored from it): the next release's half-year less its second quarter gives the same first quarter
_l = text("SA97").split("\n")
_s = [i for i, l in enumerate(_l) if re.match(rf"{SW} \|", l) and len(cells(l)) <= 3 and any(x.startswith("Research and development") for x in _l[i:i + 25])]
for _k, _lab in (("software_m", SW), ("support_m", SUP), ("ssrs_m", "Cloud and software"), ("services_m", SVC), ("sales_m", "Total revenue"), ("op_m", r"Operating profit( \(loss\))?"),
                 ("pretax_m", r"Profit( \(loss\))? before tax")):
    _v = [next(cells(x) for x in _l[i - 4:i + 46] if re.fullmatch(_lab, x.split("|")[0].strip()) and cells(x)) for i in _s[:2]]
    assert abs(_v[1][0] - _v[0][0] - IMAGE[_k][0]) <= 1, ("the page image is misread", _k, _v)

# ══════════════════════════════════════════════════════════════════
# 3. The outlooks for the year
# ══════════════════════════════════════════════════════════════════
released("SA89", "October 10, 2019")
released("SA94", "April 8, 2020")
released("SA96", "July 8, 2020")
released("SA99", "January 14, 2021")
released("SA103", "April 13, 2021")
released("SA106", "October 12, 2021")
GUIDES, RNG = g["GUIDES"], g["RNG"]
g["SOURCES"] = SOURCES
n0 = len(GUIDES)
g["PRINTS"] += PRINTS                                                  # guide() names an outlook by its quarter
LEVEL = b["LEVEL"]
fmt = lambda x: f"{x:+g}%" if x else "0%"


def outlook(fy, sid, pattern, growth, note, profit, computed=False, **more):
    """An outlook for cloud and software revenue at constant currencies. pattern: the sentence, its last two groups the growth range as printed ("flat" is 0);
    growth: the range expected. computed: the release prints the level only, and the range is that level against the year before's figure in the same release."""
    m = sentence(sid, pattern)
    lo, hi = growth
    if not computed:
        assert [0.0 if x in ("flat", "Flat") else float(x) for x in m.groups()[-2:]] == [lo, hi], (sid, m.groups())
    if sid in SAME_DAY:
        more["hour"] = f"{PUBLIC}: SAP '{sentence(sid, HOURS[sid]).group(0)}'"
    text_note = f"non-IFRS cloud and software revenue {fmt(lo)} to {fmt(hi)} at constant currencies{note}" + LEVEL
    guide(fy, sid, m.group(0), note=text_note, line=LINE, **more)
    x = GUIDES[-1]
    x["growth"], x["growth_quote"] = [float(lo), float(hi)], m.group(0).rstrip(".")
    order = ["fy", "published", "source", "doc", "words", "growth", "growth_quote", "reading", "line", "hour"]
    GUIDES[-1] = {k: x[k] for k in order if k in x}
    sentence(sid, rf"€{re.escape(profit[0])}(?: billion)? ?(?:–|-|to) ?€?{re.escape(profit[1])} billion")


G1 = r"(\d+(?:\.\d+)?)%? ?(?:–|-|to) ?(\d+(?:\.\d+)?)%"
CS = r"[Nn]on-IFRS cloud and software revenue "
B17, B18, B19, B20 = r"\(2017: €19\.55 billion\)", r"\(2018: €20\.66 billion\)", r"\(2019: €23\.09 billion\)", r"\(2020: €23\.23 billion\)"
TOT = "; the outlook for total revenue is {}"
NEWSTD = "; 2018 is under the new revenue standard, whose benefit SAP puts at 'substantially less than €0.1 billion'"
sentence("SA78", r"Revenues are expected to experience a benefit of substantially less than €0\.1 billion")
sentence("SA78", r"This outlook does not include any contributions from Callidus Software Inc\.")
outlook(2018, "SA78", rf"The Company expects full year 2018 {CS}to be in a range of €20\.7 – €21\.1 billion at constant currencies {B17}\. This range represents a growth rate of {G1} at constant currencies\.",
        (6, 8), ", Callidus left out" + TOT.format("+5% to +7%") + NEWSTD, ("7.3", "7.5"))
sentence("SA81", r"SAP is raising its outlook to reflect the closing of the Callidus acquisition on April 5, 2018")
outlook(2018, "SA81", rf"{CS}to be in a range of €20\.85 – €21\.25 billion at constant currencies {B17}, up {G1} at constant currencies\.", (6.5, 8.5),
        ", Callidus included" + TOT.format("+5.5% to +7.5%"), ("7.35", "7.50"))
outlook(2018, "SA82", rf"{CS}is now expected to be in a range of €21\.025 to €21\.250 billion at constant currencies {B17}, up {G1} at constant currencies\.", (7.5, 8.5),
        ", Callidus included" + TOT.format("+6% to +7.5%"), ("7.400", "7.500"))
outlook(2018, "SA83", rf"{CS}is now expected to be in a range of €21\.150 – €21\.350 billion at constant currencies {B17}, up {G1} at constant currencies\.", (8, 9),
        ", Callidus included" + TOT.format("+7.5% to +8.5%"), ("7.425", "7.525"))
W19 = ", Qualtrics included from its purchase on January 23, 2019; the outlook for total revenue is words only"
outlook(2019, "SA84", rf"{CS}is expected to be in a range of €22\.4 – €22\.7 billion at constant currencies {B18}, up {G1} at constant currencies\.", (8.5, 10), W19, ("7.7", "8.0"))
sentence("SA84", r"SAP expects total revenues to increase strongly, at a rate slightly lower than operating profit")
for sid in ("SA87", "SA88", "SA89", "SA90"):
    outlook(2019, sid, rf"{CS}to be in a range of €22\.4 – €22\.7 billion at constant currencies {B18}, up {G1} at constant currencies\.", (8.5, 10), W19, ("7.85", "8.05"))
    sentence(sid, r"SAP expects total revenues to increase strongly, at a rate lower than operating profit")
outlook(2020, "SA91", rf"{CS}is expected to be in a range of €24\.7 – €25\.1 billion at constant currencies {B19}, up {G1} at constant currencies", (7, 9), TOT.format("+6% to +8%"), ("8.9", "9.3"))
COVID = "; the revised outlook 'to reflect the estimated impact of the COVID-19 crisis'"
sentence("SA94", r"The Company is updating its 2020 outlook to reflect the estimated impact of the COVID-19 crisis\.")
T20 = TOT.format("+1% to +3%")
outlook(2020, "SA94", rf"{CS}is now expected to be in a range of €23\.4 to €24\.0 billion at constant currencies {B19}, up {G1} at constant currencies\.", (1, 4), COVID + T20, ("8.1", "8.7"))
outlook(2020, "SA95", rf"{CS}to be in a range of €23\.4 to €24\.0 billion at constant currencies {B19}, up {G1} at constant currencies\.", (1, 4), T20, ("8.1", "8.7"))
for sid in ("SA96", "SA97"):
    outlook(2020, sid, rf"{CS}is still expected to be in a range of €23\.4 to €24\.0 billion at constant currencies {B19}, up {G1} at constant currencies\.", (1, 4), T20, ("8.1", "8.7"))
# the cut of October 2020 prints levels alone: each end against the year before's figure, which the same release's key figures print
_r = next(l for l in text("SA98").split("\n") if l.startswith("Cloud and software (non-IFRS) |"))
quote("SA98", _r)
base19 = cells(_r)[4]
assert base19 == 23093 and cells(_r)[:4] == [5070, 5520, 5647, 6857], _r
sentence("SA98", r"SAP is therefore updating its full year 2020 outlook and now expects:")
c0, c1 = (pct(x, base19) for x in (23100, 23600))
outlook(2020, "SA98", rf"€23\.1 – 23\.6 billion {CS}at constant currencies \(previously €23\.4 – 24\.0 billion\)", (c0, c1),
        f"; the release prints the level alone: €23.1 to €23.6 billion against the €{base19:,.0f} million of 2019 in its key figures; the outlook for total revenue is a level as well", ("8.1", "8.5"),
        computed=True)


def preliminary(fy, sid, words, growth, start, base, note):
    """Preliminary figures for the year, used as points: the margin is the base the release names plus the change it states at constant currencies."""
    guide(fy, sid, words, growth, note=note, line=LINE)
    l = next(x for x in text(sid).split("\n") if x.startswith(start))
    v = cells(l)
    assert v[4] == base and len(v) == 7, (sid, v)
    quote(sid, l)
    GUIDES[-1].update(margin=[round(base + v[6], 1)] * 2, margin_quote=f"non-IFRS operating margin {v[3]:g}% ({fy - 1}: {base:g}%), {v[6]:+g} points at constant currencies", margin_base=base,
                      margin_base_note=f"the {fy - 1} non-IFRS operating margin the release names", margin_item_pp=0.0)


preliminary(2020, "SA99", "Cloud and software revenue was up 1% year over year to €23.23 billion (IFRS and non-IFRS) and up 3% (non-IFRS at constant currencies).",
            (r"to €23\.23 billion \(IFRS and non-IFRS\) and up (3)% \(non-IFRS at constant currencies\)", 1, 1), "Operating margin (in %) | 24.2 |", 29.7,
            "preliminary figures for the year: non-IFRS cloud and software revenue +3% at constant currencies; the release also gives an outlook for 2021, which counts once 2020 joins the history")
sentence("SA99", r"0\.8 percentage points to 30\.5% \(non-IFRS at constant currencies\) for the full year")
N21 = "; no outlook for total revenue"
for sid in ("SA99", "SA100"):
    outlook(2021, sid, rf"SAP expects €23\.3 – 23\.8 billion {CS}at constant currencies {B20}, (flat) to up (\d)% at constant currencies", (0, 2), N21, ("7.8", "8.2"))
for sid in ("SA103", "SA104"):
    outlook(2021, sid, rf"€23\.4 – 23\.8 billion {CS}at constant currencies {B20}, up {G1} at constant currencies\.", (1, 2), N21, ("7.8", "8.2"))
CS2 = r"cloud and software revenue "
outlook(2021, "SA105", rf"€23\.6 – 24\.0 billion {CS2}at constant currencies {B20}, up {G1} at constant currencies\.", (2, 3), N21, ("7.95", "8.25"))
outlook(2021, "SA106", rf"€23\.8 – 24\.2 billion {CS2}at constant currencies \(2020: €23\.2 ?3 billion\), up {G1} at constant currencies\.", (2, 4), N21, ("8.1", "8.3"))
outlook(2021, "SA107", rf"€23\.8 – 24\.2 billion {CS}at constant currencies {B20}, up {G1} at constant currencies\.", (2, 4), N21, ("8.1", "8.3"))
FACTS["guides"] += GUIDES[n0:]

# ══════════════════════════════════════════════════════════════════
# 4. The dividends announced before each 20-F, and the price basis
# ══════════════════════════════════════════════════════════════════
for sid, fy, date, d in (("SA79", 2017, "February 21, 2018", "1.40"), ("SA85", 2018, "February 21, 2019", "1.50"), ("SA92", 2019, "February 19, 2020", "1.58"), ("SA101", 2020, "February 25, 2021", "1.85")):
    released(sid, date)
    sentence(sid, rf"recommend that shareholders approve a dividend of €{re.escape(d)} per share for (?:the )?fiscal year {fy}")
    FACTS["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "annual": float(d),
                               "note": f"the FY{yy(fy)} dividend the {'Executive Board and the Supervisory Board recommend' if fy == 2017 else 'Supervisory Board recommends'} (release of {SOURCES[sid]['published']})"})
sentence("SA92", r"the entire €1\.5 billion of enhanced capital return for 2020 exclusively to buy back shares")
PB = FACTS["price_basis"]
i = line_index("SA80", r"^Annual Highs and Lows")                      # the last report with a table of yearly highs and lows
l = next(x for x in text("SA80").split("\n")[i:i + 8] if x.startswith("2017 |"))
quote("SA80", l)
v = cells(l)[:2]
c = [x for d_, x in FIXED.items() if d_[:4] == "2017"]
assert all(abs(a - z) <= 0.0061 for a, z in zip((max(c), min(c)), v)), (max(c), min(c), v)
PB["yearly_close_high_low"]["2017"] = {"high": v[0], "low": v[1], "printed": v, "tolerance": 0.0, "source": "SA80"}
m = sentence("SA80", r"On (February \d+, 2018), the closing sales price per ordinary share on the Frankfurt Stock Exchange \(Xetra Trading System\) was €([\d.]+\d)")
assert abs(FIXED[iso(m.group(1))] - float(m.group(2))) <= 0.0061
PB["single_closes"][iso(m.group(1))] = {"close": float(m.group(2)), "source": "SA80"}
for sid, y in (("SA86", "2018"), ("SA93", "2019"), ("SA102", "2020")):   # after it: the year-end share price in each report's notes on share-based payments
    d_ = max(x for x in DAYS if x[:4] == y)
    l = next(x for x in text(sid).split("\n") if x.startswith("Share price |"))
    quote(sid, l)
    v = set(cells(l))
    assert len(v) == 1 and abs(FIXED[d_] - min(v)) <= 0.0061, (sid, d_, v, FIXED[d_])
    PB["single_closes"][d_] = {"close": min(v), "source": sid}

SUPPORTS = {"SA79": "the dividend recommended for 2017", "SA85": "the dividend recommended for 2018", "SA89": "preliminary results of the third quarter of 2019, outlook",
            "SA92": "the dividend recommended for 2019", "SA94": "preliminary results of the first quarter of 2020, outlook", "SA95": "income statement of the quarter (printed as page images), outlook",
            "SA96": "preliminary results of the second quarter of 2020, outlook", "SA99": "preliminary figures for 2020, outlook for 2021", "SA101": "the dividend recommended for 2020",
            "SA103": "preliminary results of the first quarter of 2021, outlook", "SA106": "preliminary results of the third quarter of 2021, outlook"}
for sid in ADD:
    SOURCES[sid]["supports"] = SUPPORTS.get(sid) or ("selected financial data, income statement, cash flow statement, share prices" if sid in F else "income statement of the quarter, outlook")
docs = [k for k in FACTS if k.startswith("_doc")]
FACTS = {**{k: FACTS.pop(k) for k in docs}, "_doc_2018_2021": "2018-2021 appended by retro/generators/sap/gen_sap_2018.py from the 20-F and 6-K filings of those years; the 2008-2017 facts are "
         "unchanged (asserted by hash).", **FACTS}
BASE = json.loads(b["out"])
for k, v in BASE.items():                                              # append only
    if isinstance(v, list):
        assert FACTS[k][:len(v)] == v, k
    elif isinstance(v, dict):
        assert all(FACTS[k][a] == z for a, z in v.items() if k != "price_basis"), k
        assert k != "price_basis" or all(FACTS[k][a][y] == z for a in v for y, z in v[a].items()), k
    else:
        assert FACTS[k] == v, k
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sap.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(FACTS['history_vintages'])} vintages, {len(FACTS['prints'])} prints, {len(FACTS['guides'])} outlooks, "
          f"{sum(map(len, g['CHECKLIST'].values()))} quoted lines")
