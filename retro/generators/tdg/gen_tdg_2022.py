#!/usr/bin/env python3
"""
Extend retro/facts/TDG.json to 2022-2026 (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221; retro/README.md, "TDG 2022-2026").

    python3 retro/tools/edgar.py index 1260221 DIR
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2006-03-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A 424B4
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2010-01-01 --to 2026-12-22 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/tdg/gen_tdg_2022.py DIR       # -> retro/facts/TDG.json, DIR/checklist_tdg.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_tdg.json

It runs gen_tdg_2018.py (and so the three older generators) into DIR first and asserts that every fact of 2008-2021 stands unchanged in the
extended sheet; then it adds the filings of 2022-2026 with the same helpers. It asserts that a year-ago quarter equals that quarter's own
release, that the quarters add to the year, that each Q4 release agrees with its 10-K, that each guide's prior range in the release's own
comparison table is the one before it, that the margin guide a release prints agrees with its two dollar guides, the one-off test of each year
and of each guide, and that the 10-Ks name none of the themes read, with named exceptions (climate rules; from FY2024 artificial intelligence
as a risk to data protection).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "gen_tdg_2018.py")
src = open(BASE, encoding="utf-8").read()
LINE = 'OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TDG.json")\n'
assert src.count(LINE) == 1
S = {"__file__": BASE, "__name__": "gen_tdg_2018_base"}
_argv, sys.argv = sys.argv, [sys.argv[0], sys.argv[1]]
exec(compile(src.replace(LINE, 'OUT = os.path.join(DIR, "tdg_2008_2021.json")\n'), BASE, "exec"), S)     # the 2008-2021 sheet, regenerated
sys.argv = _argv
P, N, G, DIR = S["P"], S["N"], S["G"], S["DIR"]
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TDG.json")
facts = S["facts"] = N["facts"] = json.load(open(S["OUT"], encoding="utf-8"))
early = json.loads(json.dumps(facts))
need, load, published, pct, share = (G[k] for k in ("need", "load", "published", "pct", "share"))
SRC, ROWS, TXT, QUARTERS, CHECK = (G[k] for k in ("SRC", "ROWS", "TXT", "QUARTERS", "CHECK"))
row, usd, UNIT, VAL, make_print = S["row"], S["usd"], S["UNIT"], N["VAL"], S["make_print"]
R, K, Q, M = "EX-99.1__*", "10-K__*", "10-Q__*", "8-K__*"

SRC.update({
    "TD160": ("0001260221-22-000008", "eightk", R, "Q1 FY22 results (8-K)", "the Q1 FY22 print; no full FY2022 guide"),
    "TD161": ("0001260221-22-000013", "tenq", Q, "Q1 FY22 Form 10-Q", "the stock repurchase program of January 2022"),
    "TD162": ("0001260221-22-000018", "eightk", R, "DART Aerospace agreement (8-K)", "the agreed purchase of DART Aerospace"),
    "TD163": ("0001260221-22-000022", "eightk", R, "Q2 FY22 results (8-K)", "the Q2 FY22 print and the shares repurchased; no full FY2022 guide"),
    "TD164": ("0001260221-22-000036", "eightk", R, "DART Aerospace purchase completed (8-K)", "the completed purchase of DART Aerospace"),
    "TD165": ("0001260221-22-000050", "eightk", R, "Q3 FY22 results and special dividend (8-K)", "the Q3 FY22 print and the special dividend of $18.50; no full FY2022 guide"),
    "TD166": ("0001260221-22-000060", "eightk", R, "Q4 and full-year FY22 results (8-K)", "the Q4 FY22 print, the FY2022 figures and the FY2023 guide"),
    "TD167": ("0001260221-22-000065", "tenk", K, "FY2022 Form 10-K", "the FY2022 history vintage; the business and risk sentences"),
    "TD168": ("0001193125-22-304822", "eightk", M, "Term loans replaced (8-K)", "the term loans of December 2022"),
    "TD169": ("0001260221-23-000005", "eightk", R, "Q1 FY23 results (8-K)", "the Q1 FY23 print and the FY2023 guide"),
    "TD170": ("0001193125-23-049006", "eightk", M, "Term loans refinanced (8-K)", "the term loans and secured notes of February 2023"),
    "TD171": ("0001193125-23-066095", "eightk", M, "Additional secured notes (8-K)", "the additional secured notes of March 2023"),
    "TD172": ("0001260221-23-000029", "eightk", R, "Calspan agreement (8-K)", "the agreed purchase of Calspan"),
    "TD173": ("0001260221-23-000032", "eightk", R, "Calspan purchase completed (8-K)", "the completed purchase of Calspan"),
    "TD174": ("0001260221-23-000036", "eightk", R, "Q2 FY23 results (8-K)", "the Q2 FY23 print and the FY2023 guide"),
    "TD175": ("0001260221-23-000054", "eightk", R, "Q3 FY23 results (8-K)", "the Q3 FY23 print and the FY2023 guide"),
    "TD176": ("0001193125-23-215952", "eightk", M, "Secured notes (8-K)", "the secured notes of August 2023"),
    "TD177": ("0001260221-23-000075", "eightk", R, "CPI Electron Device Business agreement (8-K)", "the agreed purchase of CPI's Electron Device Business"),
    "TD178": ("0001260221-23-000077", "eightk", R, "Q4 and full-year FY23 results and special dividend (8-K)", "the Q4 FY23 print, the FY2023 figures, the FY2024 guide and the special dividend of $35.00"),
    "TD179": ("0001260221-23-000081", "tenk", K, "FY2023 Form 10-K", "the FY2023 history vintage; the business and risk sentences"),
    "TD180": ("0001193125-23-284319", "eightk", M, "Debt for the CPI purchase (8-K)", "the secured notes and term loans of November 2023"),
    "TD181": ("0001260221-24-000019", "eightk", R, "Q1 FY24 results (8-K)", "the Q1 FY24 print and the FY2024 guide"),
    "TD182": ("0001193125-24-050713", "eightk", M, "Secured notes (8-K)", "the secured notes of February 2024"),
    "TD183": ("0001260221-24-000043", "eightk", R, "Q2 FY24 results (8-K)", "the Q2 FY24 print and the FY2024 guide"),
    "TD184": ("0001260221-24-000052", "eightk", R, "SEI Industries purchase (8-K)", "the purchase of SEI Industries"),
    "TD185": ("0001260221-24-000054", "eightk", R, "Raptor Scientific agreement (8-K)", "the agreed purchase of Raptor Scientific"),
    "TD186": ("0001260221-24-000058", "eightk", R, "CPI Electron Device Business purchase completed (8-K)", "the completed purchase of CPI's Electron Device Business"),
    "TD187": ("0001260221-24-000062", "eightk", R, "Raptor Scientific purchase completed (8-K)", "the completed purchase of Raptor Scientific"),
    "TD188": ("0001260221-24-000066", "eightk", R, "Q3 FY24 results (8-K)", "the Q3 FY24 print and the FY2024 guide"),
    "TD189": ("0001260221-24-000071", "eightk", M, "Planned debt and special dividend (8-K)", "the planned special dividend of September 2024 and its debt"),
    "TD190": ("0001193125-24-222468", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $75.00 and the debt that funds it"),
    "TD191": ("0001260221-24-000082", "eightk", R, "Q4 and full-year FY24 results (8-K)", "the Q4 FY24 print, the FY2024 figures and the FY2025 guide"),
    "TD192": ("0001260221-24-000083", "tenk", K, "FY2024 Form 10-K", "the FY2024 history vintage; the business and risk sentences"),
    "TD193": ("0001260221-25-000012", "eightk", R, "Q1 FY25 results (8-K)", "the Q1 FY25 print, the FY2025 guide and the shares repurchased"),
    "TD194": ("0001260221-25-000024", "eightk", R, "Q2 FY25 results (8-K)", "the Q2 FY25 print and the FY2025 guide"),
    "TD195": ("0001193125-25-123144", "eightk", M, "Subordinated notes (8-K)", "the subordinated notes of May 2025"),
    "TD196": ("0001260221-25-000037", "eightk", R, "Simmonds agreement (8-K)", "the agreed purchase of Simmonds Precision Products"),
    "TD197": ("0001260221-25-000049", "eightk", R, "Q3 FY25 results (8-K)", "the Q3 FY25 print, the FY2025 guide and the purchase of Servotronics"),
    "TD198": ("0001260221-25-000053", "eightk", M, "Planned debt and special dividend (8-K)", "the planned special dividend of August 2025 and its debt"),
    "TD199": ("0001193125-25-183753", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $90.00 and the debt that funds it"),
    "TD200": ("0001260221-25-000065", "eightk", R, "Simmonds purchase completed (8-K)", "the completed purchase of Simmonds Precision Products"),
    "TD201": ("0001260221-25-000078", "eightk", R, "Q4 and full-year FY25 results (8-K)", "the Q4 FY25 print, the FY2025 figures and the FY2026 guide"),
    "TD202": ("0001260221-25-000081", "tenk", K, "FY2025 Form 10-K", "the FY2025 history vintage; the business and risk sentences"),
    "TD203": ("0001260221-25-000084", "eightk", R, "Stellant agreement (8-K)", "the agreed purchase of Stellant Systems"),
    "TD204": ("0001260221-26-000002", "eightk", R, "Jet Parts Engineering and Victor Sierra agreement (8-K)", "the agreed purchase of Jet Parts Engineering and Victor Sierra Aviation"),
    "TD205": ("0001260221-26-000015", "eightk", R, "Q1 FY26 results (8-K)", "the Q1 FY26 print and the FY2026 guide"),
    "TD206": ("0001193125-26-051416", "eightk", M, "Debt for the purchases (8-K)", "the subordinated notes and term loans of February 2026"),
    "TD207": ("0001260221-26-000031", "eightk", R, "Jet Parts Engineering and Victor Sierra purchase completed (8-K)", "the completed purchase of Jet Parts Engineering and Victor Sierra Aviation"),
    "TD208": ("0001260221-26-000033", "eightk", M, "Preliminary Q2 FY26 figures (8-K)", "preliminary sales and EBITDA As Defined of Q2 FY26"),
    "TD209": ("0001193125-26-161564", "eightk", M, "Additional debt (8-K)", "the additional notes and term loans of April 2026"),
    "TD210": ("0001260221-26-000039", "eightk", R, "Q2 FY26 results (8-K)", "the Q2 FY26 print and the FY2026 guide"),
    "TD211": ("0001260221-26-000044", "eightk", M, "Stellant purchase withdrawn (8-K)", "the withdrawal from the purchase of Stellant Systems"),
    "TD212": ("0001260221-26-000048", "eightk", R, "Prince & Izant agreement (8-K)", "the agreed purchase of Prince & Izant"),
    "TD213": ("0001260221-26-000052", "eightk", R, "Q3 FY26 results (8-K)", "the Q3 FY26 print, the FY2026 guide and the shares repurchased"),
    "TD214": ("0001260221-26-000062", "eightk", M, "Rotorcraft product lines agreement (8-K)", "the agreed purchase of product lines by Extant Aerospace"),
    "TD215": ("0001260221-26-000064", "eightk", R, "Prince & Izant purchase completed (8-K)", "the completed purchase of Prince & Izant"),
    "TD216": ("0001193125-26-406037", "eightk", M, "Secured notes (8-K)", "the secured notes of September 2026"),
    "TD217": ("0001260221-26-000073", "eightk", R, "Q4 and full-year FY26 results (8-K)", "the Q4 FY26 print, the FY2026 figures and the FY2027 guide"),
    "TD218": ("0001260221-26-000077", "tenk", K, "FY2026 Form 10-K", "the FY2026 history vintage; the business and risk sentences"),
})
RELEASES = ("TD160", "TD163", "TD165", "TD166", "TD169", "TD174", "TD175", "TD178", "TD181", "TD183", "TD188", "TD191", "TD193", "TD194", "TD197", "TD201", "TD205", "TD210", "TD213", "TD217")
KS = ("TD167", "TD179", "TD192", "TD202", "TD218")
S["MILL"].update(RELEASES, KS)                     # every filing of the range prints whole millions
S["NCI"].update(RELEASES, KS)
# the releases from Q1 FY24 print one EPS line, with no discontinued operations, and FY2024's name income before taxes "from operations"
CONT1 = r"Earnings (\(loss\) )?per share( from continuing operations)? ?[-—–]{1,2} ?basic and diluted( \(\d\))?"
S["CONT"] = N["CONT"] = CONT1
S["PER_SHARE"].add(CONT1)
PTI = r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES"
S["RENAMED"][PTI] = r"INCOME (FROM (CONTINUING )?OPERATIONS )?BEFORE INCOME TAXES"

ORG = "Organic sales growth as a percentage of net sales was {}%."
PRINTS = [
    ("TD160", "Q1 FY22", 2022, 1, "Organic sales growth was 8.7%.", 8.7, "The commercial aftermarket continues to lead the recovery of our commercial aerospace revenues", "Q2 FY22 print (May 2022)"),
    ("TD163", "Q2 FY22", 2022, 2, ORG.format(15.1), 15.1, "It is encouraging that the global commercial aerospace recovery continues to steadily progress forward.", "Q3 FY22 print (August 2022)"),
    ("TD165", "Q3 FY22", 2022, 3, ORG.format(16.7), 16.7, "Global air traffic continues to trend upwards with the pent-up demand for air travel.", "Q4 FY22 print (November 2022)"),
    ("TD166", "Q4 FY22", 2022, 4, ORG.format(16.4), 16.4, "the recovery of the industry made significant progress as passenger demand trended upward and OEMs began to ramp aircraft production rates", "Q1 FY23 print (February 2023)"),
    ("TD169", "Q1 FY23", 2023, 1, ORG.format(15.2), 15.2, "Total revenue ran ahead of our expectations and bookings outpaced revenues in all three of our major market channels", "Q2 FY23 print (May 2023)"),
    ("TD174", "Q2 FY23", 2023, 2, ORG.format(17.6), 17.6, "Total revenue for the quarter ran ahead of our expectations.", "Q3 FY23 print (August 2023)"),
    ("TD175", "Q3 FY23", 2023, 3, ORG.format(20.7), 20.7, "we are optimistic that the favorable trends in the commercial aerospace market will continue", "Q4 FY23 print (November 2023)"),
    ("TD178", "Q4 FY23", 2023, 4, ORG.format(18.5), 18.5, "Trends remain favorable across all three of our market channels", "Q1 FY24 print (February 2024)"),
    ("TD181", "Q1 FY24", 2024, 1, ORG.format(23.5), 23.5, "Total revenue ran ahead of our expectations and our commercial aftermarket revenues further expanded.", "Q2 FY24 print (May 2024)"),
    ("TD183", "Q2 FY24", 2024, 2, ORG.format(16.1), 16.1, "Total revenue for the quarter exceeded our expectations and we had a robust EBITDA as Defined margin.", "Q3 FY24 print (August 2024)"),
    ("TD188", "Q3 FY24", 2024, 3, ORG.format(14.6), 14.6, "revenues sequentially improved in all three of our major market channels", "Q4 FY24 print (November 2024)"),
    ("TD191", "Q4 FY24", 2024, 4, ORG.format(12.2), 12.2, "The commercial OEM guidance contains an appropriate level of risk around the expected OEM production build rates for fiscal 2025.", "Q1 FY25 print (February 2025)"),
    ("TD193", "Q1 FY25", 2025, 1, ORG.format(6.6), 6.6, "The consolidated business performed well in the first quarter with revenue growth driven by the commercial aftermarket and defense market.", "Q2 FY25 print (May 2025)"),
    ("TD194", "Q2 FY25", 2025, 2, ORG.format(6.9), 6.9, "we do not anticipate a material headwind from tariffs that we are unable to mitigate", "Q3 FY25 print (August 2025)"),
    ("TD197", "Q3 FY25", 2025, 3, ORG.format(6.3), 6.3, "sales in the commercial OEM market fell short of our expectations, primarily due to lower than anticipated OEM build rates and inventory destocking", "Q4 FY25 print (November 2025)"),
    ("TD201", "Q4 FY25", 2025, 4, ORG.format(10.8), 10.8, "our commercial aftermarket performed well and our defense market remained robust", "Q1 FY26 print (February 2026)"),
    ("TD205", "Q1 FY26", 2026, 1, ORG.format(7.4), 7.4, "This margin includes a dilutive impact from our recent acquisitions of roughly 2.0%.", "Q2 FY26 print (May 2026)"),
    ("TD210", "Q2 FY26", 2026, 2, ORG.format("11.0"), 11.0, "we recognize there is uncertainty in the broader aerospace environment which, depending on the duration, may impact our markets, specifically commercial aftermarket", "Q3 FY26 print (August 2026)"),
    ("TD213", "Q3 FY26", 2026, 3, ORG.format(13), 13, "Bookings have exceeded expectations, and we see the current momentum continuing.", "Q4 FY26 print (November 2026)"),
    ("TD217", "Q4 FY26", 2026, 4, ORG.format(14), 14, "We are well-positioned for continued growth as we head into our fiscal 2027 across all three of our primary end markets.", "Q1 FY27 print (February 2027)"),
]
DE = "$%s a share of dividend equivalents to option holders"
RF = "$%s of refinancing costs"
EQ = "Inclusion of the dividend equivalent payments | "
N["QUARTER_ITEMS"].update({
    "Q1 FY22": (DE % "0.77", "GAAP earnings per share were reduced in the first quarter of fiscal 2022 and 2021 by $0.77 per share and $1.32 per share"),
    "Q4 FY22": (DE % "0.70", "GAAP earnings per share were reduced in the quarter by $0.70 per share"),
    "Q1 FY23": (DE % "0.67" + " and " + RF % "0.05", EQ + "0.67 | 0.77", "Refinancing costs | 0.05 | —"),
    "Q2 FY23": ("$0.07 a share of refinancing costs", "Refinancing costs | 0.07 | — | 0.12 | —"),
    "Q3 FY23": ("$0.42 a share of refinancing costs", "Refinancing costs | 0.42 | — | 0.54 | —"),
    "Q4 FY23": ("$0.20 a share of refinancing costs", "Refinancing costs | 0.20 | — | 0.74 | 0.01"),
    "Q1 FY24": (DE % "1.75", EQ + "1.75 | 0.67"),
    "Q2 FY24": ("$0.37 a share of refinancing costs", "Refinancing costs | 0.37 | 0.07 | 0.37 | 0.12"),
    "Q3 FY24": ("$0.39 a share of refinancing costs", "Refinancing costs | 0.39 | 0.42 | 0.76 | 0.54"),
    "Q4 FY24": (DE % "2.27", EQ + "2.27 | — | 4.02 | 0.67"),
    "Q1 FY25": (DE % "0.83", EQ + "0.83 | 1.75"),
    "Q3 FY25": ("$0.10 a share of refinancing costs", "Refinancing costs | 0.10 | 0.39 | 0.10 | 0.76"),
    "Q4 FY25": (DE % "2.75" + " and " + RF % "0.04", EQ + "2.75 | 2.27 | 3.58 | 4.02", "Refinancing costs | 0.04 | (0.01) | 0.14 | 0.76"),
    "Q1 FY26": (DE % "1.02", EQ + "1.02 | 0.83"),
    "Q4 FY26": ("$0.36 a share of refinancing costs", "Refinancing costs | 0.36 | 0.04 | 0.37 | 0.14"),
})
# the one-off test of each year, per share, on the Q4 release's own words (the AAPL FY2002 test)
S["ONE_OFFS"].update({
    2022: ("TD166", 13.38, {"dividend equivalents": (1.47, EQ + "0.70 | — | 1.47 | 1.24"), "refinancing costs": (0.01, "Refinancing costs | — | 0.01 | 0.01 | 0.51")}),
    2023: ("TD178", 22.03, {"dividend equivalents": (0.67, EQ + "— | 0.70 | 0.67 | 1.47"), "refinancing costs": (0.74, "Refinancing costs | 0.20 | — | 0.74 | 0.01")}),
    2024: ("TD191", 25.62, {"dividend equivalents": (4.02, EQ + "2.27 | — | 4.02 | 0.67"), "refinancing costs": (0.76, "Refinancing costs | (0.01) | 0.20 | 0.76 | 0.74")}),
    2025: ("TD201", 32.08, {"dividend equivalents": (3.58, EQ + "2.75 | 2.27 | 3.58 | 4.02"), "refinancing costs": (0.14, "Refinancing costs | 0.04 | (0.01) | 0.14 | 0.76")}),
    2026: ("TD217", 35.51, {"dividend equivalents": (1.03, EQ + "— | 2.75 | 1.03 | 3.58"), "refinancing costs": (0.37, "Refinancing costs | 0.36 | 0.04 | 0.37 | 0.14")}),
})
S["DISC"][2022] = (13.40, "Earnings per share | 3.98 | 3.58 | 13.40 | 10.41")


def plain(p):
    """A release with one EPS line names no continuing operations: neither does the print's note."""
    if not re.search(r"^Earnings (\(loss\) )?per share from continuing operations", "\n".join(ROWS[p["source"]]), re.M | re.I):
        p["eps_note"] = p["eps_note"].replace(" GAAP diluted from continuing operations", " GAAP diluted")
        if "fy_actual" in p:
            a = p["fy_actual"]
            a["normalization_note"] = a["normalization_note"].replace("GAAP diluted from continuing operations", "GAAP diluted")
    return p


# ── guides: source, fiscal year, quarters booked, document, what the guide says about purchases (its own words) ──
RNG = r"in the range of \$([\d.,]+)( million)? to \$([\d.,]+)( million)?"
PATS = (("rev", r"Net sales are anticipated"), ("ni", r"Net income (from continuing operations )?is anticipated"), ("ebitda", r"EBITDA As Defined is anticipated"),
        ("eps", r"Earnings per share (from continuing operations )?is expected"), ("adj", r"Adjusted earnings per share is expected"))
TABLE = (("rev", r"Net Sales"), ("ni", r"(GAAP )?Net Income( from Continuing Operations)?"), ("ebitda", r"EBITDA As Defined"), ("eps", r"GAAP Earnings Per Share( from Continuing Operations)?"), ("adj", r"Adjusted Earnings Per Share"))
NONE = "it names no purchase still to close"
CPI_OUT = "This guidance excludes any EBITDA As Defined contribution from the pending acquisition of CPI's Electron Device Business."
GUIDES = (
    ("TD166", 2023, 0, "Q4 FY22 release", NONE, ["TransDigm is re-initiating guidance and providing expectations for the full fiscal year 2023"]),
    ("TD169", 2023, 1, "Q1 FY23 release", NONE, []),
    ("TD174", 2023, 2, "Q2 FY23 release", "it includes Calspan, bought in May 2023", ["as well as to include the acquisition of Calspan Corporation"]),
    ("TD175", 2023, 3, "Q3 FY23 release", "it includes Calspan and names no purchase still to close", []),
    ("TD178", 2024, 0, "Q4 FY23 release", "it excludes the pending purchase of CPI's Electron Device Business", ["This guidance excludes any impact from the pending acquisition of the Electron Device Business of CPI."]),
    ("TD181", 2024, 1, "Q1 FY24 release", "it excludes the EBITDA As Defined of the pending CPI purchase but holds the interest on the debt raised for it",
     [CPI_OUT, "we took on incremental debt to fund the pending acquisition of CPI's Electron Device Business"]),
    ("TD183", 2024, 2, "Q2 FY24 release", "it excludes the EBITDA As Defined of the pending CPI purchase", [CPI_OUT]),
    ("TD188", 2024, 3, "Q3 FY24 release", "it includes the purchases of SEI Industries, CPI's Electron Device Business and Raptor Scientific",
     ["as well as to include the recent acquisitions of SEI Industries, the CPI Electron Device Business and Raptor Scientific"]),
    ("TD191", 2025, 0, "Q4 FY24 release", NONE, []),
    ("TD193", 2025, 1, "Q1 FY25 release", "it keeps the sales range and raises EPS for a gain on a business sold, currency and the shares repurchased",
     ["GAAP Net income has been raised to reflect first quarter fiscal 2025 activities; primarily a gain on sale of a business and favorable foreign currency impact."]),
    ("TD194", 2025, 2, "Q2 FY25 release", "it repeats the February ranges", ["We are maintaining our previously issued fiscal 2025 financial guidance at this time."]),
    ("TD197", 2025, 3, "Q3 FY25 release", "it lowers the sales midpoint for weaker commercial OEM sales; the release does not say whether the pending Simmonds purchase is in it",
     ["we are decreasing our sales guidance primarily due to lower than expected commercial OEM sales"]),
    ("TD201", 2026, 0, "Q4 FY25 release", "it names no purchase still to close; Simmonds closed in October 2025", []),
    ("TD205", 2026, 1, "Q1 FY26 release", "it excludes the pending purchases of Stellant, Jet Parts Engineering and Victor Sierra", ["This guidance excludes any contribution from the pending acquisitions of Stellant and JPE and VSA."]),
    ("TD210", 2026, 2, "Q2 FY26 release", "it includes Jet Parts Engineering and Victor Sierra and excludes the pending Stellant purchase",
     ["incorporate the recently closed acquisition of Jet Parts Engineering and Victor Sierra", "This guidance excludes any contribution from the pending acquisition of Stellant."]),
    ("TD213", 2026, 3, "Q3 FY26 release", "it excludes the pending purchase of Prince & Izant", ["The guidance excludes any contribution from the pending acquisition of P&I."]),
    ("TD217", 2027, 0, "Q4 FY26 release", "it names no purchase still to close; Prince & Izant closed in September 2026", []),
)
TABLE_OPTIONAL = {"ni"}


def guide(sid, fy, n, doc, scope, words, prev):
    load(sid)
    out = {}
    for k, pat in PATS:
        line = next(l for l in ROWS[sid] if re.match(r"^([•–-] ?(\| )?)?" + pat, l) and "in the range of" in l)
        assert f"in fiscal {fy - 1}" in line, (sid, k, "the guide's year")
        m = re.search(RNG, line)
        out[k] = [VAL(m[1]), VAL(m[3])]
        need(sid, m[0])
        if k == "eps":
            quote = need(sid, re.search(r"Earnings per share .*?in the range of \$[\d.]+ to \$[\d.]+ per share", line)[0])
            sh = float(re.search(r"weighted average shares outstanding of ([\d.]+) million", line)[1])
            cont = "from continuing operations" in line
        if k == "ebitda":          # the margin the company itself prints beside the dollar range: method r2's guided margin, as published
            m = re.search(r"EBITDA As Defined margin guide of approximately ([\d.]+)% for fiscal (\d{4})", line)
            margin, mquote = float(m[1]), need(sid, m[0])
            assert int(m[2]) == fy
    assert abs(margin - sum(out["ebitda"]) / sum(out["rev"]) * 100) <= 0.12, (sid, margin, "against the two dollar guides")
    if prev:                       # the release's own table: its range, then the prior one
        for k, lab in TABLE:
            line = next((l for l in ROWS[sid] if re.match(lab + r" \| \$?[\d.,]+ to \$?[\d.,]+ \| \$?[\d.,]+ to", l)), None)
            if line is None:
                assert k in TABLE_OPTIONAL, (sid, k)
                continue
            got = [VAL(x) for ab in re.findall(r"\$?([\d.,]+) to \$?([\d.,]+)", line)[:2] for x in ab]
            assert got == out[k] + prev[k], (sid, k, got, out[k], prev[k])
            need(sid, line)
    for w in words:
        need(sid, w)
    eps_mid, ni_mid = sum(out["eps"]) / 2, sum(out["ni"]) / 2
    refi = P["refinancing"](sid, n)
    ratio = round(eps_mid / (ni_mid / sh + refi), 3)
    assert ratio >= 0.5, (sid, ratio)
    facts["guide_tests"].append({"fy": fy, "published": published(sid)[0], "source": sid, "eps_mid": round(eps_mid, 4), "net_income_mid_m": ni_mid, "shares_m": sh,
                                 "refinancing_a_share_to_date": refi, "eps_over_net_income_a_share": ratio, "void": False})
    f2 = lambda r: f"${r[0]:.2f}-{r[1]:.2f}"
    c = " from continuing operations" if cont else ""
    return out, {"fy": fy, "published": published(sid)[0], "source": sid, "doc": doc, "quote": quote, "eps_guide": out["eps"], "eps_guide_note": "GAAP diluted" + c,
                 "rev_guide_usd_b": [round(x / 1000, 6) for x in out["rev"]], "margin_guide": margin, "margin_quote": mquote,
                 "display": (f"for fiscal {fy} the {doc} also gives net income{c} ${out['ni'][0]:g}-{out['ni'][1]:g}M, EBITDA As Defined "
                             f"${out['ebitda'][0]:g}-{out['ebitda'][1]:g}M and the company's adjusted EPS {f2(out['adj'])} (display only); {scope}"), "adj_eps_guide": out["adj"]}


# ── history vintages ──
CYC, HOURS, LEAD2 = S["CYC"], S["HOURS"], S["LEAD2"]
LEAD3 = "is a leading global designer, producer and supplier of highly engineered aircraft components that are critical to the safe and effective operation of nearly all commercial and military aircraft worldwide."
NODIV = {"TD167": "we do not anticipate declaring regular quarterly or annual cash dividends on our common stock or any other equity security in the foreseeable future.",
         "TD179": "we do not anticipate declaring regular cash dividends, whether quarterly or annual, on our common stock or any other equity security in the foreseeable future.",
         "TD218": "We do not regularly declare and pay quarterly or annual cash dividends on our stock."}
NODIV["TD192"] = NODIV["TD202"] = NODIV["TD179"]
SH = ("aftermarket, which accounted for approximately {}% of our net sales for fiscal year {}", "which accounted for approximately {}% of our net sales for fiscal year {}",
      "which accounted for approximately {}% of our net sales for fiscal year {}", "Non-aerospace net sales comprised approximately {}% of our net sales for fiscal year {}")
FRA = ", approximately ${} million of finance lease obligation liabilities and approximately ${} million of government refundable advances, was approximately ${} billion"
VINT = {      # fiscal year; aftermarket, OEM, defense, other shares (None: the 10-K gives ranges, so its table of net sales by market); the aftermarket sentence; debt
    "TD167": (2022, (29, 21, 43, 7), 55, "excluding approximately $31 million in letters of credit outstanding, was approximately $20 billion", "123.5% of our total book capitalization"),
    "TD179": (2023, (32, 22, 39, 7), 56, "excluding approximately $51 million in letters of credit outstanding" + FRA.format(193, 21, 20), "approximately 111% of our total book capitalization"),
    "TD192": (2024, (31, 27, 40, 2), 55, "excluding approximately $67 million in letters of credit outstanding" + FRA.format(262, 17, 24), "approximately 134% of our total book capitalization"),
    "TD202": (2025, None, 55, "Total debt (1) | 30,015 | 24,880", "TD Group stockholders’ deficit | (9,686) | (6,290)"),
    "TD218": (2026, None, 55, "Total debt (1) | 34,763 | 30,015", "TD Group stockholders’ deficit | (10,000) | (9,686)"),
}
# what each 10-K itself says happened after its year-end, or was authorized: events that would otherwise leave the text with the older capital events
LATER = {2023: ["on November 9, 2023, TransDigm announced that it entered into a definitive agreement to acquire the Electron Device Business of Communications & Power Industries for approximately $1,385 million in cash.",
                "On November 9, 2023, the Company announced that TD Group's Board of Directors authorized and declared a special cash dividend of $35.00 on each outstanding share of common stock"],
         2024: ["On October 18, 2024, the Company paid the special cash dividend of $75.00 on each outstanding share of common stock"],
         2025: ["On October 6, 2025, the Company completed the acquisition of all the outstanding stock of the Simmonds Precision Products, Inc. Business",
                "In November 2025, the Board of Directors authorized an additional $5,000 million in share repurchases of common stock"],
         2026: ["Extant Aerospace, entered into a definitive agreement to acquire certain assets comprising a portfolio of commercial rotorcraft, land systems and business jet products",
                "As of September 30, 2026, $3,038 million remained available for repurchase under the existing stock repurchase program."]}
DISCONTINUED = {2017: "FY2017 {}a loss of $0.57", 2018: "FY2018 {}a loss of $0.08", 2019: "FY2019 {}income of $0.90", 2020: "FY2020 {}income of $0.82", 2022: "FY2022 {}income of $0.02"}


def vintage(sid, prev):
    fy, sharesplit, afterpct, debt, cap = VINT[sid]
    y2, doc = f"FY{fy % 100:02d}", f"the FY{fy} 10-K"
    UNIT["mill"] = True
    lead, nodiv = (LEAD2 if fy < 2024 else LEAD3), NODIV[sid]
    after = f"We estimate that approximately {afterpct}% of our net sales in fiscal year {fy} were generated from the aftermarket"
    for s in (lead, HOURS, nodiv, CYC, after):
        need(sid, s)
    if sharesplit:
        for f, x in zip(SH, sharesplit):
            need(sid, f.format(x, fy))
        am, oem, dfn, oth = sharesplit
        assert am + oem + dfn + oth == 100
        groups, basis = [["Commercial aerospace", am + oem], ["Defense aerospace", dfn], ["Other industries", oth]], f"{y2} approximate shares of net sales ({doc})"
        debt = need(sid, f"As of September 30, {fy}, our total indebtedness, {debt}")
        dt_ = f"debt high by design: '{debt}', '{need(sid, cap)}' ({doc})"
    else:
        at_ = r"^Net sales to external customers$"
        v = [row(sid, lab, 3, after=at_)[0][-1] for lab in (r"Commercial and non-aerospace OEM", r"Commercial and non-aerospace aftermarket", r"Defense")] + [row(sid, r"Non-aviation", 4, after=at_)[0][-1]]
        tot = row(sid, r"Net sales", 4, after=at_)[0][-1]
        assert sum(v) == tot
        groups = [["Commercial aerospace and non-aerospace", round((v[0] + v[1]) / tot * 100, 1)], ["Defense aerospace", round(v[2] / tot * 100, 1)], ["Non-aviation", round(v[3] / tot * 100, 1)]]
        basis = f"{y2} net sales by market, from the segment note ({doc})"
        need(sid, debt), need(sid, cap)
        dt_ = (f"debt high by design: total debt ${debt.split(' | ')[1]}M and a stockholders' deficit of ${cap.split(' | ')[1].strip('()')}M at September 30, {fy} ({doc})")
    dt_ += "".join(f"; '{need(sid, x)}'" for x in LATER.get(fy, []))
    need(sid, "ITEM 6. [RESERVED]")                 # the years of the income statement; earlier years keep the latest 10-K that reports them (the ACN FY21 rule)
    IS = r"^CONSOLIDATED STATEMENTS OF INCOME$"
    sales = row(sid, r"NET SALES", 3, after=IS)[0]
    eps = [x / 1000 for x in row(sid, r"Earnings per share", 3, after=IS)[0]] if fy >= 2025 else row(sid, CONT1, 3, after=IS)[0]
    eps = [round(x, 2) for x in eps]
    sh = row(sid, r"Total shares for basic and diluted earnings per share", 3)[0]
    ebitda = row(sid, r"EBITDA As Defined", 2, after=r"^The following table sets forth a reconciliation of (net )?income")[0]
    cfo, capex = row(sid, r"Net cash provided by operating activities", 3)[0], [-x for x in row(sid, r"Capital expenditures", 3, after=r"^OPERATING ACTIVITIES")[0]]
    pti, tax = row(sid, PTI, 3)[0], row(sid, r"INCOME TAX PROVISION", 3)[0]
    assert capex[0] > 0
    ys = [fy, fy - 1, fy - 2]
    at = lambda v, k: {str(y): k(v[fy - y]) for y in sorted(ys)}
    keep = lambda d: {y: x for y, x in d.items() if int(y) > fy - 10}
    ex = keep({"2013": S["EX13"], "2014": S["EX14"]})
    E, Sx, D = at(eps, lambda x: x), at(sales, lambda x: round(x / 1e6, 6)), at(sh, lambda x: round(x / 1000, 3))
    for key, new in (("eps_normalized", E), ("revenue_usd_b", Sx), ("diluted_shares_m", D)):
        for y in set(prev[key]) & set(new):
            assert abs(prev[key][y] - new[y]) < 1e-9, (sid, key, y, prev[key][y], new[y], "a year restated by the later 10-K")
    old = lambda key, new: keep({**{y: x for y, x in prev[key].items() if y not in new}, **new})
    e_all = old("eps_normalized", E)
    kept = [y for y in sorted(e_all) if y not in E]
    parts = [t.format("leaves out " if i == 0 else "") for i, t in enumerate(t for y, t in DISCONTINUED.items() if str(y) in e_all)]
    bits = [f"GAAP diluted EPS under the two-class method, {doc}", f"{', '.join('FY' + y[2:] for y in kept)} as the latest earlier 10-K to give each",
            "continuing operations, so " + ", ".join(parts[:-1]) + " and " + parts[-1] + " from discontinued operations",
            "FY2018 is $13.65, without the one-time tax benefit of $2.63 a share, as the company gives it in its Q4 release ($16.28 GAAP)",
            f"the ten fiscal years FY{fy - 9} to FY{fy}"]
    assert "2018" in e_all and e_all["2018"] == S["EPS18"]
    bits += [f"FY{y} is excluded: {t}" for y, t in ex.items()]
    out = {
        "fy_label": y2, "published": published(sid)[0], "filed": published(sid)[1], "sources": [sid, "TD122"], "company": "TransDigm Group Incorporated",
        "business_line": "proprietary aircraft components for commercial and military aircraft", "fiscal_year_ends": {str(y): f"{y}-09-30" for y in ys}, "pe_window_start": "2006-10-01",
        "eps_normalized": dict(sorted(e_all.items())), "eps_first_excluded": {}, "eps_excluded": ex, "revenue_usd_b": dict(sorted(old("revenue_usd_b", Sx).items())),
        "diluted_shares_m": dict(sorted(old("diluted_shares_m", D).items())), "normalization": "; ".join(bits), "shares_note": f"shares for diluted EPS under the two-class method, millions ({doc})",
        "prev_fy_op_margin": share(ebitda[0], sales[0]), "prev_fy_op_margin_note": f"{y2} EBITDA As Defined {usd(ebitda[0])} on net sales {usd(sales[0])}",
        "check_pretax_margin": share(pti[0], sales[0]), "check_pretax_note": f"{y2} income before income taxes {usd(pti[0])} on net sales",
        "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"{y2} income tax provision over income before income taxes", "prev_fy_sales_growth": pct(sales[1], sales[0]),
        "dividend_annual": 0.0, "dividend_note": f"no regular dividend: '{nodiv}' ({doc})", "fcf_m": round((cfo[0] - capex[0]) / 1000, 1), "fcf_label": y2,
        "fcf_note": "cash provided by operating activities less capital expenditures", "debt_text": dt_, "groups": groups, "groups_basis": basis,
        "margin_signal_name": "EBITDA As Defined margin", "kind": "CYCLICAL", "kind_text": "An indebted aircraft components maker",
        "why": f"{doc}: '{lead}'; '{after}'; '{CYC}'; '{HOURS}'", "aftermarket_pct": afterpct,
    }
    UNIT["mill"] = False
    return out


CAPITAL = [
    ("TD161", "a new stock repurchase program of up to $2,200 million authorized", "authorized a new stock repurchase program permitting repurchases of our outstanding shares not to exceed $2,200 million in the aggregate"),
    ("TD162", "an agreement to buy DART Aerospace (helicopter mission equipment) for about $360 million in cash", "for approximately $360 million in cash"),
    ("TD163", "$667 million of shares repurchased in the quarter", "during the quarter we returned $667 million of capital to shareholders via open market repurchases of our common stock"),
    ("TD164", "the DART Aerospace purchase completed", "it has successfully completed its acquisition of DART Aerospace"),
    ("TD165", "a special dividend of $18.50 a share declared (not a rate)", "Declares a Special Cash Dividend of $18.50 Per Share"),
    ("TD168", "$1,725 million of term loans replaced, due 2027 instead of 2024", "replaced such loans with approximately $1,725 million new tranche H term loans"),
    ("TD170", "$5,559 million of term loans due 2025 refinanced with $4,559 million of new ones and $1,000 million of secured notes", "completed the previously announced refinancing of all of the approximately $5,559 million of its existing"),
    ("TD171", "a further $1,100 million of secured notes issued to redeem the 8.00% notes", "an additional $1,100 million in aggregate principal amount of 6.75% Senior Secured Notes due 2028"),
    ("TD172", "an agreement to buy Calspan (aerospace testing) for about $725 million in cash", "it has entered into a definitive agreement to acquire Calspan Corporation"),
    ("TD173", "the Calspan purchase completed", "for approximately $725 million in cash, including certain tax benefits"),
    ("TD176", "$1,450 million of secured notes issued to replace older ones", "$1,450 million in aggregate principal amount of 6.875% Senior Secured Notes due 2030"),
    ("TD177", "an agreement to buy the Electron Device Business of Communications & Power Industries for about $1.385 billion in cash", "for approximately $1.385 billion in cash"),
    ("TD178", "a special dividend of $35.00 a share declared (not a rate)", "Declares a Special Cash Dividend of $35.00 Per Share"),
    ("TD180", "$2,000 million of secured notes and term loans issued, for the purchase of CPI's Electron Device Business among others", "completed the previously announced issuance of $2,000 million of new secured debt"),
    ("TD182", "$4,400 million of secured notes issued to replace those due 2026", "two new series of senior secured notes for a total of $4,400 million"),
    ("TD184", "SEI Industries (aerial firefighting equipment) bought for about $170 million", "it has completed the acquisition of SEI Industries LTD"),
    ("TD185", "an agreement to buy Raptor Scientific (test and measurement) for about $655 million in cash", "for approximately $655 million in cash, including certain tax benefits"),
    ("TD186", "the purchase of CPI's Electron Device Business completed", "it has successfully completed its acquisition of the Electron Device Business"),
    ("TD187", "the Raptor Scientific purchase completed", "it has successfully completed its acquisition of Raptor Labs Holdco, LLC"),
    ("TD189", "$3.0 billion of new debt planned for a special dividend of $3.5 to $4.5 billion", "to fund a special cash dividend to the holders of its common stock in the range of $3.5 billion to $4.5 billion"),
    ("TD190", "a special dividend of $75.00 a share declared (not a rate) and the $3.0 billion of debt raised", "authorized and declared a special cash dividend of $75.00 on each outstanding share of common stock"),
    ("TD193", "about $316 million of shares repurchased in the quarter", "for a total amount of approximately $316 million"),
    ("TD195", "$2,650 million of subordinated notes issued to replace those due 2027", "$2,650 million in aggregate principal amount of 6.375% Senior Subordinated Notes due 2033"),
    ("TD196", "an agreement to buy Simmonds Precision Products (fuel sensing) from RTX for about $765 million in cash", "for approximately $765 million in cash, including certain tax benefits"),
    ("TD197", "Servotronics (servo controls) bought for $47.00 a share in cash", "TransDigm completed the acquisition of Servotronics, Inc. for $47.00 per share in cash"),
    ("TD198", "$4,000 million of new debt planned for a special dividend of about $4,300 million", "to fund a special cash dividend of approximately $4,300 million to the holders of its common stock"),
    ("TD199", "a special dividend of $90.00 a share declared (not a rate) and $5,000 million of debt raised for it", "authorized and declared a special cash dividend of $90.00 on each outstanding share of common stock"),
    ("TD200", "the Simmonds purchase completed", "it has successfully completed its acquisition of the Simmonds Precision Products, Inc. Business"),
    ("TD203", "an agreement to buy Stellant Systems (high-power electronics) for about $960 million in cash", "for approximately $960 million in cash, including certain tax benefits"),
    ("TD204", "an agreement to buy Jet Parts Engineering and Victor Sierra Aviation (aftermarket parts) for about $2.2 billion in cash", "for approximately $2.2 billion in cash, including certain tax benefits"),
    ("TD206", "$2,000 million of subordinated notes and term loans issued for the purchases", "an aggregate of $2,000 million of new debt"),
    ("TD207", "the purchase of Jet Parts Engineering and Victor Sierra completed", "it has successfully completed its acquisition of Jet Parts Engineering and Victor Sierra Aviation Holdings"),
    ("TD208", "preliminary second-quarter figures ahead of an offering: net sales of $2,540 to $2,545 million and EBITDA As Defined of $1,330 to $1,335 million", "Net sales of approximately $2,540 million to $2,545 million"),
    ("TD209", "a further $1,500 million of notes and term loans issued, for the Stellant purchase and about $800 million of share repurchases", "approximately $800 million of common share repurchases completed in March 2026"),
    ("TD211", "the company withdraws from the Stellant purchase", "it has elected to withdraw from its proposed acquisition of Stellant Systems, Inc."),
    ("TD212", "an agreement to buy Prince & Izant (brazing alloys) for about $1.066 billion in cash", "for approximately $1.066 billion in cash, including certain tax benefits"),
    ("TD213", "about $1.0 billion of shares repurchased in the quarter", "we returned capital of approximately $1.0 billion to our shareholders through share repurchases"),
    ("TD214", "an agreement by its Extant Aerospace unit to buy rotorcraft, land systems and business jet product lines for about $240 million in cash", "for approximately $240 million in cash"),
    ("TD215", "the Prince & Izant purchase completed", "it has successfully completed its acquisition of Prince & Izant"),
    ("TD216", "$3,000 million of secured notes issued, to replace those due 2028 and for general purposes", "$3,000 million of new 6.75% Senior Secured Notes maturing January 2035"),
]

# ── prints, then the year-ago checks ──
new_prints = [plain(make_print(p)) for p in PRINTS]
RECAST = {}
for (fy, n), r in sorted(QUARTERS.items()):
    q = QUARTERS.get((fy + 1, n))
    if q and fy >= 2021:
        d = {k: (r[k], q[f"{k[:-2]}_prior_k"]) for k in ("sales_k", "gp_k", "int_k", "ebitda_k", "ni_k") if q[f"{k[:-2]}_prior_k"] != r[k]}
        d.update({k: (r[k], q[p]) for k, p in (("eps_q", "eps_q_prior"), ("dil_sh_k", "dil_sh_prior_k"), ("adj_eps_q", "adj_eps_q_prior")) if q[p] != r[k]})
        if d:
            RECAST[f"Q{n} FY{fy % 100:02d}"] = {k: list(v) for k, v in d.items()}
print("recast", RECAST)
RECAST_NAMED = set()
assert set(RECAST) == RECAST_NAMED, RECAST
for fy in range(2022, 2027):
    qs = sum(QUARTERS[(fy, n)]["sales_k"] for n in (1, 2, 3, 4))
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert abs(qs - a["revenue_usd_b"] * 1e6) <= 2000, (fy, qs, a["revenue_usd_b"])

# ── guides ──
for s, w in (("TD160", "the Company will not provide full fiscal year 2022 guidance at this time"), ("TD163", "the Company will not provide full fiscal year 2022 guidance at this time"),
             ("TD165", "the Company is not providing full fiscal year 2022 guidance")):
    need(s, w)
prev, last, new_guides = None, None, []
for sid, fy, n, doc, scope, words in GUIDES:
    prev, g = guide(sid, fy, n, doc, scope, words, prev if fy == last else None)
    last = fy
    new_guides.append(g)

# ── vintages ──
VOUT = [facts["history_vintages"][-1]]
for sid in VINT:
    VOUT.append(vintage(sid, VOUT[-1]))
for v in VOUT[1:]:
    fy = 2000 + int(v["fy_label"][2:])
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert (v["eps_normalized"].get(str(fy)), v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]) == (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]), fy
    assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["prev_fy_sales_growth"]) == (a["op_margin"], a["pretax_margin"], a["tax_rate"], a["sales_growth"]), fy

# ── themes: each reading on the 10-Ks' own words ──
THEMES = {k: (KS, pat, why) for k, (_, pat, why) in S["THEMES"].items()}
THEMES["GENAI"] = (KS, r"artificial intelligence|generative|\bA\.?I\.?\b|machine learning|language model|chatbot", "the 10-K names no artificial intelligence, and the company sells physical aircraft components")
THEMES["GLP1"] = (("TD167",) + KS[1:], r"GLP-?1|semaglutide|obesity|weight.loss|diabet", "the 10-K names no weight-loss or diabetes drug, and the company sells aircraft components, not food or medical devices")
AI = "The rapid evolution and increased adoption of artificial intelligence (“AI”) technologies may intensify these risks."
readings = []
for theme, (sids, pat, why) in THEMES.items():
    for sid in sids:
        load(sid)
        why_ = why
        hit = [x[0] for x in re.finditer(r".{0,60}(" + pat + r").{0,60}", TXT[sid], re.I)]
        if theme == "ENERGY_TRANSITION":
            assert hit
            need(sid, "higher fuel prices")
            why_ = (f"the 10-K names climate rules as a cost of compliance ('{need(sid, S['CLIMATE'])}'), not as a threat to demand for its products, and the company holds no oil, gas or coal")
            hit = []
        if theme == "GENAI" and sid in ("TD192", "TD202", "TD218"):
            assert 0 < len(hit) <= 5, hit
            why_ = f"the 10-K names artificial intelligence only as a risk to data protection and security ('{need(sid, AI)}'), not as a substitute for its products, which are physical aircraft components"
            hit = []
        assert not hit, (theme, sid, hit[:5])
        readings.append({"theme": theme, "published": published(sid)[0], "source": sid, "reading": "out of scope", "why": why_})
readings.sort(key=lambda r: r["published"])

facts["sources"].update({sid: {"published": published(sid)[0], "filed": published(sid)[1], "title": f"TransDigm Group Incorporated, {SRC[sid][3]}",
                               "url": f"https://www.sec.gov/Archives/edgar/data/1260221/{SRC[sid][0].replace('-', '')}/{SRC[sid][0]}.txt", "supports": SRC[sid][4]}
                         for sid in SRC if sid not in facts["sources"]})
facts["prints"] += new_prints
facts["guides"] += new_guides
facts["history_vintages"] += VOUT[1:]
facts["capital"] += [{"published": published(s)[0], "filed": published(s)[1], "source": s, "text": t, "quote": need(s, q)} for s, t, q in CAPITAL]
facts["special_dividends"] += [{"published": published(s)[0], "source": s, "amount": a, "month": m} for s, a, m in
                               (("TD165", 18.5, "August 2022"), ("TD178", 35.0, "November 2023"), ("TD190", 75.0, "October 2024"), ("TD199", 90.0, "September 2025"))]
facts["theme_readings"] += readings
facts["recast_year_ago"] += [{"quarter": q, "source": next(p["source"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "published": next(p["published"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "own_release_and_recast": d} for q, d in RECAST.items()]
for k, v in early.items():                                      # every fact of 2008-2021 stands unchanged
    if isinstance(v, list):
        assert facts[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: facts[k][s] for s in v} == v, k
    else:
        assert facts[k] == v, k
for k in ("prints", "guides", "history_vintages", "capital"):
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_tdg.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
print(f"{OUT}: {len(facts['sources'])} sources, {len(facts['prints'])} prints, {len(facts['guides'])} guides, {len(facts['history_vintages'])} vintages, {len(facts['capital'])} capital "
      f"events; {sum(map(len, CHECK.values()))} strings to check")
for t in [t for t in facts["one_off_tests"] + facts["guide_tests"] if t["published"] >= "2022-01-01"]:
    print({k: v for k, v in t.items() if k not in ("source",)})
for p in new_prints:
    print(p["quarter"], p["published"], p["sales_m"], p["sales_pct"], p["organic_pct"], p["ebitda_m"], p["ebitda_bp"], p["gm"], p["gm_bp"], p["int_share"], p["int_bp"], p["eps_q"], p["diluted_shares_m"], p["cash_note"])
