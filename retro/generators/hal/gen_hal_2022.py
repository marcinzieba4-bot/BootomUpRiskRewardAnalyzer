#!/usr/bin/env python3
"""
Extend retro/facts/HAL.json (Halliburton Company, NYSE: HAL, CIK 45012) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "HAL 2022-2026"). The readers are gen_hal.py's own and the source and row helpers gen_hal_2014.py's, both taken from their source.

    python3 retro/tools/edgar.py index 45012 DIR
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2022-01-01 --to 2026-12-22 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/hal/gen_hal_2022.py DIR       # -> retro/facts/HAL.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_hal_2018.py writes. To rebuild from
nothing, run gen_hal.py, gen_hal_2010.py, gen_hal_2014.py, gen_hal_2018.py, then this file. Every figure is read from its own row by label. Asserted: the
segments, corporate costs, the software upgrade and the line of charges add to operating income; the regions add to revenue; each year-ago quarter equals
that quarter's own release; the quarters add to the year; each full year agrees between the release and the 10-K; the 10-Ks repeat the earlier years'
revenue, EPS and shares; each 10-Q repeats its release and names the dividend in force. Only filings dated to 2026-12-18 are read.

Figures without items: gen_hal_2014.py's rules. A quarter: the release's own figure where it gives one, else as reported. The year-ago quarter: that
quarter's own release's, asserted against the same table's where it has the column. A full year: the company's own figure in its Q4 release. The cost of the
SAP S4 software upgrade (a line of its own from Q2 2023) stays in, as the company's figures keep it. 2016 stays out: no filing gives it another figure.
From Q1 2023 a release is an exhibit of its 8-K (EX-99.1), filed before the open. The 10-Ks have no five-year table (Item 6 is reserved): the three years
of the statement of operations come from the new one, older years from the last 10-K that reported them.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_hal.py"), encoding="utf-8").read()
_s14 = open(os.path.join(HERE, "gen_hal_2014.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a))]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_hal.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "bbf2e61eb475b6a333c76eaeaf910b1823bd81c38d3c9e18920972ef27ab2bb2"
Q8 = "results (8-K)"
VIN = "history vintage"
A_ = "0000045012-"
SRC = {
    "HL88": (A_ + "22-000008", "eightk", f"Q4 and full-year 2021 {Q8}", "the Q4 2021 print, the 2021 figures and the $0.12 quarterly dividend"),
    "HL89": (A_ + "22-000013", "tenk", "FY2021 Form 10-K", f"the FY2021 {VIN}: 2019-2021; the business and demand sentences"),
    "HL90": (A_ + "22-000029", "eightk", f"Q1 2022 {Q8}", "the Q1 2022 print"),
    "HL91": (A_ + "22-000056", "eightk", f"Q2 2022 {Q8}", "the Q2 2022 print"),
    "HL92": (A_ + "22-000065", "eightk", f"Q3 2022 {Q8}", "the Q3 2022 print"),
    "HL93": (A_ + "23-000006", "eightk", f"Q4 and full-year 2022 {Q8}", "the Q4 2022 print, the 2022 figures and the $0.16 quarterly dividend"),
    "HL94": (A_ + "23-000011", "tenk", "FY2022 Form 10-K", f"the FY2022 {VIN}: 2020-2022; the business and demand sentences"),
    "HL95": (A_ + "23-000024", "eightk", f"Q1 2023 {Q8}", "the Q1 2023 print"),
    "HL96": (A_ + "23-000043", "eightk", f"Q2 2023 {Q8}", "the Q2 2023 print"),
    "HL97": (A_ + "23-000051", "eightk", f"Q3 2023 {Q8}", "the Q3 2023 print"),
    "HL98": (A_ + "24-000003", "eightk", f"Q4 and full-year 2023 {Q8}", "the Q4 2023 print, the 2023 figures and the $0.17 quarterly dividend"),
    "HL99": (A_ + "24-000007", "tenk", "FY2023 Form 10-K", f"the FY2023 {VIN}: 2021-2023; the business and demand sentences"),
    "HL100": (A_ + "24-000012", "eightk", f"Q1 2024 {Q8}", "the Q1 2024 print"),
    "HL101": (A_ + "24-000040", "eightk", f"Q2 2024 {Q8}", "the Q2 2024 print"),
    "HL102": (A_ + "24-000049", "eightk", "Form 8-K on a cybersecurity incident", "unauthorized access to its systems, before the Q3 2024 results"),
    "HL103": (A_ + "24-000061", "eightk", f"Q3 2024 {Q8}", "the Q3 2024 print"),
    "HL104": (A_ + "25-000007", "eightk", f"Q4 and full-year 2024 {Q8}", "the Q4 2024 print and the 2024 figures"),
    "HL105": (A_ + "25-000010", "tenk", "FY2024 Form 10-K", f"the FY2024 {VIN}: 2022-2024; the business and demand sentences"),
    "HL106": (A_ + "25-000030", "eightk", f"Q1 2025 {Q8}", "the Q1 2025 print"),
    "HL107": (A_ + "25-000053", "eightk", f"Q2 2025 {Q8}", "the Q2 2025 print"),
    "HL108": (A_ + "25-000068", "eightk", f"Q3 2025 {Q8}", "the Q3 2025 print"),
    "HL109": (A_ + "26-000008", "eightk", f"Q4 and full-year 2025 {Q8}", "the Q4 2025 print and the 2025 figures"),
    "HL110": (A_ + "26-000015", "tenk", "FY2025 Form 10-K", f"the FY2025 {VIN}: 2023-2025; the business and demand sentences"),
    "HL111": (A_ + "26-000036", "eightk", f"Q1 2026 {Q8}", "the Q1 2026 print"),
    "HL112": (A_ + "26-000057", "eightk", f"Q2 2026 {Q8}", "the Q2 2026 print"),
    "HL113": (A_ + "26-000070", "eightk", f"Q3 2026 {Q8}", "the Q3 2026 print"),
    "HL114": (A_ + "26-000080", "eightk", "Form 8-K on the share repurchase program", "the additional repurchase authorization of December 2026"),
}
EXHIBIT = {s for s, v in SRC.items() if v[1] == "eightk" and Q8 in v[2] and int(s[2:]) >= 95}      # the release is EX-99.1
_readers = _part("FILE, TXT, ROWS, CHECK", "PX = prices()")
_one = '"eightk": "8-K__*"}[folder]'
assert _readers.count(_one) == 1
exec(compile(_readers.replace(_one, '"eightk": "EX-99.1__*" if sid in EXHIBIT else "8-K__*"}[folder]'), "gen_hal.py (readers)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "notes")
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_hal_2018.py's sheet"

exec(compile(_part("for sid, (acc, folder, title, supports) in SRC.items():", "# ── prints ──", _s14), "gen_hal_2014.py (sources)", "exec"))
for sid in EXHIBIT:                                # the link opens the release itself
    load(sid)
    f = os.path.basename(FILE[sid]).split("__")[1].replace(".rows.txt", ".htm")
    SOURCES[sid]["url"] = SOURCES[sid]["url"].rsplit("/", 1)[0] + "/" + f

# ── prints ──
exec(compile(_part("STM, ENDS =", "ADJ = r", _s14) + _part("QEND = {", "by = {p[", _s14) + _part("def has(", "def eps_row(", _s14) + _part("def charges(", "def adjusted(", _s14), "gen_hal_2014.py (patterns)", "exec"))
EPS1 = r"(?:Basic and d|D)iluted (?:net )?(?:income|loss|income \(loss\)|\(loss\)) per share"
SHR = r"(?:Basic and d|D)iluted weighted average common shares outstanding"
CHARGE = r"Impairments? and other (?:charges|credits|\(charges\) credits)(?: \(\w\))?"
SAP = "SAP S4 upgrade expense"
TAX = r"Income tax (?:provision|benefit|\(provision\) benefit|benefit \(provision\))(?: \(\w\))?"
# quarter, source, issue date, EPS without items as the release gives it, the sentence on its markets, items, further quotations
PRINTS = [
    ("Q4 2021", "HL88", "January 24, 2022", 0.36,
     "I expect the macro industry environment to remain supportive and the international and North America markets to continue their simultaneous growth.",
     "EPS as the company states it before a $504M tax benefit from releasing part of a valuation allowance, none of it in operating income; the year-ago EPS and operating margin before $446M of impairments and other charges",
     ["Halliburton recognized a $504 million tax benefit, primarily associated with a partial release of a valuation allowance on its deferred tax assets", "Total adjustments, net of taxes (b) | (504) | 395 | 12"]),
    ("Q1 2022", "HL90", "April 19, 2022", 0.35,
     "Supportive commodity prices and strengthening customer demand against an almost sold-out equipment market are expected to drive expansion in Completion and Production division margins.",
     "EPS and the operating margin as the company states them before $22M of impairments and other charges, mostly the write-down of its assets in Ukraine, and EPS before a $42M loss on redeeming debt early ($51M after tax in all); none in the year-ago quarter",
     ["Halliburton recorded a pre-tax charge of $22 million in the first quarter of 2022 primarily related to the write down of all its assets in Ukraine", "The redemption of the notes resulted in a loss of $42 million consisting of premiums and unamortized expenses.",
      "Total adjustments, net of taxes (b) | 51 | — | (504)"]),
    ("Q2 2022", "HL91", "July 19, 2022", 0.49,
     "Pricing gains across all product service lines supported significant sequential margin expansion in the second quarter.",
     "EPS and the operating margin as the company states them before a $344M charge for leaving Russia ($333M after tax); none in the year-ago quarter",
     ["Halliburton recorded a pre-tax charge of $344 million in the second quarter of 2022 as a result of our decision to exit Russia due to sanctions.", "Total adjustments, net of taxes (b) | 333 | — | 51"]),
    ("Q3 2022", "HL92", "October 25, 2022", 0.60,
     "Looking forward, we see activity increasing around the world -- from the smallest to the largest countries and producers.",
     "the release names none in the quarter; the year-ago EPS and operating margin are the company's before a net $12M of charges", ["Total adjustments, net of taxes (b) | — | 12 | 333"]),
    ("Q4 2022", "HL93", "January 24, 2023", 0.72,
     "Halliburton’s execution in 2022 demonstrated the earnings power of our strategy, and I expect this earnings power to strengthen in 2023 and beyond.",
     "the release names none in the quarter; the year-ago EPS is the company's before a $504M tax benefit", ["Total adjustments, net of taxes (b) | — | (504) | —"]),
    ("Q1 2023", "HL95", "April 25, 2023", None,
     "Our customers are clearly motivated to produce more oil and gas and service capacity is tight.",
     "the release names none in the quarter; the year-ago EPS and operating margin are the company's before $22M of impairments and other charges, and EPS before a $42M loss on redeeming debt early", []),
    ("Q2 2023", "HL96", "July 19, 2023", 0.77,
     "I am confident in the strength and duration of this upcycle and Halliburton’s ability to outperform in it.",
     "EPS as the company states it before a $104M loss on currency trades in Argentina ($81M after tax), none of it in operating income; $13M for a software upgrade stays in both; the year-ago ones before a $344M charge for leaving Russia",
     ["Halliburton entered into Blue Chip Swap transactions which resulted in a $104 million pre-tax loss.", "Total adjustments, net of taxes (b) | 81 | 333 | —"]),
    ("Q3 2023", "HL97", "October 24, 2023", 0.79,
     "Against this backdrop, we expect continued demand growth for oilfield services in 2024 and beyond.",
     "the release names none in the quarter or the year-ago one; $23M for a software upgrade stays in", ["Total adjustments, net of taxes (b) | — | — | 81"]),
    ("Q4 2023", "HL98", "January 23, 2024", 0.86,
     "The outlook for oilfield services demand remains strong.",
     "EPS as the company states it before a $103M loss on the devaluation of Argentina's currency and $6M on currency trades there ($108M after tax), none of it in operating income; $15M for a software upgrade stays in both; none in the year-ago quarter",
     ["Halliburton incurred a loss of $103 million due to the devaluation of the currency in Argentina", "Total adjustments, net of taxes (b) | 108 | — | —"]),
    ("Q1 2024", "HL100", "April 23, 2024", 0.76,
     "Our customers’ multi-year activity plans across markets and asset types confirms my confidence in the strength and duration of this upcycle.",
     "EPS as the company states it before an $82M charge, mostly the write-down of an investment in Argentina and the devaluation of Egypt's currency ($73M after tax), none of it in operating income; $34M for a software upgrade stays in both; none in the year-ago quarter",
     ["Halliburton incurred a charge of $82 million primarily due to impairment of an investment in Argentina and currency devaluation in Egypt.", "Total adjustments, net of taxes (c) | 73 | — | 108"]),
    ("Q2 2024", "HL101", "July 19, 2024", 0.80,
     "In our international markets we see strong demand for Halliburton’s services, high activity levels, and equipment tightness across all major basins.",
     "the release names none in the quarter; $29M for a software upgrade stays in; the year-ago EPS is the company's before a $104M loss on currency trades in Argentina", ["Total adjustments, net of taxes (c) | — | 81 | 73"]),
    ("Q3 2024", "HL103", "November 7, 2024", 0.73,
     "We experienced a $0.02 per share impact to our adjusted earnings from lost or delayed revenue due to the August cybersecurity event and storms in the Gulf of Mexico.",
     "EPS and the operating margin as the company states them before $116M of severance, impairments and the costs of a cybersecurity incident, net of a gain on an investment, and EPS before a $41M tax benefit ($70M after tax in all); $28M for a software upgrade stays in both; none in the year-ago quarter",
     ["includes a $41 million tax benefit associated with a partial release of a valuation allowance on deferred tax assets", "Total adjustments, net of taxes (c) | 70 | — | —"]),
    ("Q4 2024", "HL104", "January 22, 2025", 0.70,
     "While we expect 2025 to be sequentially softer in North America, we begin the second half of this decade in a great position, with a transformed balance sheet, leading returns, and strong free cash flow.",
     "the release names none in the quarter; $33M for a software upgrade stays in; the year-ago EPS is the company's before $109M of losses on the currency of Argentina", ["Total adjustments, net of taxes (c) | — | 108 | 70"]),
    ("Q1 2025", "HL106", "April 22, 2025", 0.60,
     "I firmly believe that despite recent pressures on the energy macro, Halliburton’s consistent focus on technology, collaboration, and service quality execution create value for our customers and drive long-term success for Halliburton and its shareholders",
     "EPS and the operating margin as the company states them before $356M of severance, impairments and other charges ($313M after tax); $30M for a software upgrade stays in both; the year-ago EPS before an $82M charge on Argentina and Egypt",
     ["Recognized a pre-tax charge of $356 million as a result of severance costs, an impairment of assets held for sale, an impairment on real estate facilities, and other items.", "Total adjustments, net of taxes (d) | 313 | 73 | —"]),
    ("Q2 2025", "HL107", "July 22, 2025", 0.55,
     "What I see tells me the oilfield services market will be softer than I previously expected over the short to medium term.",
     "the release names none in the quarter or the year-ago one; $32M for a software upgrade stays in", ["Total adjustments, net of taxes (c) | — | — | 313"]),
    ("Q3 2025", "HL108", "October 21, 2025", 0.58,
     "We also took steps that will deliver estimated savings of $100 million dollars per quarter, reset our 2026 capital budget and idled equipment that no longer meets our return expectations",
     "EPS and the operating margin as the company states them before $392M of severance, write-offs and other charges, and EPS before a $23M write-down of an investment in Argentina and a $125M tax valuation allowance ($478M after tax in all); $50M for a software upgrade stays in both; the year-ago ones before $116M of charges",
     ["Halliburton incurred a charge of $23 million due to the impairment of an investment in Argentina.", "Tax valuation allowance (c) | 125 | (41) | —", "Total adjustments, net of taxes (d) | 478 | 70 | —"]),
    ("Q4 2025", "HL109", "January 21, 2026", 0.69,
     "I expect North America is the first to respond when macro fundamentals improve.",
     "EPS and the operating margin as the company states them before $83M of impairments and other charges, and EPS before an $86M tax benefit (a net benefit of $13M after tax in all); $42M for a software upgrade stays in both; none in the year-ago quarter",
     ["Tax benefit from prepayment (c) | (86) | — | —", "Total adjustments, net of taxes (d) | (13) | — | 478"]),
    ("Q1 2026", "HL111", "April 21, 2026", 0.55,
     "In North America, I see clear signs that we are in the early innings of a recovery.",
     "the release names none in the quarter; $42M for a software upgrade and a $32M tax benefit stay in; the year-ago EPS and operating margin are the company's before $356M of severance, impairments and other charges",
     ["includes a $32 million tax benefit associated with a valuation allowance release", "Total adjustments, net of taxes (c) | — | 313 | (13)"]),
    ("Q2 2026", "HL112", "July 21, 2026", 0.55,
     "I expect our differentiated technology and value proposition set the stage for revenue growth and margin expansion.",
     "EPS and the operating margin as the company states them before a net $95M credit, mostly gains on investments and other credits ($73M after tax); $46M for a software upgrade stays in both; none in the year-ago quarter",
     ["Recognized a pre-tax credit of $95 million, related to “Impairments and other credits.”", "Total adjustments, net of taxes (c) | (73) | — | —"]),
    ("Q3 2026", "HL113", "October 20, 2026", 0.60,
     "Based on our early outlook for 2027, I expect mid-single digit revenue growth and operating margins of about 15%, an approximately 200 basis point improvement.",
     "EPS and the operating margin as the company states them before $107M of severance and other charges, net of a gain on investments ($84M after tax); $42M for a software upgrade stays in both; the year-ago ones before $392M of charges, and EPS before a $23M write-down in Argentina and a $125M tax valuation allowance",
     ["Recognized a pre-tax charge of $107 million related to impairments and other charges.", "Total adjustments, net of taxes | 84 | 478 | (73) | 11 | 791"]),
]
BUY = {"HL93": "This capital returns framework, our dividend increase, and the share buy backs we made during the fourth quarter demonstrate Halliburton’s confidence in our business, customers, employees, and value proposition.",
       "HL95": "During the first quarter of 2023, Halliburton repurchased approximately $100 million of common stock.",
       "HL96": "During the second quarter of 2023, Halliburton repurchased $248 million of common stock.",
       "HL97": "Repurchased $198 million of common stock.", "HL98": "Repurchased approximately $250 million of common stock.", "HL104": "Repurchased approximately $309 million of its common stock.",
       "HL103": "Repurchased approximately $200 million of its common stock.", "HL109": "Repurchased $250 million of its common stock.", "HL111": "Repurchased approximately $100 million of its common stock.",
       "HL112": "Repurchased approximately $200 million of its common stock.",
       **{s: "Repurchased approximately $250 million of its common stock." for s in ("HL100", "HL101", "HL106", "HL107", "HL108", "HL113")}}
YEAR = {2021: 1.08, 2022: 2.15, 2023: 3.13, 2024: 2.99, 2025: 2.42}        # the company's own full-year figures, asserted against its Q4 releases' rows
by = {p["quarter"]: p for p in sheet["prints"]}
out = []


def company_eps(sid):
    """The rows of EPS without items and as reported, in the release's order (the quarter's table, then the year's), and the figures of each."""
    res = []
    for lab in (r"Adjusted net income", r"(?:As reported n|N)et income(?: \(loss\))?"):
        ls = [l for l in ROWS[load(sid)] if re.match(lab + r" per diluted share(?: \(\w\))? \|", norm(l))]
        for l in ls:
            need(sid, l)
        res.append([[num(c) for c in norm(l).split(" | ")[1:] if is_num(c)] for l in ls])
    assert len(res[0]) == len(res[1]), sid
    return res


def company_op(sid, reported):
    """Operating income without items from the table whose first figure is this quarter's reported one: [this quarter, year-ago], or None."""
    ls = [norm(l) for l in ROWS[sid]]
    for i, l in enumerate(ls):
        if re.match(r"(?:As reported o|O)perating income(?: \(loss\))? \|", l):
            j = next((j for j in range(i, min(i + 16, len(ls))) if re.match(r"Adjusted operating income(?: \(\w\))* \|", ls[j])), None)
            v = [num(c) for c in l.split(" | ")[1:] if is_num(c)]
            if j and v[:2] == reported:
                need(sid, ROWS[sid][i]), need(sid, ROWS[sid][j])
                return [num(c) for c in ls[j].split(" | ")[1:] if is_num(c)][:2]
    return None


for qn, sid, issued, eps_co, outlook, items, quotes in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, STM, 0, ENDS)
    TOT = r"Total operating (?:income|loss|income \(loss\))"
    rev, op, corp = row(s, "Total revenue", 2), row(s, TOT, 2), row(s, CORP, 2)
    r2, o2 = (row(s, "Completion and Production", 2, "^Revenue:"), row(s, "Drilling and Evaluation", 2, "^Revenue:")), (row(s, "Completion and Production", 2, "^Operating income"), row(s, "Drilling and Evaluation", 2, "^Operating income"))
    seg, ch = [o2[0][i] + o2[1][i] for i in (0, 1)], charges(s, 2)
    sap = row(s, SAP, 2) if has(s, SAP) else [0.0, 0.0]
    assert has(s, SAP) == (qn[-4:] + qn[:2] >= "2023Q2") and (f"${-sap[0]:.0f}M for a software upgrade" in items) == (sap[0] != 0), (qn, "the software upgrade", sap)
    assert all(r2[0][i] + r2[1][i] == rev[i] and seg[i] + corp[i] + sap[i] + ch[i] == op[i] for i in (0, 1)), (sid, "segments", seg, corp, sap, ch, op)
    pt, ge, sh = row(s, PRE, 2), row(s, EPS1, 2), row(s, SHR, 1)[0]
    g = sec(sid, r"^(?:By geographic region:|Revenue Comparison by Geographic Region)", 0)
    ar = {n: row(g, n, 2) for n in AREAS4}
    na = ar["North America"]
    assert all(sum(v[i] for v in ar.values()) == rev[i] for i in (0, 1)), (sid, "regions")
    ago = by[f"Q{q} {fy - 1}"]
    ar_ = ago["raw"]                               # the year-ago quarter is that quarter's own release
    assert [ar_[k] for k in ("rev_m", "na_m", "pt_m", "op_m", "seg_m")] == [rev[1], na[1], pt[1], op[1], seg[1]] and ge[1] == ago["eps_gaap"], (qn, "year-ago", ar_, ge)
    assert ar_["seg_adj_m"] == ar_["seg_m"], qn
    seg_a, op_a = list(seg), [op[0] - ch[0], ar_["op_adj_m"]]
    t = company_op(sid, op)
    assert t == op_a if t else ch == [0, 0], (qn, "the company's operating income without items", t, op_a)
    A, G = company_eps(sid)
    e, e0 = ge[0], ago["eps_q"]
    if A:                                          # the quarter's table: this quarter, the year-ago one, the one before
        assert G[0][:2] == ge and A[0][1] == e0, (qn, A, G, e0)
        e = A[0][0]
    assert e == (eps_co if A else ge[0]) and (eps_co is None) == (not A), (qn, e, eps_co)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "na_m": na[0], "na_prior_m": na[1], "seg_m": seg[0], "seg_prior_m": seg[1], "seg_adj_m": seg_a[0], "op_m": op[0], "op_prior_m": op[1], "op_adj_m": op_a[0],
           "pt_m": pt[0], "pt_prior_m": pt[1]}
    if op_a[1] != op[1]:
        raw.update(seg_prior_adj_m=seg_a[1], op_prior_adj_m=op_a[1])
    raw.update({k: v for k, v in (("corp_items_m", op_a[0] - op[0]), ("corp_items_prior_m", op_a[1] - op[1])) if v})
    m = lambda x, r: x / r * 100
    b = sec(sid, r"^Condensed Consolidated Balance Sheets", 0, r"^Condensed Consolidated Statements")
    assert not [l for l in ROWS[sid][b[1]:b[2]] if re.match(r"(?:Investments in marketable|Short-term notes|Short-term borrowings \|)", norm(l))], sid
    debt = row(b, "Long-term debt", 1)[0] + (row(b, CUR, 1)[0] if has(b, CUR) else 0)
    cash = row(b, "Cash and equivalents", 1)[0]
    cx = row(sec(sid, r"^Condensed Consolidated Statements of Cash Flows"), "Capital expenditures", 2)
    per = f"{PERIOD[q]} {fy}" if q in PERIOD else f"{fy}" if q == 4 else qn
    need(sid, f"HOUSTON – {issued}")
    for k in quotes + [outlook] + ([BUY[sid]] if sid in BUY else []):
        need(sid, k)
    bought = BUY.get(sid, "")
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"8-K {SOURCES[sid]['filed']}; the release was issued on {issued}", "raw": raw,
         "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(na[1], na[0]), "intl_pct": pct(rev[1] - na[1], rev[0] - na[0]),
         "seg_margin": round(m(seg_a[0], rev[0]), 2), "seg_margin_bp": round((m(seg_a[0], rev[0]) - m(seg_a[1], rev[1])) * 100 + 0.0, 1),
         "op_margin": round(m(op_a[0], rev[0]), 2), "op_margin_bp": round((m(op_a[0], rev[0]) - m(op_a[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "areas_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in ar.items() if n != "North America"),
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "outlook": outlook, "buyback_quote": bought,
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if q == 4:
        y = sec(sid, STM, 1, ENDS)
        yr, yp, yt = row(y, "Total revenue", 2), row(y, PRE, 2), row(y, TAX, 2)
        ye, ys = row(y, EPS1, 2), row(y, SHR, 2)
        g1, g2 = row(y, "Completion and Production", 2, "^Revenue:"), row(y, "Drilling and Evaluation", 2, "^Revenue:")
        ytd = [by[f"Q{i} {fy}"] for i in (1, 2, 3)]
        yo = row(y, TOT, 2)
        assert sum(x["raw"]["rev_m"] for x in ytd) + rev[0] == yr[0] and sum(x["raw"]["op_m"] for x in ytd) + op[0] == yo[0], (qn, "the quarters and the year")
        assert g1[0] + g2[0] == yr[0]
        av, gv = A[1], G[1]                        # the year's own table
        assert len(A) == 2 and gv == ye and av == [YEAR[fy], YEAR.get(fy - 1, 0.65)], (qn, av, gv, ye)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": av[0], "eps_reported": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
                          "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"income before income taxes as reported, its items included, {musd(yp[0])} on ${yr[0]:,.0f}M of revenue",
                          "tax_rate": r4(-yt[0] / yp[0]), "tax_note": f"{musd(-yt[0])} on the same income",
                          "groups": [["Completion and Production", g1[0], pct(g1[1], g1[0])], ["Drilling and Evaluation", g2[0], pct(g2[1], g2[0])]],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends ──
DIV = [("HL88", 0.12, "Halliburton’s board of directors has declared a 2022 first quarter dividend of twelve cents ($0.12) a share", "$0.12 a quarter, raised from $0.045 in January 2022"),
       ("HL93", 0.16, "Halliburton's board of directors has declared a 2023 first quarter dividend of sixteen cents ($0.16) per share", "$0.16 a quarter, raised from $0.12 in January 2023"),
       ("HL98", 0.17, "Halliburton's board of directors declared a 2024 first quarter dividend of seventeen cents ($0.17) per share", "$0.17 a quarter, raised from $0.16 in January 2024")]
sheet["dividends"] += [{"published": pub(s), "source": s, "quarterly": v, "quote": need(s, x), "note": n} for s, v, x, n in DIV]
n_q = 0
for acc in sorted(os.listdir(os.path.join(DIR, "tenq"))):                      # each 10-Q repeats the release's revenue, operating income and EPS, and names the dividend in force
    if os.path.isdir(os.path.join(DIR, "tenq", acc)):
        k_ = f"10-Q {acc}"
        SRC[k_] = (acc, "tenq", "", "")
        load(k_)
        k = next(i for i, l in enumerate(ROWS[k_]) if norm(l).startswith("Total revenue |"))      # in the statement of operations, the first table
        s = (k_, k, k + 36)
        rep = ACC[acc][0]
        p = next(p for p in reversed(out) if p["published"] <= rep and p["q"] < 4)
        assert row(s, EPS1, 1)[0] == p["eps_gaap"], (acc, rep, p["quarter"], "the 10-Q moves the quarter")
        assert row(s, "Total revenue", 1)[0] == p["raw"]["rev_m"] and row(s, r"(?:Total o|O)perating (?:income|loss|income \(loss\))", 1)[0] == p["raw"]["op_m"], (acc, "10-Q")
        rate = re.search(r"dividend rate (?:is|was) \$(0\.\d+) per common share", TXT[k_])
        assert float(rate[1]) == [d["quarterly"] for d in sheet["dividends"] if d["published"] <= rep][-1], (acc, rate[0])
        n_q += 1
assert n_q == 15
CHECK = {k: v for k, v in CHECK.items() if os.sep + "tenq" + os.sep not in k}      # the 10-Qs are not sources of the sheet

# ── notes, display only until the next release ──
sheet["notes"] += [
    {"published": pub("HL102"), "source": "HL102", "topic": "quarter", "quarter": "Q3 2024", "text": "a cybersecurity incident, before the Q3 2024 results",
     "quote": need("HL102", "On August 21, 2024, Halliburton Company (the “Company”) became aware that an unauthorized third party gained access to certain of its systems.")},
    {"published": pub("HL114"), "source": "HL114", "topic": "quarter", "quarter": "Q4 2026", "text": "a larger share repurchase authorization, before the Q4 2026 results",
     "quote": need("HL114", "authorized the Company to repurchase an additional $3.7 billion of shares of its common stock under its existing share repurchase program.")}]

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; 2012 and later at the company's own figure ──
DEMAND = "Demand for our services and products is particularly sensitive to the level of exploration, development, and production activity of, and the corresponding capital spending by, oil and natural gas companies"
WORLD = "We are one of the world’s largest diversified energy services companies."
COMP = "Our services and products are sold in highly competitive markets throughout the world."
GREEN = ("Changes in or the adoption or enactment of laws, regulations, treaties or international agreements related to greenhouse gases, climate change, {} alternative energy sources, including changes that may make it more expensive "
         "to explore for and produce oil and natural gas, may negatively impact demand for our services and products.")
RANGE_ = "a comprehensive range of services and products to the energy industry"
TOOLS = "Examples of these digital technologies include analytics, automation, and cloud services."
LANDMARK = "provides cloud based digital services and artificial intelligence solutions on an open architecture for subsurface insights"
AI_RISK = "technology trends, including artificial intelligence and machine learning"
CO = {"2013": (3.15, "HL44"), "2014": (4.02, "HL50"), "2015": (1.56, "HL55"), "2017": (1.22, "HL67"), "2018": (1.90, "HL72"), "2019": (1.24, "HL77"), "2020": (0.65, "HL83"), "2012": (3.00, "HL44"),
      **{str(p["fy"]): (YEAR[p["fy"]], p["source"]) for p in out if p["q"] == 4}}
for sid, y in (("HL89", 2021), ("HL94", 2022), ("HL99", 2023), ("HL105", 2024), ("HL110", 2025)):
    load(sid)
    s = max(((sid, i, i + 40) for i, l in enumerate(ROWS[sid]) if re.match(r"(?:HALLIBURTON COMPANY ?)?Consolidated Statements of Operations$", norm(l))), key=lambda z: z[1])
    rev, eps, sh = row(s, "Total revenue", 3), row(s, r"(?:Diluted n|N)et income(?: \(loss\))? per share", 3), row(s, SHR, 3)
    pt, tx, opi = row(s, PRE, 3), row(s, TAX, 3), row(s, r"Operating income(?: \(loss\))?", 3)
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    excluded = dict(v0["eps_excluded"])
    assert list(excluded) == ["2016"]
    for i in range(3):
        k = str(y - i)
        if k in v0["revenue_usd_b"]:               # no 10-K of the range moves an earlier year
            assert v0["revenue_usd_b"][k] == r4(rev[i] / 1000) and v0["eps_detail"][k]["gaap"] == eps[i] and v0["diluted_shares_m"][k] == sh[i], (sid, k, rev, eps, sh)
        H["revenue_usd_b"][k], H["diluted_shares_m"][k] = r4(rev[i] / 1000), sh[i]
        H["shares_detail"][k] = {"printed_m": sh[i], "source": sid, "times": 1}
        H["eps_normalized"][k] = CO[k][0]
        H["eps_detail"][k] = {"printed": CO[k][0], "source": CO[k][1], "divided_by": 1, "gaap": eps[i], "gaap_source": sid, "basis": "before the items the company lists, as its Q4 release published it"}
    keep = [str(z) for z in range(y - 9, y + 1)]
    H = {k: {z: v[z] for z in keep if z in v} for k, v in H.items()}
    a = by[f"Q4 {y}"]["fy_actual"]
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and eps[0] == a["eps_reported"] and H["diluted_shares_m"][str(y)] == a["diluted_shares_m"], (sid, a)
    assert H["eps_normalized"][str(y)] == a["eps_normalized"] and opi[0] == sum(by[f"Q{i} {y}"]["raw"]["op_m"] for i in (1, 2, 3, 4))
    assert round(pt[0] / rev[0] * 100, 2) == a["pretax_margin"] and r4(-tx[0] / pt[0]) == a["tax_rate"]
    g = sec(sid, rf"(?i)^RESULTS OF OPERATIONS IN {y} COMPARED TO {y - 1}$", -1)
    c_, e_ = row(g, "Completion and Production", 2), row(g, "Drilling and Evaluation", 2)
    grp = [["Completion and Production", c_[0], pct(c_[1], c_[0])], ["Drilling and Evaluation", e_[0], pct(e_[1], e_[0])]]
    assert c_[0] + e_[0] == rev[0] and c_[1] + e_[1] == rev[1] and grp == a["groups"], (sid, grp)
    ws = [need(sid, x) for x in (WORLD, DEMAND, COMP)]
    ids = {d["source"] for D in ("eps_detail", "shares_detail") for d in H[D].values()} | {d["gaap_source"] for d in H["eps_detail"].values()} | {"HL62"}
    co = [k for k in sorted(CO) if k in H["eps_normalized"]]
    assert co == list(H["eps_normalized"]) and all(H["eps_normalized"][k] == CO[k][0] for k in co), sid      # from the FY2021 vintage every year is the company's own figure
    doc = SRC[sid][2].replace(" Form", "")
    assert not re.search(r"(?i)\b(?:e-?commerce|streaming|crypto\w*|bitcoin|blockchain|generative|glp-?1|obesity|diabetes|snacks?|beverages?)\b", TXT[sid]), sid
    green = need(sid, GREEN.format("and" if y == 2021 else "or"))
    need(sid, RANGE_), need(sid, TOOLS), need(sid, LANDMARK)
    assert (AI_RISK in TXT[sid]) == (y >= 2024), (sid, "artificial intelligence among the technology trends")
    ev = "increased demand for alternative energy and " + ("" if y == 2021 else "use of ") + "electric vehicles"
    reads = {"CLOUD": (f"does not apply: the {doc} names cloud services among the digital technologies Halliburton itself uses ('{TOOLS.rstrip('.')}') and among those its Landmark software line sells ('{LANDMARK}'), "
                       "not as a rival to its products"),
             "ECOMMERCE": f"does not apply: the {doc} does not contain the word 'e-commerce', and Halliburton has no retail or distribution business",
             "STREAMING": f"does not apply: the {doc} does not contain the word 'streaming', and Halliburton has no television business",
             "ENERGY_TRANSITION": (f"does not apply: Halliburton provides '{RANGE_}', and the reserves and the refineries belong to its customers; the {doc} names the "
                                   f"climate rules as a risk to their activity, not to assets of its own ('{green.rstrip('.')}')"),
             "EV": f"does not apply: Halliburton makes no vehicles or parts for them and sells no fuel; the {doc} names '{need(sid, ev)}' among the factors in the demand for its customers' oil and gas",
             "CRYPTO": f"does not apply: the {doc} names no cryptocurrency or blockchain, and Halliburton has no payments, banking or exchange business",
             # GENAI goes live on 2022-11-30, on the FY2021 10-K
             "GENAI": (f"does not apply: the {doc} does not contain the word 'generative' and names artificial intelligence as something its Landmark software line sells ('{LANDMARK}')"
                       + (f", and among the trends its products must keep up with ('{need(sid, AI_RISK)}')" if y >= 2024 else "")
                       + f"; the core of its revenue is work and equipment at the well, which the {doc} does not describe as open to substitution by software")}
    if y >= 2022:                                  # GLP1 goes live on 2023-08-08, on the FY2022 10-K
        reads["GLP1"] = f"does not apply: the {doc} names no such drug, and Halliburton sells no food, drink or medical device"
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(ids - {sid}, key=lambda x: int(x[2:]), reverse=True), "fy_label": f"FY{y % 100:02d}", "company": "Halliburton Company", "exchange": "NYSE", "symbol": "HAL",
           "business_line": "oilfield services (Completion and Production; Drilling and Evaluation)", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
           "eps_excluded": excluded,
           "normalization": "diluted EPS from continuing operations, the company's own figures before the items it lists: " + ", ".join(f"{k} {usd(CO[k][0])} (reported {usd(H['eps_detail'][k]['gaap'])})" for k in co)
                            + "".join(f"; {k} is excluded: {v}" for k, v in excluded.items()),
           "pe_window_start": None, "one_off_test": {},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"{musd(-tx[0])} on the same income ({sid})", "groups": grp, "groups_basis": f"FY{y % 100:02d} revenue by segment, $M ({sid})",
           "why": "CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '" + ws[2].rstrip(".") + "'", "theme_reads": reads}
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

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
