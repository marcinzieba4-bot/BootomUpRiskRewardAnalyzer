#!/usr/bin/env python3
"""
Extend retro/facts/AMAT.json (Applied Materials, Inc., Nasdaq: AMAT, CIK 6951) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "AMAT 2022-2026"). The readers and row helpers are gen_amat.py's and gen_amat_2010.py's own, taken from their source.

    python3 retro/tools/edgar.py index 6951 DIR
    python3 retro/tools/edgar.py fetch 6951 DIR --from 2021-12-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/amat/gen_amat_2022.py DIR      # -> retro/facts/AMAT.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_amat_2018.py writes. One reading is added
to a fact of the range before: GENAI goes live on 2022-11-30, while the FY2021 10-K is still the latest, so that vintage gets a 'theme_reads' entry from its
own words (the DE encoding; the builder reads it only on dates when the theme is live, so no earlier model changes). To rebuild from nothing, run gen_amat.py,
gen_amat_2010.py, gen_amat_2014.py, gen_amat_2018.py, then this file. Every figure is read from its own row by label, every quotation is asserted word for
word. Asserted: sales less costs and every operating line add up; each year-ago column equals that quarter's own release (no period is restated in this
range); each 10-Q repeats its release; the quarters add to the year; each Q4 release agrees with the 10-K after it; the 10-Ks repeat the earlier years;
segments add to net sales; both reconciliations add up line by line.

EPS stays U.S. GAAP: the company's non-GAAP figure still leaves out the amortization of purchased intangible assets, which recurs (the AVGO rule).
FY2022 to FY2026 pass the one-off test on their own Q4 releases (TEST below).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_amat.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_amat_2010.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_amat.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "21e9a6954faf7aa4ddf2c4651008868eef1a5bbc25618714480b1ee10b25b0fd"
TK, TQ, REL, K8, X1 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "EX-99.1__*")
SRC = {
    "AT133": ("0000006951-22-000005", REL, "Q1 FY22 results (8-K)", "the Q1 FY22 print and the Q2 FY22 outlook"),
    "AT134": ("0000006951-22-000016", REL, "Q2 FY22 results (8-K)", "the Q2 FY22 print and the Q3 FY22 outlook"),
    "AT135": ("0000006951-22-000022", TQ, "Q2 FY22 Form 10-Q", "the dividend of $0.26 a quarter and the $6.0 billion repurchase program"),
    "AT136": ("0000006951-22-000027", REL, "Q3 FY22 results (8-K)", "the Q3 FY22 print and the Q4 FY22 outlook"),
    "AT137": ("0001193125-22-261327", X1, "press release of October 12, 2022 (8-K)", "the Q4 FY22 outlook revised for new export regulations"),
    "AT138": ("0001193125-22-261327", K8, "Form 8-K of October 12, 2022", "the subpoena on shipments to customers in China"),
    "AT139": ("0000006951-22-000037", REL, "Q4 and full-year FY22 results (8-K)", "the Q4 FY22 print, the FY2022 figures and the Q1 FY23 outlook"),
    "AT140": ("0000006951-22-000043", TK, "FY2022 Form 10-K", "the FY2022 history vintage; the business, industry and dividend sentences"),
    "AT141": ("0000006951-23-000007", REL, "Q1 FY23 results (8-K)", "the Q1 FY23 print and the Q2 FY23 outlook"),
    "AT142": ("0000006951-23-000017", REL, "Q2 FY23 results (8-K)", "the Q2 FY23 print and the Q3 FY23 outlook"),
    "AT143": ("0000006951-23-000022", TQ, "Q2 FY23 Form 10-Q", "the dividend of $0.32 a quarter and the $10.0 billion repurchase program"),
    "AT144": ("0000006951-23-000026", REL, "Q3 FY23 results (8-K)", "the Q3 FY23 print and the Q4 FY23 outlook"),
    "AT145": ("0000006951-23-000035", REL, "Q4 and full-year FY23 results (8-K)", "the Q4 FY23 print, the FY2023 figures and the Q1 FY24 outlook"),
    "AT146": ("0000006951-23-000041", TK, "FY2023 Form 10-K", "the FY2023 history vintage; the business, industry and dividend sentences"),
    "AT147": ("0000006951-24-000006", REL, "Q1 FY24 results (8-K)", "the Q1 FY24 print and the Q2 FY24 outlook"),
    "AT148": ("0000006951-24-000012", TQ, "Q1 FY24 Form 10-Q", "the subpoenas received to February 2024"),
    "AT149": ("0000006951-24-000017", REL, "Q2 FY24 results (8-K)", "the Q2 FY24 print and the Q3 FY24 outlook"),
    "AT150": ("0000006951-24-000022", TQ, "Q2 FY24 Form 10-Q", "the dividend of $0.40 a quarter"),
    "AT151": ("0001193125-24-159104", K8, "Form 8-K of June 11, 2024", "the senior notes of June 11, 2024"),
    "AT152": ("0000006951-24-000026", REL, "Q3 FY24 results (8-K)", "the Q3 FY24 print and the Q4 FY24 outlook"),
    "AT153": ("0000006951-24-000037", REL, "Q4 and full-year FY24 results (8-K)", "the Q4 FY24 print, the FY2024 figures and the Q1 FY25 outlook"),
    "AT154": ("0000006951-24-000044", TK, "FY2024 Form 10-K", "the FY2024 history vintage; the business, industry and dividend sentences"),
    "AT155": ("0000006951-25-000005", REL, "Q1 FY25 results (8-K)", "the Q1 FY25 print and the Q2 FY25 outlook"),
    "AT156": ("0001193125-25-080269", X1, "press release of April 14, 2025 (8-K)", "the stake in BE Semiconductor Industries"),
    "AT157": ("0000006951-25-000017", REL, "Q2 FY25 results (8-K)", "the Q2 FY25 print and the Q3 FY25 outlook"),
    "AT158": ("0000006951-25-000024", TQ, "Q2 FY25 Form 10-Q", "the dividend of $0.46 a quarter and the second $10.0 billion repurchase program"),
    "AT159": ("0000006951-25-000032", REL, "Q3 FY25 results (8-K)", "the Q3 FY25 print and the Q4 FY25 outlook"),
    "AT160": ("0001193125-25-209109", K8, "Form 8-K of September 19, 2025", "the senior notes of September 18, 2025"),
    "AT161": ("0001628280-25-043753", K8, "Form 8-K of October 2, 2025", "the company's estimate of the effect of a new export rule"),
    "AT162": ("0001628280-25-046107", K8, "Form 8-K of October 23, 2025", "the workforce reduction plan"),
    "AT163": ("0001628280-25-051998", REL, "Q4 and full-year FY25 results (8-K)", "the Q4 FY25 print, the FY2025 figures and the Q1 FY26 outlook"),
    "AT164": ("0001628280-25-056742", TK, "FY2025 Form 10-K", "the FY2025 history vintage; the business, industry and dividend sentences"),
    "AT165": ("0001628280-26-007444", K8, "Form 8-K of February 11, 2026", "the settlement on export controls"),
    "AT166": ("0001628280-26-007661", REL, "Q1 FY26 results (8-K)", "the Q1 FY26 print and the Q2 FY26 outlook"),
    "AT167": ("0001628280-26-035071", REL, "Q2 FY26 results (8-K)", "the Q2 FY26 print and the Q3 FY26 outlook, and the dividend of $0.53 a quarter"),
    "AT168": ("0001628280-26-056699", REL, "Q3 FY26 results (8-K)", "the Q3 FY26 print and the Q4 FY26 outlook"),
    "AT169": ("0001628280-26-067303", K8, "Form 8-K of October 26, 2026", "the larger stake in BE Semiconductor Industries"),
    "AT170": ("0001628280-26-073360", REL, "Q4 and full-year FY26 results (8-K)", "the Q4 FY26 print, the FY2026 figures and the Q1 FY27 outlook"),
    "AT171": ("0001628280-26-078645", TK, "FY2026 Form 10-K", "the FY2026 history vintage; the business, industry and dividend sentences"),
}
# read for the checks only: each 10-Q repeats its release
TENQ = {"AT133": "0000006951-22-000011", "AT134": "0000006951-22-000022", "AT136": "0000006951-22-000032", "AT141": "0000006951-23-000012", "AT142": "0000006951-23-000022", "AT144": "0000006951-23-000031", "AT147": "0000006951-24-000012", "AT149": "0000006951-24-000022", "AT152": "0000006951-24-000032", "AT155": "0000006951-25-000011", "AT157": "0000006951-25-000024", "AT159": "0000006951-25-000037", "AT166": "0001628280-26-009694", "AT167": "0001628280-26-037227", "AT168": "0001628280-26-058235"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "ROWS = {}\n"), "gen_amat.py (readers)", "exec"))
exec(compile(_part("# ── prices: the vendor's closes", "SOURCES = {}\n").replace('"2010-01-01"', '"2026-12-19"').replace('"2009-12-31"', '"2026-12-18"'), "gen_amat.py (prices)", "exec"))
assert all(ACC[v[0]][1] < "2026-12-19" for v in SRC.values()), "a filing accepted after 2026-12-18"

# ── the 2008-2021 sheet and the new sources; the helpers ──
exec(compile(_part("sheet = json.load(open(OUT", "ST, BS, RC = ", _s10)
             .replace("base_text = ", 'sheet["history_vintages"][-1]["theme_reads"].pop("GENAI", None)      # this file\'s own reading, added below\nbase_text = '), "gen_amat_2010.py (sheet, sources and rows)", "exec"))
exec(compile(_part("ST, BS, RC = ", "L = {", _s10), "gen_amat_2010.py (headings)", "exec"))
r1 = lambda x: round(x + 0.0, 1) + 0.0                 # no "-0.0"
L = {"sales": "Net sales|Net revenue|Revenue", "cost": "Cost of products sold", "gp": r"Gross (?:margin|profit)", "rd": "Research, development and engineering", "ms": "Marketing and selling", "ga": "General and administrative",
     "sev": "Severance and related charges|Restructuring charges", "fee": "Deal termination fee|Legal settlement",
     "oi": r"Income(?: \(loss\))? from operations", "pt": r"Income(?: \(loss\))? before income taxes", "tax": "Provision(?: \\(benefit\\))? for income taxes", "ni": r"Net income(?: \(loss\))?"}


def statement(sid, after=ST):
    """Every line of the income statement, column by column, in $ thousands; EPS and diluted shares."""
    out = {}
    assert unit(sid, after) == 1000
    for key, lab in L.items():
        v = row(sid, lab, after, optional=key in ("sev", "fee"))
        out[key] = [int(round(x)) * 1000 for x in v] if v else None
    n = len(out["sales"])
    for key in ("sev", "fee"):
        out[key] = out[key] or [0] * n
    out["sga"] = [a + b for a, b in zip(out["ms"], out["ga"])]
    both = row(sid, "Basic and diluted", after, optional=True)          # one line for both where they are equal
    out["eps"], out["sh"] = both or row(sid, "Diluted", after), row(sid, "Diluted", after, nth=0 if both else 1)
    for j in range(n):
        assert out["sales"][j] - out["cost"][j] == out["gp"][j], (sid, j, "gross margin")
        assert out["gp"][j] - out["rd"][j] - out["sga"][j] - out["sev"][j] - out["fee"][j] == out["oi"][j], (sid, j, "operating income")
        assert out["pt"][j] - out["tax"][j] == out["ni"][j] and abs(out["ni"][j] / 1000 / out["sh"][j] - out["eps"][j]) < 0.0055 + out["eps"][j] / 2 / out["sh"][j], (sid, j, "net income")
    return out


exec(compile(_part('ORD = {1: "first"', "Q = {}\n", _s10), "gen_amat_2010.py (quarter names)", "exec"))
Q = {}
for p in sheet["prints"][-4:]:
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_q"])
PR, RECON, FULL = [], {}, {}


def recon(sid, col, what="net income"):
    """The lines between reported and non-GAAP net or operating income of one column: [(label, $ thousands)]; they add up."""
    ls = lines(sid)
    i0 = next(i for i, x in enumerate(ls) if re.match(rf"(?:Reported {what} - GAAP basis|GAAP reported {what})\d* \|", x))
    i1 = next(i for i in range(i0, len(ls)) if re.match(rf"Non-GAAP (?:adjusted )?{what} \|", ls[i]))
    out = []
    for x in ls[i0:i1 + 1]:
        c = [y.strip() for y in x.split("|")]
        check(sid, x)
        out.append((re.sub(r" ?\d(?:, ?\d)*$", "", c[0]), int(round(val(c[1 + col]))) * 1000))
    assert abs(sum(v for _, v in out[:-1]) - out[-1][1]) <= 1000, (sid, col, "the reconciliation does not add up", out)
    return out


_s18 = open(os.path.join(HERE, "gen_amat_2018.py"), encoding="utf-8").read()
exec(compile(_part('AMORT = "Certain items', "# Applied adopts a new revenue standard", _s18)
             .replace('"Non-GAAP adjusted earnings per diluted share"', '"Non-GAAP (?:adjusted )?earnings per diluted share"')
             .replace('row("Q" + s, "Average price paid per share")', 'row("Q" + s, AVG_ROW)'), "gen_amat_2018.py (prints)", "exec"))
AVG_ROW = r"Average price paid per share(?: \(including excise tax\))?\*?"
MOVED, AVG = {}, {}                                      # no year-ago column of the range differs from that quarter's own release
W14 = "; the year-ago quarter had 14 weeks (October 26, 2020 to January 31, 2021), this one 13"
NR, RV = "; the release calls net sales 'net revenue'", "; the release calls net sales 'revenue'"
add_print("Q1 FY22", "2022-01-30", "While the supply environment remains challenging, Applied Materials is doing everything we can to deliver for our customers and we recorded our highest-ever quarterly revenues", extra_sales=W14)
add_print("Q2 FY22", "2022-05-01", "Demand for Applied Materials’ products and services has never been stronger, yet we remain constrained by on-going supply chain issues")
add_print("Q3 FY22", "2022-07-31", "Applied Materials delivered record quarterly revenue, yet ongoing supply chain challenges constrained our ability to meet demand, and our top priority remains increasing shipments to our customers")
add_print("Q4 FY22", "2022-10-30", "Though we are slowing the rate of spending growth in the near term amid geopolitical and macroeconomic challenges, we are making the strategic investments to win the major technology inflections that will enable Applied to outgrow the semiconductor market.")
add_print("Q1 FY23", "2023-01-29", "While the economy and semiconductor industry are facing challenges in 2023, Applied Materials delivered strong first quarter results, and we believe Applied is well positioned to outperform our markets this year",
          activity=f"no total for new orders or backlog; the chief executive names a '{need('AT141', 'large backlog of differentiated products')}'")
add_print("Q2 FY23", "2023-04-30", "Applied Materials delivered strong results in our second fiscal quarter with revenues and earnings in the high-end of our guidance range, and we expect to outperform our markets in 2023")
add_print("Q3 FY23", "2023-07-30", "Applied Materials executed well in our fiscal third quarter, with revenue and earnings at the high end of our guidance range")
add_print("Q4 FY23", "2023-10-29", "Applied Materials delivered record revenue, earnings and cash flow in fiscal 2023 and is outgrowing the wafer fabrication equipment market for the fifth year in a row")
add_print("Q1 FY24", "2024-01-28", "Applied Materials delivered strong results in the first quarter of fiscal 2024 and has outperformed our markets for the fifth consecutive year", extra_sales=NR,
          extra_margin="; '" + need("AT147", "The recently disclosed change in useful lives of certain property, plant and equipment increased GAAP and non-GAAP EPS by $0.03.") + "'")
add_print("Q2 FY24", "2024-04-28", "Applied Materials continues to deliver strong performance in 2024, with fiscal second quarter revenue and earnings towards the high end of our guided range", extra_sales=NR)
add_print("Q3 FY24", "2024-07-28", "The race for AI leadership is fueling demand for our unique and connected portfolio of products and services, positioning Applied to outperform our markets over the longer term.", extra_sales=NR)
add_print("Q4 FY24", "2024-10-27", "Applied Materials’ technology leadership and strong execution drove record Q4 and fiscal 2024 performance, our fifth consecutive year of growth", extra_sales=NR)
add_print("Q1 FY25", "2025-01-26", "For the second fiscal quarter, we are encouraged by the trends supporting continued customer investments to enable leading-edge technology inflections, while also taking into account export control related headwinds.", extra_sales=NR)
add_print("Q2 FY25", "2025-04-27", "Despite the dynamic economic and trade environment, we have not seen significant changes to customer demand and are well-equipped to navigate evolving conditions with our robust global supply chain and diversified manufacturing footprint.", extra_sales=NR)
add_print("Q3 FY25", "2025-07-27", "We are expecting a decline in revenue in the fourth quarter driven by both digestion of capacity in China and non-linear demand from leading-edge customers given market concentration and fab timing", extra_sales=NR)
add_print("Q4 FY25", "2025-10-26", "we are preparing Applied’s operations and service organizations to be ready to support higher demand beginning in the second half of calendar 2026", extra_sales=NR)
add_print("Q1 FY26", "2026-01-25", "These are areas where Applied is the process equipment leader, and we expect to grow our semiconductor equipment business over 20 percent this calendar year.", extra_sales=RV)
add_print("Q2 FY26", "2026-04-26", "Applied Materials delivered record quarterly performance, and we now expect our semiconductor equipment business to grow more than 30 percent in calendar 2026", extra_sales=RV)
add_print("Q3 FY26", "2026-07-26", "Based on the increased demand visibility we are receiving from our customers, we expect another strong growth year for Applied Materials in 2027.", extra_sales=RV)
add_print("Q4 FY26", "2026-10-25", "Applied Materials delivered record results in fiscal 2026, and we are on track to grow our Semiconductor Systems business more than 40 percent in our calendar 2026", extra_sales=RV)
for p in PR:                                             # the two quarters with large tax items say what they are
    if p["quarter"] in ("Q1 FY25", "Q3 FY25"):
        t_ = {"Q1 FY25": "$644 million remeasurement of deferred tax assets resulting from new tax incentive agreements", "Q3 FY25": "$410 million valuation allowance against deferred tax assets related to corporate alternative minimum tax credits"}[p["quarter"]]
        p["eps_note"] += f"; the income taxes include a '{need(p['source'], t_)}'"

YEAR = {"AT140": 2022, "AT146": 2023, "AT154": 2024, "AT164": 2025, "AT171": 2026}
DOC = {s: f"FY{y} 10-K" for s, y in YEAR.items()}
IS = {}
BEFORE = {2020: (17202000, 3.92), 2021: (23063000, 6.40)}
for s, y in YEAR.items():
    z, f = statement(s, r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"), FULL[y]
    IS[y] = z
    d_ = [key for key in ("sales", "gp", "oi", "pt", "tax", "ni", "eps", "sh") if z[key][0] != f[key]]
    assert not d_, (y, "the 10-K differs from the Q4 release", d_)
    for key in ("sales", "gp", "oi"):
        t_ = sum(Q[f"Q{i} FY{y % 100:02d}"][key] for i in (1, 2, 3, 4))
        assert abs(t_ - z[key][0]) <= 1001, (y, key, t_, z[key][0])
    for d_ in (1, 2):                                        # the 10-Ks repeat the earlier years
        if y - d_ in IS:
            assert all(z[key][d_] == IS[y - d_][key][0] for key in ("sales", "gp", "oi", "pt", "ni", "eps")), (y, d_)
        else:
            assert (z["sales"][d_], z["eps"][d_]) == BEFORE[y - d_], (y, d_)
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS(?: — \(Continued\))?$"       # the FY2025 10-K prints the statement under "(Continued)" alone
    z["ocf"], z["capex"] = int(row(s, "Cash provided by operating activities", cf, 3)[0]) * 1000, -int(row(s, "Capital expenditures", cf, 3)[0]) * 1000
EPS5 = [7.44, 8.11, 8.61, 8.66, 12.62]
assert [IS[y]["eps"][0] for y in YEAR.values()] == EPS5

# ── TEST: the one-off test and its mirror on the reconciliation of each Q4 release, after tax (gen_amat_2010.py's measure): gen_amat_2018.py's own code.
# The gains and losses on strategic investments, the restructuring, the legal settlement and the tax items count as one-offs; the amortization does not ──
exec(compile(_part("TEST = {}\n", "assert all(0.5 < t_", _s18), "gen_amat_2018.py (test)", "exec"))
assert all(0.5 < t_["share"] < 2 for t_ in TEST.values()) and [t_["company"] for t_ in TEST.values()] == [7.70, 8.05, 8.65, 9.42, 12.89]
exec(compile(_part("def fya(y):", "for p in PR:\n", _s18), "gen_amat_2018.py (fya)", "exec"))
TAX25 = "; $1,090M of the taxes are the release's tax items on asset transfers inside the company, prior years and a valuation allowance"
assert TEST[2025]["tax_items"] == 1090000
for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])
        p["fy_actual"]["tax_note"] += TAX25 if p["fy"] == 2025 else ""

# ── the vintages ──
exec(compile(_part("def says(sid, *texts):", "BIZ = {", _s10), "gen_amat_2010.py (says)", "exec"))
Y5 = tuple(YEAR)
BIZ = {"AT140": " 'provides manufacturing equipment, services and software to the semiconductor, display and related industries'",
       "AT146": ", in its words: 'we provide manufacturing equipment, services and software to the semiconductor, display and related industries'",
       "AT154": " 'is the leader in the materials engineering solutions used to produce virtually every semiconductor and advanced display in the world'",
       "AT164": " 'is the leader in the materials engineering solutions used to produce virtually every semiconductor in the world'",
       "AT171": " 'is the leader in the materials engineering solutions that are at the foundation of virtually every new semiconductor in the world'"}
CYC = {"AT140": ["Applied’s industries historically have been cyclical, and are subject to volatility and sudden changes in customer requirements for new manufacturing capacity and advanced technology"],
       "AT146": ["We are a supplier to the global semiconductor and display and related industries, which historically have been cyclical and are subject to volatility and sudden changes in customer demand"],
       "AT154": ["We are a supplier to the global semiconductor and display and related industries, which historically have been cyclical and are subject to volatility in customer demand"],
       "AT164": ["The industries in which we operate, including the global semiconductor industry, have historically been cyclical and are subject to volatility in customer demand"]}
CYC["AT171"] = CYC["AT164"]
for s in Y5:
    CYC[s] = CYC[s] + ["Each of Applied’s segments is subject to variable industry conditions" if s == "AT140" else "Each of our segments is subject to variable industry conditions"]
COMP = {**dict.fromkeys(Y5, "The industries in which we operate are highly competitive and characterized by rapid technological change"), "AT140": "The industries in which Applied operates are highly competitive and characterized by rapid technological change",
        "AT171": "The industries and markets in which we operate are highly competitive and characterized by rapid technological change"}
KEEP = {**dict.fromkeys(Y5, "We currently anticipate that cash dividends will continue to be paid on a quarterly basis"), "AT140": "Applied currently anticipates that cash dividends will continue to be paid on a quarterly basis"}
RT = lambda y, a, b, who="our": (b, f"During fiscal {y}, {who} Board of Directors declared one quarterly cash dividend of ${a:.2f} per share and three quarterly cash dividends of ${b:.2f} per share")
RATE = {"AT140": RT(2022, 0.24, 0.26, "Applied’s"), "AT146": RT(2023, 0.26, 0.32), "AT154": RT(2024, 0.32, 0.40), "AT164": RT(2025, 0.40, 0.46), "AT171": RT(2026, 0.46, 0.53)}
LEFT = lambda day, x: f"At {day}, approximately ${x} billion remained available for future stock repurchases under the repurchase program"
P23 = "In March 2023, our Board of Directors approved a common stock repurchase program authorizing $10.0 billion in repurchases, which supplemented the previously existing $6.0 billion authorization approved in March 2022"
P25 = "In March 2025, our Board of Directors approved a common stock repurchase program authorizing $10.0 billion in repurchases, which supplemented the previous $10.0 billion authorization approved in March 2023"
AUTH = {"AT140": ["In March 2022, Applied’s Board of Directors approved a common stock repurchase program authorizing $6.0 billion in repurchases, which supplemented the previously existing $7.5 billion authorization approved in March 2021", LEFT("October 30, 2022", "4.9")],
        "AT146": [P23, LEFT("October 29, 2023", "12.7")], "AT154": [P23, LEFT("October 27, 2024", "8.9")], "AT164": [P25, LEFT("October 26, 2025", "14.0")], "AT171": [P25, LEFT("October 25, 2026", "10.8")]}
SEG = {"AT140": ["Semiconductor Systems", "Applied Global Services", "Display and Adjacent Markets", "Corporate and Other"], "AT154": ["Semiconductor Systems", "Applied Global Services", "Display", "Corporate and Other"],
       "AT164": ["Semiconductor Systems", "Applied Global Services", "Corporate and Other"], "AT171": ["Semiconductor Systems", "Applied Global Services", "Other"]}
SEG["AT146"] = SEG["AT140"]
LINE = dict.fromkeys(Y5, "equipment, services and software to make semiconductor chips and displays")
FYE = {2022: "2022-10-30", 2023: "2023-10-29", 2024: "2024-10-27", 2025: "2025-10-26", 2026: "2026-10-25"}
# what each 10-K says of the export rules for China and of the government's inquiries: text, nothing in the figures
SUB24 = "since 2022, we have received multiple subpoenas from government authorities requesting information relating to certain China customer shipments and export controls compliance"
SAYS = {"AT140": ["New export rules and regulations issued in December 2022 are expected to reduce backlog that was not reasonably expected to be filled within 12 months by approximately $989 million",
                  "in August 2022, Applied received a subpoena from the U.S. Attorney’s Office for the District of Massachusetts requesting information relating to certain China customer shipments"],
        "AT146": ["In November 2023, we received a subpoena from the U.S. Commerce Department’s Bureau of Industry and Security requesting the same information"],
        "AT154": ["As a result of new export rules and regulations issued in December 2024, backlog as of October 27, 2024 is expected to be reduced by approximately $549 million", SUB24],
        "AT164": [SUB24], "AT171": ["agreed to pay BIS $253 million, which we paid in full during our second quarter of fiscal 2026"]}
LEAD = {**dict.fromkeys(Y5, "On export rules for China and the inquiries about them"), "AT146": "On shipments to customers in China, after a first subpoena in August 2022", "AT171": "On the settlement with the Commerce Department's Bureau of Industry and Security (BIS) about shipments to customers in China"}
need("AT146", "In August 2022, we received a subpoena from the U.S. Attorney’s Office for the District of Massachusetts requesting information relating to certain China customer shipments")

has = lambda s, w: len(re.findall(w, load(s), re.I))
assert [has(s, r"\bcloud") for s in Y5] == [0, 1, 1, 1, 1] and not any(has(s, r"e-?commerce|electronic commerce|online (?:shop|retail)|\bstreaming\b|decarboni") for s in Y5)
assert not any(has(s, r"crypto|bitcoin|blockchain|digital currenc|\bGLP|obesity|weight.loss|semaglutide") for s in Y5)
assert [has(s, r"electric (?:and autonomous )?(?:vehicle|car)|\bEVs?\b") for s in Y5] == [0, 0, 3, 2, 2]
no_word = lambda s, w: f"is not read as Applied's: the {DOC[s]} does not contain the word"
AI = {"AT132": "The growth of data and emerging end-market drivers such as artificial intelligence, the Internet of Things, 5G networks, smart vehicles and augmented and virtual reality are also creating the next wave of growth for the industry",
      "AT146": "increased customer spending in PC, cloud and Artificial Intelligence (AI) data centers",
      "AT154": "Artificial intelligence is evolving rapidly and is a relatively new demand driver for semiconductors and semiconductor equipment, and it is difficult to accurately forecast such demand",
      "AT164": "Artificial intelligence (AI) and technologies related to AI are a significant demand driver for the industries we serve",
      "AT171": "Growth in the development and use of artificial intelligence (AI) technologies is a significant demand driver for the industries we serve, and can lead to significant changes in the demand for our products and services"}
AI["AT140"] = AI["AT132"]
RIVAL = "We are exposed to risks related to the use of artificial intelligence by us and our competitors"
OWN = {"AT132": "", "AT140": "; it also names it among its own training tools", "AT146": "; it also names it among the strategies that its own products must carry out in time ('" + need("AT146", "effectively and timely implement artificial intelligence strategies for our product and service offerings") + "')",
       "AT154": "; its risk factors add '" + need("AT154", RIVAL) + "'", "AT164": "; its risk factors add '" + need("AT164", "We are exposed to risks related to the use of AI by us and our competitors") + "'",
       "AT171": "; its risk factors add '" + need("AT171", "A decline in demand for AI technologies or constraints on the growth of AI could lead to decreased demand for our products and services") + "'"}
SRC["AT132"] = ("0000006951-21-000043", TK, "", "")      # the FY2021 10-K is still the latest when GENAI goes live
genai = lambda s, d: f"is not read as Applied's: the {d} names artificial intelligence as a source of demand for chips ('{need(s, AI[s])}') and nowhere as a substitute for equipment to make them{OWN[s]}"
assert sheet["history_vintages"][-1]["sources"][0] == "AT132" and PUB["AT139"] < "2022-11-30" < PUB["AT140"] < "2023-08-08" < PUB["AT146"]
sheet["history_vintages"][-1]["theme_reads"]["GENAI"] = genai("AT132", "FY2021 10-K")
AUTO = "smartphones and other mobile devices, servers, personal computers, automotive electronics, storage, and other products"
EVS = "electric and autonomous vehicles, and clean energy"
CLIM = {"AT140": "impacts of climate change on the operations of Applied, its customers and suppliers", "AT146": "impacts of climate change on our operations and those of our customers and suppliers",
        "AT154": "new climate and sustainability laws and regulations", "AT164": "new climate and sustainability laws and regulations", "AT171": "climate change disclosure rules"}
READS = {}
for s in Y5:
    READS[s] = {k_: no_word(s, k_) for k_ in ("ECOMMERCE", "STREAMING")}
    READS[s]["CLOUD"] = (no_word(s, "") if s == "AT140" else f"is not read as Applied's: the {DOC[s]} names the cloud once, as a source of demand for chips ('{need(s, AI[s])}')" if s == "AT146" else
                         f"is not read as Applied's: the {DOC[s]} names the cloud once, in its own computer security ('{need(s, 'vulnerability and cloud security management')}')")
    READS[s]["ENERGY_TRANSITION"] = f"is not read as Applied's: the {DOC[s]} names climate change only as a risk to its own operations and among the rules on them ('{need(s, CLIM[s])}')"
    READS[s]["EV"] = (f"is not read as Applied's: the {DOC[s]} does not mention electric vehicles, and names the car industry only among the uses of the chips that its customers make ('{need(s, AUTO)}')" if s in ("AT140", "AT146") else
                      f"is not read as Applied's: the {DOC[s]} names them only among the technologies that chips make possible or that drive demand for chips ('{need(s, EVS)}')")
    READS[s]["CRYPTO"] = f"is not read as Applied's: the {DOC[s]} does not mention crypto-currencies or blockchains"
    READS[s]["GENAI"] = genai(s, DOC[s])
    READS[s]["GLP1"] = f"is not read as Applied's: the {DOC[s]} names no obesity drug, and Applied sells no food, drink or medical product"
VINT, before = [], sheet["history_vintages"][-1]


def segments(s, total):
    """The segments' net sales in the table of the management's discussion (each amount with its share of the total): consecutive rows that add to net sales, the latest year first."""
    ls, n = lines(s), len(SEG[s])
    for i in range(len(ls) - n):
        c = [[y_.strip() for y_ in ls[i + k_].split("|")] for k_ in range(n + 1)]
        if [x[0] for x in c] == SEG[s] + ["Total"]:
            v = [[int(val(y_)) * 1000 for y_ in x[1:] if CELL.match(y_) and "%" not in y_] for x in c]
            if all(len(x) >= 2 for x in v) and [x for x in v[-1][:2]] == total and [sum(x[j] for x in v[:-1]) for j in (0, 1)] == total:
                for k_ in range(n + 1):
                    check(s, ls[i + k_])
                return [[x[j] for x in v[:-1]] for j in (0, 1)]
    raise AssertionError((s, "no segment table adds to net sales"))


NAMES = {"AT80": "FY2014 10-K", "AT89": "FY2015 10-K", "AT95": "FY2016 10-K", "AT101": "FY2017 10-K", "AT106": "FY2018 10-K", "AT112": "FY2019 10-K", "AT123": "FY2020 10-K", "AT132": "FY2021 10-K", **DOC}
for s, y in YEAR.items():
    doc, z = DOC[s], IS[y]
    cut = lambda d_: {k_: v for k_, v in d_.items() if int(k_) > y - 10}
    eps, rev, sh, es, rs, ss, exc = (cut(before[f]) for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "revenue_sources", "shares_sources", "eps_excluded"))
    for d_ in range(3):                          # the statement's three years; these 10-Ks have no longer table (Item 6 is reserved)
        yy, v = str(y - d_), z["sales"][d_]
        assert yy not in rev or abs(rev[yy] * 1e6 - v) <= 501, (s, yy, v)
        assert z["eps"][d_] > 0 and yy not in exc and (yy not in eps or eps[yy] == z["eps"][d_])
        rev[yy], rs[yy], es[yy], ss[yy], sh[yy], eps[yy] = round(v / 1e6, 6), s, s, s, round(z["sh"][d_], 3), z["eps"][d_]
    srt = lambda d_: {k_: d_[k_] for k_ in sorted(d_, key=int)}
    eps, rev, sh, es, rs, ss, exc = map(srt, (eps, rev, sh, es, rs, ss, exc))
    assert len(rev) == len(sh) == 10 and set(eps) | set(exc) == set(rev) and not set(eps) & set(exc) and set(exc) == ({"2013"} if y == 2022 else set()), (s, eps, exc)
    seg = segments(s, z["sales"][:2])
    v_ = {
        "published": PUB[s], "sources": list(dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()) | set(rs.values()) | {{"2013": "AT69"}[x_] for x_ in exc}, key=lambda t_: int(t_[2:])))),
        "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": f"Applied{BIZ[s]}. CYCLICAL on its own words: '" + "'; '".join(says(s, c) for c in CYC[s]) + f"'. '{says(s, COMP[s])}'. {LEAD[s]}: '" + "'; '".join(says(s, c) for c in SAYS[s]) + f"' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": exc, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): FYE[y]},
        "normalization": ("diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAMES[es[yy]]})" for yy, e in eps.items())
                          + "; FY17 and FY18 as the FY2019 10-K restated them"
                          + "; the company's own figures also leave out the amortization of purchased intangible assets, so they are not used"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(z["oi"][0], z["sales"][0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations {mil(z['oi'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_pretax_margin": margin(z["pt"][0], z["sales"][0]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(z['pt'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_gross_margin": margin(z["gp"][0], z["sales"][0]), "prev_fy_sales_growth": r1(pct(z["sales"][1], z["sales"][0])),
        "tax_rate": round(z["tax"][0] / z["pt"][0], 4), "tax_note": f"FY{y % 100:02d} income taxes {mil(z['tax'][0])} / pre-tax {mil(z['pt'][0])} ({doc})" + (TAX25 if y == 2025 else ""),
        "fcf_b": round((z["ocf"] - z["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"cash provided by operating activities {mil(z['ocf'])} less capital expenditures {mil(z['capex'])}",
        "dividend_annual": round(RATE[s][0] * 4, 2), "dividend_note": f"${RATE[s][0]:.2f} a quarter: '{says(s, RATE[s][1])}' ({doc})",
        "cash_return_text": f"a dividend of ${RATE[s][0]:.2f} a quarter ('{says(s, KEEP[s])}', {doc}); on share repurchases: " + "; ".join(f"'{says(s, a)}'" for a in AUTH[s]) + f" ({doc})",
        "business_line": LINE[s],
        "groups": [[n_, round(a / 1e6, 6), r1(pct(b_, a))] for a, b_, n_ in sorted(zip(seg[0], seg[1], SEG[s]), reverse=True)], "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})",
        "company": "Applied Materials, Inc.", "exchange": "Nasdaq", "symbol": "AMAT", "pe_window_start": None, "theme_reads": READS[s]}
    says(s, BIZ[s][BIZ[s].index("'") + 1:-1])
    says(s, "fiscal year ends on the last Sunday in October")
    VINT.append(v_)
    before = v_

# ── the outlooks: next quarter's net sales in dollars, in a sentence to Q1 FY25's and in a table from Q2 FY25's; fiscal years in words ──
exec(compile(_part("def words(s, fy, doc, quarter, text):", 'NG = "The company expects', _s10), "gen_amat_2010.py (guides)", "exec"))
B_, D_ = "without acquisition charges, so display only", "non-GAAP EPS of ${:.2f} to ${:.2f} for the quarter ({})"


def level(s, quarter, lv, text, display, doc=None):
    """A figure 'plus or minus' an amount ($ millions), read against the year-ago quarter (the NVDA level rule)."""
    n, fy = int(quarter[1]), 2000 + int(quarter[-2:])
    pq, pr = f"Q{(n - 2) % 4 + 1} FY{(fy - (n == 1)) % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    assert doc or Q[pq]["source"] == s
    return {"fy": fy, "published": PUB[s], "source": s, "doc": doc or f"{pq} release", "quarter": quarter, "level_stated": True, "level_k": [round(x * 1000) for x in lv], "prior_label": pr, "prior_sales_k": Q[pr]["sales"],
            "prior_source": Q[pr]["source"], "yoy_pct": [r1(pct(Q[pr]["sales"], x * 1000)) for x in lv], "quote": text, "display": display}


def said(s, quarter, a, b, more="", eps=None, term="net sales", doc=None, text=None, tail=""):
    """An outlook in a sentence: 'approximately $a billion, plus or minus $b million'."""
    text = need(s, (text or f"In the {ORD[int(quarter[1])]} quarter of fiscal {2000 + int(quarter[-2:])}, Applied expects {term} to be approximately ${a} billion, plus or minus ${b} million") + more)
    if isinstance(eps, tuple):                           # "$2.29, plus or minus $0.18"
        need(s, f"diluted EPS is expected to be approximately ${eps[0]:.2f}, plus or minus ${eps[1]:.2f}")
        d_ = D_.format(eps[0] - eps[1], eps[0] + eps[1], B_)
    else:
        d_ = eps_words(s, eps)
    return level(s, quarter, [float(a) * 1000 - b, float(a) * 1000 + b], text, d_ + tail, doc)


def table(s, quarter, lab, tail=""):
    """An outlook in a table, in $ millions, read from its rows: 'Total net revenue | 7,100 | +/- | 400'; the quote leaves out the cell borders."""
    ls = lines(s)
    i = next(i for i, x in enumerate(ls) if x == f"{quarter[:5]}20{quarter[-2:]}")
    v = []
    for lab_ in (lab, "Non-GAAP diluted EPS"):
        x = next(x for x in ls[i:i + 5] if x.startswith(lab_ + " |"))
        c = [y.strip() for y in x.split("|")]
        assert len(c) == 4 and c[2] == "+/-", (s, x)
        check(s, x)
        v += [val(c[1]), val(c[3])]
    a, b, e, pm = v
    return level(s, quarter, [a - b, a + b], f"{lab} {a:,.0f} +/- {b:.0f} (in millions)", D_.format(e - pm, e + pm, B_) + tail)


E = "Non-GAAP adjusted diluted EPS is expected to be in the range of "
E2 = "Non-GAAP diluted EPS is expected to be in the range of "
CHAIN = ", which includes the expected impact of ongoing supply chain challenges"
N1, N2 = "Total net revenue", "Total revenue"
GUIDES = [
    said("AT133", "Q2 FY22", "6.35", 300, CHAIN, E + "$1.75 to $2.05"),
    words("AT133", 2022, "Q1 FY22 release", "FY2022", "Our outlook for 2022 and beyond is very positive as long-term secular trends drive our markets structurally higher"),
    said("AT134", "Q3 FY22", "6.25", 400, CHAIN, E + "$1.59 to $1.95"),
    said("AT136", "Q4 FY22", "6.65", 400, CHAIN, E + "$1.82 to $2.18"),
    said("AT137", "Q4 FY22", "6.4", 250, "", "Applied now expects fourth-quarter non-GAAP adjusted diluted EPS to be in the range of $1.54 to $1.78", doc="press release of October 12, 2022",
         text="Applied is revising its fourth-quarter business outlook for net sales to approximately $6.4 billion, plus or minus $250 million",
         tail="; the release puts the effect of the new export regulations on the quarter at '" + need("AT137", "approximately $400 million, plus or minus $150 million") + "'"),
    said("AT139", "Q1 FY23", "6.70", 400, ", which includes the expected impact of recently announced U.S. export regulations and ongoing supply chain challenges", E + "$1.75 to $2.11"),
    said("AT141", "Q2 FY23", "6.40", 400, ", which includes ongoing supply chain challenges and a negative estimated impact of $250 million dollars related to a cybersecurity event recently announced by one of our suppliers", E + "$1.66 to $2.02"),
    said("AT142", "Q3 FY23", "6.15", 400, "", E + "$1.56 to $1.92"),
    said("AT144", "Q4 FY23", "6.51", 400, "", E + "$1.82 to $2.18"),
    said("AT145", "Q1 FY24", "6.47", 400, "", E + "$1.72 to $2.08"),
    said("AT147", "Q2 FY24", "6.50", 400, "", E2 + "$1.79 to $2.15", "net revenue"),
    said("AT149", "Q3 FY24", "6.65", 400, "", E2 + "$1.83 to $2.19", "net revenue"),
    said("AT152", "Q4 FY24", "6.93", 400, "", E2 + "$2.00 to $2.36", "net revenue"),
    said("AT153", "Q1 FY25", "7.15", 400, "", (2.29, 0.18), "net revenue"),
    table("AT155", "Q2 FY25", N1, f"; '{need('AT155', 'including the estimated impact of recently announced U.S. export regulations')}'"),
    table("AT157", "Q3 FY25", N1),
    table("AT159", "Q4 FY25", N1),
    words("AT159", 2025, "Q3 FY25 release", "FY2025", "we are on track to deliver our sixth consecutive year of revenue growth in fiscal 2025"),
    table("AT163", "Q1 FY26", N1),
    table("AT166", "Q2 FY26", N2),
    table("AT167", "Q3 FY26", N2),
    table("AT168", "Q4 FY26", N2),
    table("AT170", "Q1 FY27", N2),
]
assert [g["source"] for g in GUIDES if g["quarter"].startswith("Q") and g["source"] != "AT137"] == [p["source"] for p in PR]      # every release has an outlook
need("AT137", "which compares to the prior outlook of $6.65 billion, plus or minus $400 million")

act = lambda s, text, topic="action": {"published": PUB[s], "source": s, "topic": topic, "text": text}
BB = lambda n, was: f"In March {n[0]}, {n[1]} Board of Directors approved a common stock repurchase program authorizing ${n[2]} billion in repurchases, which supplemented the previously existing {was}"
NOTES = [
    act("AT135", f"'{need('AT135', BB((2022, 'Applied’s', '6.0'), '$7.5 billion authorization approved in March 2021'))}' (Q2 FY22 10-Q)", "buyback"),
    act("AT137", f"on October 12, 2022 it said of the export regulations of October 7: '{need('AT137', 'The company currently expects the new regulations will impact net sales in the first quarter of fiscal 2023 by a similar amount as in the current quarter.')}'"),
    act("AT138", f"it '{need('AT138', 'recently received a subpoena from the U.S. Attorney’s Office for the District of Massachusetts requesting information relating to certain China customer shipments')}' (8-K of October 12, 2022)"),
    act("AT143", f"'{need('AT143', BB((2023, 'our', '10.0'), '$6.0 billion authorization approved in March 2022'))}' (Q2 FY23 10-Q)", "buyback"),
    act("AT148", f"more subpoenas on shipments to customers in China: '{need('AT148', 'in November 2023, we received a subpoena from the U.S. Commerce Department’s Bureau of Industry and Security; and in February 2024, we received a subpoena from the U.S. Securities and Exchange Commission')}' (Q1 FY24 10-Q)"),
    act("AT151", f"on June 11, 2024 it issued '{need('AT151', '$700 million in aggregate principal amount of 4.800% senior unsecured notes due 2029')}'"),
    act("AT156", f"on April 14, 2025 it said that it '{need('AT156', 'has purchased 9 percent of the outstanding shares of the common stock of BE Semiconductor Industries N.V. (Besi)')}'"),
    act("AT158", f"'{need('AT158', BB((2025, 'our', '10.0'), '$10.0 billion authorization from March 2023'))}' (Q2 FY25 10-Q)", "buyback"),
    act("AT160", "on September 18, 2025 it issued '" + need("AT160", "$550 million in aggregate principal amount of 4.000% senior unsecured notes due 2031") + "' and '" + need("AT160", "$450 million in aggregate principal amount of 4.600% senior unsecured notes due 2036") + "'"),
    act("AT161", "on October 2, 2025 it put the effect of a new export rule (the BIS Affiliates Rule) at '" + need("AT161", "reduce its net revenue for the fourth quarter of fiscal 2025 by approximately $110 million") + "' and '" + need("AT161", "reduce its net revenue for fiscal 2026 by approximately $600 million") + "', without a new outlook"),
    act("AT162", "on October 23, 2025 it decided on a workforce reduction: '" + need("AT162", "approximately four percent of its global workforce to be impacted under this action and the Company to incur charges of approximately $160 million to $180 million") + "'"),
    act("AT165", "on February 11, 2026 it settled with the Commerce Department's Bureau of Industry and Security: '" + need("AT165", "the Company has agreed to pay $252.5 million to BIS in a one-time payment") + "'; '" + need("AT165", "The DOJ and the SEC have informed the Company that they have closed their respective inquiries") + "'"),
    act("AT169", "on October 26, 2026 it agreed to buy more shares of BE Semiconductor Industries: '" + need("AT169", "Applied would own approximately 20% of the outstanding shares of the common stock of Besi following the purchase under the Agreement") + "'"),
]
DV = lambda y, who: f"In March {y} and December {y - 1}, {who} Board of Directors declared quarterly cash dividends"
DIV = [{"published": PUB[s], "source": s, "quarterly": q_, "note": f"${q_:.2f} a quarter: '{says(s, t_)}' ({d_})"} for s, q_, t_, d_ in (
    ("AT135", 0.26, DV(2022, "Applied’s") + ", in the amount of $0.26 and $0.24 per share, respectively", "Q2 FY22 10-Q"),
    ("AT143", 0.32, DV(2023, "our") + ", in the amount of $0.32 and $0.26 per share, respectively", "Q2 FY23 10-Q"),
    ("AT150", 0.40, DV(2024, "our") + " in the amount of $0.40 and $0.32 per share, respectively", "Q2 FY24 10-Q"),
    ("AT158", 0.46, DV(2025, "our") + " in the amount of $0.46 and $0.40 per share, respectively", "Q2 FY25 10-Q"),
    ("AT167", 0.53, "Increased the quarterly cash dividend by 15 percent, from $0.46 to $0.53 per share", "Q2 FY26 release"))]

# ── prices: the average price of each quarter's repurchases must lie inside Yahoo's range of the quarter ──
E_ = [sheet["prints"][-1]["period_end"]] + [p["period_end"] for p in PR]
for n, p in enumerate(PR):
    c = [CLOSE[d] for d in DAYS if E_[n] < d <= E_[n + 1]]
    a_ = AVG.get(p["quarter"])
    if a_:
        assert min(c) < a_ < max(c), (p["quarter"], a_, min(c), max(c))
print("price checks: average repurchase prices inside the range of the quarter's closes:", {k_: v for k_, v in AVG.items() if v})
del SRC["AT132"]

sheet["prints"] += PR
sheet["history_vintages"] += VINT
sheet["guides"] += GUIDES
sheet["notes"] += NOTES
sheet["dividends"] += DIV
for key in ("prints", "history_vintages", "guides", "notes", "dividends"):
    assert [x["published"] for x in sheet[key]] == sorted(x["published"] for x in sheet[key]), key
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {sum(map(len, CHECK.values()))} strings on the new checklist")
