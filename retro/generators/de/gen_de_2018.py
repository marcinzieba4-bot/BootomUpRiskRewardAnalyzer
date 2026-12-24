#!/usr/bin/env python3
"""
Extend retro/facts/DE.json (Deere & Company, NYSE: DE, CIK 315189) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "DE 2018-2021"). The readers are the earlier generators' own, taken from their source; the loop over the releases is written
here, because the tables, the segments and the outlook change in this range.

    python3 retro/tools/edgar.py index 315189 DIR             # and the downloads of the earlier generators, if their sheets are to be rebuilt too
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2017-11-01 --to 2022-01-05 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/de/gen_de_2018.py DIR         # -> retro/facts/DE.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut to the facts of 2008-2017; the cut sheet must have BASE_SHA, the hash of the one gen_de_2014.py writes. To
rebuild from nothing, run gen_de.py, gen_de_2010.py, gen_de_2014.py, then this file. Asserted: the identities of the earlier generators (divisions,
year-ago quarters against their own release, quarters against the year, release against 10-K, no year restated). Only filings dated to 2021-12-31 are read.

EPS history: GAAP, but 2009, 2018 and 2019 at the company's own figures without one-offs (2018 and 2019 without the tax-law adjustments, printed in the Q4
releases). The 2018 outlooks are given with and without the tax-law charges; the figure without them is used (the ACN rule).

Outlooks: the next quarter's equipment sales to the Q3 FY2018 release; the year's only from the Q4 FY2018 one; from the Q4 FY2019 release the divisions'
only, which are not added up. An 8-K of 2020-03-23 withdraws the FY2020 outlook. From fiscal 2021 two segments replace agriculture and turf.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_de.py"), encoding="utf-8").read()
_src10 = open(os.path.join(HERE, "gen_de_2010.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a))]


def _sub(t, *pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (a, t.count(a))
        t = t.replace(a, b)
    return t


exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_de.py (constants)", "exec"))
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "").replace("\u200b", "")).strip()      # the filings from late 2018 on hold empty cells of zero-width spaces
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "1050e0a9ef22575319e4ef69bd8faba46467ec00a6e02978b656b385ccb83f24"
R8 = "results (8-K, Exhibit 99.1)"
T8 = "eightk"
SRC = {
    "DR88": ("0001104659-18-010168", T8, f"Q1 FY2018 {R8}", "the Q1 FY2018 print and the outlook", "99.1"),
    "DR89": ("0001104659-18-034240", T8, f"Q2 FY2018 {R8}", "the Q2 FY2018 print and the outlook", "99.1"),
    "DR90": ("0001558370-18-005045", "tenq", "Q2 FY2018 Form 10-Q", "the quarterly dividend of 69 cents"),
    "DR91": ("0001104659-18-052534", T8, f"Q3 FY2018 {R8}", "the Q3 FY2018 print and the outlook", "99.1"),
    "DR92": ("0001104659-18-069483", T8, f"Q4 and full-year FY2018 {R8}", "the Q4 FY2018 print, the FY2018 figures and the FY2019 outlook", "99.1"),
    "DR93": ("0001104659-18-071484", T8, "dividend announcement (8-K)", "the quarterly dividend of 76 cents"),
    "DR94": ("0001047469-18-007694", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage: 2009-2018; the business, demand and theme sentences"),
    "DR95": ("0001104659-19-008904", T8, f"Q1 FY2019 {R8}", "the Q1 FY2019 print and the outlook", "99.1"),
    "DR96": ("0001558370-19-005158", T8, f"Q2 FY2019 {R8}", "the Q2 FY2019 print and the outlook", "99.1"),
    "DR97": ("0001558370-19-008226", T8, f"Q3 FY2019 {R8}", "the Q3 FY2019 print and the outlook", "99.1"),
    "DR98": ("0001558370-19-011223", T8, f"Q4 and full-year FY2019 {R8}", "the Q4 FY2019 print, the FY2019 figures and the FY2020 outlook", "99.1"),
    "DR99": ("0001558370-19-011614", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage: 2010-2019; the business, demand and theme sentences; a repurchase authorization"),
    "DR100": ("0001558370-20-001119", T8, f"Q1 FY2020 {R8}", "the Q1 FY2020 print and the outlook", "99.1"),
    "DR101": ("0001104659-20-037036", T8, "update on the pandemic (8-K)", "the withdrawal of the FY2020 outlook"),
    "DR102": ("0001558370-20-006900", T8, f"Q2 FY2020 {R8}", "the Q2 FY2020 print and the outlook", "99.1"),
    "DR103": ("0001558370-20-010785", T8, f"Q3 FY2020 {R8}", "the Q3 FY2020 print and the outlook", "99.1"),
    "DR104": ("0001558370-20-014042", T8, f"Q4 and full-year FY2020 {R8}", "the Q4 FY2020 print, the FY2020 figures and the FY2021 outlook", "99.1"),
    "DR105": ("0001558370-20-014436", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage: 2011-2020; the business, demand and theme sentences"),
    "DR106": ("0001558370-21-001244", T8, f"Q1 FY2021 {R8}", "the Q1 FY2021 print and the outlook", "99.1"),
    "DR107": ("0001558370-21-001608", T8, "dividend announcement (8-K, Exhibit 99.1)", "the quarterly dividend of 90 cents", "99.1"),
    "DR108": ("0001558370-21-003415", T8, "recast segment data (8-K, Exhibit 99.1)", "FY2020 and FY2019 net sales of the two segments that replace agriculture and turf", "99.1"),
    "DR109": ("0001558370-21-007596", T8, f"Q2 FY2021 {R8}", "the Q2 FY2021 print and the outlook", "99.1"),
    "DR110": ("0001558370-21-011969", T8, f"Q3 FY2021 {R8}", "the Q3 FY2021 print and the outlook", "99.1"),
    "DR111": ("0001558370-21-012058", T8, "dividend announcement (8-K, Exhibit 99.1)", "the quarterly dividend of $1.05", "99.1"),
    "DR112": ("0001558370-21-012088", "tenq", "Q3 FY2021 Form 10-Q", "the end of a joint venture"),
    "DR113": ("0001558370-21-013151", T8, "labor strike (8-K, Exhibit 99.1)", "a strike that began after the outlook", "99.1"),
    "DR114": ("0001558370-21-016197", T8, "labor agreements ratified (8-K, Exhibit 99.1)", "the end of the strike", "99.1"),
    "DR115": ("0001558370-21-016306", T8, f"Q4 and full-year FY2021 {R8}", "the Q4 FY2021 print, the FY2021 figures and the FY2022 outlook", "99.1"),
    "DR116": ("0001558370-21-016864", "tenk", "FY2021 Form 10-K", "the FY2021 history vintage: 2012-2021; the business, demand and theme sentences; an acquisition agreed"),
}
exec(compile(_part("ROWS_FILE = {", "PX = prices()"), "gen_de.py (readers)", "exec"))
exec(compile(_sub(_part("def load(sid):", "# ── the 2008-2009 sheet ──", _src10), ('"eightk": "8-K__*.rows.txt"}', '"tenq": "10-Q__*.rows.txt", "eightk": "8-K__*.rows.txt"}')), "gen_de_2010.py (load)", "exec"))

# ── the 2008-2017 sheet, the sources ──
exec(compile(_sub(_part('sheet = json.load(open(OUT', "# ── the company's own per-share figures", _src10), ("<= 30}", "<= 87}"), ("a 2008-2009 fact differs from gen_de.py's sheet", "a 2008-2017 fact differs from gen_de_2014.py's sheet")),
             "gen_de_2010.py (sheet)", "exec"))
v28 = sheet["history_vintages"][-1]                 # the FY2017 vintage: the last of the sheet as it stood
CO = {y: d for y, d in v28["eps_detail"].items() if d["basis"] != "GAAP"}
assert v28["sources"][0] == "DR87" and sorted(CO) == ["2009"]

# ── the company's own figures of 2018 and 2019, net income without the tax-law adjustments: printed in the Q4 releases ──
NOTAX = "net income without the adjustments for the U.S. tax law of December 2017, as the company published it"
for y, sid, v, g, w in (("2018", "DR92", 9.39, 7.24, "Non-GAAP measure | 747.7 | 2.30 | 3,072.5 | 9.39"), ("2019", "DR98", 9.94, 10.15, "3,185 | ​ | ​ | 9.94")):
    r_ = next(l for l in ROWS[load(sid)] if [norm(c) for c in l.split(" | ") if norm(c)][:1] == ["Non-GAAP measure"])
    assert [num(norm(c)) for c in r_.split(" | ")[1:] if is_num(norm(c))][3] == v, (sid, r_)
    need(sid, r_)
    CO[y] = {"printed": v, "source": sid, "divided_by": 1, "gaap": g, "basis": NOTAX}
CO_TXT = {"2009": "2009 ($2.84; $2.06)", "2018": "2018 ($9.39; $7.24)", "2019": "2019 ($9.94; $10.15)"}
CO_WHAT = {"2009": "special items", "2018": "tax-law adjustments", "2019": "tax-law adjustments"}
co_sources = lambda de: sorted({de[y]["source"] for y in CO_TXT if y in de and de[y]["basis"] != "GAAP"}, key=lambda s: int(s[2:]))


def normalization(years):
    c = [y for y in CO_TXT if y in years]
    if c == ["2009", "2018"]:
        return f"GAAP diluted EPS, but {CO_TXT['2009']} and {CO_TXT['2018']} are the company's own figures, without special items and without tax-law adjustments"
    assert c == ["2018", "2019"], c
    return f"GAAP diluted EPS, but {CO_TXT['2018']} and {CO_TXT['2019']} are the company's own figures without tax-law adjustments"


# ── outlooks: (next quarter, growth or (low, high), currency points or None) or None, (year's growth, currency) or None, the year's net income in $M ──
RELEASES = [("Q1 FY18", "DR88"), ("Q2 FY18", "DR89"), ("Q3 FY18", "DR91"), ("Q4 FY18", "DR92"), ("Q1 FY19", "DR95"), ("Q2 FY19", "DR96"), ("Q3 FY19", "DR97"), ("Q4 FY19", "DR98"),
            ("Q1 FY20", "DR100"), ("Q2 FY20", "DR102"), ("Q3 FY20", "DR103"), ("Q4 FY20", "DR104"), ("Q1 FY21", "DR106"), ("Q2 FY21", "DR109"), ("Q3 FY21", "DR110"), ("Q4 FY21", "DR115")]
EQ, NIA = "Company equipment sales are projected to", "Net income attributable to Deere & Company"
WG = "Included in the forecast are Wirtgen results for the full fiscal year of 2019 compared with 10 months"
G = {
    "DR88": (2018, ((30, 40), 4), (29, 3), 2850, [f"{EQ} increase by about 29 percent for fiscal 2018 and by 30 to 40 percent for the second quarter compared with the same periods of 2017.",
             "Of these amounts, Wirtgen is expected to add about 12 percent to Deere’s net sales for the full year and about 16 percent for the second quarter.",
             "Also included in the forecast is a positive foreign-currency translation effect of about 3 percent for the year and about 4 percent for the second quarter.",
             f"{NIA} is forecast to be about $2.1 billion.", "The net income outlook includes an unfavorable impact of tax reform estimated at $750 million",
             "As a result, adjusted net income without the impact of the tax-reform adjustments is expected to be about $2.85 billion for the year."]),
    "DR89": (2018, (35, 1), (30, 1), 3100, [f"{EQ} increase by about 30 percent for fiscal 2018 and by about 35 percent for the third quarter compared with the same periods of 2017.",
             "Of these amounts, Wirtgen is expected to add about 12 percent to Deere sales for the full year and about 18 percent for the third quarter.",
             "Also included in the forecast is a positive foreign-currency translation effect of about 1 percent for the year and third quarter.",
             "The company’s net income forecast includes $803 million of provisional income tax expense associated with tax reform",
             "Adjusted net income attributable to Deere & Company excluding the provisional income tax adjustments associated with tax reform is forecast to be about $3.1 billion."]),
    "DR91": (2018, (21, -3), (30, 0), 3100, [f"{EQ} increase by about 30 percent for fiscal 2018 and by about 21 percent for the fourth quarter compared with the same periods of 2017.",
             "expected to add about 12 percent to Deere sales for both the full year and fourth quarter.",
             "Foreign-currency rates are not expected to have a material translation effect on equipment sales for the year but are anticipated to have an unfavorable effect of about 3 percent for the fourth quarter.",
             "The company’s net income forecast includes $741 million of provisional income tax expense associated with tax reform",
             "Adjusted net income attributable to Deere & Company, which excludes the provisional income-tax adjustments associated with tax reform, is forecast to be about $3.1 billion."]),
    "DR92": (2019, None, (7, -2), 3600, [f"{EQ} increase by about 7 percent for fiscal 2019 compared with 2018.",
             "Included will be a full year of Wirtgen sales in 2019 versus 10 months in 2018, adding about 2 percent to the company’s sales in the year ahead.",
             "Foreign-currency rates are expected to have an unfavorable translation effect on equipment sales of about 2 percent for the year.",
             "Net sales and revenues are expected to increase by about 7 percent for fiscal 2019 with net income attributable to Deere & Company forecast to be about $3.6 billion."]),
    "DR95": (2019, None, (7, -2), 3600, [f"{EQ} increase by about 7 percent for fiscal 2019 compared with 2018.", f"{WG} of the prior year.",
             "Also included in the forecast is a negative foreign-currency translation effect of about 2 percent for the year.", f"{NIA} is forecast to be about $3.6 billion."]),
    "DR96": (2019, None, (5, -3), 3300, [f"{EQ} increase by about 5 percent for fiscal 2019 compared with 2018.", f"{WG} of the prior year.",
             "Also included in the forecast is a negative foreign-currency translation effect of about 3 percent for the year.", f"{NIA} is forecast to be about $3.3 billion."]),
    "DR97": (2019, None, (4, -2), 3200, [f"{EQ} increase by about 4 percent for fiscal 2019 compared with 2018.",
             "Also included is a negative foreign-currency translation effect of about 2 percent for the year.", f"{NIA} is forecast to be about $3.2 billion."]),
    "DR98": (2020, None, None, (2700, 3100), [f"{NIA} for fiscal 2020 is forecast to be in a range of $2.7 billion to $3.1 billion.",
             "Deere’s worldwide sales of agriculture and turf equipment are forecast to decline 5 to 10 percent for fiscal-year 2020, including a negative currency-translation effect of 1 percent."]),
    "DR100": (2020, None, None, (2700, 3100), [f"{NIA} for fiscal 2020 is forecast to be in a range of $2.7 billion to $3.1 billion.",
              "Deere’s worldwide sales of agriculture and turf equipment are forecast to decline 5 to 10 percent for fiscal-year 2020, including a negative currency-translation effect of about 1 percent."]),
    "DR102": (2020, None, None, (1600, 2000), [f"{NIA} is forecast to be in a range of $1.6 billion to $2 billion for the full year.",
              "However, many uncertainties remain regarding the effects of the COVID-19 global pandemic that could negatively affect the company's results and financial position in the future.",
              "Deere worldwide sales of agriculture and turf equipment are forecast to decline 10 to 15 percent for fiscal year 2020, including a negative currency-translation effect of about 2 percent."]),
    "DR103": (2020, None, None, 2250, [f"{NIA} is forecast to be about $2.25 billion for the full year.",
              "The programs’ total pretax expense included in the forecast is about $175 million with estimated annual savings of $175 million.",
              "Deere’s worldwide sales of agriculture and turf equipment are forecast to decline about 10 percent for fiscal year 2020, including a negative currency-translation effect of about 2 percent."]),
    "DR104": (2021, None, None, (3600, 4000), [f"{NIA} for fiscal 2021 is forecast to be in a range of $3.6 billion to $4.0 billion.",
              "Deere’s worldwide sales of agriculture and turf equipment are forecast to increase by 10 to 15 percent for fiscal-year 2021, including a positive currency-translation effect of 1 percent."]),
    "DR106": (2021, None, None, (4600, 5000), [f"{NIA} for fiscal 2021 is forecast to be in a range of $4.6 billion to $5.0 billion."]),
    "DR109": (2021, None, None, (5300, 5700), [f"{NIA} for fiscal 2021 is forecast to be in a range of $5.3 billion to $5.7 billion."]),
    "DR110": (2021, None, None, (5700, 5900), [f"{NIA} for fiscal 2021 is forecasted to be in a range of $5.7 billion to $5.9 billion."]),
    "DR115": (2022, None, None, (6500, 7000), [f"{NIA} for fiscal 2022 is forecasted to be in a range of $6.5 billion to $7.0 billion."])}
ADJ = {"DR88": 2100, "DR89": 2300, "DR91": 2360}      # the same outlooks with the tax-law charges in, $M

# ── prints ──
ITEMS = {
    "DR88": "charges of $965M for the U.S. tax law of December 2017 are in the quarter, below the pretax line; Wirtgen is in from December 2017",
    "DR89": "a benefit of $174M from the tax law is in the quarter, below the pretax line; the year-ago one held a gain on SiteOne ($176M pretax)",
    "DR91": "a benefit of $62M from the tax law is in the quarter, below the pretax line; the year-ago one held a gain on SiteOne ($94M pretax)",
    "DR92": "a benefit of $37M from the tax law is in the quarter, below the pretax line; the year-ago one held an impairment for international construction and forestry operations",
    "DR95": "none listed; the year-ago quarter held the tax-law charges, below the pretax line",
    "DR96": "none listed; the year-ago quarter held a tax-law benefit, below the pretax line",
    "DR97": "a benefit of $32M from the tax law is in the quarter, below the pretax line",
    "DR98": "a benefit of $41M from the tax law is in the quarter, below the pretax line",
    "DR100": "$127M pretax of voluntary separation costs are in the quarter",
    "DR102": "impairments of $114M pretax ($105M after tax) are in the quarter",
    "DR103": "impairments and closure costs of $37M are in the quarter",
    "DR104": "impairments and separation costs of $211M after tax are in the quarter, against $74M in the year-ago one",
    "DR106": "impairments of $50M pretax are in the quarter, offset by a tax ruling in Brazil ($58M pretax); the year-ago one held $127M of separation costs",
    "DR109": "none listed for the quarter; the year-ago one held impairments of $114M pretax",
    "DR110": "a gain of $27M pretax on the sale of a closed factory in China is in the quarter",
    "DR115": "none listed in the text for the quarter; the year-ago one held impairments and separation costs of $211M after tax"}
for s, w in (("DR88", "U.S. tax reform legislation | 965.1 | 2.97"), ("DR89", "Second-quarter results included a favorable net adjustment to provisional income taxes of $174 million"),
             ("DR91", "Third-quarter results included a favorable net adjustment to provisional income taxes of $62 million"), ("DR92", "Fourth-quarter results included a favorable net adjustment to income taxes of $37 million"),
             ("DR98", "The adjustments related to tax reform were $41 million and $68 million for the respective periods."),
             ("DR100", "The voluntary employee-separation program’s total pretax expense recognized in the first quarter of 2020 was $127 million"),
             ("DR102", "the company recorded impairments totaling $114 million pretax and approximately $105 million after-tax"), ("DR103", "the company recorded impairments and closure costs totaling $37 million pretax and after-tax."),
             ("DR104", "negatively affected by impairment charges and employee-separation costs of $211 million and $458 million after-tax, respectively."), ("DR104", "For the same periods in 2019, the similar charges were $74 million and $82 million."),
             ("DR106", "the company recorded impairments totaling $50 million pretax to certain long-lived assets."), ("DR106", "a favorable indirect tax ruling in Brazil of $58 million pretax."),
             ("DR109", "In last year’s second quarter, Deere recorded impairments totaling $114 million pretax."), ("DR110", "resulting in a $27 million pretax gain."),
             ("DR115", "negatively affected by impairment charges and employee-separation costs of $211 million and $458 million after-tax, respectively.")):
    need(s, w)
# a full-year figure without one-offs is printed for 2018 and 2019 only: neither the releases nor the slides give one for 2020 or 2021
for a in ("DR104", "DR115"):
    for f in glob.glob(os.path.join(DIR, "eightk", SRC[a][0], "EX-99.*.rows.txt")):
        t = norm(open(f, encoding="utf-8", errors="replace").read())
        assert not re.search(r"(?i)non-GAAP measure|adjusted (?:net income|diluted|EPS)|(?:net income|per share) (?:excluding|without)|would have been \$", t), (a, f)


def outlook_sentence(sid):
    """The release's first sentence on industry sales of farm machinery in the United States and Canada (gen_de_2010.py's rule); from fiscal 2021 the release's table row."""
    if fy == 2021:
        a = next(i for i, l in enumerate(ROWS[load(sid)]) if re.match(r"Industry Outlook for", norm(l)))
        b = ROWS[sid][a:a + 14]
        assert any(norm(l).startswith("U.S. & Canada") for l in b[:6])
        v = [next([norm(c) for c in l.split(" | ") if norm(c)] for l in b if norm(l).startswith(n)) for n in ("Large Ag", "Small Ag & Turf")]
        need(sid, "Industry Outlook for"), [need(sid, next(l for l in b if norm(l).startswith(n))) for n in ("Large Ag", "Small Ag & Turf")]
        return f"{norm(b[0].split(' | ')[0]).replace(' (Annual)', '')}, U.S. & Canada: " + ", ".join(f"{x[0]} {x[1]}" for x in v)
    t = TXT[load(sid)].replace("U.S.", "U@S@").replace("Agriculture & Turf. ", "")
    s = next(s for s in re.split(r"(?<=[a-z\d]\.) (?=[A-Z])", t) if re.search(r"(?:United States|U@S@) and Canada", s) and re.search(r"[Ii]ndustry sales (?:of|for) (?:farm|agricultural)[ -](?:machinery|equipment)", s))
    s = s[s.index("Industry sales"):] if "|" in s else s      # the outlook table stands before the sentence
    return need(sid, s.replace("U@S@", "U.S."))


QDAY = {"Q1 FY18": "January 28, 2018", "Q2 FY18": "April 29, 2018", "Q3 FY18": "July 29, 2018", "Q4 FY18": "October 28, 2018", "Q1 FY19": "January 27, 2019", "Q2 FY19": "April 28, 2019",
        "Q3 FY19": "July 28, 2019", "Q4 FY19": "November 3, 2019", "Q1 FY20": "February 2, 2020", "Q2 FY20": "May 3, 2020", "Q3 FY20": "August 2, 2020", "Q4 FY20": "November 1, 2020",
        "Q1 FY21": "January 31, 2021", "Q2 FY21": "May 2, 2021", "Q3 FY21": "August 1, 2021", "Q4 FY21": "October 31, 2021"}
for q_, s_ in RELEASES:
    need(s_, "quarter ended " + QDAY[q_])
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
STM, BAL, CFS, SBS = r"^STATEMENT OF CONSOLIDATED INCOME$", r"^CONDENSED CONSOLIDATED BALANCE SHEET$", r"^STATEMENT OF CONSOLIDATED CASH FLOWS$", r"^CONDENSED BALANCE SHEET$"
PT = r"Income of Consolidated Group before Income Taxes"
by = {p["quarter"]: p for p in sheet["prints"]}
out, restated = [], []
m = lambda x, r: x / r * 100
for qn, sid in RELEASES:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    load(sid)
    n = 2 if q == 1 else 4                         # the quarter and the year-ago one, then the year to date
    e_ = sec(sid, STM, 0)[1]
    a_ = max(i for i in range(e_) if re.match(r"(?i)net sales(?: and revenues)?:", norm(ROWS[sid][i])))
    s = (sid, a_, e_)
    P = r"^Operating profit"
    F = "Financial services(?: revenues)?"
    split = fy >= 2021                             # agriculture and turf is two segments from fiscal 2021
    AGS = [r"Production (?:&|and) precision ag(?:riculture)?(?: net sales)?", r"Small ag(?:riculture)? (?:&|and) turf(?: net sales)?"] if split else [r"Agriculture and turf(?: net sales)?"]
    CF = r"Construction (?:&|and) forestry(?: net sales)?"
    ags, cf = [row(s, x, n) for x in AGS], row(s, CF, n)
    cr, ot, rv = row(s, F, n), row(s, "Other revenues", n), row(s, r"Total net sales and revenues", n)
    ag = [sum(x[i] for x in ags) for i in range(n)]
    if split and q > 1:                            # these tables have no line for total net sales: the statements of income have it
        ns = row(sec(sid, STM, 0), "Net sales", 2) + row(sec(sid, STM, 1), "Net sales", 2)
    else:
        ns = row(s, r"Total net sales", n)
    assert all(abs(ag[i] + cf[i] - ns[i]) <= 1 and abs(ns[i] + cr[i] + ot[i] - rv[i]) <= 1 for i in range(n)), (qn, "divisions")
    eo = [row(s, x, 2, P) for x in AGS + [CF]]
    eop = [sum(x[i] for x in eo) for i in (0, 1)]
    st = sec(sid, STM, 0, STM + "|" + BAL)
    tot, pt = row(st, "Total", 2), row(st, PT, 2)
    assert all(abs(tot[i] - rv[i]) <= 1 for i in (0, 1)), (qn, tot, rv)
    ep, sh = row(st, "Diluted", 2, "^Per Share Data"), row(st, "Diluted", 1, r"^Average Shares Outstanding")[0]
    b, e = sec(sid, BAL, 0, CFS), sec(sid, SBS, 0)

    def equip(lab):
        """Equipment operations: the first figure of the supplemental balance sheet; with financial services it adds to the consolidated one."""
        k_ = 2 if q == 4 else 3                    # columns a side: the quarter-end first
        l = next((l for l in ROWS[sid][e[1]:e[2]] if norm(l).startswith(lab + " |")), None)
        assert l, (qn, lab)
        v = [num(norm(c)) for c in l.split(" | ")[1:] if is_num(norm(c))]
        need(sid, l)
        con = row(b, lab, 1)[0]
        assert len(v) > k_ and any(abs(v[0] + v[i] - con) < 1.1 for i in (k_, -k_, -2 * k_) if -len(v) < i < len(v)), (qn, lab, v, con)      # a blank cell leaves no column
        return v[0]

    debt = sum(equip(x) for x in ("Short-term borrowings", "Short-term securitization borrowings", "Long-term borrowings"))
    cash = equip("Cash and cash equivalents") + equip("Marketable securities")
    fs = sum(row(b, x, 1)[0] for x in ("Short-term borrowings", "Short-term securitization borrowings", "Long-term borrowings")) - debt
    c = sec(sid, CFS, 0)
    cx, bb = row(c, "Purchases of property and equipment", 2), row(c, "Repurchases of common stock", 1)[0]
    per = {1: qn, 2: f"the first six months of FY{fy % 100:02d}", 3: f"the first nine months of FY{fy % 100:02d}", 4: f"FY{fy % 100:02d}"}[q]
    raw = {"ag_m": None if split else ag[0], "ag_prior_m": None if split else ag[1], "cf_m": cf[0], "cf_prior_m": cf[1], "ns_m": ns[0], "ns_prior_m": ns[1], "eop_m": eop[0], "eop_prior_m": eop[1],
           "rev_m": tot[0], "rev_prior_m": tot[1], "pt_m": pt[0], "pt_prior_m": pt[1]}
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "ag_label": "Agriculture and turf", "sales_b": r4(ns[0] / 1000), "sales_pct": pct(ns[1], ns[0]), "ag_pct": None if split else pct(ag[1], ag[0]), "cf_pct": pct(cf[1], cf[0]),
         "eop_margin": round(m(eop[0], ns[0]), 2), "eop_margin_bp": round((m(eop[0], ns[0]) - m(eop[1], ns[1])) * 100 + 0.0, 1),
         "pt_margin": round(m(pt[0], tot[0]), 2), "pt_margin_bp": round((m(pt[0], tot[0]) - m(pt[1], tot[1])) * 100 + 0.0, 1),
         "rev_b": r4(rv[0] / 1000), "rev_pct": pct(rv[1], rv[0]),
         "eps_q": ep[0], "eps_q_prior": ep[1], "eps_printed": ep, "per_share_divided_by": 1, "diluted_shares_m": sh, "diluted_shares_printed_m": sh,
         "items_note": ITEMS[sid], "net_debt_m": round(debt - cash, 1), "fs_debt_m": round(fs, 1), "net_debt_date": QDAY[qn],
         "capex_note": f"purchases of property and equipment ${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "buyback_note": f"${abs(bb):,.0f}M of common stock repurchased in {per}" if bb else f"no common stock repurchased in {per}",
         "outlook": outlook_sentence(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if split:
        p["ag_split"] = [[lab, x[0], x[1], pct(x[1], x[0])] for lab, x in zip(("Production and precision ag", "Small ag and turf"), ags)]
    ago = by[f"Q{q} FY{fy % 100 - 1:02d}"]          # each year-ago quarter is that quarter's own release, the two new segments together the old line
    a = ago["raw"]
    assert abs(a["ns_m"] - ns[1]) <= 1 and abs(a["cf_m"] - cf[1]) <= 1 and (a["ag_m"] is None or abs(a["ag_m"] - ag[1]) <= 1) and abs(a["rev_m"] - tot[1]) <= 1 and abs(a["pt_m"] - pt[1]) <= 1, (qn, a, raw)
    if abs(a["eop_m"] - eop[1]) > 1:                # the pension cost standard adopted in fiscal 2018 moves the year-ago operating profit; the release's own comparison is used
        restated.append((qn, a["eop_m"], eop[1]))
    if abs(ago["eps_q"] - ep[1]) > 0.001:
        restated.append((qn, "EPS", ago["eps_q"], ep[1]))
    assert abs(ago["eps_q"] - ep[1]) < (0.0151 if fy == 2018 else 0.0051), (qn, ago["eps_q"], ep)
    GRN = (["Production and precision ag", "Small ag and turf"] if split else ["Agriculture and turf"]) + ["Construction and forestry", "Financial services", "Other"]
    if q == 4:
        y = sec(sid, STM, 1)
        yt, yp, yx = row(y, "Total", 2), row(y, PT, 2), row(y, r"Provision for income taxes", 2)
        ye, ys = row(y, "Diluted", 2, "^Per Share Data")[0], row(y, "Diluted", 2, r"^Average Shares Outstanding")
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3 and abs(sum(x["raw"]["ns_m"] for x in ytd) + ns[0] - ns[2]) <= 2 and abs(sum(x["raw"]["rev_m"] for x in ytd) + tot[0] - yt[0]) <= 2, (qn, "quarters")
        gr = [[nm, v[2], pct(v[3], v[2])] for nm, v in zip(GRN, ags + [cf, cr, ot])]
        co = CO.get(str(fy))
        assert not co or (co["source"], co["gaap"]) == (sid, ye), (qn, co, ye)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": co["printed"] if co else ye, "revenue_usd_b": r4(rv[2] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(rv[3], rv[2]),
                          "equipment_sales_b": r4(ns[2] / 1000), "pretax_margin": round(yp[0] / yt[0] * 100, 2), "pretax_margin_note": f"income of the consolidated group before income taxes, ${yp[0]:,.0f}M on ${yt[0]:,.0f}M of net sales and revenues",
                          "tax_rate": r4(yx[0] / yp[0]), "tax_note": f"${yx[0]:,.0f}M on the same income", "groups": gr, "groups_basis": f"FY{fy % 100:02d} net sales and revenues by line, $M ({sid})"}
        if co:
            p["fy_actual"].update(eps_source=sid, eps_note=f"without the tax-law adjustments (${ye:.2f} with them)")
    by[qn] = p
    out.append(p)
    gy, nx, yg, ni, words = G[sid]
    mid = lambda v: (v[0] + v[1]) // 2 if isinstance(v, tuple) else v
    assert all(not isinstance(v, tuple) or sum(v) % 2 == 0 for v in (nx[0] if nx else 0, ni))
    g, x = nx or (None, None)
    gd = {"published": pub(sid), "source": sid, "doc": f"{qn} release", "fy": gy, "next_q": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d}", "q_sales_pct": mid(g), "q_currency_pp": x, "q_sales_lc": None if nx is None else mid(g) - x,
          "fy_sales_pct": yg[0] if yg else None, "fy_currency_pp": yg[1] if yg else None, "ni_m": mid(ni), "shares_m": sh, "eps": round(mid(ni) / sh, 3), "quotes": [need(sid, w) for w in words]}
    if isinstance(g, tuple):
        gd["q_sales_range"] = list(g)
    if isinstance(ni, tuple):
        gd["ni_range"] = list(ni)
    if sid in ADJ:
        need(sid, f"GAAP measure | {ADJ[sid]:,}.0")
        gd["ni_gaap_m"] = ADJ[sid]
    if nx is None:                                  # no outlook for a quarter's equipment sales; from the Q4 FY2019 release none for the company's either, in the release or its slides
        for f in glob.glob(os.path.join(DIR, "eightk", SRC[sid][0], "EX-99.[13]__*.rows.txt")):
            t = norm(open(f, encoding="utf-8", errors="replace").read())
            assert not re.search(r"(?i)equipment sales are (?:projected|forecast)[^.]{0,120}quarter|quarter 20\d\d forecast", t), (qn, f)
            assert yg or not re.search(r"(?i)company equipment sales are|net sales \(equipment operations\) (?:~|up|down)|net sales and revenues are (?:projected|expected)", t), (qn, f)
    sheet["guides"].append(gd)
sheet["prints"] += out

# ── the withdrawal of 2020-03-23 (the LOW 2020 rule: it voids the outlooks given for the year before it) ──
W_ = {"published": pub("DR101"), "source": "DR101", "doc": "8-K of March 23, 2020", "fy": 2020, "withdrawn": True,
      "quote": need("DR101", "Deere & Company is withdrawing the financial outlook for 2020 provided in its Form 8-K filed on February 21, 2020")}
sheet["guides"].insert(next(i for i, x in enumerate(sheet["guides"]) if x["published"] > W_["published"]), W_)

print("year-ago equipment operating profit restated by the later release:", restated)

# ── dividends and notes shown until the next release ──
for sid, d, w in (("DR90", 0.69, "The Company’s Board of Directors at its meeting on May 30, 2018 declared a quarterly dividend of $.69 per share"), ("DR93", 0.76, "today increased the company’s quarterly dividend to $.76 per share on common stock."),
                  ("DR107", 0.90, "today increased the company’s quarterly dividend to $.90 per share on common stock."), ("DR111", 1.05, "today declared an increased quarterly dividend of $1.05 per share on the company’s common stock.")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": d, "printed": d, "divided_by": 1, "quote": need(sid, w), "note": f"${d:.2f} a quarter"})
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "quarter", "text": t, "quote": need(s, w)} for s, t, w in (
    ("DR99", "in the 10-K, more share repurchases", "In December 2019, the Board of Directors also authorized the repurchase of up to $8,000 million of additional common stock."),
    ("DR112", "in the 10-Q, the end of the excavator joint venture with Hitachi", "entered into a Joint Venture Dissolution Agreement (Dissolution Agreement) pursuant to which the parties agreed to voluntarily terminate (Termination) the joint venture agreement dated May 16, 1988"),
    ("DR113", "after the outlook, a strike", "has called a strike against Deere & Company (NYSE: DE), affecting more than 10,000 workers at 14 facilities across the United States."),
    ("DR114", "after the outlook, the end of the strike", "have voted to ratify new six-year collective bargaining agreements that cover more than 10,000 workers at 14 facilities across the United States."),
    ("DR116", "in the 10-K, the purchase of a battery maker agreed", "On December 14, 2021, the company announced a definitive agreement to acquire majority ownership in Kreisel Electric, Inc."))]

# ── vintages: each 10-K's own ten-year table ──
FARM = ("Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and government policies, including global trade policies "
        "and the amount and timing of government payments.")
FARM21 = ("Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields, and government policies, including global trade policies, "
          "the amount and timing of government payments, and policies related to climate change.")
WORLD = "All of the company%ss businesses and its results are affected by general economic conditions in the global markets and industries in which the company operates"
SELL = {2018: "John Deere manufactures its agriculture and turf equipment for sale primarily through independent retail dealer networks",
        2021: "John Deere manufactures its production and precision agriculture equipment for sale primarily through independent retail dealer networks."}
SELL[2019] = SELL[2020] = SELL[2018]
CLIMATE = {2018: "John Deere may incur increased costs due to new or more stringent greenhouse gas emission standards designed to address climate change",
           2020: "New or more stringent greenhouse gas emission standards designed to address climate change could increase costs to John Deere",
           2021: "Compliance with emissions regulations has added and will continue to add to the cost of John Deere’s products."}
CLIMATE[2019] = CLIMATE[2018]
ENGINE = "Increasingly stringent engine emission regulations or bans on internal combustion engines could impact John Deere’s ability to manufacture and distribute certain engines or equipment"
prev_item = {k: x for v in sheet["history_vintages"] for k, x in v.get("one_off_test", {}).items()}
ITEM = {k: (x["source"], x["item_m"], x["income_m"], x["note"]) for k, x in prev_item.items() if int(k) >= 2010}
ITEM["2020"] = ("DR104", -458, 2751, "impairments and employee-separation costs")
ITEM["2021"] = ("DR116", 35, 5963, "a tax ruling in Brazil ($58M) and a gain on a closed factory ($27M) less impairments ($50M), before tax")
need("DR105", "Net income in 2020 was negatively affected by impairment charges and employee-separation costs of $458 million after-tax")
need("DR116", "resulting in a $27 million pretax gain.")
for y, (_, c_, i_, _n) in ITEM.items():
    assert 0.5 < i_ / (i_ - c_) < 2, (y, i_ / (i_ - c_))
absent = lambda sid, *w: all(not re.search(rf"(?i)\b{x}", TXT[sid]) for x in w)


def theme_reads(sid, y):
    """The registry's themes that go live by the end of the vintage's days, read on that 10-K's own words, on the scope as registered."""
    assert absent(sid, "e-commerce", "electronic commerce", "online", "streaming", "television", "fossil", "decarboni", r"coal\b", "refining", "electric vehicle", "electrification", "crypto", "blockchain", "bitcoin", "digital currenc")
    assert len(re.findall(r"(?i)\bcloud", TXT[sid])) == 1 == len(re.findall(r"(?i)\bcloud computing arrangement", TXT[sid]))
    r = {"CLOUD": f"does not apply: the FY{y} 10-K has the word 'cloud' only in an accounting standard on cloud computing arrangements, and Deere sells none of the products in that scope",
         "ECOMMERCE": f"does not apply: Deere is a manufacturer, not a retailer or distributor; the FY{y} 10-K does not contain the words 'e-commerce' or 'online' and says '{need(sid, SELL[y]).rstrip('.')}'",
         "STREAMING": f"does not apply: the FY{y} 10-K contains neither 'streaming' nor 'television'",
         "ENERGY_TRANSITION": f"does not apply: Deere owns no oil, gas or coal reserves and no refinery; the FY{y} 10-K names emission rules as a cost ('{need(sid, CLIMATE[y]).rstrip('.')}'), not as stranded assets"}
    if y >= 2019:
        r["EV"] = ("does not apply: Deere sells tractors and construction machines, not cars, car parts or fuel; " +
                   (f"the FY{y} 10-K does not contain the words 'electric vehicle'" if y < 2021 else f"the FY{y} 10-K does not contain the words 'electric vehicle' and names bans on engines as a rule-making risk ('{need(sid, ENGINE)}'), not as sales lost to battery machines"))
        r["CRYPTO"] = f"does not apply: Deere's finance arm lends against equipment; the FY{y} 10-K does not contain the words 'crypto', 'bitcoin' or 'blockchain'"
    return r


NETB = r"^Net income per share [–—-] basic"
for sid, y in (("DR94", 2018), ("DR99", 2019), ("DR105", 2020), ("DR116", 2021)):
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
    assert sh[0] > 0 and min(H["eps_normalized"].values()) > 0
    i_ = sec(sid, STM, 0)
    pt, tx, rvv = row(i_, PT, 3), row(i_, "Provision for income taxes", 3), row(i_, "Total", 3)
    u = sec(sid, r"^Unaffiliated customers:", 0)
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    AGL = [("Production and precision ag", r"Production & precision ag net sales"), ("Small ag and turf", r"Small ag & turf net sales")] if y == 2021 else [("Agriculture and turf", r"Agriculture and turf net sales")]
    gr = [(n, row(u, lab, 3)) for n, lab in AGL + [("Construction and forestry", "Construction (?:and|&) forestry net sales"), ("Financial services", r"Financial services revenues"), ("Other", r"Other revenues\*?")]]
    assert abs(sum(v[0] for _, v in gr) - rev[0]) <= 1 and abs(sum(v[0] for _, v in gr[:-2]) - nsa[0]) <= 1, (sid, gr)
    groups = [[n, v[0], pct(v[1], v[0])] for n, v in gr]
    # the full year of a Q4 release is the 10-K's that follows
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and H["eps_normalized"][str(y)] == a["eps_normalized"] and sh[0] == a["diluted_shares_m"] and r4(nsa[0] / 1000) == a["equipment_sales_b"] and groups == a["groups"], (sid, a, groups)
    assert round(pt[0] / rvv[0] * 100, 2) == a["pretax_margin"] and r4(tx[0] / pt[0]) == a["tax_rate"], sid
    for k, x in ITEM.items():
        if y - 10 < int(k) <= y:
            assert inc[y - int(k)] == x[2], (sid, k, inc)
    assert not re.search(r"\bcyclical", TXT[sid], re.I), (sid, "cyclical")
    ws = [need(sid, FARM21 if y == 2021 else FARM), need(sid, WORLD % ("'" if y == 2018 else "’"))]
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + co_sources(H["eps_detail"]), "fy_label": f"FY{y % 100:02d}", "company": "Deere & Company", "exchange": "NYSE", "symbol": "DE",
           "business_line": "agricultural, turf and construction equipment, with a finance arm", **H, "equipment_sales_b": a["equipment_sales_b"], "normalization": normalization(H["eps_normalized"]),
           "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ITEM.items() if y - 10 < int(k) <= y},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"${tx[0]:,.0f}M on the same income ({sid})",
           "why": f"DURABLE: no 10-K read to date calls the business cyclical; the FY{y} Form 10-K says '{ws[0].rstrip('.')}' and '{ws[1]}'",
           "groups": groups, "groups_basis": f"FY{y % 100:02d} net sales and revenues by line, $M ({sid})", "theme_reads": theme_reads(sid, y)}
    sheet["history_vintages"].append(vin)
    if y == 2020:                                    # the recast 8-K of March 2021: the same year on the new segment lines, nothing else moves
        z = sec("DR108", r"^Segment Information [–-] as recast$", 0)
        g8 = [(n, row(z, lab, 3)) for n, lab in (("Production and precision ag", "Production & precision ag net sales"), ("Small ag and turf", "Small ag & turf net sales"),
                                                 ("Construction and forestry", "Construction & forestry net sales"), ("Financial services", "Financial services revenues"), ("Other", "Other revenues"))]
        assert g8[0][1][0] + g8[1][1][0] == gr[0][1][0] and [v for _, v in g8[2:]] == [v for _, v in gr[1:]]
        assert row(z, "Total net sales and revenues", 3) == rev[:3]
        need("DR108", "Agriculture & turf net sales")
        sheet["history_vintages"].append({**vin, "published": pub("DR108"), "doc": "FY2020 Form 10-K with the segment lines recast (8-K)", "sources": vin["sources"] + ["DR108"],
                                          "groups": [[n, v[0], pct(v[1], v[0])] for n, v in g8], "groups_basis": "FY20 net sales and revenues by line as recast, $M (DR108)"})
for k in ("history_vintages", "prints", "guides", "dividends", "notes"):
    assert [x["published"] for x in sheet[k]] == sorted(x["published"] for x in sheet[k]), k

# ── prices: the closes at the fiscal year's last trading day the 10-Ks print (they print no quarterly highs and lows any more), against Yahoo's ──
for sid, d, v in (("DR94", "2018-10-26", "133.00"), ("DR99", "2019-11-01", "176.11"), ("DR105", "2020-10-30", "225.91"), ("DR116", "2021-10-29", "342.31")):
    need(sid, f"closing common stock price of ${v} per share")
    assert f"{PX[d][2]:.2f}" == v, (d, PX[d])
need("DR99", "Fiscal year 2019 contained 53 weeks compared to 52 weeks in fiscal years 2018 and 2017.")

exec(compile(_sub(_src10[_src10.index('if "--check" in sys.argv:'):], ("checklist_2010.json", "checklist_2018.json")), "gen_de_2010.py (write)", "exec"))
