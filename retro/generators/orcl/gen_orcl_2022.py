#!/usr/bin/env python3
"""
Extend retro/facts/ORCL.json (Oracle Corporation, CIK 1341439) with 2022-2026, asserting every 2008-2021 fact unchanged (retro/README.md,
"ORCL 2022-2026"). The readers (sec(), row(), need(), num(), prices()) are gen_orcl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1341439 DIR/f; python3 retro/tools/edgar.py index 777676 DIR/p
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --from 2021-12-10 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/orcl/gen_orcl_2022.py DIR     # -> retro/facts/ORCL.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_orcl_2018.py writes. To rebuild from
nothing, run gen_orcl.py, gen_orcl_2010.py, gen_orcl_2014.py, gen_orcl_2018.py, then this file. Every figure is read from its own row by label. Asserted: the
lines of revenue add to total revenues in every quarter and year; each year-ago quarter equals that quarter's own release, across the regrouping; the quarters
add to the year; each full year agrees between the release and the 10-K that follows; no 10-K restates a year; the one-off tests; every monthly average price of
the shares Oracle bought lies in that month's range. Only filings dated to 2026-12-18 are read.

The lines of revenue. From the Q1 FY26 release the statement reports cloud, software, hardware and services. The release's table of revenues by offering splits
software into software license and software support, and its fiscal 2025 columns prove the regrouping to the dollar: software license is the old license line, cloud
and software support are the old cloud services and license support. So signal 1 stays the license line and signal 2 the sum ('sup_parts'), both on the old scope.

Guides. The Q3 FY25 release expects a 15% increase in revenue in fiscal 2026; from the Q3 FY26 release a section gives the next quarter's total revenue growth in
constant currency, the year's revenue in dollars and non-GAAP EPS ('q_guide', 'fy_guides', 'eps_guide'). 'guide_words' holds what a release says of growth in
words, of a part of the business or of a later year; 'rpo_quote' its remaining performance obligations. The strings are listed by hand and asserted in the filing.

One-offs. Fiscal 2022 holds $4.7 billion of litigation charges and fiscal 2026 a $2.7 billion pre-tax gain on Ampere: both pass the test and stay in ('eps_item').
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_orcl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "c978c8e9364d9279876a571f1408320f5fdca42236b4666ee7d6db6802157866"
RES = "results (8-K)"
VIN = "the business, competition and cloud sentences"
SRC = {
    "OC105": ("0001564590-22-009640", "eightk", f"Q3 FY2022 {RES}", "the Q3 FY22 print"),
    "OC106": ("0001193125-22-169835", "eightk", "8-K on the completed purchase of Cerner", "the completed purchase of Cerner"),
    "OC107": ("0001564590-22-023099", "eightk", f"Q4 and full-year FY2022 {RES}", "the Q4 FY22 print and the fiscal 2022 figures"),
    "OC108": ("0001564590-22-023675", "tenk", "FY2022 Form 10-K", f"the FY2022 history vintage: fiscal 2020-2022; {VIN}"),
    "OC109": ("0001564590-22-031466", "eightk", f"Q1 FY2023 {RES}", "the Q1 FY23 print"),
    "OC110": ("0001564590-22-039236", "eightk", f"Q2 FY2023 {RES}", "the Q2 FY23 print"),
    "OC111": ("0001564590-23-003362", "eightk", f"Q3 FY2023 {RES}", "the Q3 FY23 print; the $0.40 quarterly dividend"),
    "OC112": ("0000950170-23-027490", "eightk", f"Q4 and full-year FY2023 {RES}", "the Q4 FY23 print and the fiscal 2023 figures"),
    "OC113": ("0000950170-23-028914", "tenk", "FY2023 Form 10-K", f"the FY2023 history vintage: fiscal 2021-2023; {VIN}"),
    "OC114": ("0000950170-23-047471", "eightk", f"Q1 FY2024 {RES}", "the Q1 FY24 print"),
    "OC115": ("0000950170-23-069410", "eightk", f"Q2 FY2024 {RES}", "the Q2 FY24 print"),
    "OC116": ("0000950170-24-029250", "eightk", f"Q3 FY2024 {RES}", "the Q3 FY24 print"),
    "OC117": ("0000950170-24-071916", "eightk", f"Q4 and full-year FY2024 {RES}", "the Q4 FY24 print and the fiscal 2024 figures"),
    "OC118": ("0000950170-24-075605", "tenk", "FY2024 Form 10-K", f"the FY2024 history vintage: fiscal 2022-2024; {VIN}"),
    "OC119": ("0000950170-24-104753", "eightk", f"Q1 FY2025 {RES}", "the Q1 FY25 print"),
    "OC120": ("0000950170-24-134537", "eightk", f"Q2 FY2025 {RES}", "the Q2 FY25 print"),
    "OC121": ("0000950170-25-036295", "eightk", f"Q3 FY2025 {RES}", "the Q3 FY25 print; the $0.50 quarterly dividend; the revenue guide for fiscal 2026"),
    "OC122": ("0000950170-25-084831", "eightk", f"Q4 and full-year FY2025 {RES}", "the Q4 FY25 print and the fiscal 2025 figures"),
    "OC123": ("0000950170-25-087926", "tenk", "FY2025 Form 10-K", f"the FY2025 history vintage: fiscal 2023-2025; {VIN}"),
    "OC124": ("0001193125-25-152035", "eightk", "8-K of June 30, 2025 (Item 7.01)", "a large cloud contract, display only"),
    "OC125": ("0001193125-25-199175", "eightk", f"Q1 FY2026 {RES}", "the Q1 FY26 print, the first with cloud and software lines"),
    "OC126": ("0001193125-25-314207", "eightk", f"Q2 FY2026 {RES}", "the Q2 FY26 print"),
    "OC127": ("0001193125-26-039344", "eightk", "8-K on the mandatory convertible preferred stock", "the preferred stock sold in February 2026"),
    "OC128": ("0001193125-26-100148", "eightk", f"Q3 FY2026 {RES}", "the Q3 FY26 print; the revenue guides for the next quarter and fiscal 2026 and 2027"),
    "OC129": ("0001193125-26-265848", "eightk", f"Q4 and full-year FY2026 {RES}", "the Q4 FY26 print and the fiscal 2026 figures"),
    "OC130": ("0001193125-26-277521", "tenk", "FY2026 Form 10-K", f"the FY2026 history vintage: fiscal 2024-2026; {VIN}"),
    "OC131": ("0001193125-26-387905", "eightk", f"Q1 FY2027 {RES}", "the Q1 FY27 print"),
    "OC132": ("0001193125-26-435853", "eightk", "8-K on the 2026 Investor Day (Item 7.01)", "the outlook to fiscal 2030, display only"),
    "OC133": ("0001193125-26-447507", "eightk", "8-K on the common stock and notes of November 2026", "the common stock sold in November 2026"),
    "OC134": ("0001193125-26-495937", "eightk", f"Q2 FY2027 {RES}", "the Q2 FY27 print"),
}
RELEASED = {"OC105": "March 10, 2022", "OC107": "June 13, 2022", "OC109": "September 12, 2022", "OC110": "December 12, 2022", "OC111": "March 9, 2023", "OC112": "June 12, 2023",
            "OC114": "September 11, 2023", "OC115": "December 11, 2023", "OC116": "March 11, 2024", "OC117": "June 11, 2024", "OC119": "September 9, 2024", "OC120": "December 9, 2024",
            "OC121": "March 10, 2025", "OC122": "June 11, 2025", "OC125": "September 9, 2025", "OC126": "December 10, 2025", "OC128": "March 10, 2026", "OC129": "June 10, 2026",
            "OC131": "September 10, 2026", "OC134": "December 14, 2026"}
EXHIBIT = {*RELEASED, "OC132"}      # read in exhibit 99.1
MAIN = {"eightk": "8-K__*.rows.txt", "tenk": "10-K__*.rows.txt"}
exec(compile(_part("TXT, ROWS, FILE, CHECK", "PX = prices()"), "gen_orcl.py (readers)", "exec"))


def load(sid):                                 # as gen_orcl.py's, for the forms read here
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, ACC[acc][1], folder, acc, "EX-99.1__*.rows.txt" if sid in EXHIBIT else MAIN[folder]))
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


CITY = lambda sid: "AUSTIN, Texas"


def first_quote(sid):
    """The first sentence the release quotes from an officer (gen_orcl.py's fixed rule); in a release that quotes none, its first sentence."""
    t = TXT[load(sid)]
    t = t[t.index(CITY(sid)):t.index("Earnings Conference Call")]
    if "“" not in t:
        return need(sid, re.match(r".*? -- (.*?[a-z%\d])\.(?=\s)", t)[1]), "first sentence"
    m = re.search(r"[“\"]([^”\"]+)[”\"]", t)
    return need(sid, re.split(r"(?<=[a-z%\d])\.(?=\s|$)", m[1])[0].rstrip(",")), "first quoted sentence"


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_orcl_2018.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc][0]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:                                       # before or during trading: public before that day's close (r2); no print is among these
        assert sid not in RELEASED and day in PX, (sid, how)
        how += ", before the close: counted from that day"
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Oracle Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1341439/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)

# ── prints ──
STM = r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS"
BSH = r"^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = r"^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
QEND = {1: "August 31", 2: "November 30", 3: "February 28", 4: "May 31"}
PRINTS = [("Q3 FY22", "OC105"), ("Q4 FY22", "OC107"), ("Q1 FY23", "OC109"), ("Q2 FY23", "OC110"), ("Q3 FY23", "OC111"), ("Q4 FY23", "OC112"),
            ("Q1 FY24", "OC114"), ("Q2 FY24", "OC115"), ("Q3 FY24", "OC116"), ("Q4 FY24", "OC117"), ("Q1 FY25", "OC119"), ("Q2 FY25", "OC120"),
            ("Q3 FY25", "OC121"), ("Q4 FY25", "OC122"), ("Q1 FY26", "OC125"), ("Q2 FY26", "OC126"), ("Q3 FY26", "OC128"), ("Q4 FY26", "OC129"),
            ("Q1 FY27", "OC131"), ("Q2 FY27", "OC134")]
OPINC = r"(?i)OPERATING INCOME(?: \(LOSS\))?"
EPSH, SHH = r"^EARNINGS (?:\(LOSS\) )?PER SHARE(?: ATTRIBUTABLE TO COMMON SHAREHOLDERS)?:", "^WEIGHTED AVERAGE"
LIT = "included the impact of litigation related charges totaling $4.7 billion"
ITEM = {     # what the release itself says of a one-off or a purchase in the quarter: text only, no figure of a model changes with it
    "OC109": ("the release says: '{}'", "For the first quarter of fiscal 2023, Cerner contributed $1.4 billion to total revenues"),
    "OC110": ("the release says: '{}'; the year-ago quarter's operating loss, it says, '" + LIT + "'", "For the second quarter of fiscal 2023, Cerner contributed $1.5 billion to total revenues"),
    "OC111": ("the release says: '{}'", "For the third quarter of fiscal 2023, Cerner contributed $1.5 billion to total revenues"),
    "OC112": ("the release says: '{}'", "For the fourth quarter of fiscal 2023, Cerner contributed $1.5 billion to total revenues"),
    "OC125": ("the release says: '{}'", "Provision for income taxes for the first quarter of fiscal 2026 includes the impact of the One, Big, Beautiful Bill Act, which was signed into law on July 4, 2025"),
    "OC126": ("its EPS was, the release says, 'positively impacted by {}'", "a $2.7 billion pre-tax gain in the sale of Oracle’s interest in our Ampere chip company"),
    "OC129": ("the release says: '{}'", "Q4 and FY 2026 results include one-time net investment gains from certain transactions")}
ITEMS = {2022: ("OC107", "Acquisition related and other for fiscal 2022 included the impact of litigation related charges totaling $4.7 billion", ", $4.7 billion of litigation charges included"),
         2026: ("OC126", "a $2.7 billion pre-tax gain in the sale of Oracle’s interest in our Ampere chip company", ", a $2.7 billion pre-tax gain on the sale of Ampere included")}
RPO = {     # remaining performance obligations, from the first release that gives them; display only
    "OC115": "Oracle’s total Remaining Performance Obligations (RPO) climbed to over $65 billion",
    "OC116": "Large new cloud infrastructure contracts signed in Q3 drove Oracle’s total Remaining Performance Obligations up 29% to over $80 billion",
    "OC117": "These record level sales drove RPO up 44% to $98 billion",
    "OC119": "RPO was up 53% from last year to a record $99 billion",
    "OC120": "our remaining performance obligation (RPO) up 50% to $97 billion",
    "OC121": "Total Remaining Performance Obligations were up 62% year-over-year in USD, and up 63% in constant currency, to $130 billion",
    "OC125": "Total Remaining Performance Obligations were up 359% year-over-year in both USD and constant currency to $455 billion",
    "OC126": "Total Remaining Performance Obligations were up 438% year-over-year in USD to $523 billion",
    "OC128": "Remaining Performance Obligations, or RPO, ended the quarter at $553 billion, up 325% from last year",
    "OC129": "Remaining Performance Obligations, or RPO, ended the quarter at $638 billion, up 363% USD year-over-year",
    "OC131": "Oracle booked more than $30 billion of additional AI cloud contracts in Q1 increasing its RPO to $664 billion",
    "OC134": "Remaining Performance Obligations, or RPO, ended the quarter at $638 billion, up $115 billion year-over-year"}
WORDS = {     # expected growth in words, of a part of the business or of a later year; display only
    "OC109": "we expect our constant currency organic revenue growth rate to hit double-digits",
    "OC116": "We expect that 43% of our current $80 billion of Remaining Performance Obligations will be recognized as revenue over the next four quarters",
    "OC117": "I expect continued strong AI demand to push Oracle sales and RPO even higher—and result in double-digit revenue growth this fiscal year",
    "OC120": "This fiscal year, total Oracle Cloud revenue should top $25 billion",
    "OC121": "We expect that our huge $130 billion sales backlog will help drive a 15% increase in Oracle’s overall revenue in our next fiscal year beginning this June",
    "OC122": "We expect our total cloud growth rate—applications plus infrastructure—will increase from 24% in FY25 to over 40% in FY26",
    "OC125": "we expect Oracle Cloud Infrastructure revenue to grow 77% to $18 billion this fiscal year",
    "OC128": "For fiscal year 2027, we are raising total revenue guidance to $90 billion",
    "OC134": "Oracle continues to expect total revenue of $225 billion or more in fiscal year 2030"}
QG = {     # the next quarter's total revenue growth, constant currency first
    "OC128": (18, 20, "Total revenues are expected to grow from 18% to 20% in constant currency"), "OC129": (27, 29, "Total Revenues are expected to grow from 27% to 29% in both constant currency and USD"),
    "OC131": (30, 34, "Total revenues are expected to grow between 30% and 34% in constant currency and USD"), "OC134": (38, 42, "Total revenues are expected to grow between 38% and 42% in constant currency")}
FYG = {     # the full year's total revenue: fiscal year, growth in percent or billions of dollars, the short form, the words
    "OC121": [(2026, 15, None, "+15%", "We expect that our huge $130 billion sales backlog will help drive a 15% increase in Oracle’s overall revenue in our next fiscal year beginning this June")],
    "OC128": [(2026, None, 67, "$67 billion", "For fiscal year 2026, we expect revenue of $67 billion"), (2027, None, 90, "$90 billion", "For fiscal year 2027, we are raising total revenue guidance to $90 billion")],
    "OC129": [(2027, None, 90, "$90 billion", "For fiscal year 2027, we confirm our prior revenue guidance of $90 billion total revenue")],
    "OC131": [(2027, None, 90, "at least $90 billion", "For fiscal year 2027, we now expect total revenue to be at least $90 billion")],
    "OC134": [(2027, None, 90, "above $90 billion", "For fiscal year 2027, Oracle continues to expect total revenue above $90 billion")]}
EPSG = {
    "OC128": "Non-GAAP earnings per share is expected to grow between 15% to 17% and be between $1.92 and $1.96 in constant currency",
    "OC129": "raise our non-GAAP EPS guidance to $8.05", "OC131": "non-GAAP EPS to be at $8.10", "OC134": "above $8.10"}
by = {p["quarter"]: p for p in sheet["prints"]}
out = sheet["prints"]
growth = lambda a, b: pct(a, b) if a else None


def lines(s, n, era):
    """The revenue lines, total and operating income of a statement: era 4 licenses, cloud services with support; 5 cloud, software (license and support in split())."""
    t = {"hw": row(s, "Hardware(?: revenues)?", n), "svc": row(s, "Services(?: revenues)?", n), "rev": row(s, "Total [Rr]evenues", n)}
    try:
        t["op"] = row(s, OPINC, n)
    except SystemExit:                       # against a loss: the release prints no growth rate for it
        t["op"] = row(s, OPINC, 4)
        assert t["op"][2] < 0
    if era == 5:
        t["cl"], t["sw"] = row(s, "Cloud", n), row(s, "Software", n)
    else:
        t["new"], t["sup"] = row(s, "Cloud license and on-premise license", n), row(s, "Cloud services and license support", n)
    return t


def adds(t, era, cols):
    return all(sum(t[k][i] for k in (("cl", "sw") if era == 5 else ("new", "sup")) + ("hw", "svc")) == t["rev"][i] for i in cols)


def split(sid, q):
    """The release's revenues by offering in quarter q, [this year, a year earlier, growth in constant currency]: cloud, software license, software support."""
    a = sec(sid, r"^SUPPLEMENTAL ANALYSIS OF GAAP REVENUES", 0, r"^AS REPORTED REVENUE GROWTH")
    c = sec(sid, r"^CONSTANT CURRENCY REVENUE GROWTH RATES", 0, r"^CLOUD REVENUES BY OFFERINGS")
    f = lambda lab: (lambda v, g: [v[4 + q], v[q - 1], g[4 + q]])(row(a, lab, 5 + q), row(c, lab, 5 + q))
    return {k: f(lab) for k, lab in (("cl", "Cloud"), ("new", "Software license"), ("sp", "Software support"), ("sw", "Software"))}


def groups(t, prior, era):
    g = (("Cloud", "cl"), ("Software", "sw")) if era == 5 else (("Cloud services, support", "sup"), ("Licenses", "new"))
    return [[n, t[k][0], growth(t[k][prior], t[k][0])] for n, k in g + (("Hardware", "hw"), ("Services", "svc"))]


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    era = 5 if fy >= 2026 else 4
    s = sec(sid, STM, 0, r"RECONCILIATION")
    t = lines(s, 6, era)
    assert adds(t, era, (0, 2)), (sid, "revenues")
    assert all(abs(pct(v[2], v[0]) - v[4]) <= 1.0 for v in t.values() if len(v) == 6), (sid, "growth in US dollars", t)
    eps, sh = row(s, "Diluted", 2, EPSH), row(s, "Diluted", 2, SHH)[0]
    am = row(s, "Amortization of intangible assets", 1)[0]
    try:
        aq = row(s, r"Acquisition related and other(?: \(\d\))?", 1)[0]
        costs = f"${aq:,.0f}M acquisition related and ${row(s, 'Restructuring', 1)[0]:,.0f}M of restructuring"
    except SystemExit:                                # one line from the Q4 FY26 release
        costs = f"${row(s, 'Restructuring and other', 1)[0]:,.0f}M of restructuring and other"
    ng = row(sec(sid, STM), r"DILUTED EARNINGS (?:\(LOSS\) )?PER SHARE(?: ATTRIBUTABLE TO COMMON SHAREHOLDERS)?(?: \(\d+\))?", 4)
    assert ng[0] == eps[0] and ng[2] == eps[1], (sid, ng, eps)
    b = sec(sid, BSH, 0, CFS)
    cash = row(b, "Cash and cash equivalents", 1)[0] + row(b, "Marketable securities", 1)[0]
    debt = row(b, r"Notes payable, current|Notes payable and other borrowings, current", 1)[0] + row(b, "Notes payable and other borrowings, non-current", 1)[0]
    dfr = row(b, "Deferred revenues", 1)[0]
    try:
        rep = f"${-row(sec(sid, CFS), 'Payments for repurchases of common stock', 1)[0]:,.0f}M of common stock repurchased"
    except SystemExit:                                # fiscal 2027: shares sold, none bought on the statement
        rep = f"no repurchase of common stock on the statement of cash flows, ${row(sec(sid, CFS), r'Proceeds from issuances of common stock.*(?:offering|program|ATM|at-the-market).*', 1)[0]:,.0f}M of common stock sold"
    need(sid, f"{CITY(sid)}, {RELEASED[sid]}")
    a_ = by[f"Q{q} FY{fy % 100 - 1:02d}"]             # the year-ago quarter, as that quarter's own release prints it
    ago = a_["raw"]
    if era == 5:                                      # signal 1 and 2 on the old lines: software license; cloud and software support
        o = split(sid, q)
        assert o["cl"][:2] == [t["cl"][0], t["cl"][2]] and all(abs(o["sw"][i] - (t["sw"][0], t["sw"][2])[i]) <= 1 and abs(o["new"][i] + o["sp"][i] - o["sw"][i]) <= 1 for i in (0, 1)), (sid, o, t)
        t["new"] = [o["new"][0], 0, o["new"][1], 0, 0, o["new"][2]]
        t["sup"] = [o["cl"][0] + o["sp"][0], 0, o["cl"][1] + o["sp"][1], 0, 0, None]
    lic = [t["new"][i] for i in (0, 2)]
    own = (ago["lic_m"], ago["sup_m"], ago["rev_m"], ago["op_m"], a_["hw_m"])
    now = (lic[1], t["sup"][2], t["rev"][2], t["op"][2], t["hw"][2])
    assert own == now, (qn, own, now)
    raw = {"lic_m": lic[0], "lic_prior_m": lic[1]}
    for k in ("sup", "rev", "op"):
        raw[f"{k}_m"], raw[f"{k}_prior_m"] = t[k][0], t[k][2]
    raw["def_m"], raw["def_prior_m"] = dfr, ago["def_m"]
    m = lambda i: t["op"][i] / t["rev"][i] * 100
    qend = "February 29" if (q, fy) == (3, 2024) else QEND[q]
    per = {1: "the first quarter of ", 2: "the first six months of ", 3: "the first nine months of ", 4: ""}[q] + f"FY{fy % 100:02d}"
    note = f"operating expenses include ${am:,.0f}M of amortization of intangible assets, {costs}"
    if sid in ITEM:
        assert sid != "OC110" or need(sid, LIT)
        note += "; " + ITEM[sid][0].format(need(sid, ITEM[sid][1]))
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": dt.datetime.strptime(RELEASED[sid], "%B %d, %Y").date().isoformat(),
         "release_time": f"8-K {SOURCES[sid]['filed']}, so public before the open of {pub(sid)}", "raw": raw,
         "sales_b": round(t["rev"][0] / 1000, 4), "sales_pct": pct(t["rev"][2], t["rev"][0]), "sales_cc_pct": t["rev"][5], "lic_pct": pct(lic[1], lic[0]), "lic_cc_pct": t["new"][5],
         "sup_pct": pct(t["sup"][2], t["sup"][0]), "sup_cc_pct": t["sup"][5], "svc_pct": pct(t["svc"][2], t["svc"][0]), "def_pct": pct(raw["def_prior_m"], dfr),
         "op_margin": round(m(0), 2), "op_margin_bp": round((m(0) - m(2)) * 100 + 0.0, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_non_gaap": ng[1], "eps_non_gaap_prior": ng[3], "hw_m": t["hw"][0], "hw_prior_m": t["hw"][2], "hw_name": "hardware", "items_note": note,
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{qend}, {fy if q > 2 else fy - 1}", "buyback_note": f"{rep} in {per}",
         "outlook": first_quote(sid)[0], "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if first_quote(sid)[1] != "first quoted sentence":
        p["outlook_kind"] = first_quote(sid)[1]
    p["lic_scope"] = "software license" if era == 5 else "licenses"
    if era == 5:
        p["sup_parts"] = [["cloud", o["cl"][0], o["cl"][1], o["cl"][2]], ["software support", o["sp"][0], o["sp"][1], o["sp"][2]]]
    for k, table in (("rpo_quote", RPO), ("guide_words", WORDS), ("eps_guide", EPSG)):
        if sid in table:
            p[k] = need(sid, table[sid])
    if sid in QG:
        lo, hi, words = QG[sid]
        assert re.search(rf"\b{lo}% (?:to|and) {hi}% in (?:both )?constant currency", words)
        p["q_guide"] = {"period": p["next_print"][:7], "lo": lo, "hi": hi, "quote": need(sid, words)}
    if sid in FYG:
        p["fy_guides"] = [{"fy": y_, "pct": a1, "usd_b": b1, "short": c1, "quote": need(sid, w1)} for y_, a1, b1, c1, w1 in FYG[sid]]
        assert all((f"{g['pct']}%" if g["usd_b"] is None else f"${g['usd_b']} billion") in g["quote"] and g["short"].lstrip("+") in g["quote"].replace("+", "") for g in p["fy_guides"])
    assert abs(p["op_margin_bp"]) < 1300 or qn == "Q2 FY23"      # against the quarter of the litigation charges
    if q == 4:
        y = sec(sid, STM, 1, r"RECONCILIATION")
        T = lines(y, 6, era)
        pt = row(y, "INCOME BEFORE INCOME TAXES", 6)[0]
        ni = row(y, "NET INCOME", 2)[0]
        tx = pt - ni
        assert abs(row(y, r"\(?Provision for(?:\) benefit from)? income taxes(?: \(\d\))?", 1)[0]) == abs(tx), (sid, "taxes")
        assert adds(T, era, (0, 2)), (sid, "revenues of the year")
        ye, ys = row(y, "Diluted", 2, EPSH), row(y, "Diluted", 2, SHH)
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3
        for k in ("lic", "sup", "rev", "op"):
            want = {"rev": "rev", "op": "op"}.get(k)
            total = T[want][0] if want else (T["new" if k == "lic" else "sup"][0] if era == 4 else None)
            if total is not None:                      # fiscal 2026's statement has no license line: its four quarters add in the release's own table
                assert abs(sum(x["raw"][f"{k}_m"] for x in ytd) + raw[f"{k}_m"] - total) <= 3, (qn, k, "the quarters add to the year")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(T["rev"][0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(T["rev"][2], T["rev"][0]),
                          "pretax_margin": round(pt / T["rev"][0] * 100, 2), "pretax_margin_note": f"income before provision for income taxes, ${pt:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
                          "tax_rate": r4(tx / pt), "tax_note": f"${tx:,.0f}M on the same income" if tx > 0 else f"a net benefit of ${-tx:,.0f}M on the same income",
                          "groups": groups(T, 2, era), "groups_basis": f"FY{fy % 100:02d} revenue by line, $M ({sid})"}
        if fy in ITEMS:                                # a one-off that passes the test stays in: the label names it
            s_, words, label = ITEMS[fy]
            need(s_, words)
            p["fy_actual"]["eps_item"] = label
    by[qn] = p
    out.append(p)

# ── dividends: the quarterly rate in force ──
RATE = {s: 0.32 if pub(s) < pub("OC111") else 0.40 if pub(s) < pub("OC121") else 0.50 for s in RELEASED}
for sid, x in RATE.items():
    need(sid, f"quarterly cash dividend of ${x:.2f} per share of outstanding common stock")
DIV = "declared a quarterly cash dividend of ${:.2f} per share of outstanding common stock, reflecting a {}% increase over the current quarterly dividend of ${:.2f}"
sheet["dividends"] += [
    {"published": pub("OC111"), "source": "OC111", "quarterly": 0.40, "quote": need("OC111", DIV.format(0.40, 25, 0.32)), "note": "$0.40 a quarter, raised from $0.32 with the Q3 FY23 results"},
    {"published": pub("OC121"), "source": "OC121", "quarterly": 0.50, "quote": need("OC121", DIV.format(0.50, 25, 0.40)), "note": "$0.50 a quarter, raised from $0.40 with the Q3 FY25 results"}]

# ── the purchase, the shares sold and the Item 7.01 outlooks that Oracle's own 8-Ks report, display only ──
for sid, topic, text, quote in (
        ("OC106", "deal", "the completed purchase of Cerner", "On June 8, 2022, Oracle Corporation, a Delaware corporation (“Oracle”), completed its acquisition of Cerner Corporation"),
        ("OC124", "outlook", "a cloud contract", "we signed multiple large cloud services agreements including one that is expected to contribute more than $30 billion in annual revenue starting in FY28"),
        ("OC127", "financing", "preferred stock sold", "Oracle agreed to issue and sell 100,000,000 depositary shares (the “Depositary Shares”), each representing a 1/2,000th interest in a share of Oracle’s 6.50% Series D Mandatory Convertible Preferred Stock"),
        ("OC132", "outlook", "the outlook of its Investor Day", "Oracle reaffirmed its fiscal 2027 outlook for total revenue of at least $90 billion and non-GAAP earnings per share of $8.10"),
        ("OC133", "financing", "common stock sold", "Oracle agreed to issue and sell 86,206,897 shares of its common stock")):
    sheet["notes"].append({"published": pub(sid), "source": sid, "topic": topic, "text": text, "quote": need(sid, quote), "ends": True})
for sid in RELEASED:
    need(sid, "Oracle Corporation (NYSE: ORCL)")

# ── vintages ──
TEN_K = {"OC108": 2022, "OC113": 2023, "OC118": 2024, "OC123": 2025, "OC130": 2026}
MARKET = "Economic, political and market conditions can adversely affect our business, results of operations and financial condition, including our revenue growth and profitability"
RIVALS = "{} compete directly with certain offerings from some of the largest and most competitive companies in the world, including Amazon.com, Inc., Microsoft Corporation"
PRICE = "the increasing prevalence of cloud delivery models offered by us and our competitors may unfavorably impact the pricing of our other {}, hardware and services offerings, and we {} increased cloud delivery expenses as we expand our cloud operations and update our infrastructure, all of which could reduce our revenues and{} profitability"
IT = "Oracle provides products and services that address enterprise information technology (IT) {}"
BIG4 = "Our enterprise cloud, license and hardware offerings compete directly with certain offerings from some of the largest and most competitive companies in the world, including Adobe Systems Incorporated, Alphabet Inc., Amazon.com, Inc."
WHY = {   # the business; its rivals; cloud adoption among what moves its sales; what cloud delivery does to its prices; its own cloud services
    "OC108": (IT.format("environments"), RIVALS.format("Our enterprise cloud, license and hardware offerings"), "market adoption of cloud-based IT offerings including SaaS and cloud infrastructure offerings",
              PRICE.format("cloud and license", "may also incur", "/or"), "cloud services revenues, which provide customers access to Oracle Cloud applications and infrastructure technologies via cloud-based deployment models"),
    "OC113": (IT.format("environments"), RIVALS.format("Our enterprise cloud, license and hardware offerings"), "market adoption of cloud-based IT offerings, including SaaS and cloud infrastructure offerings",
              PRICE.format("cloud and license", "may also incur", ""), "Oracle SaaS and OCI (collectively Oracle Cloud Services) offerings provide comprehensive and integrated applications and infrastructure services delivered via various cloud delivery models"),
    "OC118": (IT.format("needs"), BIG4, "market adoption of cloud-based IT offerings, including SaaS and cloud infrastructure offerings", PRICE.format("cloud and license", "may also incur", ""),
              "Oracle SaaS and OCI (collectively Oracle Cloud Services) offerings provide comprehensive and integrated applications and infrastructure services"),
    "OC123": (IT.format("needs"), BIG4, "market adoption of cloud-based IT offerings, including Oracle Cloud Services offerings", PRICE.format("cloud and license", "have incurred", ""),
              "Oracle Cloud Applications (OCA) and Oracle Cloud Infrastructure (OCI, collectively with OCA, Oracle Cloud Services) offerings provide comprehensive and integrated applications and infrastructure services"),
    "OC130": ("Oracle provides products and services that build, run and support enterprise information technology (IT) frameworks", BIG4.replace("license", "software"), "market adoption of cloud-based IT offerings, including Oracle Cloud offerings",
              PRICE.format("cloud, software", "have incurred", "").replace("software, hardware", "software, hardware"), "The broad spectrum of OCA offerings provides customers with a choice of software applications delivered via a cloud-based IT environment that we deploy and manage")}
AI_FIELD = "Machine learning and {} are increasingly driving innovations in technology, {}"
AI_RACE = "and AI technology and services are highly competitive and rapidly evolving"
GENAI = {   # the first 10-K that names rivals' AI products as a risk is the FY2024 one: the field; the risk; its own AI services
    "OC118": (AI_FIELD.format("AI, including generative AI,", AI_RACE), "if our competitors’ AI products achieve higher market acceptance than ours, we may fail to recoup our investments in AI and our business and reputation may be harmed",
              "new and innovative services such as AI Infrastructure offerings and emerging technologies such as generative AI"),
    "OC123": (AI_FIELD.format("AI, including generative AI, agentic AI and LLMs,", AI_RACE), "if our competitors’ AI products achieve higher market acceptance than ours", "new and innovative services such as AI Infrastructure offerings and emerging technologies such as generative AI, agentic AI"),
    "OC130": (AI_FIELD.format("AI, including generative AI, agentic AI and LLMs,", AI_RACE), "if our competitors’ AI products achieve higher market acceptance than ours", "new and innovative solutions such as AI Infrastructure, generative AI and agentic AI")}
AI_EARLY = {2022: AI_FIELD.format("artificial intelligence", "but if they fail to operate as anticipated or our other products do not perform as promised, our business and reputation may be harmed"),
            2023: AI_FIELD.format("AI", "but if they fail to operate as anticipated or our other products do not perform as promised, our business and reputation may be harmed")}
CLIMATE = "the effects of climate change (such as increased storm severity, drought and pandemics)"
MIX = "the greenhouse gas emissions and energy mix for our data center operations"


def reads(sid, y):
    """The themes live by the vintage's dates, on the 10-K's own words (retro_tool's registry has the dates); all out of scope."""
    doc = f"the FY{y} 10-K"
    low = TXT[load(sid)].lower()
    has = lambda w: re.search(w, low) is not None
    need(sid, "retail")
    ec = has(r"e-?commerce")
    assert ec == (y == 2025) and not has("television|broadcast|pay-tv") and not has(r"\bstreaming\b") and not has(r"bitcoin|cryptocurrenc|crypto-|digital currenc|virtual currenc|stablecoin"), sid
    assert not has(r"electric vehicle|\bev\b") and len(re.findall(r"\bvehicles\b", low)) == (1 if y < 2024 else 0) and has("automotive") and not has(r"glp-1|obesity|semaglutide|weight.loss"), sid
    need(sid, "blockchain")
    r = {"ECOMMERCE": f"is out of scope: {doc} names retail only as an industry its products serve" + (" and e-commerce only in an officer's biography" if ec else " and never uses the word e-commerce"),
         "STREAMING": f"is out of scope: {doc} never uses the word, and Oracle holds no television network",
         "ENERGY_TRANSITION": f"is out of scope: {doc} names '{need(sid, CLIMATE)}' as a risk to its operations and speaks of '{need(sid, MIX)}'; Oracle holds no oil, gas or coal reserves",
         "EV": f"is out of scope: {doc} names " + (f"vehicles only among the things Oracle leases ('{need(sid, 'facilities, data centers and vehicles')}'), and automotive" if y < 2024 else "no vehicle, and automotive only") + " as an industry its applications serve",
         "CRYPTO": f"is out of scope: {doc} names no cryptocurrency, and blockchain only as a technology in its own products; Oracle is no bank, exchange or payments network",
         "GLP1": f"is out of scope: {doc} names no obesity drug; healthcare is an industry its applications serve"}
    need(sid, "healthcare")
    if y < 2024:                                       # no rival's AI named as a risk: read, not listed
        assert "competitors’ AI" not in TXT[sid] and need(sid, AI_EARLY[y])
        r["GENAI"] = f"is not on the watch list: {doc} names no rival's AI as a risk and says only '{AI_EARLY[y]}'"
    return r


CYC = "the seasonality and cyclicality of the revenues, expenses and margins of our cloud and {} business"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
HIST = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
ONEOFF = {2022: ("we remitted and recorded $4.7 billion for certain litigation related charges during fiscal 2022", 4700, "OC108"), 2026: ("a $2.7 billion gain from the sale of our investment in Ampere Computing Holdings LLC (Ampere)", -2700, "OC130")}
for sid, y in TEN_K.items():
    st = sec(sid, ST, -1, r"^See notes")
    rev, eps, sh = row(st, "Total revenues", 3), row(st, "Diluted", 3, "^Earnings per share"), row(st, "Diluted", 3, "^Weighted average")
    v0 = sheet["history_vintages"][-1]
    H, src = {k: dict(v0[k]) for k in HIST}, dict(v0["year_sources"])
    for i in range(len(rev)):
        k = str(y - i)
        new = (eps[i], r4(rev[i] / 1000), sh[i])
        assert k not in H["revenue_usd_b"] or tuple(H[n].get(k) for n in HIST) == new, (sid, k, "restated")
        for n, x in zip(HIST, new):
            H[n][k] = x
        src[k] = sid
    keep = [str(n) for n in range(y - 9, y + 1)]
    H, src = {n: {k: v[k] for k in keep if k in v} for n, v in H.items()}, {k: src[k] for k in keep}
    assert set(keep) - set(H["eps_normalized"]) == {"2018"}
    era = 5 if y >= 2026 else 4
    T = lines(st, 3, era)
    pt, ni = row(st, "Income before income taxes", 3)[0], row(st, "Net income", 3)[0]
    tx = pt - ni
    assert abs(row(st, r"\(?Provision for(?:\) benefit from)? income taxes", 3)[0]) == abs(tx)
    assert adds(T, era, range(3)), (sid, "revenues")
    items = -row(st, "Restructuring and other", 3)[0] if era == 5 else -row(st, "Acquisition related and other", 3)[0] - row(st, "Restructuring", 3)[0]
    assert (0.9 if y != 2022 else 0.5) < pt / (pt - items) < 1.1, (y, pt, items)
    test = {k: v for k, v in v0["one_off_test"].items() if k in keep}
    test[str(y)] = {"source": sid, "listed_items_m": items, "pretax_income_m": pt, "net_income_m": ni}
    if y in ONEOFF:                                    # the listed item before tax, so more than its effect on income: under half (a charge) or more than double (a benefit) excludes the year
        words, amount, s_ = ONEOFF[y]
        assert s_ == sid and need(sid, words)
        ratio = ni / (ni + amount)
        test[str(y)].update(item_pretax_m=-amount, reported_over_without=round(ratio, 3))
        assert 0.5 < ratio < 2, (y, ratio)
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    for k in HIST:                                      # the full year of a Q4 release is the 10-K's that follows
        assert H[k].get(str(y)) == a[k], (sid, k, H[k].get(str(y)), a[k])
    grp, pm, tr = groups(T, 1, era), round(pt / T["rev"][0] * 100, 2), r4(tx / pt)
    assert a["pretax_margin"] == pm and a["tax_rate"] == tr and a["groups"] == grp, (sid, a, grp, pm, tr)
    con = T["svc"][0]
    need(sid, "consulting services" if y == 2026 else "consulting services and advanced customer services")
    assert not re.search(r"(?i)\boff-?shore\b", TXT[sid]), (sid, "offshore")
    biz, rivals, adoption, price, own = WHY[sid]
    cyc = CYC.format("software" if y == 2026 else "license")
    for x in (biz, MARKET, rivals, cyc):
        need(sid, x)
    exch = need(sid, "Our common stock is traded on the New York Stock Exchange under the symbol “ORCL")
    fl, doc = f"FY{y % 100:02d}", SRC[sid][2].replace("Form ", "")
    exn = v0["eps_excluded"]["2018"]["note"]
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(set(src.values()) - {sid}, key=lambda s: int(s[2:]), reverse=True), "fy_label": fl, "company": "Oracle Corporation",
         "exchange": "NYSE", "symbol": "ORCL", "listing_quote": exch, "business_line": "cloud services and software (database, middleware, applications), hardware and related services",
         **H, "year_sources": src, "normalization": f"GAAP diluted EPS, fiscal years to May 31; fiscal 2018 left out: {exn}", "pe_window_start": None, "excluded": {},
         "eps_excluded": v0["eps_excluded"], "one_off_test": test,
         "prev_fy_sales_growth": pct(T["rev"][1], T["rev"][0]), "prev_fy_pretax_margin": pm, "prev_fy_pretax_margin_note": a["pretax_margin_note"],
         "tax_rate": tr, "tax_note": f"{a['tax_note']} ({sid})", "groups": grp, "groups_basis": f"{fl} revenue by line, $M ({sid})",
         "consulting_m": con, "consulting_share_pct": round(con / T["rev"][0] * 100, 1), "consulting_label": "services, consulting among them, were",
         "why": f"CYCLICAL, on the {doc}'s own words: it speaks of '{cyc}' and says '{MARKET}'. The business: '{biz}'; on its competition: '{rivals}'"}
    v["trigger_tail"] = "Economic conditions\n  'can adversely affect' its 'revenue growth and profitability', by the company's own account."
    v["cloud"] = {"doc": doc, "risk_quote": rivals, "adoption_quote": need(sid, adoption), "price_quote": need(sid, price), "own_quote": need(sid, own)}
    v["theme_reads"] = reads(sid, y)
    if sid in GENAI:
        f_, r_, o_ = GENAI[sid]
        v["genai"] = {"doc": doc, "field_quote": need(sid, f_), "risk_quote": need(sid, r_), "own_quote": need(sid, o_)}
    v["eps_item"] = {**{k: x for k, x in v0["eps_item"].items() if k in keep}, **({str(y): ITEMS[y][2]} if y in ITEMS else {})}
    sheet["history_vintages"].append(v)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the monthly average prices paid for Oracle's own shares against Yahoo's range of the month; no report prints a price table ──
mc, months = [], set()
for f in sorted(glob.glob(os.path.join(DIR, "f", "tenq", "*", "10-Q__*.rows.txt")) + glob.glob(os.path.join(DIR, "f", "tenk", "*", "10-K__*.rows.txt"))):
    for l in open(f, encoding="utf-8"):
        m_ = re.match(r"([A-Z][a-z]+) 1, (20\d\d) ?[—–-][^|]*\| ([\d.]+) \| \$? ?([\d.]+) \|", norm(l))
        if m_ and "2021-12" <= (ym := dt.datetime.strptime(f"{m_[1]} {m_[2]}", "%B %Y").strftime("%Y-%m")) <= "2026-11":
            dd = [d for d in DAYS if d.startswith(ym)]
            lo, hi = min(PX[d][1] for d in dd), max(PX[d][0] for d in dd)
            months.add(ym)
            if not lo <= float(m_[4]) <= hi:
                mc.append((ym, float(m_[4]), round(lo, 2), round(hi, 2)))
print("monthly average prices paid:", len(months), "outside the month's range:", mc)
assert len(months) == 44 and min(months) == "2021-12" and max(months) == "2025-07" and not mc      # every month to July 2025; the later reports show no month with a purchase

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
