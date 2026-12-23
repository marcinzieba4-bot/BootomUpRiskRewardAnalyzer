#!/usr/bin/env python3
"""
Extend retro/facts/DE.json (Deere & Company, NYSE: DE, CIK 315189) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "DE 2014-2017"). The readers are gen_de.py's and gen_de_2010.py's own, taken from their source; the loop over the releases is
gen_de_2010.py's, with this range's outlooks, items and quarter-end dates.

    python3 retro/tools/edgar.py index 315189 DIR             # and the downloads of the two earlier generators, if their sheets are to be rebuilt too
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2013-11-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/de/gen_de_2014.py DIR         # -> retro/facts/DE.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut to the facts of 2008-2013; the cut sheet must have BASE_SHA, the hash of the one gen_de_2010.py writes. To
rebuild from nothing, run gen_de.py, gen_de_2010.py, then this file. Asserted: the identities of the earlier generators (divisions, year-ago quarters,
quarters against the year, release against 10-K, no year restated, the 10-Ks' price tables against Yahoo's). Only filings dated to 2017-12-29 are read.

EPS history: GAAP, but 2006 and 2009 at the company's own figures without one-offs. Neither the releases, the slides nor the 10-Ks of the range print a
full-year figure without one-offs for 2014 to 2017 (searched below), and each year passes the one-off test and its mirror.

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
RANGE_START, RANGE_END = "2014-01-01", "2017-12-29"
BASE_SHA = "b59d9c368ba52a8de50d36186b5a522c524a946512691d1aa4738aa209e847a2"
R8, S8 = "results (8-K, Exhibit 99.1)", "results slides (8-K, Exhibit 99.3)"
SRC = {
    "DR63": ("0001104659-14-008760", "eightk", f"Q1 FY2014 {R8}", "the Q1 FY2014 print and the outlook", "99.1"),
    "DR64": ("0001104659-14-008760", "eightk", f"Q1 FY2014 {S8}", "the currency effect in the Q2 FY2014 sales outlook", "99.3"),
    "DR65": ("0001104659-14-038394", "eightk", f"Q2 FY2014 {R8}", "the Q2 FY2014 print and the outlook", "99.1"),
    "DR66": ("0001104659-14-042322", "tenq", "Q2 FY2014 Form 10-Q", "the quarterly dividend of 60 cents"),
    "DR67": ("0001104659-14-060196", "eightk", f"Q3 FY2014 {R8}", "the Q3 FY2014 print and the outlook", "99.1"),
    "DR68": ("0001104659-14-083524", "eightk", f"Q4 and full-year FY2014 {R8}", "the Q4 FY2014 print, the FY2014 figures and the FY2015 outlook", "99.1"),
    "DR69": ("0001104659-14-087794", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage: 2005-2014; the business, demand and theme sentences"),
    "DR70": ("0001104659-15-012398", "eightk", f"Q1 FY2015 {R8}", "the Q1 FY2015 print and the outlook", "99.1"),
    "DR71": ("0001104659-15-040168", "eightk", f"Q2 FY2015 {R8}", "the Q2 FY2015 print and the outlook", "99.1"),
    "DR72": ("0001104659-15-061260", "eightk", f"Q3 FY2015 {R8}", "the Q3 FY2015 print and the outlook", "99.1"),
    "DR73": ("0001104659-15-081285", "eightk", f"Q4 and full-year FY2015 {R8}", "the Q4 FY2015 print, the FY2015 figures and the FY2016 outlook", "99.1"),
    "DR74": ("0001047469-15-009300", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage: 2006-2015; the business, demand and theme sentences"),
    "DR75": ("0001104659-16-098292", "eightk", f"Q1 FY2016 {R8}", "the Q1 FY2016 print and the outlook", "99.1"),
    "DR76": ("0001104659-16-122197", "eightk", f"Q2 FY2016 {R8}", "the Q2 FY2016 print and the outlook", "99.1"),
    "DR77": ("0001558370-16-006167", "tenq", "Q2 FY2016 Form 10-Q", "a gain that the net income outlook includes"),
    "DR78": ("0001104659-16-140591", "eightk", f"Q3 FY2016 {R8}", "the Q3 FY2016 print and the outlook", "99.1"),
    "DR79": ("0001104659-16-158724", "eightk", f"Q4 and full-year FY2016 {R8}", "the Q4 FY2016 print, the FY2016 figures and the FY2017 outlook", "99.1"),
    "DR80": ("0001047469-16-017244", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: 2007-2016; the business, demand and theme sentences; a gain outside the outlook"),
    "DR81": ("0001104659-17-009994", "eightk", f"Q1 FY2017 {R8}", "the Q1 FY2017 print and the outlook", "99.1"),
    "DR82": ("0001104659-17-033895", "eightk", f"Q2 FY2017 {R8}", "the Q2 FY2017 print and the outlook", "99.1"),
    "DR83": ("0001104659-17-036728", "eightk", "agreement to acquire the Wirtgen Group (8-K)", "an acquisition announced after the outlook"),
    "DR84": ("0001104659-17-052527", "eightk", f"Q3 FY2017 {R8}", "the Q3 FY2017 print and the outlook", "99.1"),
    "DR85": ("0001104659-17-070026", "eightk", f"Q4 and full-year FY2017 {R8}", "the Q4 FY2017 print, the FY2017 figures and the FY2018 outlook", "99.1"),
    "DR86": ("0001104659-17-071760", "eightk", "acquisition of the Wirtgen Group completed (8-K)", "the closing of the acquisition"),
    "DR87": ("0001047469-17-007719", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: 2008-2017; the business, demand and theme sentences"),
}
exec(compile(_part("ROWS_FILE = {", "PX = prices()"), "gen_de.py (readers)", "exec"))
exec(compile(_sub(_part("def load(sid):", "# ── the 2008-2009 sheet ──", _src10), ('"eightk": "8-K__*.rows.txt"}', '"tenq": "10-Q__*.rows.txt", "eightk": "8-K__*.rows.txt"}')), "gen_de_2010.py (load)", "exec"))

# ── the 2008-2013 sheet, the sources ──
exec(compile(_sub(_part('sheet = json.load(open(OUT', "# ── the company's own per-share figures", _src10), ("<= 30}", "<= 62}"), ("a 2008-2009 fact differs from gen_de.py's sheet", "a 2008-2013 fact differs from gen_de_2010.py's sheet")),
             "gen_de_2010.py (sheet)", "exec"))
v28 = sheet["history_vintages"][-1]                 # the FY2013 vintage: the last of the sheet as it stood
CO = {y: d for y, d in v28["eps_detail"].items() if d["basis"] != "GAAP"}
assert v28["sources"][0] == "DR61" and sorted(CO) == ["2006", "2009"]
exec(compile(_part("CO_TXT = {", "# the years kept at GAAP"), "gen_de.py (the sentence on the basis)", "exec"))

# ── outlooks: (next quarter, growth, currency points or None), (year's growth, currency), the year's net income in $M ──
RELEASES = [("Q1 FY14", "DR63"), ("Q2 FY14", "DR65"), ("Q3 FY14", "DR67"), ("Q4 FY14", "DR68"), ("Q1 FY15", "DR70"), ("Q2 FY15", "DR71"), ("Q3 FY15", "DR72"), ("Q4 FY15", "DR73"),
            ("Q1 FY16", "DR75"), ("Q2 FY16", "DR76"), ("Q3 FY16", "DR78"), ("Q4 FY16", "DR79"), ("Q1 FY17", "DR81"), ("Q2 FY17", "DR82"), ("Q3 FY17", "DR84"), ("Q4 FY17", "DR85")]
NI = "net income attributable to Deere & Company is anticipated to be"
EQ, INC = "Company equipment sales are projected to", "Included in the forecast is a"
FLAT = "Foreign-currency rates are not expected to have a material translation effect on equipment sales for the year or %s quarter."
G = {
    "DR63": (2014, ("Q2 FY14", -6, -1), (-3, None), 3300, [f"{EQ} decrease about 3 percent for fiscal 2014 and be down about 6 percent for the second quarter compared with the same periods of 2013.",
             f"For the full year, {NI} approximately $3.3 billion."]),
    "DR65": (2014, ("Q3 FY14", -4, None), (-4, -1), 3300, [f"{EQ} decrease about 4 percent for fiscal 2014 and for the third quarter compared with the year-ago periods.",
             "Included is an unfavorable currency-translation effect of about 1 percent for the year.", f"For the fiscal year, {NI} about $3.3 billion."]),
    "DR67": (2014, ("Q4 FY14", -8, None), (-6, -1), 3100, [f"{EQ} decrease about 6 percent for fiscal 2014 and to be down about 8 percent for the fourth quarter compared with the year-ago periods.",
             "Included is an unfavorable currency-translation effect of about 1 percent for the year.", f"For 2014, {NI} about $3.1 billion."]),
    "DR68": (2015, ("Q1 FY15", -21, None), (-15, None), 1900, [f"{EQ} decrease about 15 percent for fiscal 2015 and to be down about 21 percent for the first quarter compared with year-ago periods.",
             f"For fiscal 2015, {NI} about $1.9 billion."]),
    "DR70": (2015, ("Q2 FY15", -19, -4), (-17, -3), 1800, [f"{EQ} decrease about 17 percent for fiscal 2015 and be down about 19 percent for the second quarter compared with year-ago periods.",
             f"{INC} negative currency-translation effect of about 3 percent for the full year and 4 percent for the second quarter.", f"For fiscal 2015, {NI} about $1.8 billion."]),
    "DR71": (2015, ("Q3 FY15", -17, -6), (-19, -4), 1900, [f"{EQ} decrease about 19 percent for fiscal 2015 and to be about 17 percent lower for the third quarter compared with year-ago periods.",
             f"{INC} negative foreign-currency translation effect of about 4 percent for the full year and 6 percent for the third quarter.", f"For fiscal 2015, {NI} about $1.9 billion."]),
    "DR72": (2015, ("Q4 FY15", -24, -5), (-21, -4), 1800, [f"{EQ} decrease about 21 percent for fiscal 2015 and to be down about 24 percent for the fourth quarter compared with year-ago periods.",
             f"{INC} negative foreign-currency translation effect of about 4 percent for the full year and 5 percent for the fourth quarter.", f"For fiscal 2015, {NI} about $1.8 billion."]),
    "DR73": (2016, ("Q1 FY16", -11, -4), (-7, -2), 1400, [f"{EQ} decrease about 7 percent for fiscal 2016 and to be down about 11 percent for the first quarter compared with year-ago periods.",
             f"{INC} negative foreign-currency translation effect of about 2 percent for the full year and 4 percent for the first quarter.", f"For fiscal 2016, {NI} about $1.4 billion."]),
    "DR75": (2016, ("Q2 FY16", -8, -3), (-10, -3), 1300, [f"{EQ} decrease about 10 percent for fiscal 2016 and to be down about 8 percent for the second quarter compared with the same period a year ago.",
             f"{INC} negative foreign-currency translation effect of about 3 percent for the full year and second quarter.", f"For fiscal 2016, {NI} about $1.3 billion."]),
    "DR76": (2016, ("Q3 FY16", -12, -1), (-9, -2), 1200, [f"{EQ} decrease about 9 percent for fiscal 2016 and to be about 12 percent lower for the third quarter compared with year-ago periods.",
             f"{INC} negative foreign-currency translation effect of about 2 percent for the full year and 1 percent in the third quarter.", f"For fiscal 2016, {NI} about $1.2 billion."]),
    "DR78": (2016, ("Q4 FY16", -8, 1), (-10, -2), 1350, [f"{EQ} decrease about 10 percent for fiscal 2016 and be down about 8 percent for the fourth quarter compared with year-ago periods.",
             f"{INC} negative foreign-currency translation effect of about 2 percent", "for the full year and a positive translation effect of about 1 percent in the fourth quarter.", f"For fiscal 2016, {NI} about $1.350 billion."]),
    "DR79": (2017, ("Q1 FY17", -4, 2), (-1, 1), 1400, [f"{EQ} decrease about 1 percent for fiscal 2017 and be down about 4 percent for the first quarter compared with the same periods of 2016.",
             f"{INC} positive foreign-currency translation effect of about 1 percent for the year and about 2 percent for the first quarter.",
             f"Net sales and revenues are projected to decrease about 1 percent for fiscal 2017, while {NI} about $1.4 billion."]),
    "DR81": (2017, ("Q2 FY17", 1, 0), (4, 0), 1500, [f"{EQ} increase about 4 percent for fiscal 2017 and be up about 1 percent for the second quarter compared with the same periods of 2016.",
             FLAT % "second", "Net sales and revenues are projected to increase about 4 percent for fiscal 2017 with net income attributable to Deere & Company of about $1.5 billion."]),
    "DR82": (2017, ("Q3 FY17", 18, 0), (9, 0), 2000, [f"{EQ} increase about 9 percent for fiscal 2017 and to rise about 18 percent for the third quarter compared with the same periods of 2016.",
             FLAT % "third", "Net sales and revenues are projected to increase about 9 percent for fiscal 2017 with net income attributable to Deere & Company of about $2.0 billion."]),
    "DR84": (2017, ("Q4 FY17", 24, 2), (10, 1), 2075, [f"{EQ} increase about 10 percent for fiscal 2017 and be up about 24 percent for the fourth quarter compared with the same periods of 2016.",
             f"{INC} positive foreign-currency translation effect of about 1 percent for the full year and about 2 percent in the fourth quarter.",
             "Net sales and revenues are projected to increase about 11 percent for fiscal 2017 with net income attributable to Deere & Company of about $2.075 billion."]),
    "DR85": (2018, ("Q1 FY18", 38, 3), (22, 2), 2600, [f"{EQ} increase by about 22 percent for fiscal 2018 and by about 38 percent for the first quarter compared with the same periods of 2017.",
             f"{INC} positive foreign-currency translation effect of about 2 percent for the year and about 3 percent for the first quarter.",
             "Net sales and revenues are projected to increase about 19 percent for fiscal 2018, with net income attributable to Deere & Company of about $2.6 billion.",
             "Wirtgen is expected to add about 12 percent to Deere’s sales for the full year and about 6 percent for the first quarter in comparison with 2017.",
             "After estimated expenses for purchase accounting and transaction costs, Wirtgen is expected to contribute about $75 million to operating profit and about $25 million to net income in fiscal 2018."])}
CUR = {"DR63": ("DR64", "Second Quarter 2014 Forecast Net sales: Down ~ 6% vs. Q2 2013 Price realization: ~ +2 points JD Landscapes: ~ (3) points Currency translation: ~ (1) point")}

# ── prints ──
ITEMS = {
    "DR63": "none listed in the text; the sale of 60 percent of John Deere Landscapes closed in the quarter with 'no significant gain or loss'",
    "DR65": "an impairment of John Deere Water, held for sale, is in the quarter ($36M pretax, $4M after tax)",
    "DR67": "a loss of about $10M on the sale of John Deere Water is in the quarter",
    "DR68": "an impairment charge for the China operations is in the quarter; the year-ago one held impairments of John Deere Landscapes and John Deere Water",
    "DR70": "none listed",
    "DR71": "a gain on the sale of the crop insurance business is in the quarter ($41M pretax, $38M after tax)",
    "DR72": "none listed",
    "DR73": "a lower tax rate, mainly from the reduction of a valuation allowance, is in the quarter, below the pretax line",
    "DR75": "none listed",
    "DR76": "none listed for the quarter; the year-ago one held the gain on the sale of the crop insurance business",
    "DR78": "a gain on the sale of a partial interest in SiteOne is in the quarter ($75M pretax, $47M after tax)",
    "DR79": "an impairment charge for international construction and forestry operations is in the quarter",
    "DR81": "a gain on the sale of a partial interest in SiteOne ($105M pretax, $66M after tax) and voluntary separation expenses are in the quarter",
    "DR82": "a gain on the sale of a partial interest in SiteOne is in the quarter ($176M pretax, $111M after tax)",
    "DR84": "a gain on the sale of the remaining interest in SiteOne is in the quarter ($94M pretax, $59M after tax)",
    "DR85": "an impairment charge for international construction and forestry operations is in the quarter, as in the year-ago one"}
for s, w in (("DR63", "with no significant gain or loss."), ("DR65", "$36 million pretax or $4 million after-tax for an impairment to write the Water operations down to fair value less costs to sell"),
             ("DR67", "with a loss of approximately $10 million, pretax and after-tax"), ("DR68", "an impairment charge for the China operations"),
             ("DR68", "Last year’s results also were affected by impairment charges for the John Deere Landscapes and John Deere Water operations."),
             ("DR71", "a gain on the previously announced sale of the crop insurance business"), ("DR71", "$41 million pretax and $38 million after-tax"),
             ("DR73", "The lower rate resulted mainly from a reduction of a valuation allowance recorded during the quarter"), ("DR76", "Prior-year results benefited from a gain on the sale of the crop insurance business."),
             ("DR78", "a total gain of $75 million pretax or $47 million after-tax"), ("DR79", "an impairment charge for international construction and forestry operations"),
             ("DR81", "a gain of $105 million pretax or $66 million after-tax"), ("DR81", "expenses associated with the previously announced voluntary employee-separation program"),
             ("DR82", "a gain of $176 million pretax or $111 million after-tax"), ("DR84", "a gain of $94 million pretax or $59 million after-tax"),
             ("DR85", "an impairment charge for international construction and forestry operations")):
    need(s, w)
# no full-year figure without one-offs: no filing of a Q4 release or 10-K speaks of net income or earnings excluding an item
for a in ("DR68", "DR73", "DR79", "DR85"):
    for f in glob.glob(os.path.join(DIR, "eightk", SRC[a][0], "EX-99.*.rows.txt")):
        t = norm(open(f, encoding="utf-8", errors="replace").read())
        assert not re.search(r"(?i)(?:net income|earnings|per share)[^.]{0,160}(?:excluding|without)|adjusted (?:net income|earnings|EPS)", t), (a, f)
exec(compile(_sub(_part("def outlook_sentence(sid):", "QEND = {", _src10), ("[ -]machinery", "[ -](?:machinery|equipment)")), "gen_de_2010.py (sentence on markets)", "exec"))
QDAY = {"Q1 FY17": "January 29, 2017", "Q2 FY17": "April 30, 2017", "Q3 FY17": "July 30, 2017", "Q4 FY17": "October 29, 2017"}      # the dates the releases print from fiscal 2017 on
for q_, s_ in RELEASES:
    if q_ in QDAY:
        need(s_, "quarter ended " + (QDAY[q_] if q_ != "Q1 FY17" else "January 29"))
exec(compile(_sub(_part("QEND = {", "# ── dividends and notes", _src10), ('f"{QEND[q]}, {fy}"', 'QDAY.get(qn, f"{QEND[q]}, {fy}")')), "gen_de_2010.py (prints and outlooks)", "exec"))

# ── the dividend and notes shown until the next release ──
sheet["dividends"].append({"published": pub("DR66"), "source": "DR66", "quarterly": 0.60, "printed": 0.60, "divided_by": 1,
                           "quote": need("DR66", "The Company’s Board of Directors at its meeting on May 28, 2014 declared a quarterly dividend of $.60 per share"), "note": "$0.60 a quarter"})
for s in ("DR68", "DR73", "DR79", "DR85"):
    need(s, "Dividends declared | .60 | " + (".51" if s == "DR68" else ".60"))
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "quarter", "text": t, "quote": need(s, w)} for s, t, w in (
    ("DR69", "after the outlook, the sale of the crop insurance business agreed", "The company signed an agreement in December 2014 to sell the stock of the Crop Insurance operations"),
    ("DR74", "in the 10-K, two acquisitions in planting equipment", "In November 2015, the company announced the signing of definitive purchase agreements to acquire Monosem, a European market leader for precision planters, and Precision Planting LLC."),
    ("DR77", "in the 10-Q, a gain on SiteOne of about $48M after tax that the outlook includes", "This gain was considered in the fiscal year 2016 net income forecast."),
    ("DR80", "after the outlook, a gain on SiteOne of about $66M after tax", "This gain is not included in the fiscal year 2017 net income forecast above."),
    ("DR83", "after the outlook, an agreement to buy the Wirtgen Group for EUR 4,357M", "The parties expect the Acquisition to close in the first quarter of the 2018 fiscal year."),
    ("DR86", "after the outlook, which includes it, the purchase of the Wirtgen Group completed", "completed its previously announced acquisition"))]
need("DR77", "a total gain of approximately $76 million pretax or $48 million after-tax"), need("DR80", "a gain of approximately $105 million pretax or $66 million after-tax"), need("DR83", "EUR 4,357,000,000")

# ── vintages: each 10-K's own ten-year table ──
FARM = "Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and government policies, including the amount and timing of government payments."
WORLD = {2014: "All of the company’s businesses and its reported results are affected by general economic conditions in the global markets in which the company operates",
         2015: "All of the company's businesses and its reported results are affected by general economic conditions in the global markets and industries in which the company operates",
         2016: "All of the company's businesses and its results are affected by general economic conditions in the global markets and industries in which the company operates"}
WORLD[2017] = WORLD[2016]
SELL = "John Deere manufactures its agriculture and turf equipment for sale primarily through independent retail dealer networks"
CLIMATE = "John Deere may incur increased costs due to new or more stringent greenhouse gas emission standards designed to address climate change"
ITEM = {   # listed one-offs after tax against the year's income, and the reported income neither under half nor over double the income without them
    **{y: ("DR61", *x) for y, x in {"2012": (-31, 3065, "a goodwill impairment"), "2013": (-96, 3537, "impairments of the water ($51M) and landscapes ($45M, before tax) operations")}.items()},
    "2008": ("DR61", -31, 2053, "the closing of the Welland factory"),
    "2010": ("DR61", -179.5, 1865, "the tax charge for health care legislation ($129.5M), a goodwill charge ($25M) and the wind energy write-down (about $25M)"),
    "2014": ("DR69", -74, 3162, "impairments in the water ($30M) and China ($34M) operations and a loss of about $10M on the sale of the water operations"),
    "2015": ("DR74", 40, 1940, "a gain on the sale of the crop insurance operations"),
    "2016": ("DR80", 11, 1524, "a gain on SiteOne ($47M) less impairments in China ($13M) and Brazil ($12M) and separation costs ($11M, before tax)"),
    "2017": ("DR87", 108, 2159, "gains on SiteOne ($66M, $111M and $59M) less an impairment ($26M) and separation costs ($102M, before tax)")}
for s, w in (("DR69", "impairment of long-lived assets of $18 million and other assets of $16 million pretax and after-tax"), ("DR69", "non-cash charges of $62 million pretax, or $30 million after-tax, related to the Water operations"),
             ("DR74", "$42 million pretax and $40 million after-tax"), ("DR80", "impairment of long-lived assets of $13 million pretax and after-tax"), ("DR80", "a non-cash charge of $12 million pretax and after-tax"),
             ("DR87", "a non-cash charge of $40 million pretax in equity in loss of unconsolidated affiliates"), ("DR87", "$14 million income tax benefit"),
             ("DR87", "of which $11 million was recorded in the fourth quarter of 2016 and $102 million in 2017")):
    need(s, w)
prev_item = {k: x for v in sheet["history_vintages"] for k, x in v.get("one_off_test", {}).items()}
for y, (sid, c_, i_, n_) in ITEM.items():
    assert 0.5 < i_ / (i_ - c_) < 2, (y, i_ / (i_ - c_))
    if y in prev_item:                                # a year of the earlier ranges keeps its entry
        p_ = prev_item[y]
        assert (p_["item_m"], p_["income_m"]) == (c_, i_), (y, p_)
        ITEM[y] = (p_["source"], p_["item_m"], p_["income_m"], p_["note"])


def norm_text(years):
    """gen_de.py's sentence on the EPS basis; from the FY2016 table, with 2006 out, one company figure is left and no line for discontinued operations."""
    return normalization(years) if "2006" in years else f"GAAP diluted EPS, but {CO_TXT['2009']} is the company's own figure without special items"


NETB = r"^Net income per share [–—-] basic"
absent = lambda sid, *w: all(not re.search(rf"(?i)\b{x}", TXT[sid]) for x in w)


def cloud_ok(sid, y):
    """The word appears in no 10-K to FY2014, and from FY2015 only in the title or text of one accounting standard."""
    n = len(re.findall(r"(?i)\bcloud", TXT[sid]))
    return n == {2014: 0, 2015: 2, 2016: 2, 2017: 1}[y] == len(re.findall(r"(?i)\bcloud computing arrangement", TXT[sid]))


def theme_reads(sid, y):
    """The registry's themes that go live by the end of the vintage's days, read on that 10-K's own words, on the scope as registered."""
    assert absent(sid, "e-commerce", "electronic commerce", "online", "streaming", "television", "fossil", "decarboni", "coal", "refining")
    c = "does not contain the word 'cloud'" if y == 2014 else "has the word 'cloud' only in an accounting standard on cloud computing arrangements"
    return {"CLOUD": f"does not apply: the FY{y} 10-K {c}, and Deere sells none of the products in that scope",
            "ECOMMERCE": f"does not apply: Deere is a manufacturer, not a retailer or distributor; the FY{y} 10-K does not contain the words 'e-commerce' or 'online' and says '{need(sid, SELL)}'",
            "STREAMING": f"does not apply: the FY{y} 10-K contains neither 'streaming' nor 'television'",
            "ENERGY_TRANSITION": f"does not apply: Deere owns no oil, gas or coal reserves and no refinery; the FY{y} 10-K names emission rules as a cost ('{need(sid, CLIMATE)}'), not as stranded assets"}


_v = _sub(_part("CONT = r", "for k in (\"history_vintages\", \"prints\"", _src10),
    ('(("DR39", 2010), ("DR45", 2011), ("DR52", 2012), ("DR61", 2013))', '(("DR69", 2014), ("DR74", 2015), ("DR80", 2016), ("DR87", 2017))'),
    ("row(s, DIL, 10, CONT), ", "row(s, DIL, 10, CONT if y < 2016 else NETB), "),
    ('r"Income (?:\\(loss\\) )?from continuing operations(?:\\*| attributable to Deere & Company)"', 'r"Income from continuing operations\\*" if y < 2016 else r"Net income\\*"'),
    ('not re.search(r"(?i)\\bcloud", TXT[sid])', "cloud_ok(sid, y)"),
    ('need(sid, FARM % ("government" if y == 2013 else "governmental")), need(sid, WORLD)', "need(sid, FARM), need(sid, WORLD[y])"),
    ('normalization(H["eps_normalized"])', 'norm_text(H["eps_normalized"])'),
    ("""{"CLOUD": f"does not apply: the FY{y} 10-K does not contain the word 'cloud', and Deere sells none of the products in that scope"}""", "theme_reads(sid, y)"))
exec(compile(_v, "gen_de_2010.py (vintages)", "exec"))
for k in ("history_vintages", "prints", "guides", "dividends", "notes"):
    assert [x["published"] for x in sheet[k]] == sorted(x["published"] for x in sheet[k]), k

# ── prices: the 10-Ks' quarterly highs and lows and closes at the fiscal year's last trading day, against Yahoo's ──
_p = _part("# ── prices: the 10-Ks' quarterly", "for sid, d, v in ((", _src10)
exec(compile(_sub(_p, ('(("DR39", (2010, 2009)), ("DR52", (2012, 2011)), ("DR61", (2013, 2012)))', '(("DR69", (2014, 2013)), ("DR80", (2016, 2015)), ("DR87", (2017, 2016)))'),
                  ("sx[1] + 12]", "sx[1] + 16]"), ('need(sid, R_[n][j]).split(" | ")[1:5]', '[x for x in need(sid, R_[n][j]).split(" | ")[1:] if is_num(norm(x))]')), "gen_de_2010.py (prices)", "exec"))
for sid, d, v in (("DR69", "2014-10-31", "85.54"), ("DR74", "2015-10-30", "78.00"), ("DR80", "2016-10-28", "87.17"), ("DR87", "2017-10-27", "133.25")):
    need(sid, f"closing common stock price of ${v} per share")
    assert f"{PX[d][2]:.2f}" == v, (d, PX[d])
need("DR74", "historically and continues to use a 52/53 week fiscal year ending on the last Sunday in the reporting period"), need("DR74", "Fiscal year 2014 contained 53 weeks.")
print("price checks:", pc, "off by more than 1.2%:", off_)

exec(compile(_sub(_src10[_src10.index('if "--check" in sys.argv:'):], ("checklist_2010.json", "checklist_2014.json")), "gen_de_2010.py (write)", "exec"))
