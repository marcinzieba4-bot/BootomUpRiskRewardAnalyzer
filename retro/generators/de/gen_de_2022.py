#!/usr/bin/env python3
"""
Extend retro/facts/DE.json (Deere & Company, NYSE: DE, CIK 315189) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "DE 2022-2026"). The readers are the earlier generators' own, taken from their source, and so is the loop over the releases
(gen_de_2018.py's), with the substitutions this range needs, each asserted to hit once.

    python3 retro/tools/edgar.py index 315189 DIR
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2022-01-01 --to 2026-12-23 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 315189 DIR --acc 0001558370-21-016864      # the FY2021 10-K, for its reading on GENAI
    python3 -I retro/generators/de/gen_de_2022.py DIR         # -> retro/facts/DE.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut to the facts of 2008-2021; the cut sheet must have BASE_SHA, the hash of the one gen_de_2018.py writes. One key is
added to an earlier vintage: the FY2021 10-K is in force when GENAI goes live (2022-11-30), so its reading joins that vintage's 'theme_reads' (no model
before that day quotes it). Only filings dated to 2026-12-18 are read. Asserted: the identities of the earlier generators (divisions, year-ago
quarters against their own release, quarters against the year, release against 10-K, no year restated).

EPS history: GAAP for 2022 to 2026. No release, slide or 10-K prints a full-year figure without the listed special items (searched below), and each year passes
the one-off test and its mirror. 2018 and 2019 stay the company's own figures without tax-law adjustments.

Outlooks: net income as a range or "approximately", equipment sales by division only. The Q2 FY2022 outlook includes a net gain and the FY2027 one a pension settlement
charge; neither is given without the item, so both count as published. The FY2024 10-K is the first to call sales of agricultural equipment cyclical.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_de.py"), encoding="utf-8").read()
_src10 = open(os.path.join(HERE, "gen_de_2010.py"), encoding="utf-8").read()
_src18 = open(os.path.join(HERE, "gen_de_2018.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a))]


def _sub(t, *pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (a, t.count(a))
        t = t.replace(a, b)
    return t


exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_de.py (constants)", "exec"))
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "").replace("\u200b", "")).strip()
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "295418f8b8c25cf3ddc917002288ca3f172534621ec7bad7a42071885cc595f4"
R8 = "results (8-K, Exhibit 99.1)"
T8 = "eightk"
DV = "dividend announcement (8-K, Exhibit 99.1)"
SRC = {
    "DR117": ("0001558370-22-001380", T8, f"Q1 FY2022 {R8}", "the Q1 FY2022 print and the outlook", "99.1"),
    "DR118": ("0001558370-22-001900", "tenq", "Q1 FY2022 Form 10-Q", "the purchase of a battery maker completed"),
    "DR119": ("0001558370-22-009205", T8, f"Q2 FY2022 {R8}", "the Q2 FY2022 print and the outlook", "99.1"),
    "DR120": ("0001558370-22-009334", T8, DV, "the quarterly dividend of $1.13", "99.1"),
    "DR121": ("0001558370-22-013796", T8, f"Q3 FY2022 {R8}", "the Q3 FY2022 print and the outlook", "99.1"),
    "DR122": ("0001558370-22-018162", T8, f"Q4 and full-year FY2022 {R8}", "the Q4 FY2022 print, the FY2022 figures and the FY2023 outlook", "99.1"),
    "DR123": ("0001558370-22-018439", T8, DV, "the quarterly dividend of $1.20", "99.1"),
    "DR124": ("0001558370-22-018703", "tenk", "FY2022 Form 10-K", "the FY2022 history vintage: 2013-2022; the business, demand and theme sentences; a repurchase authorization"),
    "DR125": ("0001558370-23-001480", T8, f"Q1 FY2023 {R8}", "the Q1 FY2023 print and the outlook", "99.1"),
    "DR126": ("0001558370-23-001713", T8, DV, "the quarterly dividend of $1.25", "99.1"),
    "DR127": ("0001558370-23-010220", T8, f"Q2 FY2023 {R8}", "the Q2 FY2023 print and the outlook", "99.1"),
    "DR128": ("0001558370-23-015085", T8, f"Q3 FY2023 {R8}", "the Q3 FY2023 print and the outlook", "99.1"),
    "DR129": ("0001558370-23-015338", T8, DV, "the quarterly dividend of $1.35", "99.1"),
    "DR130": ("0001558370-23-019292", T8, f"Q4 and full-year FY2023 {R8}", "the Q4 FY2023 print, the FY2023 figures and the FY2024 outlook", "99.1"),
    "DR131": ("0001558370-23-019502", T8, DV, "the quarterly dividend of $1.47", "99.1"),
    "DR132": ("0001558370-23-019812", "tenk", "FY2023 Form 10-K", "the FY2023 history vintage: 2014-2023; the business, demand and theme sentences"),
    "DR133": ("0001558370-24-001189", T8, f"Q1 FY2024 {R8}", "the Q1 FY2024 print and the outlook", "99.1"),
    "DR134": ("0001558370-24-008339", T8, f"Q2 FY2024 {R8}", "the Q2 FY2024 print and the outlook", "99.1"),
    "DR135": ("0001558370-24-008911", T8, "workforce reduction (8-K)", "a workforce reduction, with the guidance unchanged"),
    "DR136": ("0001558370-24-012287", T8, f"Q3 FY2024 {R8}", "the Q3 FY2024 print and the outlook", "99.1"),
    "DR137": ("0001558370-24-015876", T8, f"Q4 and full-year FY2024 {R8}", "the Q4 FY2024 print, the FY2024 figures and the FY2025 outlook", "99.1"),
    "DR138": ("0001558370-24-015982", T8, DV, "the quarterly dividend of $1.62", "99.1"),
    "DR139": ("0001558370-24-016169", "tenk", "FY2024 Form 10-K", "the FY2024 history vintage: 2015-2024; the business, demand and theme sentences"),
    "DR140": ("0001558370-25-000892", T8, f"Q1 FY2025 {R8}", "the Q1 FY2025 print and the outlook", "99.1"),
    "DR141": ("0001558370-25-001714", "tenq", "Q1 FY2025 Form 10-Q", "an antitrust lawsuit by a federal agency"),
    "DR142": ("0001558370-25-007795", T8, f"Q2 FY2025 {R8}", "the Q2 FY2025 print and the outlook", "99.1"),
    "DR143": ("0001558370-25-011453", T8, f"Q3 FY2025 {R8}", "the Q3 FY2025 print and the outlook", "99.1"),
    "DR144": ("0001104659-25-116130", T8, f"Q4 and full-year FY2025 {R8}", "the Q4 FY2025 print, the FY2025 figures and the FY2026 outlook", "99.1"),
    "DR145": ("0001104659-25-122321", "tenk", "FY2025 Form 10-K", "the FY2025 history vintage: 2016-2025; the business, demand and theme sentences"),
    "DR146": ("0001104659-26-017239", T8, f"Q1 FY2026 {R8}", "the Q1 FY2026 print and the outlook", "99.1"),
    "DR147": ("0001104659-26-064747", T8, f"Q2 FY2026 {R8}", "the Q2 FY2026 print and the outlook", "99.1"),
    "DR148": ("0001104659-26-098904", T8, f"Q3 FY2026 {R8}", "the Q3 FY2026 print and the outlook", "99.1"),
    "DR149": ("0001104659-26-131741", T8, f"Q4 and full-year FY2026 {R8}", "the Q4 FY2026 print, the FY2026 figures and the FY2027 outlook", "99.1"),
    "DR150": ("0001104659-26-133683", T8, DV, "the quarterly dividend of $1.70", "99.1"),
    "DR151": ("0001104659-26-138268", "tenk", "FY2026 Form 10-K", "the FY2026 history vintage: 2017-2026; the business, demand and theme sentences"),
}
RELEASES = [("Q1 FY22", "DR117"), ("Q2 FY22", "DR119"), ("Q3 FY22", "DR121"), ("Q4 FY22", "DR122"), ("Q1 FY23", "DR125"), ("Q2 FY23", "DR127"), ("Q3 FY23", "DR128"), ("Q4 FY23", "DR130"), ("Q1 FY24", "DR133"), ("Q2 FY24", "DR134"), ("Q3 FY24", "DR136"), ("Q4 FY24", "DR137"), ("Q1 FY25", "DR140"), ("Q2 FY25", "DR142"), ("Q3 FY25", "DR143"), ("Q4 FY25", "DR144"), ("Q1 FY26", "DR146"), ("Q2 FY26", "DR147"), ("Q3 FY26", "DR148"), ("Q4 FY26", "DR149")]
G = {
    "DR117": (2022, None, None, (6700, 7100), ["Net income attributable to Deere & Company for fiscal 2022 is forecast to be in a range of $6.7 billion to $7.1 billion."]),
    "DR119": (2022, None, None, (7000, 7400), ["Net income attributable to Deere & Company for fiscal 2022 is forecast to be in a range of $7.0 billion to $7.4 billion, which includes a net $220 million gain from special items in the second quarter of 2022."]),
    "DR121": (2022, None, None, (7000, 7200), ["Net income attributable to Deere & Company for fiscal 2022 is forecast to be in a range of $7.0 billion to $7.2 billion."]),
    "DR122": (2023, None, None, (8000, 8500), ["Net income attributable to Deere & Company for fiscal 2023 is forecast to be in a range of $8.0 billion to $8.5 billion."]),
    "DR125": (2023, None, None, (8750, 9250), ["Net income attributable to Deere & Company for fiscal 2023 is forecast to be in a range of $8.75 billion to $9.25 billion."]),
    "DR127": (2023, None, None, (9250, 9500), ["Net income attributable to Deere & Company for fiscal 2023 is forecast to be in a range of $9.25 billion to $9.50 billion."]),
    "DR128": (2023, None, None, (9750, 10000), ["Net income attributable to Deere & Company for fiscal 2023 is forecast to be in a range of $9.75 billion to $10.00 billion."]),
    "DR130": (2024, None, None, (7750, 8250), ["Net income attributable to Deere & Company for fiscal 2024 is forecasted to be in a range of $7.75 billion to $8.25 billion."]),
    "DR133": (2024, None, None, (7500, 7750), ["Net income attributable to Deere & Company for fiscal 2024 is forecasted to be in a range of $7.50 billion to $7.75 billion."]),
    "DR134": (2024, None, None, 7000, ["Net income attributable to Deere & Company for fiscal 2024 is forecasted to be approximately $7.0 billion."]),
    "DR136": (2024, None, None, 7000, ["Net income attributable to Deere & Company for fiscal 2024 is forecasted to be approximately $7.0 billion."]),
    "DR137": (2025, None, None, (5000, 5500), ["Net income attributable to Deere & Company for fiscal 2025 is forecasted to be in a range of $5.0 billion to $5.5 billion."]),
    "DR140": (2025, None, None, (5000, 5500), ["Net income attributable to Deere & Company for fiscal 2025 is forecasted to remain in a range of $5.0 billion to $5.5 billion."]),
    "DR142": (2025, None, None, (4750, 5500), ["Net income attributable to Deere & Company for fiscal 2025 is forecasted to be in a range of $4.75 billion to $5.50 billion.", "The Deere & Company outlook incorporates the impacts from global import tariffs that are in effect as of May 13, 2025."]),
    "DR143": (2025, None, None, (4750, 5250), ["Net income attributable to Deere & Company for fiscal 2025 is forecasted to be in a range of $4.75 billion to $5.25 billion."]),
    "DR144": (2026, None, None, (4000, 4750), ["Net income attributable to Deere & Company for fiscal 2026 is forecasted to be in a range of $4.00 billion to $4.75 billion."]),
    "DR146": (2026, None, None, (4500, 5000), ["Net income attributable to Deere & Company for fiscal 2026 is forecasted to be in a range of $4.5 billion to $5.0 billion."]),
    "DR147": (2026, None, None, (4500, 5000), ["Net income attributable to Deere & Company for fiscal 2026 is forecasted to be in a range of $4.5 billion to $5.0 billion."]),
    "DR148": (2026, None, None, (4750, 5000), ["Net income attributable to Deere & Company for fiscal 2026 is forecasted to be in a range of $4.75 billion to $5.00 billion."]),
    "DR149": (2027, None, None, (4500, 5250), ["Net income attributable to Deere & Company for fiscal 2027 is forecasted to be in a range of $4.50 to $5.25 billion.", "The forecast includes an estimated one-time, non-cash pension settlement charge of $0.25 to $0.40 billion associated with a voluntary lump-sum payment option for certain U.S. salaried retirees."])}
ADJ = {}
ITEMS = {
    "DR117": "a $90M payment for the ratified labor agreement is in the quarter; the year-ago one held impairments of $50M, offset by a tax ruling in Brazil ($58M)",
    "DR119": "a gain of $326M on the former excavator joint venture and $120M of costs from the events in Russia and Ukraine are in the quarter, $220M after tax together",
    "DR121": "$7M of costs from the events in Russia and Ukraine are in the quarter; the year-ago one held a gain of $27M on a closed factory in China",
    "DR122": "$128M of costs from the events in Russia and Ukraine are in the quarter; none in the year-ago one",
    "DR125": "none listed; the year-ago quarter held the $90M payment for the ratified labor agreement",
    "DR127": "a correction of the accounting for financing incentives costs $173M pretax ($135M after tax) in the quarter; the year-ago one held special items that added $220M after tax",
    "DR128": "a tax ruling in Brazil gives $243M in income taxes, below the pretax line, and $47M of interest income in the quarter; the year-ago one held $7M of costs from the events in Russia and Ukraine",
    "DR130": "a loss of $18M on the sale of the Russian roadbuilding business is in the quarter; the year-ago one held $128M of costs from the events in Russia and Ukraine",
    "DR133": "none listed for either quarter",
    "DR134": "none listed; the year-ago quarter held the $173M correction of the accounting for financing incentives",
    "DR136": "$124M of employee-separation costs and a $15M loss on the Brazilian bank held for sale are in the quarter; the year-ago one held a tax ruling in Brazil ($243M in income taxes and $47M of interest income)",
    "DR137": "$47M of net special costs are in the quarter: the Brazilian bank held for sale, separation costs and an impairment, less patent settlements; the year-ago one held an $18M loss on a Russian business",
    "DR140": "tax benefits of $110M and $53M, below the pretax line, and a $32M gain on the Brazilian bank held for sale are in the quarter",
    "DR142": "none listed for the quarter",
    "DR143": "an impairment of $61M pretax for overseas battery operations is in the quarter; the year-ago one held $135M of separation costs and of a loss on the Brazilian bank",
    "DR144": "$95M pretax of litigation costs are in the quarter; the year-ago one held $47M of net special costs",
    "DR146": "none for the quarter; the year-ago one held tax benefits of $110M and $53M and a $32M gain on the Brazilian bank",
    "DR147": "a recovery of $272M of import tariffs is in the quarter",
    "DR148": "tariff recoveries of $110M are in the quarter; the year-ago one held an impairment of $61M pretax for overseas battery operations",
    "DR149": "none listed for the quarter; the year-ago one held $95M pretax of litigation costs"}
exec(compile(_part("ROWS_FILE = {", "PX = prices()"), "gen_de.py (readers)", "exec"))
exec(compile(_sub(_part("def load(sid):", "# ── the 2008-2009 sheet ──", _src10), ('"eightk": "8-K__*.rows.txt"}', '"tenq": "10-Q__*.rows.txt", "eightk": "8-K__*.rows.txt"}')), "gen_de_2010.py (load)", "exec"))

# ── the 2008-2021 sheet, the sources ──
exec(compile(_sub(_part('sheet = json.load(open(OUT', "# ── the company's own per-share figures", _src10), ("<= 30}", "<= 116}"), ("a 2008-2009 fact differs from gen_de.py's sheet", "a 2008-2021 fact differs from gen_de_2018.py's sheet"),
                  ("base_text = ", 'sheet["history_vintages"][-1]["theme_reads"].pop("GENAI", None)      # this file\'s own reading, added below\nbase_text = ')),
             "gen_de_2010.py (sheet)", "exec"))
v28 = sheet["history_vintages"][-1]                 # the FY2021 vintage: the last of the sheet as it stood
CO = {y: d for y, d in v28["eps_detail"].items() if d["basis"] != "GAAP"}
assert v28["sources"][0] == "DR116" and sorted(CO) == ["2018", "2019"]
co_sources = lambda de: sorted({d["source"] for d in de.values() if d["basis"] != "GAAP"}, key=lambda s: int(s[2:]))

# the special items, as each release words them
for s, w in (("DR117", "the company had a one-time payment related to the ratification of the UAW collective bargaining agreement, totaling $90 million."),
             ("DR119", "special items increased net income for the second quarter of 2022 by $220 million."), ("DR119", "Total Russia/Ukraine events after-tax expense"),
             ("DR121", "resulting in a $27 million pretax gain."), ("DR122", "There were no special items in the fourth quarter of 2021."),
             ("DR127", "The cumulative effect of this correction, $173 million pretax ($135 million after-tax), was recorded in the second quarter of 2023."),
             ("DR128", "a favorable tax ruling in Brazil allowed the company to record a $243 million reduction in the provision for income taxes and $47 million of interest income."),
             ("DR130", "the company sold its Russian roadbuilding business, recognizing a loss of $18 million (pretax and after-tax)."),
             ("DR136", "with $124 million recorded in the third quarter of 2024."), ("DR137", "the company recognized a total of $57 million pretax gain ($45 million after-tax)"),
             ("DR140", "tax benefits of $110 million related to the realization of foreign net operating losses from the consolidation of certain subsidiaries and $53 million from an adjustment to an uncertain tax position"),
             ("DR140", "resulting in a pretax and after-tax gain (reversal of previous losses) of $32 million"), ("DR143", "$61 million pretax ($49 million after-tax), primarily related to the trade name and customer relationship assets of external overseas battery operations"),
             ("DR144", "in connection with a consolidated multidistrict class action antitrust lawsuit by $95 million pretax ($75 million after-tax)"),
             ("DR147", "The company recorded a recovery of $272 million for refund claims related to IEEPA tariffs"),
             ("DR148", "The company recorded tariff recoveries in the third quarter and first nine months of 2026 of $110 million and $382 million, respectively."),
             ("DR149", "The company recorded $383 million of tariff recoveries in 2026.")):
    need(s, w)


def total(sid, i, want):
    """The special-items table's total for the quarter: the i-th 'Total expense (benefit)' row ('Total 2024 expense', 'Total expense') of the release."""
    r_ = [l for l in ROWS[load(sid)] if re.match(r"Total (?:2024 )?expense(?: \(benefit\))?(?: \||$)", norm(l))][i]
    need(sid, r_)
    assert want in [num(norm(c)) for c in r_.split(" | ")[1:] if is_num(norm(c))], (sid, r_)


for a in (("DR119", 0, -206), ("DR121", 0, 7), ("DR122", 0, 128), ("DR130", 1, 128), ("DR136", 0, 135), ("DR137", 0, 47), ("DR143", 1, 135), ("DR144", 0, 95), ("DR144", 1, 47)):
    total(*a)
# no full-year figure without the special items: neither the Q4 releases, nor their slides, nor the 10-Ks print one
for a in ("DR122", "DR124", "DR130", "DR132", "DR137", "DR139", "DR144", "DR145", "DR149", "DR151"):
    for f in glob.glob(os.path.join(DIR, SRC[a][1], SRC[a][0], "EX-99.*.rows.txt" if SRC[a][1] == "eightk" else "10-K__*.rows.txt")):
        t = norm(open(f, encoding="utf-8", errors="replace").read())
        m_ = re.search(r"(?i)adjusted (?:net income|diluted|earnings|EPS)|(?:net income|earnings|per share) (?:attributable to Deere & Company )?(?:excluding|without)|would have been \$|non-GAAP (?:net income|earnings|EPS|diluted)", t)
        assert not m_, (a, f, m_ and t[m_.start() - 100:m_.end() + 100])

fy = None
_f18 = _part("def outlook_sentence(sid):", "    t = TXT[load(sid)].replace(", _src18)
exec(compile(_sub(_f18, ("    if fy == 2021:\n", "    if fy >= 2022:\n")), "gen_de_2018.py (outlook table)", "exec"))      # the release's table for the U.S. and Canada

QDAY = {"Q1 FY22": "January 30, 2022", "Q2 FY22": "May 1, 2022", "Q3 FY22": "July 31, 2022", "Q4 FY22": "October 30, 2022", "Q1 FY23": "January 29, 2023", "Q2 FY23": "April 30, 2023",
        "Q3 FY23": "July 30, 2023", "Q4 FY23": "October 29, 2023", "Q1 FY24": "January 28, 2024", "Q2 FY24": "April 28, 2024", "Q3 FY24": "July 28, 2024", "Q4 FY24": "October 27, 2024",
        "Q1 FY25": "January 26, 2025", "Q2 FY25": "April 27, 2025", "Q3 FY25": "July 27, 2025", "Q4 FY25": "November 2, 2025", "Q1 FY26": "February 1, 2026", "Q2 FY26": "May 3, 2026",
        "Q3 FY26": "August 2, 2026", "Q4 FY26": "November 1, 2026"}
for q_, s_ in RELEASES:
    need(s_, "quarter ended " + QDAY[q_])


def twice(sid, label, after=None):
    """A row of the statement of income for the quarter and the year to date: one table with four columns, or (May 2022) two with two."""
    n_ = len([1 for l in ROWS[load(sid)] if re.search(STM, norm(l))])
    if n_ == 1:
        return row(sec(sid, STM, 0, BAL), label, 4, after)
    return row(sec(sid, STM, 0, STM), label, 2, after) + row(sec(sid, STM, 1, BAL), label, 2, after)


blank = []
loop = _part("QN = {1:", "# ── the withdrawal of 2020-03-23", _src18)
loop = _sub(loop,
            (r'STM, BAL, CFS, SBS = r"^STATEMENT OF CONSOLIDATED INCOME$", r"^CONDENSED CONSOLIDATED BALANCE SHEET$", r"^STATEMENT OF CONSOLIDATED CASH FLOWS$", r"^CONDENSED BALANCE SHEET$"',
             r'STM, BAL, CFS, SBS = r"^STATEMENTS OF CONSOLIDATED INCOME$", r"^CONDENSED CONSOLIDATED BALANCE SHEETS$", r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$", r"^CONDENSED BALANCE SHEETS$"'),
            # no release of this range has a line for total net sales in its segment table
            ('    if split and q > 1:                            # these tables have no line for total net sales: the statements of income have it\n'
             '        ns = row(sec(sid, STM, 0), "Net sales", 2) + row(sec(sid, STM, 1), "Net sales", 2)\n', '    if split:\n        ns = row(sec(sid, STM, 0, BAL), "Net sales", 2) if q == 1 else twice(sid, "Net sales")\n'),
            # a cell left blank for the equipment operations: the finance arm's figure is then the consolidated one
            ('        assert len(v) > k_ and any(abs(v[0] + v[i] - con) < 1.1 for i in (k_, -k_, -2 * k_) if -len(v) < i < len(v)), (qn, lab, v, con)      # a blank cell leaves no column\n',
             '        if not (len(v) > k_ and any(abs(v[0] + v[i] - con) < 1.1 for i in (k_, -k_, -2 * k_) if -len(v) < i < len(v))):\n'
             '            assert lab == "Short-term securitization borrowings" and v.count(con) >= 2, (qn, lab, v, con)      # blank for the equipment operations\n'
             '            blank.append(qn)\n            return 0.0\n'),
            ("        y = sec(sid, STM, 1)\n        yt, yp, yx = row(y, \"Total\", 2), row(y, PT, 2), row(y, r\"Provision for income taxes\", 2)\n"
             "        ye, ys = row(y, \"Diluted\", 2, \"^Per Share Data\")[0], row(y, \"Diluted\", 2, r\"^Average Shares Outstanding\")\n",
             "        yt, yp, yx = twice(sid, \"Total\")[2:], twice(sid, PT)[2:], twice(sid, r\"Provision for income taxes\")[2:]\n"
             "        ye, ys = twice(sid, \"Diluted\", \"^Per Share Data\")[2], twice(sid, \"Diluted\", r\"^Average Shares Outstanding\")[2:]\n"),
            ('"EX-99.[13]__*.rows.txt"', '"EX-99.[123]__*.rows.txt"'))
exec(compile(loop, "gen_de_2018.py (the releases)", "exec"))
print("equipment operations, no securitization borrowings:", blank)
assert not restated, restated                        # every year-ago figure is that quarter's own

# ── dividends and notes shown until the next release ──
for sid, d, w in (("DR120", 1.13, "today declared a quarterly dividend of $1.13 per share"), ("DR123", 1.20, "today declared a quarterly dividend of $1.20 per share"), ("DR126", 1.25, "today declared a quarterly dividend of $1.25 per share"),
                  ("DR129", 1.35, "today declared a quarterly dividend of $1.35 per share"), ("DR131", 1.47, "today declared a quarterly dividend of $1.47 per share"), ("DR138", 1.62, "today declared a quarterly dividend of $1.62 per share"),
                  ("DR150", 1.70, "today declared a quarterly dividend of $1.70 per share")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": d, "printed": d, "divided_by": 1, "quote": need(sid, w), "note": f"${d:.2f} a quarter"})
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "quarter", "text": t, "quote": need(s, w)} for s, t, w in (
    ("DR118", "in the 10-Q, the purchase of a battery maker completed", "In February 2022, the Company acquired majority ownership in Kreisel Electric, Inc., a battery technology provider based in Austria."),
    ("DR124", "in the 10-K, more share repurchases", "In December 2022, the Board of Directors authorized the repurchase of up to $18,000 million of additional common stock."),
    ("DR135", "after the outlook, a workforce reduction, with the guidance unchanged", "The workforce reduction described in Item 8.01 hereof is not expected to impact such guidance."),
    ("DR141", "in the 10-Q, an antitrust lawsuit", "On January 15, 2025, the Federal Trade Commission (FTC), along with the Attorneys General of the States of Illinois and Minnesota filed a lawsuit against us"))]
need("DR135", "The guidance provided by Deere & Company (the “Company”) on its earnings call held on May 16, 2024 is unchanged.")

# ── vintages: each 10-K's own ten-year table ──
_f = "Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity "
FARM = {2022: _f + "prices, acreage planted, crop yields, and government policies, including global trade policies, the amount and timing of government payments, and policies related to climate change.",
        2024: _f + "prices, acreage planted, crop yields, and government policies, including global trade policies, and the amount and timing of government payments.",
        2025: _f + "and protein prices, world grain stocks, acreage available and planted, crop yields, soil conditions, farm input costs, government policies, including global trade policies, and the amount and timing of government support.",
        2026: "Sales of agricultural equipment are affected by farm income, which reflects levels of farm commodity, specialty crop, and protein prices, world grain stocks, acreage available and planted, crop yields, "
              "soil conditions, farm input costs, government policies, including global trade policies, and the amount and timing of government support."}
FARM[2023] = FARM[2022]
WORLD = {2022: "General economic conditions, interest rate levels, the availability of credit, and certain commodity prices, such as oil and gas, and those applicable to pulp, paper, and saw logs, also influence sales.",
         2023: "General economic conditions, interest rate levels, the availability of credit, and certain commodity prices, such as those applicable to oil and gas, pulp, paper, and saw logs, also influence sales."}
# from the FY2024 10-K the company calls the sales of its own equipment cyclical: the kind follows it (the CAT and MU reading)
CYC = {2024: "Sales of agricultural equipment, in turn, are also cyclical and generally reflect the economic health of the agricultural industry.",
       2025: "Historically, the agricultural industry has been cyclical and subject to a variety of economic and other factors; consequently, sales of agricultural equipment are also cyclical and generally reflect the economic health of the agricultural industry.",
       2026: "Historically, the agricultural industry has been cyclical; consequently, sales of agricultural equipment are also cyclical and generally reflect the economic health of the agricultural industry."}
DEALERS = "Through the U.S. and Canada, we market products to approximately 2,050 independent dealer locations."
SELL = {2022: "John Deere manufactures its production and precision agriculture equipment for sale primarily through independent retail dealer networks.", 2023: DEALERS, 2024: DEALERS, 2025: DEALERS, 2026: DEALERS}
CLIMATE = {2022: "Compliance with emissions regulations has added and will continue to add to the cost of John Deere’s products.", 2023: "Compliance with emissions regulations adds to the cost of our products.",
           2024: "compliance with emissions regulations adds to the cost of our products.",
           2026: "The regulation of GHG emissions from certain stationary or mobile sources or the imposition of carbon pricing mechanisms could result in additional costs to us in the form of taxes or emission allowances"}
CLIMATE[2025] = CLIMATE[2024]
PLAN = "we plan to deliver hybrid-electric and battery electric equipment solutions to help customers reduce tailpipe emissions without sacrificing power and performance."
EVQ = {2022: "Increasingly stringent engine emission regulations or bans on internal combustion engines could impact John Deere’s ability to manufacture and distribute certain engines or equipment", 2023: PLAN, 2024: PLAN, 2025: PLAN,
       2026: "We also continue to develop hybrid-electric and battery-electric equipment solutions to help customers reduce tailpipe emissions without sacrificing power or performance."}
ECOM = {2023: "aftermarket and customer solutions to keep equipment running, including machine monitoring, remote diagnostics, predictive maintenance alerts, and e-commerce solutions.",
        2025: "owner support tools sold through our e-commerce John Deere Store.", 2026: "owner support tools sold through our e-commerce platform, Shop.Deere.com."}
CLOUDQ = {2025: "Our reliance on cloud-based systems owned by third parties creates particular risks.", 2026: "Our reliance on cloud-based systems operated by third parties creates additional risks."}
AIQ = {2023: "We utilize automation and machine learning and intelligence in some of our products.",
       2024: "We utilize automation and machine learning in some of our products, including consumer-facing features, and leverage generative artificial intelligence in our business processes.",
       2025: "We utilize and intend to expand our use of automation and machine learning in many of our products, including consumer-facing features, and we leverage generative artificial intelligence in our business processes.",
       2026: "We utilize and intend to expand our use of artificial intelligence, automation, and machine learning in many of our products, including consumer-facing features, and we leverage generative artificial intelligence in our business processes."}
prev_item = {k: x for v in sheet["history_vintages"] for k, x in v.get("one_off_test", {}).items()}
ITEM = {k: (x["source"], x["item_m"], x["income_m"], x["note"]) for k, x in prev_item.items() if int(k) >= 2010}
ITEM["2022"] = ("DR124", -19, 7131, "costs from the events in Russia and Ukraine ($255M) and a labor agreement payment ($90M) less a gain on a former joint venture ($326M), before tax")
ITEM["2023"] = ("DR132", 99, 10166, "a tax ruling in Brazil ($243M in income taxes and $47M of interest income) less a correction for financing incentives ($173M) and a loss on a Russian business ($18M), before tax")
ITEM["2024"] = ("DR139", -182, 7100, "separation costs ($152M), a loss on a Brazilian bank held for sale ($59M) and an impairment ($28M) less patent settlements ($57M), before tax")
ITEM["2025"] = ("DR145", 39, 5027, "tax benefits ($163M) and a gain on the Brazilian bank ($32M) less litigation costs ($95M) and an impairment ($61M), before tax")
ITEM["2026"] = ("DR149", 383, 4860, "recoveries of import tariffs, before tax")
need("DR124", "Gain on remeasurement of equity investment – Other income"), need("DR132", "which allowed us to record a $243 reduction in the provision for income taxes and $47 of interest income")
for y, (_, c_, i_, _n) in ITEM.items():
    assert 0.5 < i_ / (i_ - c_) < 2, (y, i_ / (i_ - c_))
absent = lambda sid, *w: all(not re.search(rf"(?i)\b{x}", TXT[sid]) for x in w)
count = lambda sid, w: len(re.findall(rf"(?i)\b{w}", TXT[sid]))
NOAI = "does not apply: Deere sells tractors, combines and construction machines, none of the products in that scope; "


def genai(sid, y):
    if y <= 2022:
        assert absent(sid, "generative", "artificial intelligence", "chatbot", "large language") and count(sid, "machine learning") == (y == 2022)
        return NOAI + f"the FY{y} 10-K contains neither 'generative' nor 'artificial intelligence'"
    assert y > 2023 or absent(sid, "generative", "artificial intelligence")
    assert absent(sid, r"(?:replac|substitut)\w* [^.]{0,80}(?:our products|equipment)[^.]{0,60}artificial intelligence", "chatbot")
    return NOAI + f"the FY{y} 10-K names the technology as a tool of its own ('{need(sid, AIQ[y]).rstrip('.')}'), not as a substitute for its products"


def theme_reads(sid, y):
    """The registry's themes that go live by the end of the vintage's days, read on that 10-K's own words, on the scope as registered."""
    assert absent(sid, "electronic commerce", "streaming", "television", "fossil", "decarboni", r"coal\b", "refining", "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc")
    assert count(sid, "cloud") == (2 if y >= 2025 else 0) and count(sid, "e-commerce") == (y in ECOM) and count(sid, "online") == (y in (2022, 2024))
    if y in (2022, 2024):                            # a staff forum; the company's own farm management system
        need(sid, "online forum panel series" if y == 2022 else "(our online farm management system)")
    r = {"CLOUD": "does not apply: " + (f"the FY{y} 10-K does not contain the word 'cloud'" if y < 2025 else f"the FY{y} 10-K names the cloud as a service Deere uses ('{need(sid, CLOUDQ[y]).rstrip('.')}')") + ", and Deere sells none of the products in that scope",
         "ECOMMERCE": "does not apply: Deere is a manufacturer, not a retailer or distributor; " + (f"the FY{y} 10-K does not contain the word 'e-commerce'" if y not in ECOM else f"the FY{y} 10-K has 'e-commerce' once, for its own offer ('{need(sid, ECOM[y]).rstrip('.')}')") + f" and says '{need(sid, SELL[y]).rstrip('.')}'",
         "STREAMING": f"does not apply: the FY{y} 10-K contains neither 'streaming' nor 'television'",
         "ENERGY_TRANSITION": f"does not apply: Deere owns no oil, gas or coal reserves and no refinery; the FY{y} 10-K names emission rules as a cost ('{need(sid, CLIMATE[y]).rstrip('.')}'), not as stranded assets",
         "EV": f"does not apply: Deere sells tractors and construction machines, not cars, car parts or fuel; the FY{y} 10-K does not contain the words 'electric vehicle' and " +
               (f"names bans on engines as a rule-making risk ('{need(sid, EVQ[y])}'), not as sales lost to battery machines" if y == 2022 else f"names battery machines as its own products to come ('{need(sid, EVQ[y]).rstrip('.')}')"),
         "CRYPTO": f"does not apply: Deere's finance arm lends against equipment; the FY{y} 10-K does not contain the words 'crypto', 'bitcoin' or 'blockchain'",
         "GENAI": genai(sid, y)}
    assert absent(sid, "obesity", "weight[- ]loss", "semaglutide", "GLP") and absent(sid, "Ozempic", "appetite")
    r["GLP1"] = f"does not apply: Deere sells no food, beverage or medical device; the FY{y} 10-K does not contain the words 'obesity' or 'weight-loss'"
    return r


# the FY2021 10-K is still in force when GENAI goes live
SRC["DR116"] = ("0001558370-21-016864", "tenk", "", "")
v28["theme_reads"]["GENAI"] = genai(load("DR116"), 2021)

NETB = r"^Net income per share [–—-] basic"
for sid, y in (("DR124", 2022), ("DR132", 2023), ("DR139", 2024), ("DR145", 2025), ("DR151", 2026)):
    s = sec(sid, r"SELECTED FINANCIAL DATA(?: \(Dollars.*)?$", -1)
    h_ = next(l for l in ROWS[sid][s[1]:s[1] + 8] if norm(l).lstrip("| ").startswith(str(y)))
    assert [int(num(norm(c_))) for c_ in h_.split(" | ") if is_num(norm(c_))] == list(range(y, y - 10, -1)), (sid, h_)
    DIL = r"[–—-] ?diluted\*?"
    rev, nsa = row(s, "Net sales and revenues", 10), row(s, "Net sales", 10)
    eps, net = row(s, DIL, 10, NETB), row(s, DIL, 10, NETB)
    sh, inc = row(s, DIL, 10, r"^Average number of common shares outstanding"), row(s, r"Net income\*", 10)
    v0 = sheet["history_vintages"][-1]
    H = {"eps_normalized": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "eps_detail": {}, "shares_detail": {}}
    for i in range(9, -1, -1):
        k = str(y - i)
        co = CO.get(k)
        d = {**co, "gaap": eps[i], "gaap_net": net[i], "gaap_source": sid} if co else {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "gaap_net": net[i], "gaap_source": sid, "basis": "GAAP"}
        assert not co or eps[i] == co["gaap"], (sid, k, eps[i])
        H["eps_detail"][k], H["eps_normalized"][k] = d, r4(d["printed"] / d["divided_by"])
        H["revenue_usd_b"][k], H["diluted_shares_m"][k] = r4(rev[i] / 1000), sh[i]
        H["shares_detail"][k] = {"printed_m": sh[i], "source": sid, "times": 1}
        if k in v0["eps_detail"]:                    # no year already in the sheet is restated
            assert v0["revenue_usd_b"][k] == H["revenue_usd_b"][k] and v0["eps_detail"][k]["gaap"] == eps[i] and v0["diluted_shares_m"][k] == sh[i], (sid, k, "restated")
    assert sh[0] > 0 and min(H["eps_normalized"].values()) > 0 and {"2018", "2019"} <= set(H["eps_normalized"])
    i_ = sec(sid, r"^STATEMENTS OF CONSOLIDATED INCOME$", 0)
    pt, tx, rvv = row(i_, PT, 3), row(i_, "Provision for income taxes", 3), row(i_, "Total", 3)
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    names = ["Production and precision ag", "Small ag and turf", "Construction and forestry", "Financial services", "Other"]
    if y <= 2024:
        u = sec(sid, r"^Unaffiliated customers:", 0)
        gr = [row(u, lab, 3) for lab in (r"Production & precision ag net sales", r"Small ag & turf net sales", "Construction (?:and|&) forestry net sales", r"Financial services revenues", r"Other revenues\*?")]
    else:                                            # the segment note's new layout: a block a year, segments in columns; the rest of the revenue is 'other'
        gr = [[], [], [], [], []]
        for yy, tot_ in ((y, rev[0]), (y - 1, rev[1])):
            u = sec(sid, rf"^\|? ?{yy}\b[ |]*$", next(n_ for n_ in range(99) if ROWS[sid][sec(sid, rf"^\|? ?{yy}\b[ |]*$", n_)[1] + 1].startswith("External net sales")))
            x, f1, f2 = row(u, "External net sales", 4), row(u, "External finance and interest income", 5), row(u, "External other income", 5)
            for g_, v_ in zip(gr, x[:3] + [f1[3] + f2[3]]):
                g_.append(v_)
            gr[4].append(tot_ - sum(x[:3]) - f1[3] - f2[3])
    assert abs(sum(v[0] for v in gr) - rev[0]) <= 1 and abs(sum(v[0] for v in gr[:3]) - nsa[0]) <= 1, (sid, gr)
    groups = [[n, v[0], pct(v[1], v[0])] for n, v in zip(names, gr)]
    # the full year of a Q4 release is the 10-K's that follows
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and H["eps_normalized"][str(y)] == a["eps_normalized"] and sh[0] == a["diluted_shares_m"] and r4(nsa[0] / 1000) == a["equipment_sales_b"] and groups == a["groups"], (sid, a, groups)
    assert round(pt[0] / rvv[0] * 100, 2) == a["pretax_margin"] and r4(tx[0] / pt[0]) == a["tax_rate"], sid
    for k, x in ITEM.items():
        if y - 10 < int(k) <= y:
            assert inc[y - int(k)] == x[2], (sid, k, inc)
    assert (count(sid, "cyclical") > 0) == (y in CYC), (sid, "cyclical")
    farm = need(sid, FARM[y]).rstrip(".")
    if y in CYC:
        why = f"CYCLICAL: the FY{y} Form 10-K calls sales of the company's own equipment cyclical ('{need(sid, CYC[y]).rstrip('.')}') and says '{farm}'"
    else:
        why = f"DURABLE: no 10-K read to date calls the business cyclical; the FY{y} Form 10-K says '{farm}' and '{need(sid, WORLD[y]).rstrip('.')}'"
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + co_sources(H["eps_detail"]), "fy_label": f"FY{y % 100:02d}", "company": "Deere & Company", "exchange": "NYSE", "symbol": "DE",
           "business_line": "agricultural, turf and construction equipment, with a finance arm", **H, "equipment_sales_b": a["equipment_sales_b"], "normalization": v28["normalization"],
           "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ITEM.items() if y - 10 < int(k) <= y},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"${tx[0]:,.0f}M on the same income ({sid})", "why": why,
           "groups": groups, "groups_basis": f"FY{y % 100:02d} net sales and revenues by line, $M ({sid})", "theme_reads": theme_reads(sid, y)}
    if y in CYC:
        vin["kind"] = "CYCLICAL"
    if y == 2026:                                    # this 10-K no longer says 'total farm cash receipts'
        vin["farm_words"] = need(sid, "affected by farm income")
    else:
        need(sid, "affected by total farm cash receipts")
    sheet["history_vintages"].append(vin)
for k in ("history_vintages", "prints", "guides", "dividends", "notes"):
    assert [x["published"] for x in sheet[k]] == sorted(x["published"] for x in sheet[k]), k

# ── prices: the closes at the fiscal year's last trading day the 10-Ks print, against Yahoo's; the 53-week year ──
for sid, d, v in (("DR124", "2022-10-28", "396.85"), ("DR132", "2023-10-27", "361.15"), ("DR139", "2024-10-25", "407.93"), ("DR145", "2025-10-31", "461.63"), ("DR151", "2026-10-30", "675.48")):
    need(sid, f"${v} per share")
    assert f"{PX[d][2]:.2f}" == v, (d, PX[d])
need("DR145", "Fiscal year 2025 contained 53 weeks compared to 52 weeks in fiscal years 2024 and 2023.")

exec(compile(_sub(_src10[_src10.index('if "--check" in sys.argv:'):], ("checklist_2010.json", "checklist_2022.json")), "gen_de_2010.py (write)", "exec"))
