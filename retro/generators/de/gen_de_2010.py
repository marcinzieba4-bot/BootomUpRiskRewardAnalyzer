#!/usr/bin/env python3
"""
Extend retro/facts/DE.json (Deere & Company, NYSE: DE, CIK 315189) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "DE 2010-2013"). The readers (sec(), row(), need(), num(), prices()) are gen_de.py's own, taken from its source.

    python3 retro/tools/edgar.py index 315189 DIR             # and gen_de.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2006-11-01 --to 2014-01-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q
    python3 -I retro/generators/de/gen_de_2010.py DIR         # -> retro/facts/DE.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut to gen_de.py's own facts; the cut sheet must have BASE_SHA, the hash of the one gen_de.py writes. To rebuild
from nothing, run gen_de.py, then this file. Every figure is read from its own row by label. Asserted: the divisions add to equipment net sales and,
with financial services and other revenues, to net sales and revenues; each year-ago quarter equals that quarter's own release; the quarters add to
the year; each full year agrees between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

EPS history: as before, GAAP continuing operations, but a year whose one-offs the company takes out in a per-share figure of its own uses that
figure (the ACN rule). Beside 2001 and 2002 these are 2006 ($6.47 before the split) and 2009 ($2.84), printed in the slides filed as Exhibit 99.3 of
the Q4 FY2006 and Q4 FY2009 releases' 8-Ks. The 2008-2009 models were built without them: the builder applies them from HIST_FROM on.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_de.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_de.py (constants)", "exec"))
RANGE_START, RANGE_END, HIST_FROM = "2010-01-01", "2013-12-31", "2010-01-01"
BASE_SHA = "e70f7bfebd972f9a952bb5cfd8b3653970365e8713c8d07a3b1500a4e4ce0ea7"
R8, S8 = "results (8-K, Exhibit 99.1)", "results slides (8-K, Exhibit 99.3)"
SRC = {
    "DR29": ("0001104659-06-076798", "eightk", f"Q4 and full-year FY2006 {S8}", "2006 EPS without special items", "99.3"),
    "DR30": ("0001104659-09-066992", "eightk", f"Q4 and full-year FY2009 {S8}", "2009 EPS without the goodwill impairment and voluntary separations", "99.3"),
    "DR31": ("0001104659-10-007504", "eightk", f"Q1 FY2010 {R8}", "the Q1 FY2010 print and the outlook", "99.1"),
    "DR32": ("0001104659-10-016494", "eightk", "effect of the health care act (8-K)", "a tax charge outside the company's net income outlook"),
    "DR33": ("0001104659-10-029461", "eightk", f"Q2 FY2010 {R8}", "the Q2 FY2010 print and the outlook", "99.1"),
    "DR34": ("0001104659-10-030918", "eightk", "dividend increase (8-K)", "the quarterly dividend of 30 cents"),
    "DR35": ("0001104659-10-044920", "eightk", f"Q3 FY2010 {R8}", "the Q3 FY2010 print and the outlook", "99.1"),
    "DR36": ("0001104659-10-046675", "eightk", "agreement to sell the wind energy business (8-K)", "a charge outside the company's fourth-quarter forecast"),
    "DR37": ("0001104659-10-059901", "eightk", f"Q4 and full-year FY2010 {R8}", "the Q4 FY2010 print, the FY2010 figures and the FY2011 outlook", "99.1"),
    "DR38": ("0001104659-10-060636", "eightk", "dividend increase (8-K)", "the quarterly dividend of 35 cents"),
    "DR39": ("0001104659-10-063219", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: 2001-2010; the business and demand sentences"),
    "DR40": ("0001104659-11-007707", "eightk", f"Q1 FY2011 {R8}", "the Q1 FY2011 print and the outlook", "99.1"),
    "DR41": ("0001104659-11-029784", "eightk", f"Q2 FY2011 {R8}", "the Q2 FY2011 print and the outlook", "99.1"),
    "DR42": ("0001104659-11-030968", "eightk", "dividend increase (8-K)", "the quarterly dividend of 41 cents"),
    "DR43": ("0001104659-11-047329", "eightk", f"Q3 FY2011 {R8}", "the Q3 FY2011 print and the outlook", "99.1"),
    "DR44": ("0001104659-11-065920", "eightk", f"Q4 and full-year FY2011 {R8}", "the Q4 FY2011 print, the FY2011 figures and the FY2012 outlook", "99.1"),
    "DR45": ("0001104659-11-070023", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: 2002-2011; the business and demand sentences"),
    "DR46": ("0001104659-12-009955", "eightk", f"Q1 FY2012 {R8}", "the Q1 FY2012 print and the outlook", "99.1"),
    "DR47": ("0001104659-12-014372", "eightk", "dividend increase (8-K)", "the quarterly dividend of 46 cents"),
    "DR48": ("0001104659-12-037687", "eightk", f"Q2 FY2012 {R8}", "the Q2 FY2012 print and the outlook", "99.1"),
    "DR49": ("0001104659-12-058032", "eightk", f"Q3 FY2012 {R8}", "the Q3 FY2012 print and the outlook", "99.1"),
    "DR50": ("0001104659-12-079457", "eightk", f"Q4 and full-year FY2012 {R8}", "the Q4 FY2012 print, the FY2012 figures and the FY2013 outlook", "99.1"),
    "DR51": ("0001104659-12-079457", "eightk", f"Q4 and full-year FY2012 {S8}", "the currency effect in the Q1 FY2013 sales outlook", "99.3"),
    "DR52": ("0001104659-12-084558", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: 2003-2012; the business and demand sentences"),
    "DR53": ("0001104659-13-009935", "eightk", f"Q1 FY2013 {R8}", "the Q1 FY2013 print and the outlook", "99.1"),
    "DR54": ("0001104659-13-009935", "eightk", f"Q1 FY2013 {S8}", "the currency effect in the Q2 FY2013 sales outlook", "99.3"),
    "DR55": ("0001104659-13-014697", "eightk", "dividend increase (8-K)", "the quarterly dividend of 51 cents"),
    "DR56": ("0001104659-13-041703", "eightk", f"Q2 FY2013 {R8}", "the Q2 FY2013 print and the outlook", "99.1"),
    "DR57": ("0001104659-13-063636", "eightk", f"Q3 FY2013 {R8}", "the Q3 FY2013 print and the outlook", "99.1"),
    "DR58": ("0001104659-13-078165", "eightk", "agreement to sell 60 percent of John Deere Landscapes (8-K)", "a sale announced after the outlook"),
    "DR59": ("0001104659-13-085905", "eightk", f"Q4 and full-year FY2013 {R8}", "the Q4 FY2013 print, the FY2013 figures and the FY2014 outlook", "99.1"),
    "DR60": ("0001104659-13-088267", "eightk", "share repurchase authorization (8-K)", "a repurchase programme of $8 billion"),
    "DR61": ("0001104659-13-090354", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage: 2004-2013; the business and demand sentences"),
    "DR62": ("0001104659-13-091878", "eightk", "partial sale of the landscapes business completed (8-K)", "the closing of the sale"),
}
exec(compile(_part("ROWS_FILE = {", "PX = prices()"), "gen_de.py (readers)", "exec"))


def load(sid):
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        pat = f"EX-{SRC[sid][4]}__*.rows.txt" if SRC[sid][4:] else {"tenk": "10-K__*.rows.txt", "eightk": "8-K__*.rows.txt"}[folder]
        fs = glob.glob(os.path.join(DIR, folder, acc, pat))
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if int(k[2:]) <= 28}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "notes"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
sheet.pop("history_company_eps", None)
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_de.py's sheet"

for sid, (acc, folder, title, supports, *ex) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert day <= RANGE_END and (day >= RANGE_START or sid in ("DR29", "DR30"))
    doc = os.path.basename(FILE[load(sid)]).split("__")[1].replace(".rows.txt", ".htm") if ex == ["99.3"] else r[4]
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Deere & Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/315189/{acc.replace('-', '')}/{doc}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the company's own per-share figures without one-offs, printed in the slides ──
need("DR29", "Income from continuing operations 1,453.2 6.16 Other special items: Expenses related to tender offer for debt securities 44.2 0.19 Expenses related to Woodstock factory closing 27.6 0.12 "
             "Income from continuing operations, excluding special items $1,525.0 $6.47")
need("DR30", "Net income / (loss), as reported $ (222.8) $ (0.53) $ 873.5 $ 2.06 Expenses related to: Goodwill impairment 274.2 0.65 274.2 0.65 Voluntary employee-separation program 47.6 0.11 57.6 0.13 "
             "Net income, as adjusted $ 99.0 $ 0.23 $ 1,205.3 $ 2.84")
NEW_CO = {"2006": {"printed": 6.47, "source": "DR29", "divided_by": f_("DR29"), "gaap": 3.08, "gaap_net": 3.59, "gaap_source": "DR28", "gaap_in_that_filing": 6.16,
                   "basis": "income from continuing operations without special items, as the company published it"},
          "2009": {"printed": 2.84, "source": "DR30", "divided_by": f_("DR30"), "gaap": 2.06, "gaap_net": 2.06, "gaap_source": "DR28", "gaap_in_that_filing": 2.06,
                   "basis": "net income without the goodwill impairment and voluntary separations, as the company published it"}}
CO_TXT = {"2001": "2001 ($0.32; $(0.18) with them)", "2002": "2002 ($0.755; $0.61)", "2006": "2006 ($3.235; $3.08)", "2009": "2009 ($2.84; $2.06)"}
v28 = sheet["history_vintages"][-1]
assert v28["sources"][0] == "DR28" and all(v28["eps_detail"][y]["gaap"] == d["gaap"] and v28["eps_detail"][y]["gaap_net"] == d["gaap_net"] for y, d in NEW_CO.items())


def normalization(years):
    c = [CO_TXT[y] for y in CO_TXT if y in years]
    return ("GAAP diluted EPS from continuing operations, but " + ", ".join(c[:-1]) + " and " + c[-1] + " are the company's own figures without special items, "
            "those printed before the 2-for-1 split of December 2007 halved")


co_sources = lambda de: sorted({de[y]["source"] for y in CO_TXT if y in de}, key=lambda s: int(s[2:]))
# the FY2009 vintage from HIST_FROM on: the two figures replace the GAAP ones (the 2008-2009 models keep the vintage as it stands)
sheet["history_company_eps"] = {"applied_from": HIST_FROM, "vintage": "DR28", "eps_detail": NEW_CO, "normalization": normalization(v28["eps_normalized"]),
                                "sources": ["DR28"] + co_sources({**v28["eps_detail"], **NEW_CO})}

# ── outlooks: (next quarter, growth or (low, high), currency points or None), (year's growth, currency), the year's net income in $M or None ──
RELEASES = [("Q1 FY10", "DR31"), ("Q2 FY10", "DR33"), ("Q3 FY10", "DR35"), ("Q4 FY10", "DR37"), ("Q1 FY11", "DR40"), ("Q2 FY11", "DR41"), ("Q3 FY11", "DR43"), ("Q4 FY11", "DR44"),
            ("Q1 FY12", "DR46"), ("Q2 FY12", "DR48"), ("Q3 FY12", "DR49"), ("Q4 FY12", "DR50"), ("Q1 FY13", "DR53"), ("Q2 FY13", "DR56"), ("Q3 FY13", "DR57"), ("Q4 FY13", "DR59")]
NI = "net income attributable to Deere & Company is anticipated to be"
G = {
    "DR31": (2010, ("Q2 FY10", (4, 6), 5), ((6, 8), 3), 1300, ["Company equipment sales are projected to be up 6 to 8 percent for fiscal 2010 and up 4 to 6 percent for the second quarter compared with the same periods a year ago.",
             "Included is a favorable currency-translation impact of about 3 percent for the year and about 5 percent for the quarter.", f"For the full year, {NI} approximately $1.3 billion."]),
    "DR33": (2010, ("Q3 FY10", (21, 23), 2), ((11, 13), 3), 1600, ["Company equipment sales are projected to be up 11 to 13 percent for fiscal 2010 and up 21 to 23 percent for the third quarter compared with the same periods a year ago.",
             "Included is a favorable currency-translation impact of about 3 percent for the year and about 2 percent for the quarter.", f"For the full year, {NI} approximately $1.6 billion.",
             "This amount includes the tax charge of approximately $130 million related to U.S. health-care legislation."]),
    "DR35": (2010, ("Q4 FY10", 32, -1), (12, 2), None, ["Company equipment sales are projected to be up about 12 percent for fiscal 2010 and up about 32 percent for the fourth quarter",
             "Included are a favorable currency-translation impact of about 2 percent for the year and an unfavorable impact of about 1 percent for the quarter.", f"For the fourth quarter, {NI} approximately $375 million."]),
    "DR37": (2011, ("Q1 FY11", 34, -2), ((10, 12), -1), 2100, ["Company equipment sales are projected to be up 10 to 12 percent for fiscal 2011 and up about 34 percent for the first quarter compared with the same periods of the previous year.",
             "Included is an unfavorable currency-translation impact of about 1 percent for the year and about 2 percent for the quarter.", "Net income attributable to Deere & Company is anticipated to be approximately $2.1 billion for the full year."]),
    "DR40": (2011, ("Q2 FY11", 25, 2), ((18, 20), 2), 2500, ["Company equipment sales now are projected to be up 18 to 20 percent for fiscal 2011 and up about 25 percent for the second quarter compared with the same periods of the previous year.",
             "Included is a favorable currency-translation impact of about 2 percent for the year and the quarter.", "Net income attributable to Deere & Company is anticipated to be approximately $2.5 billion for the full year."]),
    "DR41": (2011, ("Q3 FY11", 20, 6), ((21, 23), 3), 2650, ["Company equipment sales are projected to be up 21 to 23 percent for fiscal 2011 and up about 20 percent for the third quarter compared with the same periods a year ago.",
             "Included is a favorable currency-translation impact of about 3 percent for the year and about 6 percent for the quarter.", f"For the full year, {NI} about $2.650 billion."]),
    "DR43": (2011, ("Q4 FY11", 20, 4), (25, 4), 2700, ["Company equipment sales are projected to be up about 25 percent for fiscal 2011 and up about 20 percent for the fourth quarter compared with the same periods a year ago.",
             "Included is a favorable currency-translation impact of about 4 percent for both periods.", f"For the full year, {NI} approximately $2.7 billion."]),
    "DR44": (2012, ("Q1 FY12", (16, 18), 3), (15, 1), 3200, ["Company equipment sales are projected to increase about 15 percent for the year and to be up 16 to 18 percent for the first quarter compared with the same periods of 2011.",
             "Included is a favorable currency-translation impact of about 3 percent for the quarter and about 1 percent for the year.", f"For the full year, {NI} approximately $3.2 billion."]),
    "DR46": (2012, ("Q2 FY12", 15, -3), (15, -3), 3275, ["Company equipment sales are projected to be up about 15 percent for fiscal 2012 and for the second quarter compared with the same periods of the previous year.",
             "Included is an unfavorable currency-translation impact of about 3 percent for the year and the second quarter.", f"For the full year, {NI} approximately $3.275 billion."]),
    "DR48": (2012, ("Q3 FY12", 25, -4), (15, -3), 3350, ["Company equipment sales are projected to increase by about 15 percent for fiscal 2012 and by about 25 percent for the third quarter compared with the same periods a year ago.",
             "Included is an unfavorable currency-translation impact of about 3 percent for the year and 4 percent for the third quarter.", f"For the full year, {NI} about $3.350 billion."]),
    "DR49": (2012, ("Q4 FY12", 13, -4), (13, -3), 3100, ["Company equipment sales are projected to increase by about 13 percent for both fiscal 2012 and the fourth quarter compared with the same periods a year ago.",
             "Included is an unfavorable currency-translation impact of about 3 percent for the year and about 4 percent for the fourth quarter.", f"For the full year, {NI} about $3.1 billion."]),
    "DR50": (2013, ("Q1 FY13", 10, -1), (5, None), 3200, ["Company equipment sales are projected to increase by about 5 percent for full year 2013 and to be up about 10 percent for the first quarter compared with the same periods of 2012.",
             f"For fiscal 2013, {NI} about $3.2 billion."]),
    "DR53": (2013, ("Q2 FY13", 4, -1), (6, None), 3300, ["Company equipment sales are projected to be up about 6 percent for fiscal 2013 and up about 4 percent for the second quarter compared with the same periods of 2012.",
             f"For the full year, {NI} approximately $3.3 billion."]),
    "DR56": (2013, ("Q3 FY13", 3, None), (5, -1), 3300, ["Company equipment sales are projected to increase by about 5 percent for fiscal 2013 and by about 3 percent for the third quarter compared with the same periods a year ago.",
             "Included is an unfavorable currency-translation impact of about 1 percent for the year.", f"For the full year, {NI} about $3.3 billion."]),
    "DR57": (2013, ("Q4 FY13", -5, None), (5, -1), 3450, ["Company equipment sales are projected to be up about 5 percent for fiscal 2013 and to decrease by about 5 percent for the fourth quarter compared with the year-ago periods.",
             "Included is an unfavorable currency-translation impact of about 1 percent for the year.", f"For the full year, {NI} about $3.45 billion."]),
    "DR59": (2014, ("Q1 FY14", -2, None), (-3, None), 3300, ["Company equipment sales are projected to decrease about 3 percent for fiscal 2014 and be down about 2 percent for the first quarter compared with year-ago periods.",
             f"For fiscal 2014, {NI} about $3.3 billion.", "The outlook contemplates the sale of 60 percent of John Deere Landscapes operations, as previously announced."])}
# a currency effect that the release leaves out and the slides of the same 8-K state
CUR = {"DR50": ("DR51", "First Quarter 2013 Forecast Net sales: Up ~ 10% vs. Q1 2012 Price realization: ~ +4 points Currency translation: ~ (1) point"),
       "DR53": ("DR54", "Second Quarter 2013 Forecast Net sales: Up ~ 4% vs. Q2 2012 Price realization: ~ +2 points Currency translation: ~ (1) point")}

# ── prints ──
ITEMS = {s: "none listed" for _, s in RELEASES}
ITEMS.update({
    "DR33": "a tax charge of $129.5M ($0.30 a share) for U.S. health care legislation is in the quarter's net income, below the pretax line; without it the company states $1.58 a share",
    "DR37": "a goodwill charge and the write-down of wind energy assets held for sale are in the quarter; the year-ago one held $364.8M pretax of goodwill impairment and voluntary separations",
    "DR41": "none listed for the quarter; the year-ago one held a tax charge of $129.5M for U.S. health care legislation",
    "DR50": "a goodwill impairment of the John Deere Water reporting unit is in the quarter ($33.4M in the year's cash flow statement)",
    "DR57": "an impairment of long-lived assets of John Deere Water is in the quarter ($50.4M in the nine months' cash flow statement)",
    "DR59": "a write-down of John Deere Landscapes to realizable value and an impairment of John Deere Water's long-lived assets are in the quarter"})
for s, w in (("DR33", "Without this item, earnings for the quarter would have been $677.0 million, or $1.58 per share."), ("DR33", "Affecting second quarter results was a tax charge of $129.5 million, or $0.30 per share"),
             ("DR37", "Partially offsetting these items was a write-down of wind energy assets held for sale to fair value."), ("DR37", "Goodwill impairment charges | 27.2 | 289.2"), ("DR37", "These charges totaled $364.8 million pretax"),
             ("DR41", "excluding a tax charge of $129.5 million, or $0.30 per share"), ("DR50", "a goodwill impairment charge related to the company’s John Deere Water reporting unit"), ("DR50", "Goodwill impairment charge | 33.4"),
             ("DR57", "an impairment charge for long-lived assets related to John Deere Water operations"), ("DR57", "Impairment charges | 50.4"),
             ("DR59", "a charge to write down John Deere Landscapes operations to realizable value and an impairment charge for long-lived assets related to John Deere Water")):
    need(s, w)


def outlook_sentence(sid):
    """The release's sentence on industry sales of farm machinery in the United States and Canada, under 'Market Conditions & Outlook' (a rule, not a pick)."""
    t = TXT[load(sid)]
    t = t[t.index("Market Conditions & Outlook"):].replace("U.S.", "U@S@")
    s = next(s for s in re.split(r"(?<=[a-z\d]\.) (?=[A-Z])", t) if re.search(r"(?:United States|U@S@) and Canada", s) and re.search(r"(?:farm|agricultural)[ -]machinery", s))
    return need(sid, re.sub(r"^.*Deere Announces \w+-Quarter Earnings \| \d+ ", "", s.replace("U@S@", "U.S.")))


QEND = {1: "January 31", 2: "April 30", 3: "July 31", 4: "October 31"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
D_ = r"^(?:DEERE & COMPANY )?"
STM, BAL, CFS = D_ + "STATEMENT OF CONSOLIDATED INCOME", D_ + "CONDENSED CONSOLIDATED BALANCE SHEET", D_ + "STATEMENT OF CONSOLIDATED CASH FLOWS"
DILQ = r"(?:Net income(?: \(loss\))? ?[-–—] ?diluted|Diluted)"
PT = r"Income (?:\([Ll]oss\) )?of Consolidated Group before Income Taxes"
by = {p["quarter"]: p for p in sheet["prints"]}
out = []
for qn, sid in RELEASES:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    s = sec(sid, rf"^{QN[q]} Quarter (?:and )?{fy} Press Release", 0, STM)
    n = 2 if q == 1 else 4                         # the quarter and the year-ago one, then the year to date
    P = r"^Operating profit"
    AG, CF, F = r"Agriculture and turf(?: net sales)? ?\*{0,4}", r"Construction and forestry(?: net sales)? ?\*{0,4}", ("Financial services" if fy >= 2011 else "Credit revenues") + r" ?\*?"
    ag, cf, ns = row(s, AG, n), row(s, CF, n), row(s, r"Total net sales ?\*?", n)
    cr, ot, rv = row(s, F, n), row(s, "Other revenues", n), row(s, r"Total net sales and revenues ?\*?", n)
    assert all(abs(ag[i] + cf[i] - ns[i]) <= 1 and abs(ns[i] + cr[i] + ot[i] - rv[i]) <= 1 for i in range(n)), (qn, "divisions")
    eo = [row(s, x, 2, P) for x in (AG, CF)]
    eop = [eo[0][i] + eo[1][i] for i in (0, 1)]
    st = sec(sid, STM, 0, STM + "|" + BAL[1:])
    tot, pt = row(st, "Total", 2), row(st, PT, 2)
    assert all(abs(tot[i] - rv[i]) <= 1 for i in (0, 1)), (qn, tot, rv)
    ep, sh = row(st, DILQ, 2, "^Per Share Data"), row(st, "Diluted", 1, r"^Average Shares Outstanding")[0]
    b, e = sec(sid, BAL, 0, CFS), sec(sid, r"CONDENSED BALANCE SHEET", 0)
    k_ = 2 if q == 4 else 3                        # columns a side: the quarter-end first

    def equip(lab):                                 # equipment operations = consolidated less financial services (a blank cell leaves no column in the row)
        l = next(l for l in ROWS[sid][e[1]:e[2]] if norm(l).startswith(lab + " |"))
        v = [num(norm(c)) for c in l.split(" | ")[1:] if is_num(norm(c))]
        assert k_ <= len(v) <= 2 * k_, (qn, lab, v)
        need(sid, l)
        d = round(row(b, lab, 1)[0] - v[-k_], 1)
        assert abs(d - (v[0] if len(v) == 2 * k_ else d)) < 0.11, (qn, lab, d, v)
        return d

    sec_ = row(b, "Short-term securitization borrowings", 1)[0] if any(norm(l).startswith("Short-term securitization borrowings |") for l in ROWS[sid][b[1]:b[2]]) else 0.0
    debt, cash = equip("Short-term borrowings") + equip("Long-term borrowings"), equip("Cash and cash equivalents") + equip("Marketable securities")
    fs = row(b, "Short-term borrowings", 1)[0] + sec_ + row(b, "Long-term borrowings", 1)[0] - debt
    c = sec(sid, CFS, 0)
    cx, bb = row(c, "Purchases of property and equipment", 2), row(c, "Repurchases of common stock", 1)[0]
    per = {1: qn, 2: f"the first six months of FY{fy % 100:02d}", 3: f"the first nine months of FY{fy % 100:02d}", 4: f"FY{fy % 100:02d}"}[q]
    m = lambda x, r: x / r * 100
    raw = {"ag_m": ag[0], "ag_prior_m": ag[1], "cf_m": cf[0], "cf_prior_m": cf[1], "ns_m": ns[0], "ns_prior_m": ns[1], "eop_m": eop[0], "eop_prior_m": eop[1],
           "rev_m": tot[0], "rev_prior_m": tot[1], "pt_m": pt[0], "pt_prior_m": pt[1]}
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "ag_label": "Agriculture and turf", "sales_b": r4(ns[0] / 1000), "sales_pct": pct(ns[1], ns[0]), "ag_pct": pct(ag[1], ag[0]), "cf_pct": pct(cf[1], cf[0]),
         "eop_margin": round(m(eop[0], ns[0]), 2), "eop_margin_bp": round((m(eop[0], ns[0]) - m(eop[1], ns[1])) * 100 + 0.0, 1),
         "pt_margin": round(m(pt[0], tot[0]), 2), "pt_margin_bp": round((m(pt[0], tot[0]) - m(pt[1], tot[1])) * 100 + 0.0, 1),
         "rev_b": r4(rv[0] / 1000), "rev_pct": pct(rv[1], rv[0]),
         "eps_q": ep[0], "eps_q_prior": ep[1], "eps_printed": ep, "per_share_divided_by": 1, "diluted_shares_m": sh, "diluted_shares_printed_m": sh,
         "items_note": ITEMS[sid], "net_debt_m": round(debt - cash, 1), "fs_debt_m": round(fs, 1), "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"purchases of property and equipment ${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "buyback_note": f"${abs(bb):,.0f}M of common stock repurchased in {per}",
         "outlook": outlook_sentence(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by[f"Q{q} FY{fy % 100 - 1:02d}"]          # each year-ago quarter is that quarter's own release
    a = ago["raw"]                                # (2009's pretax income by up to $0.5M under the noncontrolling interests standard of fiscal 2010)
    assert a["ns_m"] == ns[1] and a["cf_m"] == cf[1] and ns[1] - cf[1] == ag[1] and abs(a["rev_m"] - tot[1]) < 0.06 and abs(a["pt_m"] - pt[1]) < (0.6 if fy == 2010 else 0.06) and abs(a["eop_m"] - eop[1]) <= 1, (qn, a, raw)
    assert abs(ago["eps_q"] - ep[1]) < 0.0051, (qn, ago["eps_q"], ep)
    if q == 4:
        y = sec(sid, STM, 1)
        yt, yp, yx = row(y, "Total", 2), row(y, PT, 2), row(y, r"Provision for income taxes", 2)
        ye, ys = row(y, DILQ, 2, "^Per Share Data")[0], row(y, "Diluted", 2, r"^Average Shares Outstanding")
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3 and abs(sum(x["raw"]["ns_m"] for x in ytd) + ns[0] - ns[2]) <= 2 and abs(sum(x["raw"]["rev_m"] for x in ytd) + tot[0] - yt[0]) < 0.3, (qn, "quarters")
        gr = [[AG_N, v[2], pct(v[3], v[2])] for AG_N, v in (("Agriculture and turf", ag), ("Construction and forestry", cf), ("Financial services" if fy >= 2011 else "Credit", cr), ("Other", ot))]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye, "revenue_usd_b": r4(rv[2] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(rv[3], rv[2]),
                          "equipment_sales_b": r4(ns[2] / 1000), "pretax_margin": round(yp[0] / yt[0] * 100, 2), "pretax_margin_note": f"income of the consolidated group before income taxes, ${yp[0]:,.0f}M on ${yt[0]:,.0f}M of net sales and revenues",
                          "tax_rate": r4(yx[0] / yp[0]), "tax_note": f"${yx[0]:,.0f}M on the same income", "groups": gr, "groups_basis": f"FY{fy % 100:02d} net sales and revenues by line, $M ({sid})"}
    by[qn] = p
    out.append(p)
    gy, (nq, g, x), (yg, yx_), ni, words = G[sid]
    mid = lambda v: (v[0] + v[1]) // 2 if isinstance(v, tuple) else v
    assert all(not isinstance(v, tuple) or sum(v) % 2 == 0 for v in (g, yg))
    gd = {"published": pub(sid), "source": sid, "doc": f"{qn} release", "fy": gy, "next_q": nq, "q_sales_pct": mid(g), "q_currency_pp": x, "q_sales_lc": mid(g) - (x or 0),
          "fy_sales_pct": mid(yg), "fy_currency_pp": yx_, "ni_m": ni, "shares_m": sh, "eps": None if ni is None else round(ni / sh, 3), "quotes": [need(sid, w) for w in words]}
    if isinstance(g, tuple):
        gd["q_sales_range"] = list(g)
    if isinstance(yg, tuple):
        gd["fy_sales_range"] = list(yg)
    if sid in CUR:
        gd["currency_source"] = CUR[sid][0]
        gd["currency_quote"] = need(*CUR[sid])
    elif x is None:                                  # neither the release nor its slides give one for the quarter
        assert not re.search(r"quarter[^.]{0,80}currency|currency[^.]{0,120}quarter\.", " ".join(words))
    sheet["guides"].append(gd)
sheet["prints"] += out

# ── dividends and notes shown until the next release ──
for sid, d, w in (("DR34", 0.30, "declared a dividend payment of $.30 a share on common stock"), ("DR38", 0.35, "today increased the company’s dividend to $.35 a share on common stock."),
                  ("DR42", 0.41, "has approved an increase of the company’s dividend to $.41 a share on common stock."), ("DR47", 0.46, "has approved an increase of the company’s dividend to $.46 a share on common stock."),
                  ("DR55", 0.51, "has approved an increase of the company’s dividend to $.51 a share on common stock.")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": d, "printed": d, "divided_by": 1, "quote": need(sid, w), "note": f"${d:.2f} a quarter"})
need("DR59", "Dividends declared | .51 | .46 | 1.99 | 1.79")
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "quarter", "text": t, "quote": need(s, w)} for s, t, w in (
    ("DR32", "after the outlook, a tax charge for U.S. health care legislation", "As a result, the Company’s tax expenses are expected to be about $150 million higher, primarily in the second quarter."),
    ("DR36", "after the outlook, an after-tax charge of about $25M on the sale of the wind energy business", "The charge was not reflected in Deere’s fourth quarter earnings forecast of approximately $375 million that was announced August 18th."),
    ("DR58", "after the outlook, the sale of a majority of John Deere Landscapes", "On October 26, 2013, Deere entered into an Investment Agreement (“Agreement”) with CD&R Landscapes Bidco, Inc."),
    ("DR60", "after the outlook, more share repurchases", "today authorized the repurchase of up to $8 billion of additional common stock."),
    ("DR62", "after the outlook, the landscapes sale completed", "has completed its sale of a majority interest in its landscapes business to the private equity investment firm of Clayton, Dubilier & Rice, LLC."))]
need("DR36", "will result in an after-tax charge of approximately $25 million in its fourth quarter results.")

# ── vintages: each 10-K's own ten-year table ──
FARM = "Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and %s policies, including the amount and timing of government payments."
WORLD = "All of the company’s businesses and its reported results are affected by general economic conditions in the global markets in which the company operates"
ITEM = {   # listed one-offs after tax against the year's income, and the reported income neither under half nor over double the income without them
    "2008": ("DR20", -31, 2053, "the closing of the Welland factory"),
    "2010": ("DR39", -179.5, 1865, "the tax charge for health care legislation ($129.5M), a goodwill charge ($25M) and the wind energy write-down (about $25M)"),
    "2012": ("DR52", -31, 3065, "a goodwill impairment"), "2013": ("DR61", -96, 3537, "impairments of the water ($51M) and landscapes ($45M, before tax) operations")}
need("DR39", "In the fourth quarter of 2010 and 2009, the company recorded a non-cash pretax charge in cost of sales of $27 million ($25 million after-tax) and $289 million ($274 million after-tax), respectively.")
need("DR52", "$33 million pretax, or $31 million after-tax"), need("DR61", "$57 million pretax, or $51 million after-tax"), need("DR61", "Asset impairment | (45)")
CONT = r"Income (?:\(loss\) )?per share from continuing operations ?[–—-] ?basic\*?"
for y, (_, c_, i_, _) in ITEM.items():
    assert 0.5 < i_ / (i_ - c_) < 2, (y, i_ / (i_ - c_))
for sid, y in (("DR39", 2010), ("DR45", 2011), ("DR52", 2012), ("DR61", 2013)):
    s = sec(sid, r"^SELECTED FINANCIAL DATA$", -1)
    assert [int(num(c_)) for c_ in ROWS[sid][s[1] + 2].split(" | ")] == list(range(y, y - 10, -1))
    DIL = r"[–—-] ?diluted\*?"
    rev, nsa = row(s, "Net sales and revenues", 10), row(s, "Net sales", 10)
    eps, net = row(s, DIL, 10, CONT), row(s, DIL, 10, r"^Net income (?:\(loss\) )?per share ?[–—-] ?basic")
    sh, inc = row(s, DIL, 10, r"^Average number of common shares outstanding"), row(s, r"Income (?:\(loss\) )?from continuing operations(?:\*| attributable to Deere & Company)", 10)
    v0 = sheet["history_vintages"][-1]
    H = {"eps_normalized": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "eps_detail": {}, "shares_detail": {}}
    for i in range(9, -1, -1):
        k = str(y - i)
        co = NEW_CO.get(k) or (v28["eps_detail"][k] if k in ("2001", "2002") else None)
        d = {**co, "gaap": eps[i], "gaap_net": net[i], "gaap_source": sid} if co else {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "gaap_net": net[i], "gaap_source": sid, "basis": "GAAP"}
        assert not co or eps[i] == co["gaap"], (sid, k, eps[i])
        H["eps_detail"][k], H["eps_normalized"][k] = d, r4(d["printed"] / d["divided_by"])
        H["revenue_usd_b"][k], H["diluted_shares_m"][k] = r4(rev[i] / 1000), sh[i]
        H["shares_detail"][k] = {"printed_m": sh[i], "source": sid, "times": 1}
        if k in v28["eps_detail"]:                   # no year already in the sheet is restated
            assert v28["revenue_usd_b"][k] == H["revenue_usd_b"][k] and v28["eps_detail"][k]["gaap"] == eps[i] and v28["diluted_shares_m"][k] == sh[i], (sid, k, "restated")
        if k in v0["eps_detail"]:
            assert v0["revenue_usd_b"][k] == H["revenue_usd_b"][k] and v0["eps_detail"][k]["gaap"] == eps[i], (sid, k, "restated")
    assert sh[0] > 0 and min(H["eps_normalized"].values()) > 0
    i_ = sec(sid, r"^STATEMENT OF CONSOLIDATED INCOME", 0)
    pt, tx, rvv = row(i_, PT, 3), row(i_, "Provision for income taxes", 3), row(i_, "Total", 3)
    u = sec(sid, r"^Unaffiliated customers:", 0)
    ns = row(u, "Total net sales", 3)
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    fin = [("Credit", "Credit revenues"), ("Other", r"Other revenues\*?")] if y == 2010 else [("Financial services", r"Financial services revenues\*?"), ("Other", r"Other revenues\*{0,2}")]
    gr = [(n, row(u, lab, 3)) for n, lab in [("Agriculture and turf", r"Agriculture and turf net sales\*{0,3}"), ("Construction and forestry", "Construction and forestry net sales")] + fin]
    assert abs(sum(v[0] for _, v in gr) - rev[0]) <= 1 and ns[0] == nsa[0], (sid, gr)
    groups = [[n, v[0], pct(v[1], v[0])] for n, v in gr]
    # the full year of a Q4 release is the 10-K's that follows
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and eps[0] == a["eps_normalized"] and sh[0] == a["diluted_shares_m"] and r4(ns[0] / 1000) == a["equipment_sales_b"] and groups == a["groups"], (sid, a, groups)
    assert round(pt[0] / rvv[0] * 100, 2) == a["pretax_margin"] and r4(tx[0] / pt[0]) == a["tax_rate"], sid
    for k, x in ITEM.items():
        if y - 10 < int(k) <= y:
            assert inc[y - int(k)] == x[2], (sid, k, inc)
    assert not re.search(r"\bcyclical", TXT[sid], re.I) and not re.search(r"(?i)\bcloud", TXT[sid]), (sid, "cyclical or cloud")
    ws = [need(sid, FARM % ("government" if y == 2013 else "governmental")), need(sid, WORLD)]
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + co_sources(H["eps_detail"]), "fy_label": f"FY{y % 100:02d}", "company": "Deere & Company", "exchange": "NYSE", "symbol": "DE",
           "business_line": "agricultural, turf and construction equipment, with a finance arm", **H, "equipment_sales_b": a["equipment_sales_b"], "normalization": normalization(H["eps_normalized"]),
           "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ITEM.items() if y - 10 < int(k) <= y},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"${tx[0]:,.0f}M on the same income ({sid})",
           "why": f"DURABLE: no 10-K read to date calls the business cyclical; the FY{y} Form 10-K says '{ws[0].rstrip('.')}' and '{ws[1]}'",
           "groups": groups, "groups_basis": f"FY{y % 100:02d} net sales and revenues by line, $M ({sid})"}
    if y >= 2011:                                    # CLOUD goes live on 2012-10-30: its reading rests on the 10-K then current
        vin["theme_reads"] = {"CLOUD": f"does not apply: the FY{y} 10-K does not contain the word 'cloud', and Deere sells none of the products in that scope"}
    sheet["history_vintages"].append(vin)
for k in ("history_vintages", "prints", "guides", "dividends", "notes"):
    assert [x["published"] for x in sheet[k]] == sorted(x["published"] for x in sheet[k]), k

# ── prices: the 10-Ks' quarterly highs and lows and year-end closes, against Yahoo's ──
pc, off_ = 0, []
for sid, years in (("DR39", (2010, 2009)), ("DR52", (2012, 2011)), ("DR61", (2013, 2012))):
    sx = sec(sid, r"^Common stock per share sales prices from New York Stock Exchange", 0)
    R_ = {n: [l for l in ROWS[sid][sx[1]:sx[1] + 12] if norm(l).startswith(n + " |")] for n in ("High", "Low")}
    for j, y in enumerate(years):
        hi, lo = ([num(c_) for c_ in need(sid, R_[n][j]).split(" | ")[1:5]] for n in ("High", "Low"))
        for i, (a_, b_) in enumerate(((f"{y-1}-11-01", f"{y}-01-31"), (f"{y}-02-01", f"{y}-04-30"), (f"{y}-05-01", f"{y}-07-31"), (f"{y}-08-01", f"{y}-10-31"))):
            ds_ = [d for d in DAYS if a_ <= d <= b_]
            for v, w in ((hi[i], (max(PX[d][0] for d in ds_), max(PX[d][2] for d in ds_))), (lo[i], (min(PX[d][1] for d in ds_), min(PX[d][2] for d in ds_)))):
                pc += 1
                if min(abs(v / x_ - 1) for x_ in w) > 0.012:
                    off_.append((y, i + 1, v, round(w[0], 2)))
for sid, d, v in (("DR39", "2010-10-29", "76.80"), ("DR45", "2011-10-31", "75.90"), ("DR52", "2012-10-31", "85.44"), ("DR61", "2013-10-31", "81.84")):
    need(sid, f"closing common stock price of ${v} per share")
    assert f"{PX[d][2]:.2f}" == v, (d, PX[d])
print("price checks:", pc, "off by more than 1.2%:", off_)

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
