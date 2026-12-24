#!/usr/bin/env python3
"""
Extend retro/facts/SAP.json (SAP SE, Xetra: SAP) with 2022-2026, from its forms 20-F and 6-K (SEC CIK 1000184).

    python3 -I retro/generators/sap/gen_sap_2022.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sap_2018.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 2022-01-01 --to 2026-12-24 --forms 6-K 6-K/A 20-F 20-F/A
gen_sap_2018.py (and through it the three earlier ones) runs first, in memory, and its 2008-2021 facts must be byte for byte the committed ones (BASE_SHA); this
file only appends to them. Every figure comes from its own labelled row, every rate is computed and every quotation is asserted in its own filing. One release
(Q4 2021) prints its tables as page images only: IMAGE holds the rows read by eye, with checks on them. Writes DIR/checklist_sap.json for all parts.
"""
import contextlib
import copy
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "6bc5b6eb097182eb79b5eafe8643d695098a43eed2027d62840eff03419ec5a3"      # sha256 of the sheet gen_sap_2018.py writes
N = "0001104659-"
QS = lambda q, y: f"SAP Q{q} {y} quarterly statement"
ADD = {     # id: (accession, form, title, main document, exhibit read: "" the form itself)
    "SA108": (N + "22-004251", "6-K", "SAP release on its preliminary 2021 results", "tm223003d1_ex99-1.htm", "EX-99.1"),
    "SA109": (N + "22-008576", "6-K", QS(4, 2021), "tm224644d1_ex99-1.htm", "EX-99.1"),
    "SA110": (N + "22-026352", "6-K", "SAP release on the dividend for 2021", "tm2133773d2_ex99-1.htm", "EX-99.1"),
    "SA111": (N + "22-029675", "20-F", "SAP FY2021 20-F", "sap-20211231x20f.htm", ""),
    "SA112": (N + "22-049353", "6-K", QS(1, 2022), "tm2213341d1_ex99-1.htm", "EX-99.1"),
    "SA113": (N + "22-082561", "6-K", QS(2, 2022), "tm2221653d1_ex99-1.htm", "EX-99.1"),
    "SA114": (N + "22-111300", "6-K", QS(3, 2022), "tm2228876d1_ex99-1.htm", "EX-99.1"),
    "SA115": (N + "23-007144", "6-K", QS(4, 2022), "tm234497d1_ex99-1.htm", "EX-99.1"),
    "SA116": (N + "23-024514", "6-K", "SAP release on the dividend for 2022", "tm237666d1_ex99-1.htm", "EX-99.1"),
    "SA117": (N + "23-027626", "20-F", "SAP FY2022 20-F", "sap-20221231x20f.htm", ""),
    "SA118": (N + "23-048563", "6-K", QS(1, 2023), "tm2313409d1_ex99-1.htm", "EX-99.1"),
    "SA119": (N + "23-083597", "6-K", QS(2, 2023), "tm2321795d1_ex99-1.htm", "EX-99.1"),
    "SA120": (N + "23-110264", "6-K", QS(3, 2023), "tm2328766d1_ex99-1.htm", "EX-99.1"),
    "SA121": (N + "24-006500", "6-K", QS(4, 2023), "tm244006d1_ex99-1.htm", "EX-99.1"),
    "SA122": (N + "24-026342", "6-K", "SAP release on the dividend for 2023", "tm246987d1_ex99-1.htm", "EX-99.1"),
    "SA123": (N + "24-029038", "20-F", "SAP FY2023 20-F", "sap-20231231x20f.htm", ""),
    "SA124": (N + "24-050758", "6-K", QS(1, 2024), "tm2412483d1_ex99-1.htm", "EX-99.1"),
    "SA125": (N + "24-082105", "6-K", QS(2, 2024), "tm2419988d1_ex99-1.htm", "EX-99.1"),
    "SA126": (N + "24-110719", "6-K", QS(3, 2024), "tm2426630d1_ex99-1.htm", "EX-99.1"),
    "SA127": (N + "25-006886", "6-K", QS(4, 2024), "tm254685d1_ex99-1.htm", "EX-99.1"),
    "SA128": (N + "25-017815", "20-F", "SAP FY2024 20-F", "sap-20241224x20f.htm", ""),
    "SA129": (N + "25-038859", "6-K", QS(1, 2025), "tm2512979d1_ex99-1.htm", "EX-99.1"),
    "SA130": (N + "25-070485", "6-K", QS(2, 2025), "tm2521516d1_ex99-1.htm", "EX-99.1"),
    "SA131": (N + "25-102307", "6-K", QS(3, 2025), "tm2529346d1_ex99-1.htm", "EX-99.1"),
    "SA132": (N + "26-009465", "6-K", QS(4, 2025), "tm264433d1_ex99-1.htm", "EX-99.1"),
    "SA133": (N + "26-020058", "20-F", "SAP FY2025 20-F", "sap-20251231x20f.htm", ""),
    "SA134": (N + "26-049650", "6-K", QS(1, 2026), "tm2612672d1_ex99-1.htm", "EX-99.1"),
    "SA135": (N + "26-087251", "6-K", QS(2, 2026), "tm2621275d1_ex99-1.htm", "EX-99.1"),
    "SA136": (N + "26-118617", "6-K", QS(3, 2026), "tm2628113d1_ex99-1.htm", "EX-99.1"),
}
if "--urls" in sys.argv:
    for sid, (acc, _, _, doc, _) in ADD.items():
        print(f"{sid:<6} https://www.sec.gov/Archives/edgar/data/1000184/{acc.replace('-', '')}/{doc}")
    sys.exit()
CHECK = "--check" in sys.argv
b = {"__name__": "gen_sap_2018", "__file__": os.path.join(HERE, "gen_sap_2018.py")}
argv, sys.argv = sys.argv, [b["__file__"], sys.argv[1], "--check"]      # --check: the earlier parts write nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(b["__file__"], encoding="utf-8").read(), b["__file__"], "exec"), b)
sys.argv = argv
assert hashlib.sha256(b["out"].encode()).hexdigest() == BASE_SHA, "gen_sap_2018.py no longer writes the 2008-2021 facts byte for byte"
g = b["g"]
FACTS = json.loads(b["out"])
D, OUT, DAYS, FIXED = g["D"], g["OUT"], g["DAYS"], g["FIXED"]
_cells = g["cells"]
cells = g["cells"] = lambda r: _cells(re.sub(r"–(?=\d)", "-", r))        # these filings print the minus as an en dash
quote, row, text, norm, sentence, line_index = (g[k] for k in ("quote", "row", "text", "norm", "sentence", "line_index"))
pct, yy, dated, guide, released = g["pct"], g["yy"], g["dated"], b["guide"], b["released"]
FY, SEL, ST, DOCS, url = g["FY"], g["SEL"], g["ST"], g["DOCS"], g["url"]
LINE, LEVEL, PUBLIC = b["LINE"], b["LEVEL"], b["PUBLIC"]                # cloud and software revenue; "no margin is given or derived"
DOCS.update(ADD)
SOURCES = g["SOURCES"] = b["SOURCES"] = FACTS["sources"]
for sid, (acc, form, title, doc, _) in ADD.items():
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url(sid), "supports": ""}
SW, SUP, CLOUD, SVC = "Software licenses", "Software support", "Cloud", "Services"
CONT = "( from continuing operations)?"

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs of FY2021-FY2025: income statements (three years; no table of five years any more), history vintages
# ══════════════════════════════════════════════════════════════════
F = {"SA111": 2021, "SA117": 2022, "SA123": 2023, "SA128": 2024, "SA133": 2025}
FY.update(F)
g["RANK"].extend(F)
statement = b["statement"]
for sid, fy in F.items():
    assert not re.search(r"SELECTED FINANCIAL DATA: IFRS", text(sid)), sid
    lo = statement(sid)
    lab = {"software": SW, "support": SUP, "cloud": CLOUD, "ssrs": "Cloud and software", "services": SVC, "sales": "Total revenue", "op": "Operating profit",
           "pretax": "Profit before tax" + CONT, "tax": "Income tax expense", "net": "Profit after tax" + CONT, "restructuring": "Restructuring"}
    v = {k: row(sid, l, 0, lo, lo + 50)[0] for k, l in lab.items()}
    v["eps"] = row(sid, r"Earnings per share, diluted \(in €\)" + (" from continuing operations" if fy >= 2023 else ""), 0, lo, lo + 52)[0]
    v["shares"] = row(sid, r"Weighted average shares outstanding, diluted ?\d?")[0]
    assert all(len(x) == 3 for x in v.values()), (sid, v)
    ST[sid] = {str(fy - k): {n: v[n][k] for n in v} for k in range(3)}
    for y, s in ST[sid].items():
        assert abs(s["cloud"] + s["software"] + s["support"] + s["services"] - s["sales"]) <= 1, (sid, y, "the lines must add up to total revenue")
        assert abs(s["pretax"] + s["tax"] - s["net"]) <= 1 and 1 < s["eps"] < 7 and 1160 < s["shares"] < 1200, (sid, y, s)
    SEL[sid] = {"sales": {y: s["sales"] / 1000 for y, s in ST[sid].items()}, "eps_printed": {y: s["eps"] for y, s in ST[sid].items()}, "conv": 1,
                "continuing": fy >= 2023, "eps": {y: s["eps"] for y, s in ST[sid].items()}, "shares": {y: s["shares"] for y, s in ST[sid].items()}}
assert [ST[s][str(y)]["eps"] for s, y in F.items()] == [4.46, 1.94, 3.08, 2.65, 6.10] and ST["SA123"]["2021"]["eps"] == 5.45 and ST["SA123"]["2022"]["eps"] == 2.79

# ── the one-off test, year by year on each report (reported profit against the profit without the item: the lines are half and twice). The items are before tax and the
#    profit is after it, so each share overstates the item ──
one = {s: ST[s][str(y)] for s, y in F.items()}
gl = {}
for sid in F:                                                          # gains and losses on equity securities (SAP's venture funds)
    up = row(sid, r"[Tt]hereof gains from (financial assets at fair value through profit or loss|disposals and fair value adjustments of equity securities) ?\d?")[0][0]
    down = row(sid, r"[Tt]hereof losses from (financial assets at fair value through profit or loss|disposals and fair value adjustments of equity securities) ?\d?")[0][0]
    gl[sid] = (up, down)
assert gl["SA111"] == (3067, -654) and gl["SA117"] == (608, -1802) and gl["SA123"] == (380, -525) and gl["SA128"][1] == -316, gl
share = lambda sid, item: one[sid]["net"] / (one[sid]["net"] - item)
x21, x21g = share("SA111", sum(gl["SA111"])), share("SA111", gl["SA111"][0])
x22 = share("SA117", sum(gl["SA117"]) + one["SA117"]["restructuring"])
x23 = share("SA123", sum(gl["SA123"]) + one["SA123"]["restructuring"])
r24 = one["SA128"]["restructuring"]
x24, x24t = share("SA128", r24), share("SA128", r24 * (1 + one["SA128"]["tax"] / one["SA128"]["pretax"]))
tera = -float(sentence("SA133", r"negatively impacted by a provision of €(387) million \(2024: €0 million\) related to the Teradata litigation").group(1))
x25 = share("SA133", sum(gl["SA133"]) + tera + one["SA133"]["restructuring"])
assert 1.75 < x21 < 1.85 and x21g > 2 and 0.5 < x22 < 0.6 and 0.85 < x23 < 1 and 0.5 < x24 < 0.501 and 0.59 < x24t < 0.61 and 1 < x25 < 1.1, (x21, x21g, x22, x23, x24, x24t, x25)
KEPT = "the lines are half and twice"
eq = lambda sid: f"gains of €{gl[sid][0]:,.0f}M and losses of €{-gl[sid][1]:,.0f}M on equity securities before tax"
FACTS["one_off_tests"].update({
    "2021": f"{eq('SA111')} (net €{sum(gl['SA111']):,.0f}M) against profit after tax of €{one['SA111']['net']:,.0f}M: kept (reported profit is {x21:.2f} times the profit without the net amount; {KEPT}). "
            f"The gains alone, before tax and without the losses of the same kind, would give {x21g:.2f} times. Share-based pay and its rise with the Qualtrics IPO weigh the other way",
    "2022": f"{eq('SA117')} and restructuring charges of €{-one['SA117']['restructuring']:,.0f}M against profit after tax of €{one['SA117']['net']:,.0f}M: kept (reported profit is "
            f"{x22 * 100:.0f}% of the profit without them, all before tax; {KEPT})",
    "2023": f"{eq('SA123')} and restructuring charges of €{-one['SA123']['restructuring']:,.0f}M against profit after tax from continuing operations of €{one['SA123']['net']:,.0f}M: kept. The gain "
            "on the sale of Qualtrics stands in discontinued operations, outside this figure",
    "2024": f"restructuring charges of €{-r24:,.0f}M before tax against profit after tax of €{one['SA128']['net']:,.0f}M: kept, a near case (reported profit is {x24 * 100:.2f}% of the profit without "
            f"them before tax and {x24t * 100:.0f}% after tax at the year's rate; the line is 50%). The non-IFRS EPS also leaves out yearly amortization",
    "2025": f"{eq('SA133')} and a provision of €{-tera:,.0f}M for the Teradata litigation against profit after tax of €{one['SA133']['net']:,.0f}M: kept (reported profit is {x25:.2f} times the profit "
            "without them)"})

CORE = "We derive our revenue from fees charged to our customers for the use of our cloud offerings, for licenses to our on-premise software products, and for standardized and premium support " \
       "services, consulting, customer-specific software developments, training, and other services."
EFFECT = "dverse, near-term revenue effects due to increasing cloud business and conversions from on-premise licenses to cloud subscriptions from existing SAP customers"
RISK = {"SA111": "Price pressure, cost increases, and loss of market share through traditional, new, and especially cooperating competitors and hyperscalers"}
RISK.update({s: "price pressure, cost increases, and loss of market share through traditional, new, and cooperating competitors and hyperscalers" for s in F if s != "SA111"})
OFFER, SHOP = "the use of our cloud offerings", "developing and marketing integrated product and service solutions for e-commerce"
GREEN = {s: "SAP is committed to the goal set by the Paris Agreement of limiting global warming to 1.5 degrees Celsius" for s in F}
GREEN["SA133"] = "compatible with limiting global warming to 1.5°C, as advocated by the Paris Agreement"
FLEET = {"SA111": "employees will no longer be able to order vehicles with internal combustion engines (ICEV) or plug-in hybrid electric vehicles (PHEV) as company cars",
         "SA117": "leading to an outphasing of plug-in hybrid electric vehicles (PHEV) and vehicles with internal combustion engines (ICEV) as corporate cars",
         "SA123": "plug-in hybrid electric vehicles (PHEV) and vehicles with internal combustion engines (ICEV) as company cars", "SA128": "transitioning our car fleet to electric vehicles"}
OWN_AI = {"SA111": "Intelligent enterprises use data with embedded artificial intelligence (AI)", "SA117": "Intelligent enterprises use data with embedded artificial intelligence (AI)",
          "SA123": "We are integrating AI into a number of our products", "SA128": "We are integrating AI into several of our products"}
RIVAL_AI = "they might consider other competing solutions in the market, or that they may leverage AI to produce their own solutions"


def reads(sid):
    """The themes on the report's own words: CLOUD on the watch list, GENAI from the first report that names it as a rival; the others are scoped to businesses SAP does not run (text only)."""
    fy, t = FY[sid], text(sid)
    doc = f"FY{fy} 20-F"
    for q in (RISK[sid], EFFECT, OFFER, SHOP, GREEN[sid]):
        quote(sid, q)
    for q in (r"\bstreaming|\bpay-?TV|\bcable (TV|network|television)", r"\bstranded", r"crypto-?(currenc|asset)|bitcoin|stablecoin|digital currenc", r"\bobes|GLP-1|weight.loss|semaglut"):
        assert not re.search(q, t, re.I), (sid, q, "read the words first")
    out = {"CLOUD": {"doc": doc, "risk": RISK[sid], "effect": ("A" if sid == "SA111" else "a") + EFFECT, "offering": OFFER,
                     "risk_short": "'price pressure, cost increases, and loss of market share' through competitors 'and hyperscalers'", "offering_short": "'cloud offerings'"},
           "ECOMMERCE": {"doc": doc, "scope": "physical retail", "words": f"SAP runs no stores, and the report names e-commerce only as something it sells software for ('{SHOP}')"},
           "STREAMING": {"doc": doc, "scope": "linear TV and pay-TV", "words": "SAP owns no TV network or pay-TV bundle, and the report has no word on streaming or pay-TV"},
           "ENERGY_TRANSITION": {"doc": doc, "scope": "oil, gas and coal", "words": f"SAP holds no reserves, and the report's words are about its own emissions ('{GREEN[sid]}')"},
           "EV": {"doc": doc, "scope": "combustion-engine cars, their parts suppliers and fuel retail"},
           "CRYPTO": {"doc": doc, "scope": "payment networks, banks, exchanges and remittance"}}
    quote(sid, out["CLOUD"]["effect"])
    if sid in FLEET:
        quote(sid, FLEET[sid])
        out["EV"]["words"] = f"SAP makes no cars or parts, and the report names electric vehicles for its own company cars ('{FLEET[sid]}')"
    else:
        assert not re.search(r"electric (vehicle|car)|\bEVs?\b", t), (sid, "read the words first")
        out["EV"]["words"] = "SAP makes no cars or parts, and the report has no word on electric vehicles"
    chain = bool(re.search(r"\bblockchain\b", t, re.I))
    assert chain == (fy == 2021), (sid, "read the words first")
    out["CRYPTO"]["words"] = ("SAP runs none of these, and the report names blockchain only as a technology its software uses, with no word on cryptocurrencies" if chain else
                              "SAP runs none of these, and the report has no word on cryptocurrencies or blockchain")
    if fy >= 2025:
        quote(sid, RIVAL_AI)
        out["GENAI"] = {"doc": doc, "listed": True, "risk": RIVAL_AI}
    else:                                                              # in force when the theme goes live (November 2022) or later
        quote(sid, OWN_AI[sid])
        assert not re.search(r"leverage AI to produce|\bAI[- ](native|based|driven|powered) (competitor|rival|vendor|start)", t, re.I), (sid, "read the words first")
        out["GENAI"] = {"doc": doc, "listed": False, "words": f"names artificial intelligence as something SAP builds into its own software ('{OWN_AI[sid]}') and not as a rival to it"}
    if fy >= 2022:                                                     # in force when the theme goes live (August 2023)
        out["GLP1"] = {"doc": doc, "scope": "snacks, drinks and medical devices", "words": "SAP makes none of them, and the report has no word on obesity drugs"}
    return out


DIV = {"SA111": ("2.45", 1.95), "SA117": ("2.05", 2.05), "SA123": ("2.20", 2.20), "SA128": ("2.35", 2.35), "SA133": ("2.50", 2.50)}
SPECIAL = ", without the extraordinary €0.50 for the 50th anniversary"
BOUGHT = {"SA111": 0, "SA117": -1500, "SA123": -949, "SA128": -2106, "SA133": -1937}


def vintage(sid):
    fy = FY[sid]
    eps, printed, src, sales, shs = g["history"](fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    groups = [[n, round(st[k] / 1000, 3), pct(st[k], st0[k])] for n, k in (("Software licences", "software"), ("Cloud", "cloud"), ("Software support", "support"), ("Services", "services"))]
    ls = text(sid).split("\n")
    END = r"(/ )?Cash and cash equivalents at the end of the period"
    i_cf = next(i for i, l in enumerate(ls) if re.match(r"Net cash flows from operating activities( – continuing operations)? \|", l) and any(re.match(END, x) for x in ls[i:i + 45]))
    flow = lambda lab: row(sid, lab, 0, i_cf, i_cf + 45)[0][-3]
    cfo, capex = flow("Net cash flows from operating activities( – continuing operations)?"), flow("Purchase of intangible assets and property, plant, and equipment")
    cash, bought = flow(END), flow("Purchase of treasury shares")
    assert 5000 < cfo < 10000 and -900 < capex < -700 and 8000 < cash < 10000 and bought == BOUGHT[sid], (sid, cfo, capex, cash, bought)
    whole, div = DIV[sid]
    sentence(sid, rf"the Executive Board intends to propose that a dividend of €{re.escape(whole)} per share")
    if fy == 2021:
        sentence(sid, r"includes an extraordinary dividend component of €0\.50 per share to celebrate SAP’s 50th anniversary")
    quote(sid, CORE)
    assert not re.search(r"\bcyclical|\boff-?shore", text(sid), re.I), (sid, "read the wording first")
    per = lambda a, x: round(x / a * 100, 2)
    t = DOCS[sid][2]
    cont = fy >= 2023
    return {"published": SOURCES[sid]["published"], "sources": sorted({*src.values(), sid}, key=lambda s: int(s[2:])), "company": "SAP SE", "exchange": "Xetra",
            "listed_symbol": "SAP", "fy_label": f"FY{yy(fy)}", "business_line": "business software, cloud subscriptions, support and services", "eps_normalized": eps, "eps_sources": src,
            "eps_as_published": printed, "eps_basis": {y: "IFRS, continuing operations" if SEL[s]["continuing"] else "IFRS" for y, s in src.items()}, "excluded_years": {}, "revenue_eur_b": sales,
            "revenue_label": "total revenue as the latest 20-F prints it: IFRS" + (", continuing operations (Qualtrics left out) from FY2021" if cont else ""),
            "shares_m": shs, "shares_all_diluted": True, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": per(st["sales"], st["op"]),
            "prev_fy_op_margin_note": f"FY{yy(fy)} IFRS operating profit €{st['op']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_pretax_margin": per(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} profit before tax €{st['pretax']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_software_pct": pct(st["software"], st0["software"]),
            "prev_fy_support_pct": pct(st["support"], st0["support"]), "tax_rate": round(-st["tax"] / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income tax expense €{-st['tax']:,.0f}M / €{st['pretax']:,.0f}M ({t})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash flows from operating activities{' of continuing operations' if cont else ''} €{cfo:,.0f}M less purchases of intangible assets and property, plant and equipment "
                        f"€{-capex:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": f"the FY{yy(fy)} dividend the Executive Board intends to propose{SPECIAL if fy == 2021 else ''} ({t})",
            "cash_return_text": f"SAP bought back €{-bought / 1000:.2f}B of its shares in {fy}" if bought else f"SAP bought back no shares in {fy}", "groups": groups,
            "groups_basis": f"FY{yy(fy)} revenue by line ({t})", "kind": "DURABLE", "why": f"'{CORE}' (FY{fy} 20-F); the report does not call its business cyclical",
            "services_share": round(st["services"] / st["sales"] * 100, 1), "theme_reads": reads(sid), "pe_window_start": None,
            "normalization": "diluted earnings per share, each year from the latest 20-F that prints it: IFRS" + (", from continuing operations (Qualtrics left out) from FY2021" if cont else ""),
            "accounts": "IFRS"}


VINTAGES = {s: vintage(s) for s in F}

# ══════════════════════════════════════════════════════════════════
# 2. The prints: IFRS, each quarter against the year-ago quarter as its own release prints it (from Q1 2023 continuing operations: Qualtrics left out of both)
# ══════════════════════════════════════════════════════════════════
PR = {"SA109": (2021, 4, "January 27, 2022"), "SA112": (2022, 1, "April 22, 2022"), "SA113": (2022, 2, "July 21, 2022"), "SA114": (2022, 3, "October 25, 2022"), "SA115": (2022, 4, "January 26, 2023"),
      "SA118": (2023, 1, "April 21, 2023"), "SA119": (2023, 2, "July 20, 2023"), "SA120": (2023, 3, "October 18, 2023"), "SA121": (2023, 4, "January 23, 2024"), "SA124": (2024, 1, "April 22, 2024"),
      "SA125": (2024, 2, "July 22, 2024"), "SA126": (2024, 3, "October 21, 2024"), "SA127": (2024, 4, "January 28, 2025"), "SA129": (2025, 1, "April 22, 2025"), "SA130": (2025, 2, "July 22, 2025"),
      "SA131": (2025, 3, "October 22, 2025"), "SA132": (2025, 4, "January 29, 2026"), "SA134": (2026, 1, "April 23, 2026"), "SA135": (2026, 2, "July 23, 2026"), "SA136": (2026, 3, "October 21, 2026")}
HOUR = r"(?:press conference|financial analyst conference call) on [A-Z][a-z]+, [A-Z][a-z]+ \d+(?:st|nd|rd|th) at \d+:\d\d [AP]M \(CES?T\)"
SAME_DAY = {"SA112", "SA118"}                                          # two Fridays, the weekly date: that afternoon's call at 2:00 pm shows them public before the close

# Q4 2021: the exhibit prints its tables only as page images (tm224644d1_ex99-1img015.jpg, page 15, the quarter; img017.jpg, page 17, the year; img021.jpg, page 21, the reconciliation). Read by eye.
IMAGE = {"software_m": [1458.0, 1703.0], "support_m": [2920.0, 2835.0], "ssrs_m": [6990.0, 6579.0], "services_m": [991.0, 960.0], "sales_m": [7981.0, 7538.0], "op_m": [1466.0, 2657.0],
         "pretax_m": [1960.0, 2706.0]}
IMAGE_EPS, IMAGE_CLOUD, IMAGE_CC, IMAGE_OM = [1.24, 1.62], [2611.0, 2041.0], 3.0, 18.4
IMAGE_YEAR = {"software_m": [3248.0, 3642.0], "support_m": [11412.0, 11506.0], "ssrs_m": [24078.0, 23228.0], "services_m": [3764.0, 4110.0], "sales_m": [27842.0, 27338.0],
              "op_m": [4659.0, 6623.0], "pretax_m": [6850.0, 7220.0]}
IMAGE_YEAR_EPS, IMAGE_YEAR_TAX, IMAGE_YEAR_CLOUD = [4.46, 4.35], [-1467.0, -1938.0], [9418.0, 8080.0]
_t = "SA109"
for _k, _p in (("software_m", -14), ("support_m", 3), ("ssrs_m", 6), ("services_m", 3), ("sales_m", 6), ("op_m", -45), ("pretax_m", -28)):      # against the growth the page prints
    assert abs(pct(*IMAGE[_k]) - _p) <= 0.6, _k
for _k, _p in (("software_m", -11), ("support_m", -1), ("ssrs_m", 4), ("services_m", -8), ("sales_m", 2), ("op_m", -30), ("pretax_m", -5)):
    assert abs(pct(*IMAGE_YEAR[_k]) - _p) <= 0.6, _k
assert all(IMAGE_YEAR[k][1] == {"software_m": 3642, "support_m": 11506, "ssrs_m": 23228, "services_m": 4110, "sales_m": 27338, "op_m": 6623, "pretax_m": 7220}[k] for k in IMAGE_YEAR)
_q3 = [p for p in FACTS["prints"] if p["fy"] == 2021]                   # the year less the three quarters of the earlier releases gives the fourth
assert len(_q3) == 3 and all(abs(IMAGE_YEAR[k][0] - sum(p["raw"][k][0] for p in _q3) - IMAGE[k][0]) <= 2 for k in IMAGE), "the page images are misread"
sentence(_t, r"Cloud & software revenue Full year \| in € millions 24,078 \+4% \(\+5% @cc\) Total revenue Full year \| in € millions 27,842 \+2% \(\+3% @cc\)")
sentence("SA108", r"Cloud and software revenue was up 6% to €6\.99 billion and up 3% at constant currencies")
sentence("SA108", r"IFRS earnings per share decreased 23% to €1\.24")

PRINTS = []
for sid, (fy, q, date) in PR.items():
    d = released(sid, date)
    hour = sentence(sid, HOUR).group(0)
    lines = text(sid).split("\n")
    cont = fy >= 2023 and fy < 2025                                    # these statements label the figure; from 2025 on nothing is discontinued

    def shares(s):
        m = re.search(r"weighted average number of shares was ([\d,]+) million \( ?diluted:? ([\d,]+) million", s)
        n, dil = (float(x.replace(",", "")) for x in m.groups())
        assert 0 <= dil - n <= 15, (sid, m.group(0))
        quote(sid, m.group(0))
        return dil

    def block(lo):
        lo -= 4
        get = lambda lab: row(sid, lab, 0, lo, lo + 55)[0][:2]
        r = {"software_m": get(SW), "support_m": get(SUP), "ssrs_m": get("Cloud and software"), "services_m": get(SVC), "sales_m": get("Total revenue"),
             "op_m": get(r"Operating profit \(loss\)"), "pretax_m": get(r"Profit \(loss\) before tax" + CONT)}
        e = get(r"Earnings per share, diluted \(in €\) ?\d?" + (" from continuing operations" if cont else ""))
        return r, e, shares(" ".join(lines[lo:lo + 62])), get("Income tax expense"), get(CLOUD)

    if sid == "SA109":
        t = norm(text(sid))
        raw, eps, cloud, cc, om_printed = IMAGE, IMAGE_EPS, IMAGE_CLOUD, IMAGE_CC, IMAGE_OM
        sh = shares(t[t.index("For the three months ended December 31, 2021"):])
        yb = (IMAGE_YEAR, IMAGE_YEAR_EPS, shares(t[t.index("For the twelve months ended December 31, 2021"):]), IMAGE_YEAR_TAX, IMAGE_YEAR_CLOUD)
    else:
        # the consolidated income statements: the first licence line with the quarter's expenses and at most three figures a row; the year's or the half's comes second
        starts = [i for i, l in enumerate(lines) if re.match(rf"{SW} \|", l) and len(cells(l)) <= 3 and any(x.startswith("Research and development") for x in lines[i:i + 25])]
        lo = starts[0]
        assert re.search(rf"\| Q{q} {fy} \| Q{q} {fy - 1} \| \S+ in ?%", " ".join(lines[lo - 6:lo])), (sid, lines[lo - 6:lo])
        raw, eps, sh, _, cloud = block(lo)
        # the line's growth at constant currencies: the last figure of the same quarter's reconciliation row
        l = next(x for x in lines[lo + 20:] if re.match(r"Cloud and software \|", x) and len(cells(x)) in (6, 9) and cells(x)[0] == raw["ssrs_m"][0])
        v = cells(l)
        assert v[3 if len(v) == 6 else 4] == raw["ssrs_m"][1] and abs(pct(v[-4 if len(v) == 6 else 3], raw["ssrs_m"][1]) - v[-1]) <= 0.6, (sid, l)
        quote(sid, l)
        cc = v[-1]
        om_printed = next(cells(x)[0] for x in lines[lo:] if re.match(r"Operating margin \(in %\) \|", x))
        yb = block(starts[1]) if q == 4 else None
        assert q < 4 or re.search(rf"Q1–Q4 {fy} \| Q1–Q4 {fy - 1} \|", " ".join(lines[starts[1] - 6:starts[1]])), sid
    assert 1150 < sh < 1185 and -0.8 < eps[0] < 2, (sid, sh, eps)
    assert all(abs(raw["ssrs_m"][k] + raw["services_m"][k] - raw["sales_m"][k]) <= 1 and abs(raw["software_m"][k] + raw["support_m"][k] + cloud[k] - raw["ssrs_m"][k]) <= 1 for k in (0, 1)), (sid, raw)
    gr = lambda k: pct(*raw[k])
    om = [raw["op_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    pm = [raw["pretax_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    assert abs(om_printed - om[0]) < 0.06, (sid, om_printed, om)
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    two = lambda n, v: f"{n} €{v[0]:,.0f}M against €{v[1]:,.0f}M"
    basis = "diluted, IFRS" + (", continuing operations" if cont else "")
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}",
          "release_time": f"hour of the release not stated; {PUBLIC + ': ' if sid in SAME_DAY else ''}{hour}",
          "raw": raw, "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr("sales_m"), "software_pct": gr("software_m"), "support_pct": gr("support_m"),
          "services_pct": gr("services_m"), "ssrs_pct": gr("ssrs_m"), "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "pretax_margin": round(pm[0], 2),
          "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": basis, "shares_m": sh,
          "shares_basis": f"weighted average of the quarter, diluted, treasury stock excluded ({DOCS[sid][2]})", "ssrs_cc_pct": cc,
          "ssrs_note": f"{LINE} {cc:+g}% (non-IFRS, at constant currencies), as the release prints it ({gr('ssrs_m'):+.1f}% as reported)",
          "factors_note": ", ".join([two("software licences", raw["software_m"]), two("cloud", cloud), two("software support", raw["support_m"]), two("services", raw["services_m"])]),
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)", "line": LINE}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        yr, ye, yn, yt, _ = yb
        t = DOCS[sid][2]
        ys, yo, yp = yr["sales_m"], yr["op_m"], yr["pretax_m"]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": None,
                           "normalization_note": f"FY{yy(fy)} €{ye[0]:.2f} {basis}, as the release prints it",
                           "revenue_eur_b": round(ys[0] / 1000, 3), "shares_m": round(yn, 3), "op_margin": round(yo[0] / ys[0] * 100, 2),
                           "op_margin_note": f"FY{yy(fy)} IFRS operating profit €{yo[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} profit before tax €{yp[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "sales_growth": pct(*ys), "software_pct": pct(*yr["software_m"]), "support_pct": pct(*yr["support_m"]), "tax_rate": round(-yt[0] / yp[0], 4),
                           "tax_note": f"FY{yy(fy)} income tax expense €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M"}
    PRINTS.append(pr)
FACTS["prints"] += PRINTS
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if p["q"] == 4] == [4.46, 1.95, 3.05, 2.65, 6.24]
# a check of the page images' reading only (nothing is stored from it): the 2022 releases' key figures and statements print the same quarter of 2021
_v = next(cells(x) for x in text("SA112").split("\n") if re.match(r"Cloud and software \|", x) and len(cells(x)) == 6)
assert _v[3:5] == [IMAGE["ssrs_m"][0], IMAGE_YEAR["ssrs_m"][0]], _v
_p = next(p for p in PRINTS if p["source"] == "SA115")
assert all(_p["raw"][k][1] == IMAGE[k][0] for k in ("software_m", "support_m", "ssrs_m", "services_m", "sales_m")) and all(abs(_p["raw"][k][1] - IMAGE[k][0]) <= 3 for k in ("op_m", "pretax_m"))

# ── the release of 2023-04-21 recasts 2022 without Qualtrics (discontinued operations): a vintage of its own from that day ──
sentence("SA118", r"In Q1 2023, the Qualtrics consolidated group \(\"Qualtrics\"\) has been classified as discontinued operations under IFRS 5")
_ls = text("SA118").split("\n")
_h = next(i for i, l in enumerate(_ls) if re.search(r"\| Q1 2022 \| Q2 2022 \| Q3 2022 \| Q4 2022 \| TY 2022 \| Q1 2023", l))
key = lambda lab: row("SA118", lab, 0, _h, _h + 90)[0]
year = lambda lab: (lambda v: v[4])(key(lab))
sales22, op22, net22, eps22 = year("Total revenue"), year(r"Operating profit \(loss\) \(IFRS\)"), year(r"Profit \(loss\) after tax \(IFRS\)"), year(
    r"Earnings per share, basic \(IFRS, in €\) from continuing operations")
tax22, om22 = year(r"Effective tax rate \(IFRS, in %\)"), year(r"Operating margin \(IFRS, in %\)")
i = next(i for i, l in enumerate(_ls) if i > _h and l.startswith("Total revenue |"))
yoy22 = cells(quote("SA118", _ls[i + 1]))[4]
assert (sales22, op22, net22, eps22, tax22, yoy22) == (29520, 6090, 3068, 2.80, 32.0, 10) and round(op22 / sales22 * 100, 1) == om22, (sales22, op22, net22, eps22, tax22, yoy22)
RECAST = copy.deepcopy(VINTAGES["SA117"])
pre22 = net22 / (1 - tax22 / 100)
NOQ = "without Qualtrics, as the Q1 2023 release recasts it"
RECAST.update(published=SOURCES["SA118"]["published"], sources=[*RECAST["sources"][:-1], "SA118", "SA117"],
              eps_normalized={**RECAST["eps_normalized"], "2022": eps22}, eps_sources={**RECAST["eps_sources"], "2022": "SA118"},
              eps_as_published={**RECAST["eps_as_published"], "2022": eps22}, eps_basis={**RECAST["eps_basis"], "2022": "IFRS, continuing operations, basic"},
              revenue_eur_b={**RECAST["revenue_eur_b"], "2022": round(sales22 / 1000, 3)}, revenue_label=f"total revenue as the latest 20-F prints it: IFRS; FY2022 {NOQ}",
              prev_fy_op_margin=round(op22 / sales22 * 100, 2), prev_fy_op_margin_note=f"FY22 IFRS operating profit €{op22:,.0f}M / total revenue €{sales22:,.0f}M, {NOQ}",
              prev_fy_pretax_margin=round(pre22 / sales22 * 100, 2),
              prev_fy_pretax_margin_note=f"FY22 profit before tax €{pre22:,.0f}M (profit after tax €{net22:,.0f}M at the printed tax rate of {tax22:g}%) / total revenue €{sales22:,.0f}M, {NOQ}",
              prev_fy_sales_growth=yoy22, tax_rate=tax22 / 100, tax_note=f"FY22 effective tax rate (IFRS), {NOQ}",
              groups_basis="FY22 revenue by line (SAP FY2022 20-F, Qualtrics included: the release prints no services line for the year)",
              normalization=RECAST["normalization"] + f"; FY22 €{eps22:.2f} from continuing operations, basic (the only figure for the year), {NOQ}")
FACTS["history_vintages"] += [VINTAGES["SA111"], VINTAGES["SA117"], RECAST, VINTAGES["SA123"], VINTAGES["SA128"], VINTAGES["SA133"]]

# ══════════════════════════════════════════════════════════════════
# 3. The outlooks for the year
# ══════════════════════════════════════════════════════════════════
released("SA108", "January 13, 2022")
GUIDES = g["GUIDES"]
n0 = len(GUIDES)
g["PRINTS"] += PRINTS                                                  # guide() names an outlook by its quarter


def outlook(fy, sid, base, growth, note, profit, upper=False):
    """An outlook for cloud and software revenue at constant currencies, as a range printed beside the year before's figure; the operating profit outlook must be a level in euros."""
    tail = rf"at constant currencies \({fy - 1}: €{re.escape(base)} billion\), up (\d+)% to (\d+)% at constant currencies"
    lead = r"To generate cloud and software revenue towards the upper end of the outlook range of €[\d.]+ – [\d.]+ billion " if upper else r"€[\d.]+ – [\d.]+ billion (?:non-IFRS )?cloud and software revenue "
    m = sentence(sid, lead + tail)
    assert [float(x) for x in m.groups()] == list(growth), (sid, m.groups())
    more = {"hour": f"{PUBLIC}: SAP '{sentence(sid, HOUR).group(0)}'"} if sid in SAME_DAY else {}
    guide(fy, sid, m.group(0) + ("." if m.group(0) + "." in norm(text(sid)) else ""), note=f"cloud and software revenue {growth[0]:+g}% to {growth[1]:+g}% at constant currencies{note}" + LEVEL, line=LINE, **more)
    x = GUIDES[-1]
    x["growth"], x["growth_quote"] = [float(v) for v in growth], m.group(0)
    order = ["fy", "published", "source", "doc", "words", "growth", "growth_quote", "reading", "line", "hour"]
    GUIDES[-1] = {k: x[k] for k in order if k in x}
    sentence(sid, rf"€{re.escape(profit[0])} – {re.escape(profit[1])} billion (?:non-IFRS )?operating profit|non-IFRS operating profit towards the upper end of the outlook range of €{re.escape(profit[0])} – {re.escape(profit[1])} billion")


b["preliminary"](2021, "SA108", "Cloud and software revenue was up 4% year over year to €24.08 billion and up 5% to €24.41 billion at constant currencies",
                 (r"to €24\.08 billion and up (5)% to €24\.41 billion at constant currencies", 1, 1), "Operating margin (in %) | 16.7 |", 30.3,
                 "preliminary figures for the year: cloud and software revenue +5% at constant currencies; the release also gives an outlook for 2022, which counts once 2021 joins the history")
P22 = ("7.8", "8.25")
for sid in ("SA108", "SA109", "SA112"):
    outlook(2022, sid, "24.08", (4, 6), "", P22)
sentence("SA112", r"At the beginning of March, SAP stopped all new sales in Russia and Belarus")
for sid in ("SA113", "SA114"):
    outlook(2022, sid, "24.08", (4, 6), "; the end of business in Russia and Belarus taken in", ("7.6", "7.9"))
# the release that says SAP explores a sale of its stake in Qualtrics; the earlier outlooks say nothing of it
outlook(2023, "SA115", "26.52", (6, 8), "; Qualtrics included", ("8.8", "9.1"))
outlook(2023, "SA118", "25.39", (6, 8), "; continuing operations, Qualtrics left out", ("8.6", "8.9"))
sentence("SA118", r"SAP is updating its full-year 2023 outlook to cover only continuing operations")
for sid in ("SA119", "SA120"):
    outlook(2023, sid, "25.39", (6, 8), "; continuing operations, Qualtrics left out", ("8.65", "8.95"))
SBP = "; the profit outlook is on SAP's new non-IFRS definition, which takes in share-based pay and leaves out equity gains and losses"
sentence("SA121", r"beginning in 2024, include share-based compensation expenses and exclude gains and losses from equity securities, net")
for sid, base in (("SA121", "26.93"), ("SA124", "26.92"), ("SA125", "26.92")):
    outlook(2024, sid, base, (8, 10), SBP, ("7.6", "7.9"))
outlook(2024, "SA126", "26.92", (10, 11), SBP, ("7.8", "8.0"))
for sid in ("SA127", "SA129", "SA130", "SA131"):
    outlook(2025, sid, "29.83", (11, 13), "", ("10.3", "10.6"))
for sid in ("SA132", "SA134"):
    outlook(2026, sid, "32.54", (12, 13), "", ("11.9", "12.3"))
outlook(2026, "SA135", "32.54", (12, 13), "", ("11.8", "12.2"))
outlook(2026, "SA136", "32.54", (12, 13), "; 'towards the upper end' is words, so the range stands", ("11.8", "12.2"), upper=True)
FACTS["guides"] += GUIDES[n0:]

# ══════════════════════════════════════════════════════════════════
# 4. The dividends announced before each 20-F (those for 2024 and 2025 stand first in the 20-F), and the price basis
# ══════════════════════════════════════════════════════════════════
for sid, fy, date, whole, d in (("SA110", 2021, "February 24, 2022", "2.45", 1.95), ("SA116", 2022, "February 22, 2023", "2.05", 2.05), ("SA122", 2023, "February 21, 2024", "2.20", 2.20)):
    released(sid, date)
    sentence(sid, rf"recommend that shareholders approve a dividend of €{re.escape(whole)} per share for fiscal year {fy}")
    FACTS["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "annual": d,
                               "note": f"the FY{yy(fy)} dividend the Supervisory Board and the Executive Board recommend{SPECIAL.replace('extraordinary', 'special') if fy == 2021 else ''} "
                                       f"(release of {SOURCES[sid]['published']})"})
sentence("SA110", r"This payment includes a special dividend of €0\.50 to celebrate SAP’s 50th anniversary")
PB = FACTS["price_basis"]
for sid, fy in F.items():                                              # the year-end share price in each report's notes on share-based payments
    d_ = max(x for x in DAYS if x[:4] == str(fy))
    l = next(x for x in text(sid).split("\n") if x.startswith("Share price |"))
    quote(sid, l)
    v = set(cells(l))
    assert len(v) == 1 and abs(FIXED[d_] - min(v)) <= 0.0061, (sid, d_, v, FIXED[d_])
    PB["single_closes"][d_] = {"close": min(v), "source": sid}

SUPPORTS = {"SA108": "preliminary figures for 2021, outlook for 2022", "SA109": "income statements of the quarter and the year (printed as page images), outlook",
            "SA110": "the dividend recommended for 2021", "SA116": "the dividend recommended for 2022", "SA122": "the dividend recommended for 2023",
            "SA118": "income statement of the quarter, outlook, 2022 recast for continuing operations"}
for sid in ADD:
    SOURCES[sid]["supports"] = SUPPORTS.get(sid) or ("income statement, cash flow statement, share price at year-end" if sid in F else "income statement of the quarter, outlook")
docs = [k for k in FACTS if k.startswith("_doc")]
FACTS = {**{k: FACTS.pop(k) for k in docs}, "_doc_2022_2026": "2022-2026 appended by retro/generators/sap/gen_sap_2022.py from the 20-F and 6-K filings of those years; the 2008-2021 facts are "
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
