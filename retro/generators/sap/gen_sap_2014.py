#!/usr/bin/env python3
"""
Extend retro/facts/SAP.json (SAP AG, from July 2014 SAP SE; Xetra: SAP) with 2014-2017, from its forms 20-F and 6-K (SEC CIK 1000184).

    python3 -I retro/generators/sap/gen_sap_2014.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sap_2010.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 2014-02-01 --to 2017-12-31 --forms 6-K 6-K/A 20-F
gen_sap_2010.py (and through it gen_sap.py) runs first, in memory, and its 2008-2013 facts must be byte for byte the committed ones (BASE_SHA); this file
only appends to them. Every figure comes from its own labelled row, every rate is computed and every quotation is asserted in its own filing. Writes
DIR/checklist_sap.json for all parts. Later ranges append to this sheet, so keep it byte-stable.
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
BASE_SHA = "44ed82c41cae69828218faa76e528b060ac95180712678befdb3fc55a72e8465"      # sha256 of the sheet gen_sap_2010.py writes
ADD = {     # id: (accession, form, title, main document, exhibit read: "" the form itself)
    "SA51": ("0001193125-14-008711", "6-K", "SAP release on its preliminary 2013 results", "d657065dex991.htm", "EX-99.1"),
    "SA52": ("0001193125-14-019521", "6-K", "SAP Q4 2013 results release", "d660444dex991.htm", "EX-99.1"),
    "SA53": ("0001193125-14-109290", "20-F", "SAP FY2013 20-F", "d679397d20f.htm", ""),
    "SA54": ("0001193125-14-151635", "6-K", "SAP Q1 2014 results release", "d712946dex991.htm", "EX-99.1"),
    "SA55": ("0001193125-14-262093", "6-K", "SAP 6-K on its change of legal form", "d753954d6k.htm", ""),
    "SA56": ("0001193125-14-272205", "6-K", "SAP Q2 2014 results release", "d760457dex991.htm", "EX-99.1"),
    "SA57": ("0001193125-14-376813", "6-K", "SAP Q3 2014 results release", "d807278dex991.htm", "EX-99.1"),
    "SA58": ("0001193125-15-009922", "6-K", "SAP release on its preliminary 2014 results", "d851400dex991.htm", "EX-99.1"),
    "SA59": ("0001193125-15-015559", "6-K", "SAP Q4 2014 results release", "d854663dex991.htm", "EX-99.1"),
    "SA60": ("0001193125-15-099258", "20-F", "SAP FY2014 20-F", "d875102d20f.htm", ""),
    "SA61": ("0001193125-15-140902", "6-K", "SAP Q1 2015 results release", "d912993dex991.htm", "EX-99.1"),
    "SA62": ("0001193125-15-260668", "6-K", "SAP Q2 2015 results release", "d55126dex991.htm", "EX-99.1"),
    "SA63": ("0001193125-15-342024", "6-K", "SAP release on its preliminary third quarter 2015 results", "d67237dex991.htm", "EX-99.1"),
    "SA64": ("0001193125-15-351472", "6-K", "SAP Q3 2015 results release", "d41809dex991.htm", "EX-99.1"),
    "SA65": ("0001193125-16-427377", "6-K", "SAP release on its preliminary 2015 results", "d112780dex991.htm", "EX-99.1"),
    "SA66": ("0001193125-16-436203", "6-K", "SAP Q4 2015 results release", "d123101dex991.htm", "EX-99.1"),
    "SA67": ("0001193125-16-520379", "20-F", "SAP FY2015 20-F", "d138619d20f.htm", ""),
    "SA68": ("0001193125-16-537810", "6-K", "SAP release on its preliminary first quarter 2016 results", "d150919dex991.htm", "EX-99.1"),
    "SA69": ("0001193125-16-549515", "6-K", "SAP Q1 2016 quarterly statement", "d178710dex991.htm", "EX-99.1"),
    "SA70": ("0001193125-16-657477", "6-K", "SAP Q2 2016 quarterly statement", "d227291dex991.htm", "EX-99.1"),
    "SA71": ("0001193125-16-745973", "6-K", "SAP Q3 2016 quarterly statement", "d271302dex991.htm", "EX-99.1"),
    "SA72": ("0001193125-17-017387", "6-K", "SAP Q4 2016 quarterly statement", "d296734dex991.htm", "EX-99.1"),
    "SA73": ("0001193125-17-054852", "6-K", "SAP release on the dividend for 2016", "d284438dex991.htm", "EX-99.1"),
    "SA74": ("0001193125-17-060157", "20-F", "SAP FY2016 20-F", "d344005d20f.htm", ""),
    "SA75": ("0001193125-17-137802", "6-K", "SAP Q1 2017 quarterly statement", "d359960dex991.htm", "EX-99.1"),
    "SA76": ("0001193125-17-235721", "6-K", "SAP Q2 2017 quarterly statement", "d415554dex991.htm", "EX-99.1"),
    "SA77": ("0001193125-17-316057", "6-K", "SAP Q3 2017 quarterly statement", "d336810dex991.htm", "EX-99.1"),
}
if "--urls" in sys.argv:
    for sid, (acc, _, _, doc, _) in ADD.items():
        print(f"{sid:<5} https://www.sec.gov/Archives/edgar/data/1000184/{acc.replace('-', '')}/{doc}")
    sys.exit()
CHECK = "--check" in sys.argv
b = {"__name__": "gen_sap_2010", "__file__": os.path.join(HERE, "gen_sap_2010.py")}
argv, sys.argv = sys.argv, [b["__file__"], sys.argv[1], "--check"]      # --check: the earlier parts write nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(b["__file__"], encoding="utf-8").read(), b["__file__"], "exec"), b)
sys.argv = argv
assert hashlib.sha256(b["out"].encode()).hexdigest() == BASE_SHA, "gen_sap_2010.py no longer writes the 2008-2013 facts byte for byte"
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
NEXT_DAY = lambda day: next(d for d in DAYS if d > day)
OLD_LINE, NEW_LINE = "software and software-related service revenue", "cloud and software revenue"
SW, SUP = r"Software( licenses)?", r"(Software )?[Ss]upport"
SSRS, SVC = r"Software and software-related service revenue|Cloud and software", r"Professional services and other service revenue|Services"

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs of FY2013-FY2016: selected data, income statements, history vintages
# ══════════════════════════════════════════════════════════════════
F = {"SA53": 2013, "SA60": 2014, "SA67": 2015, "SA74": 2016}
FY.update(F)
g["RANK"].extend(F)
for sid, fy in F.items():
    lo = line_index(sid, r"^(SELECTED FINANCIAL DATA|Selected Financial Data): IFRS")
    years = [str(fy - i) for i in range(5)]
    get = lambda lab: row(sid, lab, 0, lo, lo + 40)[0][1:]             # the first figure is the convenience translation into dollars
    s, e, w = get("Total revenue"), get("Diluted in €"), get("Diluted")
    assert len(s) == len(e) == len(w) == 5 and all(1 < x < 4 for x in e) and all(1180 < x < 1210 for x in w), (sid, s, e, w)
    SEL[sid] = {"sales": {y: v / 1000 for y, v in zip(years, s)}, "eps_printed": dict(zip(years, e)), "conv": 1, "continuing": False,
                "eps": dict(zip(years, e)), "shares": dict(zip(years, w))}


def statement(sid):
    ls = text(sid).split("\n")
    return next(i for i, l in enumerate(ls) if re.match(r"Total revenue \| \(5\) \|", l) and any(x.startswith("Total operating expenses") for x in ls[i:i + 24])) - 10


def stmt(sid):
    """{year: {software, support, services, sales, op, pretax, tax, net}} of the consolidated income statement (three years, EUR millions)"""
    lo, y0 = statement(sid), FY[sid]
    lab = {"software": SW, "support": SUP, "ssrs": SSRS, "services": SVC, "sales": "Total revenue", "op": "Operating profit", "pretax": "Profit before tax",
           "tax": "Income tax expense", "net": "Profit after tax"}
    v = {k: row(sid, l, 0, lo, lo + 45)[0][-3:] for k, l in lab.items()}
    return {str(y0 - k): {n: v[n][k] for n in v} for k in range(3)}


for sid, fy in F.items():
    ST[sid] = stmt(sid)
    assert all(ST[sid][str(fy - k)]["sales"] / 1000 == SEL[sid]["sales"][str(fy - k)] for k in range(3)), (sid, ST[sid])

# ── the one-off test, year by year on each report (reported profit against the profit without the item: the lines are half and twice) ──
item = lambda sid, label: row(sid, label, 0, statement(sid), statement(sid) + 45)[0][-3]
r13, r14, r15, r16 = (item(s, "Restructuring") for s in F)
l14, t14 = item("SA60", "TomorrowNow and Versata litigation"), item("SA60", "Income tax TomorrowNow and Versata litigation")
assert (r13, r14, r15, r16, l14, t14) == (-70, -126, -621, -28, -309, 86), (r13, r14, r15, r16, l14, t14)
net = {fy: ST[s][str(fy)]["net"] for s, fy in F.items()}
share = {2014: net[2014] / (net[2014] - l14 - t14 - r14), 2015: net[2015] / (net[2015] - r15)}
assert net[2013] / (net[2013] - r13) > 0.95 and share[2014] > 0.5 and share[2015] > 0.5 and net[2016] / (net[2016] - r16) > 0.95
FACTS["one_off_tests"].update({
    "2013": f"restructuring charges of €{-r13:,.0f}M before tax against profit after tax of €{net[2013]:,.0f}M: kept",
    "2014": f"the TomorrowNow and Versata litigation, €{-l14 - t14:,.0f}M after tax, and restructuring charges of €{-r14:,.0f}M before tax, against profit after tax of €{net[2014]:,.0f}M: kept "
            f"(reported profit is {share[2014] * 100:.0f}% of the profit without them; the line is 50%). No report prints an EPS without only them: the non-IFRS EPS also leaves out acquired "
            "intangibles' yearly amortization and share-based pay",
    "2015": f"restructuring charges of €{-r15:,.0f}M before tax against profit after tax of €{net[2015]:,.0f}M: kept (reported profit is {share[2015] * 100:.0f}% of the profit without them)",
    "2016": f"restructuring charges of €{-r16:,.0f}M before tax against profit after tax of €{net[2016]:,.0f}M: kept"})

G = {"SA53": [("Software", "Software"), ("Cloud", "Cloud subscriptions and support"), ("Support", "Support"), ("Consulting", "Consulting")],
     "SA60": [("Software", "Software"), ("Cloud", "Cloud subscriptions and support"), ("Support", "Support"), ("Professional and other services", SVC)],
     "SA67": [("Software licences", "Software licenses"), ("Cloud", "Cloud subscriptions and support"), ("Software support", "Software support"), ("Services", "Services")]}
G["SA74"] = G["SA67"]
CORE = {"SA53": "We derive our revenue from fees charged to our customers for licensing of on-premise software products and solutions, and the use of our cloud solutions by subscription.",
        "SA60": "We derive our revenue from fees charged to our customers for the use of our cloud solutions and for licensing of on-premise software products and solutions.",
        "SA67": "We derive our revenue from fees charged to our customers for the use of our cloud solutions, for licensing of on-premise software products and solutions, and transaction fees for "
                "activity on our business networks.",
        "SA74": "We derive our revenue from fees charged to our customers for (a) the use of our hosted cloud offerings, (b) licenses to our on-premise software products, and (c) standardized and "
                "premium support services, consulting, customer-specific on-premise software development agreements, training, and other services."}
BUSINESS = {"SA53": "business software, cloud subscriptions, support and consulting", "SA60": "business software, cloud subscriptions, support and professional services",
            "SA67": "business software, cloud subscriptions, support and services", "SA74": "business software, cloud subscriptions, support and services"}
DIVR = {"SA53": r"the Executive Board of SAP AG intends to propose a dividend of €(1\.00) per share", "SA60": r"the Executive Board intends to propose that a dividend of €(1\.10) per share",
        "SA67": r"the Executive Board intends to propose that a dividend of €(1\.15) per share", "SA74": r"the Executive Board intends to propose that a dividend of €(1\.25) per share"}
RISK = {"SA53": "the trend in the market to invest more in cloud solutions might lead to a risk related to the potential loss of existing on-premise customers",
        "SA60": "the trend in the market to invest more in cloud solutions might lead to an increased risk of the potential loss of existing on-premise customers",
        "SA67": "the trend in the market to invest more in cloud solutions might lead to a risk of the potential loss of existing on-premise customers"}
RISK["SA74"] = RISK["SA67"]
EFFECT = {"SA53": "It may also have a temporary adverse effect on our revenue due to conversions from on-premise licenses to cloud subscriptions from existing SAP customers in our installed base.",
          "SA60": "It may also have a temporary adverse effect on our revenue due to an increased number of conversions from on-premise licenses to cloud subscriptions from existing SAP customers in "
                  "our installed base.",
          "SA67": "It may also have a temporary adverse effect on our revenue due to the number of conversions from on-premise licenses to cloud subscriptions from existing SAP customers in our "
                  "installed base",
          "SA74": "It might also have a temporary adverse effect on our revenue due to the number of conversions from on-premise licenses to cloud subscriptions from existing SAP customers in our "
                  "installed base"}
OFFER = {"SA53": "We recognize cloud subscription and support revenue over the duration of our cloud business customer agreements",
         "SA60": "We recognize cloud subscription and support revenue over the term of the respective service periods",
         "SA67": "We recognize cloud subscriptions revenue as we provide the respective services", "SA74": "We recognize cloud subscriptions revenue as we provide the respective services"}
SHOP = "developing and marketing integrated product and service solutions for e-commerce"
GREEN = "customers, employees, and investors expect a reliable energy and carbon strategy"


def reads(sid):
    """The themes on the report's own words: CLOUD on the watch list; the others are scoped to businesses SAP does not run (text only)."""
    doc = f"FY{FY[sid]} 20-F"
    for q in (RISK[sid], EFFECT[sid], OFFER[sid], SHOP):
        quote(sid, q)
    out = {"CLOUD": {"doc": doc, "risk": RISK[sid], "effect": EFFECT[sid].rstrip("."), "offering": OFFER[sid],
                     "risk_short": "'the potential loss of existing on-premise customers' as the market invests 'more in cloud solutions'",
                     "offering_short": "'cloud subscription and support revenue'" if sid in ("SA53", "SA60") else "'cloud subscriptions revenue'"},
           "ECOMMERCE": {"doc": doc, "scope": "physical retail", "words": f"SAP runs no stores, and the report names e-commerce only as something it sells software for ('{SHOP}')"}}
    if FY[sid] >= 2014:                                                # in force when the two themes go live (August and December 2015)
        quote(sid, GREEN)
        assert not re.search(r"\bstreaming|\bpay-?TV|\bcable (TV|network|television)", text(sid), re.I), (sid, "read the streaming words first")
        assert not re.search(r"stranded|Paris Agreement|decarboni", text(sid), re.I), (sid, "read the energy words first")
        out["STREAMING"] = {"doc": doc, "scope": "linear TV and pay-TV", "words": "SAP owns no TV network or pay-TV bundle, and the report has no word on streaming or pay-TV"}
        out["ENERGY_TRANSITION"] = {"doc": doc, "scope": "oil, gas and coal", "words": f"SAP holds no reserves, and the report's words are about its own energy use and emissions ('{GREEN}')"}
    return out


def vintage(sid):
    fy = FY[sid]
    eps, printed, src, sales, shs = g["history"](fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    lo = statement(sid)
    three = [(n, row(sid, lab, 0, lo, lo + 20)[0][-3:]) for n, lab in G[sid]]
    groups = [[n, round(v[0] / 1000, 3), pct(v[0], v[1])] for n, v in three]
    rest = [st["sales"] - sum(v[0] for _, v in three), st0["sales"] - sum(v[1] for _, v in three)]
    if sid == "SA53":
        groups.append(["Other", round(rest[0] / 1000, 3), pct(*rest)])
    else:
        assert max(map(abs, rest)) <= 1, (sid, rest, "the lines must add up to total revenue")
    i_cf = line_index(sid, r"^Net cash flows from operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    flow = lambda lab: row(sid, lab, 0, i_cf, i_cf + 30)[0][-3]
    cfo, capex = flow("Net cash flows from operating activities"), flow("Purchase of intangible assets and property, plant, and equipment")
    cash = flow("Cash and cash equivalents at the end of the period")
    bought = [l for l in text(sid).split("\n")[i_cf:i_cf + 30] if l.startswith("Purchase of treasury shares")]
    assert cfo > 3000 and -1100 < capex < -500 and 2500 < cash < 4000 and (not bought or flow("Purchase of treasury shares") == 0), (sid, cfo, capex, cash, bought)
    div = float(sentence(sid, DIVR[sid]).group(1))
    quote(sid, CORE[sid])
    off = re.findall(r"\boff-?shore[^.]*", text(sid), re.I)            # the FY2015 report has one: a mining customer's "offshore locations"
    assert not re.search(r"\bcyclical", text(sid), re.I) and off == (["offshore locations"] if sid == "SA67" else []), (sid, off, "read the wording first")
    per = lambda a, b: round(b / a * 100, 2)
    us = sorted(y for y in src if int(y) < 2006)
    assert all(SEL[src[y]]["conv"] == 1 for y in src) and all(src[y] == "SA9" for y in us) and [y for y in us] == [str(y) for y in range(fy - 9, 2006)], (sid, src)
    span = "" if not us else f"FY{yy(us[0])}" if len(us) == 1 else f"FY{yy(us[0])}-FY{yy(us[-1])}"
    norm_ = "diluted earnings per share, each year from the latest 20-F that prints it: " + (f"IFRS from FY06 (no 20-F to date prints an earlier IFRS year), U.S. GAAP for {span}, from continuing operations"
                                                                                             if us else "IFRS")
    t = DOCS[sid][2]
    return {"published": SOURCES[sid]["published"], "sources": sorted({*src.values(), sid}, key=lambda s: int(s[2:])), "company": "SAP AG" if sid == "SA53" else "SAP SE", "exchange": "Xetra",
            "listed_symbol": "SAP", "fy_label": f"FY{yy(fy)}", "business_line": BUSINESS[sid], "eps_normalized": eps, "eps_sources": src,
            "eps_as_published": printed, "eps_basis": {y: "U.S. GAAP" if y in us else "IFRS" for y in src}, "excluded_years": {}, "revenue_eur_b": sales,
            "revenue_label": "total revenue as the latest 20-F prints it: IFRS" + (f" from FY06, U.S. GAAP for {span}" if us else ""),
            "shares_m": shs, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": per(st["sales"], st["op"]),
            "prev_fy_op_margin_note": f"FY{yy(fy)} IFRS operating profit €{st['op']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_pretax_margin": per(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} profit before tax €{st['pretax']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_software_pct": pct(st["software"], st0["software"]),
            "prev_fy_support_pct": pct(st["support"], st0["support"]), "tax_rate": round(-st["tax"] / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income tax expense €{-st['tax']:,.0f}M / €{st['pretax']:,.0f}M ({t})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash flows from operating activities €{cfo:,.0f}M less purchases of intangible assets and property, plant and equipment €{-capex:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": f"the FY{yy(fy)} dividend the Executive Board intends to propose ({t})",
            "cash_return_text": f"SAP bought back no shares in {fy}", "groups": groups,
            "groups_basis": f"FY{yy(fy)} revenue by line ({t})", "kind": "DURABLE", "why": f"'{CORE[sid]}' (FY{fy} 20-F); the report does not call its business cyclical",
            "services_share": round(st["services"] / st["sales"] * 100, 1), "theme_reads": reads(sid), "pe_window_start": None, "normalization": norm_, "accounts": "IFRS"}


FACTS["history_vintages"] += [vintage(s) for s in F]

# ── the legal form: SAP SE from the 6-K of 2014-07-07, filed after the close ──
sentence("SA55", r"On July 7, 2014, SAP AG \(“SAP”\) announced the completion of its conversion into a European Company \(Societas Europaea, SE\)\.")
sentence("SA55", r"SAP AG now operates and reports as SAP SE")
assert SOURCES["SA55"]["published"] == "2014-07-08", SOURCES["SA55"]
FACTS["company_names"].append({"published": SOURCES["SA55"]["published"], "source": "SA55", "name": "SAP SE",
                               "note": "SAP AG converted into a European Company on 2014-07-07; the 6-K came after that day's close"})

# ══════════════════════════════════════════════════════════════════
# 2. The prints: IFRS, each quarter against the year-ago quarter as its own release prints it
# ══════════════════════════════════════════════════════════════════
PR = {"SA52": (2013, 4, "January 21, 2014"), "SA54": (2014, 1, "April 17, 2014"), "SA56": (2014, 2, "July 17, 2014"), "SA57": (2014, 3, "October 20, 2014"), "SA59": (2014, 4, "January 20, 2015"),
      "SA61": (2015, 1, "April 21, 2015"), "SA62": (2015, 2, "July 21, 2015"), "SA64": (2015, 3, "October 20, 2015"), "SA66": (2015, 4, "January 22, 2016"), "SA69": (2016, 1, "April 20, 2016"),
      "SA70": (2016, 2, "July 20, 2016"), "SA71": (2016, 3, "October 21, 2016"), "SA72": (2016, 4, "January 24, 2017"), "SA75": (2017, 1, "April 25, 2017"), "SA76": (2017, 2, "July 20, 2017"),
      "SA77": (2017, 3, "October 19, 2017")}


def released(sid, date, next_day=False):
    """The release's own dateline is its date; without evidence of its hour, one made on a weekly date counts from the next trading day."""
    m = re.search(rf"W(?:ALLDORF|alldorf), Germany [—–] {re.escape(date)}\b", norm(text(sid)))
    assert m, (sid, date)
    quote(sid, m.group(0))
    day = iso(date)
    assert 0 <= (accepted(DOCS[sid][0]).date() - dt.date.fromisoformat(day)).days <= 6, (sid, "the 6-K came later")
    if next_day:
        SOURCES[sid].update(published=NEXT_DAY(day), filed=f"released {day}, hour not stated: counts from the next trading day; the 6-K came later")
    else:
        SOURCES[sid].update(published=day, filed=f"released {day}, before the 6-K")
    return SOURCES[sid]["published"]


PRESS, CALL = r"press conference in Walldorf today at 10:00 AM \(CET\)", r"conference call for financial analysts and media on {} at 2:00 PM \(CEST\)"
CALL2, TODAY = r"conference call for financial analysts (?:will take place )?on {} at 2:00 PM \(CEST\)", r"financial analyst conference call (?:today )?at 2:00 PM \(CET\)"
HOURS = {"SA52": PRESS, "SA54": CALL.format("Thursday, April 17th"), "SA56": CALL.format("Thursday, July 17th"), "SA57": CALL.format("Monday, October 20th"), "SA59": PRESS,
         "SA61": CALL2.format("Tuesday, April 21st"), "SA62": CALL2.format("Tuesday, July 21st"), "SA64": CALL2.format("Tuesday, October 20th"), "SA66": PRESS,
         "SA69": CALL2.format("Wednesday, April 20th"), "SA70": CALL2.format("Wednesday, July 20th"), "SA71": CALL2.format("Friday, October 21st"), "SA72": PRESS, "SA75": TODAY, "SA76": TODAY,
         "SA77": TODAY}
PUBLIC = b["PUBLIC"]
SAME_DAY = {"SA54", "SA66", "SA71"}                                    # releases on a weekly date: that day's call or press conference shows them public before the close
PRINTS = []
for sid, (fy, q, date) in PR.items():
    d = released(sid, date)
    hour = sentence(sid, HOURS[sid]).group(0)
    new = fy >= 2015                                                   # from Q1 2015 premium support is in services, and the subtotal is cloud and software revenue
    lines = text(sid).split("\n")
    # the consolidated income statements: the first software line with the quarter's expenses and at most three figures a row; the year's or the half's comes second
    starts = [i for i, l in enumerate(lines) if re.match(rf"{SW} \|", l) and len(cells(l)) <= 3 and any(x.startswith("Research and development") for x in lines[i:i + 25])]
    lo = starts[0]
    head = " ".join(lines[lo - 6:lo])
    assert (re.search(r"[Tt]hree months ended", head) and re.search(rf"\| {fy} \| {fy - 1} \| Change ?in %", head)) or re.search(
        rf"\| Q{q} ?{fy} \| (Q{q} ?{fy - 1}|{fy - 1} ?Q{q}) \| \S+ in %", head), (sid, head)

    def block(lo):
        lo -= 4
        get = lambda lab: row(sid, lab, 0, lo, lo + 50)[0][:2]
        r = {"software_m": get(SW), "support_m": get(SUP), "ssrs_m": get(SSRS), "services_m": get(SVC), "sales_m": get("Total revenue"), "op_m": get("Operating profit"),
             "pretax_m": get("Profit before tax")}
        e = get(r"Earnings per share, diluted \(in €\)(\*|1\))?")
        l = next(x for x in lines[lo:lo + 55] if re.search(r"weighted average number of shares was ([\d,]+) million", x))
        quote(sid, l)
        sh = float(re.search(r"weighted average number of shares was ([\d,]+) million", l).group(1).replace(",", ""))
        assert 1190 < sh < 1200 and 0 < e[0] < 4, (sid, sh, e)
        assert abs(r["ssrs_m"][0] + r["services_m"][0] - r["sales_m"][0]) <= 1, (sid, r)
        return r, e, sh, get("Income tax expense"), get("Cloud subscriptions and support")

    raw, eps, sh, _, cloud = block(lo)
    # the line's growth at constant currencies: the last figure of the same quarter's reconciliation row
    l = next(x for x in lines[lo + 60:] if re.match(rf"({SSRS}) \|", x) and len(cells(x)) == 11 and cells(x)[0] == raw["ssrs_m"][0] and cells(x)[5] == raw["ssrs_m"][1])
    quote(sid, l)
    cc = cells(l)[-1]
    gr = lambda k: pct(*raw[k])
    om = [raw["op_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    pm = [raw["pretax_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    k = next(cells(x)[0] for x in lines[lo:] if re.match(r"Operating margin \(in %\) \|", x))
    assert abs(k - om[0]) < 0.06, (sid, k, om)
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    line = NEW_LINE if new else OLD_LINE
    two = lambda n, v: f"{n} €{v[0]:,.0f}M against €{v[1]:,.0f}M"
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}",
          "release_time": f"hour of the release not stated; {PUBLIC + ': ' if sid in SAME_DAY else ''}{hour}",
          "raw": raw, "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr("sales_m"), "software_pct": gr("software_m"), "support_pct": gr("support_m"),
          "services_pct": gr("services_m"), "ssrs_pct": gr("ssrs_m"), "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "pretax_margin": round(pm[0], 2),
          "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": "diluted, IFRS", "shares_m": sh,
          "shares_basis": f"weighted average of the quarter, treasury stock excluded ({DOCS[sid][2]})", "ssrs_cc_pct": cc,
          "ssrs_note": f"{line} {cc:+g}% (non-IFRS, at constant currencies), as the release prints it ({gr('ssrs_m'):+.1f}% as reported)",
          "factors_note": ", ".join([two("software licences" if new else "software", raw["software_m"]), two("cloud subscriptions and support", cloud),
                                     two("software support" if new else "support", raw["support_m"]), two("services" if new else "professional services", raw["services_m"])]),
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)", **({"line": line} if new else {})}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        y2 = starts[1]
        assert re.search(rf"[Tt]welve months ended|Q1–Q4 {fy} \| Q1–Q4 {fy - 1} \|", " ".join(lines[y2 - 6:y2])), sid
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

# ══════════════════════════════════════════════════════════════════
# 3. The outlooks for the year
# ══════════════════════════════════════════════════════════════════
released("SA51", "January 10, 2014", next_day=True)                    # Fridays without an hour: the week's model does not see them
released("SA58", "January 12, 2015")
released("SA63", "October 13, 2015")
released("SA65", "January 11, 2016")
released("SA68", "April 8, 2016", next_day=True)
GUIDES, RNG = g["GUIDES"], g["RNG"]
g["SOURCES"] = SOURCES
n0 = len(GUIDES)
g["PRINTS"] += PRINTS                                                  # guide() names an outlook by its quarter
LEVEL = "; the operating profit outlook is a level in euros, and no margin is given or derived"
NEWLINE = "the outlook's line is now cloud and software revenue, without premium support"


def outlook(fy, sid, words, base, note, profit, **more):
    """An outlook for the line's growth in a range at constant currencies, measured against the year before's figure the release names."""
    new = fy >= 2015
    lab = r"cloud (?:&|and) software revenue" if new else "software and software-related service revenue"
    if sid in SAME_DAY:
        more["hour"] = f"{PUBLIC}: SAP '{sentence(sid, HOURS[sid]).group(0)}'"
    guide(fy, sid, words, (rf"full year {fy} non-IFRS {lab} to increase by {RNG} at constant currencies \({fy - 1}: €{re.escape(base)} billion\)", 1, 1), note=note + LEVEL,
          **({"line": NEW_LINE} if new else {}), **more)
    sentence(sid, rf"non-IFRS operating profit to be in a range of €{re.escape(profit[0])} billion (?:–|-|to) €{re.escape(profit[1])} billion ")
    if sid in ("SA51", "SA68"):
        GUIDES[-1]["doc"] = f"release of {SOURCES[sid]['filed'][9:19]}"      # its own dateline, not the day it counts from


guide(2013, "SA51", "Full Year 2013 Non-IFRS Software and Software-Related Service Revenue Increased 11% at Constant Currencies",
      (r"Full Year 2013 Non-IFRS Software and Software-Related Service Revenue Increased (11)% at Constant Currencies", 1, 1),
      r"Non-IFRS Operating Margin Expansion of 140 Basis Points at Constant Currencies to (33\.4)%", (32.0, "the 2012 non-IFRS operating margin the release names", None),
      note="preliminary figures for the year: non-IFRS software and software-related service revenue +11% at constant currencies")
GUIDES[-1]["doc"] = f"release of {SOURCES['SA51']['filed'][9:19]}"
quote("SA51", next(l for l in text("SA51").split("\n") if l.startswith("Operating margin (%) | 26.6 | 25.1 | 1.5pp | 32.6 | 32.0")))
P14 = "non-IFRS software and software-related service revenue +6% to +8% at constant currencies"
outlook(2014, "SA52", "The Company expects full year 2014 non-IFRS software and software-related service revenue to increase by 6% – 8% at constant currencies (2013: €14.03 billion).", "14.03", P14, ("5.8", "6.0"))
outlook(2014, "SA54", "The Company reiterates the outlook for the full-year 2014, which remains unchanged from the outlook provided on January 21, 2014", "14.03", P14, ("5.8", "6.0"))
outlook(2014, "SA56", "The Company continues to expect full year 2014 non-IFRS software and software-related service revenue to increase by 6% – 8% at constant currencies (2013: €14.03 billion).",
        "14.03", P14, ("5.8", "6.0"))
outlook(2014, "SA57", "With the customer-driven mix shift from upfront to cloud subscription revenue the Company now expects full-year 2014 non-IFRS operating profit to be in a range of €5.6 billion – "
                      "€5.8 billion (previously €5.8 – €6.0 billion) at constant currencies (2013: €5.48 billion).", "14.03", P14 + ", Concur left out", ("5.6", "5.8"))
sentence("SA57", r"The 2014 business outlook does not include any contributions from the planned addition of Concur Technologies, Inc\.")


def preliminary(fy, sid, words, growth, base, step, note):
    """Preliminary figures for the year, used as points: the margin is the base the release names plus the change it states at constant currencies."""
    guide(fy, sid, words, growth, note=note, **({"line": NEW_LINE} if fy >= 2015 else {}))
    if step.endswith("|row"):
        l = next(x for x in text(sid).split("\n") if x.startswith(step[:-4]))
        change = cells(l)[-1]
        assert cells(l)[4] == base
        quote(sid, l)
        q_ = f"non-IFRS operating margin {cells(l)[3]:g}% ({fy - 1}: {base:g}%), {change:+g} points at constant currencies"
    else:
        m = sentence(sid, step)
        change, q_ = -float(m.group(1)), m.group(0)
    GUIDES[-1].update(margin=[round(base + change, 1)] * 2, margin_quote=q_, margin_base=base, margin_base_note=f"the {fy - 1} non-IFRS operating margin the release names", margin_item_pp=0.0)


preliminary(2014, "SA58", "Non-IFRS software and software-related service revenue grew 7% at constant currencies (6% at actual currencies to €14.87 billion) achieving the full year target for 6% - 8% "
                          "growth at constant currencies.", (r"Non-IFRS software and software-related service revenue grew (7)% at constant currencies", 1, 1), 32.4,
            "Operating margin (%) | 24.7 | 26.6 | –2.0pp | 32.1 | 32.4 | –0.4pp | –0.7pp|row",
            "preliminary figures for the year: non-IFRS software and software-related service revenue +7% at constant currencies")
P15 = f"non-IFRS cloud and software revenue +8% to +10% at constant currencies ({NEWLINE})"
R15 = "The Company expects full year 2015 non-IFRS cloud and software revenue to increase by 8% - 10% at constant currencies (2014: €14.33 billion)."
outlook(2015, "SA59", "The Company expects full year 2015 non-IFRS cloud & software revenue to increase by 8% – 10% at constant currencies (2014: €14.33 billion).", "14.33", P15, ("5.6", "5.9"))
sentence("SA59", r"replaced by the subtotal ‘Cloud & software’ which excludes premium support services")
sentence("SA59", r"starting with the first quarter of 2015 by presenting one revenue line item called ‘Services’ which includes premium support services")
for sid in ("SA61", "SA62", "SA63", "SA64"):
    quote(sid, "The Company reiterates the following " + ("full year " if sid == "SA64" else "") + "2015 outlook")
    outlook(2015, sid, R15, "14.33", P15, ("5.6", "5.9"))
P16 = "non-IFRS cloud and software revenue +6% to +8% at constant currencies"
preliminary(2015, "SA65", "Full Year Non-IFRS Cloud and Software Revenue Up 20% (12% at Constant Currencies, Beating Company Guidance)",
            (r"Non-IFRS cloud and software revenue was €17\.23 billion \(2014: €14\.33 billion\), an increase of 20% \((12)% at constant currencies\)", 1, 1), 32.1,
            r"Non-IFRS operating margin was 30\.5% \(2014: 32\.1%\), a decrease of 1\.6 percentage points \((1\.5) percentage points at constant currencies\)",
            "preliminary figures for the year: non-IFRS cloud and software revenue +12% at constant currencies; the release also gives an outlook for 2016, which counts once 2015 joins the history")
R16 = "The Company expects full year 2016 non-IFRS cloud and software revenue to increase by 6% - 8% at constant currencies (2015: €17.23 billion)."
outlook(2016, "SA65", R16, "17.23", P16, ("6.4", "6.7"))
outlook(2016, "SA66", R16.replace("6% - 8%", "6% – 8%"), "17.23", P16, ("6.4", "6.7"))
for sid in ("SA68", "SA69", "SA70"):
    outlook(2016, sid, R16, "17.23", P16, ("6.4", "6.7"))
outlook(2016, "SA71", "The Company now expects full year 2016 non-IFRS cloud and software revenue to increase by 6.5% - 8.5% at constant currencies (2015: €17.23 billion).", "17.23",
        "non-IFRS cloud and software revenue +6.5% to +8.5% at constant currencies", ("6.5", "6.7"))
T17 = "; the outlook for total revenue, {}, is a level in euros"
W17 = {"SA72": ("The Company expects full year 2017 non-IFRS cloud & software revenue to increase by 6% - 8% at constant currencies (2016: €18.43 billion).", "+6% to +8%", ("23.2", "23.6"), ("6.8", "7.0")),
       "SA75": ("The Company expects full year 2017 non-IFRS cloud & software revenue to increase by 6% to 8% at constant currencies (2016: €18.43 billion).", "+6% to +8%", ("23.2", "23.6"), ("6.8", "7.0")),
       "SA76": ("Due to increasing adoption of S/4HANA and our Digital Business Platform the Company now expects full year 2017 non-IFRS cloud & software revenue to increase by 6.5% to 8.5% at constant "
                "currencies (2016: €18.43 billion).", "+6.5% to +8.5%", ("23.3", "23.7"), ("6.8", "7.0")),
       "SA77": ("Due to increasing adoption of S/4HANA and our Digital Business Platform the Company now expects full year 2017 non-IFRS cloud & software revenue to increase by 7.0% to 8.5% at constant "
                "currencies (2016: €18.43 billion).", "+7% to +8.5%", ("23.4", "23.8"), ("6.85", "7.0"))}
for sid, (words, r_, tot, op) in W17.items():
    outlook(2017, sid, words, "18.43", f"non-IFRS cloud and software revenue {r_} at constant currencies" + T17.format(f"€{tot[0]} to €{tot[1]} billion"), op)
    sentence(sid, rf"full year 2017 non-IFRS total revenue in a range of €{re.escape(tot[0])} billion to €{re.escape(tot[1])} billion at constant currencies \(2016: €22\.07 billion\)")
FACTS["guides"] += GUIDES[n0:]

# ══════════════════════════════════════════════════════════════════
# 4. The dividend announced before the FY2016 20-F, and the price basis
# ══════════════════════════════════════════════════════════════════
released("SA73", "February 23, 2017")
sentence("SA73", r"recommend that shareholders approve a dividend of €1\.25 per share for the fiscal year 2016")
FACTS["dividends"].append({"published": SOURCES["SA73"]["published"], "source": "SA73", "fy": 2016, "annual": 1.25,
                           "note": "the FY16 dividend the Executive Board and the Supervisory Board recommend (release of 2017-02-23)"})
PB = FACTS["price_basis"]
for sid, y in F.items():                                               # each report's table of yearly highs and lows, its own year
    i = line_index(sid, r"^Annual Highs and Lows")
    l = next(x for x in text(sid).split("\n")[i:i + 8] if x.startswith(f"{y} |"))
    quote(sid, l)
    v = cells(l)[:2]
    c = [x for d_, x in FIXED.items() if d_[:4] == str(y)]
    for a, z in zip((max(c), min(c)), v):
        assert abs(a - z) <= 0.0061, (y, a, z, "the SAP.DE closes do not follow the ordinary share")
    PB["yearly_close_high_low"][str(y)] = {"high": v[0], "low": v[1], "printed": v, "tolerance": 0.0, "source": sid}
    m = sentence(sid, r"On ((?:March|February) \d+, 20\d\d), the closing sales price per ordinary share on the Frankfurt Stock Exchange \(Xetra Trading System\) was € ?([\d.]+\d)")
    d_, v = iso(m.group(1)), float(m.group(2))
    if abs(FIXED[d_] - v) > 0.0061:
        print("note:", d_, "printed", v, "series", round(FIXED[d_], 4))
        continue
    PB["single_closes"][d_] = {"close": v, "source": sid}

SUPPORTS = {"SA51": "preliminary figures for 2013", "SA55": "the change of legal form and name", "SA58": "preliminary figures for 2014", "SA63": "preliminary results of the third quarter of 2015, outlook",
            "SA65": "preliminary figures for 2015, outlook for 2016", "SA68": "preliminary results of the first quarter of 2016, outlook", "SA73": "the dividend recommended for 2016"}
for sid in ADD:
    SOURCES[sid]["supports"] = ("selected financial data, income statement, cash flow statement, share prices" if sid in F else "income statement of the quarter, outlook" if sid in PR else
                                SUPPORTS[sid])
docs = [k for k in FACTS if k.startswith("_doc")]
FACTS = {**{k: FACTS.pop(k) for k in docs}, "_doc_2014_2017": "2014-2017 appended by retro/generators/sap/gen_sap_2014.py from the 20-F and 6-K filings of those years; the 2008-2013 facts are "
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
