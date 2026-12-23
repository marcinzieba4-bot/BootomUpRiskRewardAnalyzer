#!/usr/bin/env python3
"""
Extend retro/facts/HAL.json (Halliburton Company, NYSE: HAL, CIK 45012) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "HAL 2014-2017"). The readers (sec(), row(), need(), num(), prices()) are gen_hal.py's own, taken from its source.

    python3 retro/tools/edgar.py index 45012 DIR
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/hal/gen_hal_2014.py DIR       # -> retro/facts/HAL.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_hal_2010.py writes. To rebuild from
nothing, run gen_hal.py, gen_hal_2010.py, then this file. Every figure is read from its own row by label. Asserted: the segments, corporate costs and
(from 2015) the lines of charges add to operating income; the regions add to revenue; each year-ago quarter equals that quarter's own release, with and
without items; the quarters add to the year; each full year agrees between the release and the 10-K; the 10-Ks repeat the earlier years; each 10-Q repeats
its release; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2017-12-31 are read.

Figures without items. A quarter: the release's own figure where it gives one, else as reported. The year-ago quarter: the same table's figure where it has
that column, else the company's figure in that quarter's own release. A full year: the company's own figure, which the Q4 releases print from 2013 (2012 and
2013 in the Q4 2013 release, 2014 and 2015 in their own): the section's rule for 2002. 2016 is a loss on that figure too, so it leaves the EPS history.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_hal.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_hal.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "96acc097594b69dbedd5211dc3a3ac385796ac083517f7b3f8d2bd5102c857ef"
Q8 = "results (8-K)"
VIN = "history vintage"
SRC = {
    "HL44": ("0000045012-14-000066", "eightk", f"Q4 and full-year 2013 {Q8}", "the Q4 2013 print, the 2013 figures, 2012 and 2013 without items and the $0.15 quarterly dividend"),
    "HL45": ("0000045012-14-000069", "tenk", "FY2013 Form 10-K", f"the FY2013 {VIN}: 2009-2013; the business and demand sentences"),
    "HL46": ("0000045012-14-000182", "eightk", f"Q1 2014 {Q8}", "the Q1 2014 print"),
    "HL47": ("0000045012-14-000275", "eightk", f"Q2 2014 {Q8}", "the Q2 2014 print"),
    "HL48": ("0000045012-14-000338", "eightk", f"Q3 2014 {Q8}", "the Q3 2014 print and the 20% dividend increase"),
    "HL49": ("0001193125-14-415370", "exhibit", "agreement to combine with Baker Hughes (8-K, press release)", "the agreed purchase of Baker Hughes"),
    "HL50": ("0000045012-15-000035", "eightk", f"Q4 and full-year 2014 {Q8}", "the Q4 2014 print and the 2014 figures"),
    "HL51": ("0000045012-15-000040", "tenk", "FY2014 Form 10-K", f"the FY2014 {VIN}: 2010-2014; the business and demand sentences"),
    "HL52": ("0000045012-15-000076", "eightk", f"Q1 2015 {Q8}", "the Q1 2015 print"),
    "HL53": ("0000045012-15-000101", "eightk", f"Q2 2015 {Q8}", "the Q2 2015 print"),
    "HL54": ("0000045012-15-000154", "eightk", f"Q3 2015 {Q8}", "the Q3 2015 print"),
    "HL55": ("0000045012-16-000268", "eightk", f"Q4 and full-year 2015 {Q8}", "the Q4 2015 print and the 2015 figures"),
    "HL56": ("0000045012-16-000272", "tenk", "FY2015 Form 10-K", f"the FY2015 {VIN}: 2011-2015; the business and demand sentences"),
    "HL57": ("0000045012-16-000288", "eightk", "first-quarter 2016 operational update (8-K)", "a rounded Q1 2016 revenue figure before the results, in words"),
    "HL58": ("0000045012-16-000290", "eightk", f"Q1 2016 {Q8}", "the Q1 2016 print"),
    "HL59": ("0000045012-16-000295", "eightk", "termination of the merger agreement (8-K)", "the end of the agreed purchase of Baker Hughes and its $3.5B fee"),
    "HL60": ("0000045012-16-000328", "eightk", f"Q2 2016 {Q8}", "the Q2 2016 print"),
    "HL61": ("0000045012-16-000388", "eightk", f"Q3 2016 {Q8}", "the Q3 2016 print"),
    "HL62": ("0000045012-17-000039", "eightk", f"Q4 and full-year 2016 {Q8}", "the Q4 2016 print and the 2016 figures"),
    "HL63": ("0000045012-17-000047", "tenk", "FY2016 Form 10-K", f"the FY2016 {VIN}: 2012-2016; the business and demand sentences"),
    "HL64": ("0000045012-17-000089", "eightk", f"Q1 2017 {Q8}", "the Q1 2017 print"),
    "HL65": ("0000045012-17-000154", "eightk", f"Q2 2017 {Q8}", "the Q2 2017 print"),
    "HL66": ("0000045012-17-000214", "eightk", f"Q3 2017 {Q8}", "the Q3 2017 print"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_hal.py (readers)", "exec"))
_load = load


def load(sid):
    """gen_hal.py's reader, and the press release that an 8-K carries as its exhibit 99.1."""
    if sid in TXT or SRC[sid][1] != "exhibit":
        return _load(sid)
    fs = glob.glob(os.path.join(DIR, "eightk", SRC[sid][0], "EX-99.1__*.rows.txt"))
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2013 sheet ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits")
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet.pop("notes", None)                       # this range's own list
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_hal_2010.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Halliburton Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/45012/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
musd = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── prints ──
STM, ENDS = r"^Condensed Consolidated Statements of Operations", r"^Condensed Consolidated (?:Balance|Statements)"
AREAS4 = ("North America", "Latin America", "Europe/Africa/CIS", "Middle East/Asia")
ADJ = r"^Adjusted operating income by geographic region"
# quarter, source, issue date, operating income without items (Y the table by region; T a reconciliation; N none), its columns (T only: this quarter's, the year-ago one's or None),
# EPS without items (None: as reported), its row's columns likewise, sentence on markets, items, further quotations
PRINTS = [
    ("Q4 2013", "HL44", "On January 21, 2014", "Y", None, 0.93, None,
     "We are optimistic about our ability to grow our North America revenue and margins, and to realize continued revenue and margin growth in our international business, which we believe will result in double-digit growth in our earnings per share in 2014.",
     "EPS and margins as the company states them before $38M of restructuring charges ($28M after tax)",
     ["$798 million, or $0.93 per diluted share, excluding restructuring charges of $28 million, after-tax, or $0.03 per diluted share"]),
    ("Q1 2014", "HL46", "On April 21, 2014", "Y", None, None, 0,
     "We are optimistic about the potential for increased activity levels in the second half of the year, and expect North America margins to expand over the remainder of 2014.",
     "the release names none in the quarter; the year-ago EPS and margins are the company's before a $1,000M charge on the Macondo litigation ($637M after tax)",
     ["$624 million, or $0.67 per diluted share, excluding a $637 million charge, after-tax, or $0.68 per diluted share, to increase a reserve related to the Macondo litigation"]),
    ("Q2 2014", "HL47", "On July 21, 2014", "N", None, None, None,
     "“We expect North America activity levels to continue to improve, with margins approaching 20% in the third quarter.",
     "the release names none in the quarter; the year-ago EPS and margins are that quarter's own release's, before a $55M charitable contribution booked after it",
     ["Includes a $55 million, pre-tax, charge in the three months ended June 30, 2013, related to a charitable contribution to the National Fish and Wildlife Foundation."]),
    ("Q3 2014", "HL48", "On October 20, 2014", "Y", None, 1.19, 1,
     "Service intensity levels surged to unprecedented levels, as completion volumes per well were up more than 50% compared to the third quarter of last year, and we expect this level of activity to continue.",
     "EPS and margins as the company states them before a $195M gain on the Macondo well incident ($0.14 a share), booked in corporate costs, and the year-ago ones before $54M of restructuring charges",
     ["for a total $195 million positive adjustment to operating income", "Macondo-related activity | 195 | 0.14 | — | —"]),
    ("Q4 2014", "HL50", "On January 20, 2015", "Y", None, 1.19, None,
     "“We delivered an excellent 2014, but it is clear that 2015 will be a challenging year for the industry.",
     "EPS and margins as the company states them before $129M of restructuring charges ($90M after tax) and $17M of costs of the agreed purchase of Baker Hughes ($19M after tax), and the year-ago ones before $38M of restructuring charges",
     ["excluding restructuring charges of $90 million, after-tax, or $0.11 per diluted share, and Baker Hughes acquisition-related costs of $19 million, after-tax, or $0.02 per diluted share"]),
    ("Q1 2015", "HL52", "On April 20, 2015", "T", (0, 1), 0.49, None,
     "“Industry prospects will continue to be challenged in the coming quarters, and visibility to the ultimate depth and length of this cycle remains uncertain.",
     "EPS and the operating margin as the company states them before $1,208M of impairments and other charges ($823M after tax) and $39M of costs of the agreed purchase of Baker Hughes ($35M after tax), and EPS before a $199M currency loss in Venezuela",
     ["recorded approximately $823 million, after-tax, or $0.97 per diluted share, in company-wide charges", "Halliburton also recorded a Venezuela currency devaluation loss of $199 million, or $0.23 per diluted share, and Baker Hughes acquisition-related costs of $35 million, after-tax, or $0.04 per diluted share."]),
    ("Q2 2015", "HL53", "On July 20, 2015", "T", (0, 1), 0.44, None,
     "“We expect the global markets will remain transitional, and in these times, operational execution is an even more critical source of differentiation.",
     "EPS and the operating margin as the company states them before $306M of impairments and other charges ($258M after tax) and $83M of costs of the agreed purchase of Baker Hughes ($67M after tax); depreciation that stopped on businesses held for sale, $53M after tax or $0.06 a share, lifts both and stays in",
     ["This resulted in a positive impact to reported results of $53 million, after-tax, or $0.06 per diluted share.", "Halliburton recorded Baker Hughes acquisition-related costs of $67 million, after-tax, or $0.08 per diluted share, in the second quarter of 2015"]),
    ("Q3 2015", "HL54", "On October 19, 2015", "T", (0, 1), 0.31, None,
     "There are a number of moving parts in the market today, and we are not going to try to call the exact shape of recovery, but we expect that the longer it takes, the sharper it will be.",
     "EPS and the operating margin as the company states them before $381M of impairments and other charges ($257M after tax) and $82M of costs of the agreed purchase of Baker Hughes ($62M after tax), and the year-ago ones before the $195M gain on the Macondo well incident",
     ["asset write-offs and severance costs of approximately $257 million, after-tax, or $0.30 per diluted share, in the third quarter of 2015", "Halliburton recorded Baker Hughes acquisition-related costs of $62 million, after-tax, or $0.07 per diluted share, in the third quarter of 2015"]),
    ("Q4 2015", "HL55", "On January 25, 2016", "T", (0, 1), 0.31, None,
     "“2016 is expected to be another challenging year for the industry.",
     "EPS and the operating margin as the company states them before $282M of impairments and other charges ($192M after tax) and $105M of costs of the agreed purchase of Baker Hughes ($79M after tax), and EPS before $27M after tax of interest on the debt issued for it; the year-ago ones before $129M and $17M of the same two",
     ["asset write-offs and severance costs of approximately $192 million, after-tax, or $0.22 per diluted share, in the fourth quarter of 2015", "Halliburton also incurred $27 million, after-tax, or $0.03 per diluted share, of interest expense associated with the $7.5 billion debt issuance in the fourth quarter of 2015."]),
    ("Q1 2016", "HL58", "On May 3, 2016", "T", (0, 1), 0.07, None,
     "The rig count declined to historic lows during the quarter, in the face of continued depressed commodity prices, which created further widespread pricing pressure and activity reductions for the company's products and services on a global basis.",
     "EPS and the operating margin as the company states them before $2,766M of impairments and other charges ($2,051M after tax) and $538M of costs of the ended purchase of Baker Hughes ($378M after tax), and EPS before $45M after tax of interest on the debt issued for it; the year-ago ones before $1,208M and $39M of the same two",
     ["asset impairments and severance costs of approximately $2.1 billion, after-tax, or $2.39 per diluted share, in the first quarter of 2016", "Halliburton recorded Baker Hughes acquisition-related costs of $378 million, after-tax, or $0.44 per diluted share, in the first quarter of 2016",
      "Impairments and other charges, net of tax (a) | 2,051 | 192", "Halliburton also incurred $45 million, after-tax, or $0.05 per diluted share, of interest expense"]),
    ("Q2 2016", "HL60", "On July 20, 2016", "T", (0, 1), -0.14, None,
     "We expect to see a modest uptick in rig count during the second half of the year.",
     "EPS and the operating margin as the company states them before $3,519M for the fee and costs of ending the purchase of Baker Hughes and $423M of impairments and other charges, and EPS before a $41M debt redemption ($3,087M after tax in all); the year-ago ones before $83M and $306M of the first two",
     ["Halliburton paid a $3.5 billion termination fee which was recognized during the quarter", "Total adjustments, net of tax | 3,087 | 2,474"]),
    ("Q3 2016", "HL61", "On October 19, 2016", "T", (None, 0), None, None,
     "“As we look forward, we expect an increased commodity price to stimulate rig count growth.",
     "the release names none in the quarter; the year-ago EPS and operating margin are the company's before $381M of impairments and other charges and $82M of costs of the purchase of Baker Hughes", []),
    ("Q4 2016", "HL62", "On January 23, 2017", "T", (0, 1), 0.04, 1,
     "We do not expect to see an inflection in the international markets until the latter half of 2017.",
     "EPS and the operating margin as the company states them before $169M of impairments and other charges and a $54M class action settlement ($184M after tax in all), and the year-ago ones before $282M and $105M of charges; $92M of currency losses stay in EPS",
     ["excluding impairments and other charges and a class action lawsuit settlement, was $35 million, or $0.04 per diluted share", "Class action lawsuit settlement | 54 | — | 54 | —", "Total adjustments, net of tax | 184 | 298 | 5,745 | 1,998",
      "Halliburton incurred approximately $92 million of foreign currency exchange losses that were included in the company’s $0.04 adjusted income from continuing operations per diluted share."]),
    ("Q1 2017", "HL64", "On April 24, 2017", "T", (0, None), 0.04, None,
     "While we believe that the first quarter represents the bottom in the Eastern Hemisphere rig count, the full year average for 2017 will likely be only marginally higher than the full year average for 2016.",
     "EPS as the company states it before $104M of costs of redeeming debt early ($66M after tax), none of it in operating income; the year-ago EPS and operating margin are the company's before $2,766M of impairments and other charges and $538M of costs of the ended purchase of Baker Hughes",
     ["Costs related to the early extinguishment of debt | 104 | —", "Total adjustments, net of tax | 66 | 184"]),
    ("Q2 2017", "HL65", "On July 24, 2017", "T", (0, None), 0.23, None,
     "“Overall, I am confident about Halliburton’s ability to grow North America margins, and continue to maintain the run rate for our international business.",
     "EPS and the operating margin as the company states them before a $262M write-down of a promissory note in Venezuela ($173M after tax); $42M of litigation settlements and executive compensation stay in; the year-ago ones are the company's before $3,519M for ending the purchase of Baker Hughes and $423M of impairments and other charges",
     ["excluding a fair market value adjustment associated with an expected promissory note in Venezuela, was $201 million, or $0.23 per diluted share", "Includes an aggregate $42 million of litigation settlements and one-time executive compensation charges", "Total adjustments, net of tax | 173 | 66"]),
    ("Q3 2017", "HL66", "On October 23, 2017", "T", (0, None), None, None,
     "I am confident we are working on the right things that create the most value and generate the highest returns.", "the release names none in the quarter or the year-ago one", []),
]
TARGET = {"HL44": "In 2014, we expect low double-digit year-over-year growth in Eastern Hemisphere revenue",
          "HL48": "Despite geopolitical headwinds in Russia and the Middle East, we continue to forecast full-year Eastern Hemisphere revenue expansion in the low double-digits."}
QUARTER_GUIDE = {"HL46": "We expect earnings per share to grow approximately 25% in the second quarter, with further increases to follow."}
BUY = {"HL44": "We repurchased approximately $4.4 billion, or 10%, of our outstanding shares of common stock.",
       "HL46": "During the first quarter of 2014, Halliburton repurchased approximately 9 million shares of common stock at a total cost of $500 million.",
       "HL47": "Our board recently approved an additional $4.8 billion in stock repurchase authorization, to a new total repurchase capacity of $6 billion.",
       "HL48": "During the third quarter of 2014, Halliburton repurchased approximately 4.4 million shares of common stock at a total cost of $300 million."}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PERIOD = {2: "the first six months of", 3: "the first nine months of"}
LI = r"(?:Income|Loss|Income \(loss\))"
IC = LI + r" from continuing operations"
PRE = LI + r"(?: from continuing operations)? before income taxes"
DIL = r"^Diluted (?:income|loss|income \(loss\)) per share"
ONE = r"(?:Basic and d|D)iluted net (?:income|loss|income \(loss\)) per share(?: attributable to company)?"
SHR = r"(?:Basic and d|D)iluted weighted average common shares outstanding"
CORP = r"Corporate and other(?: \(\w\))?"
CHARGE = r"(?:Impairments and other charges(?: \(\w\))?|Baker Hughes .*|Merger.*)"
CUR = r"(?:Short-term borrowings and c|C)urrent maturities of long-term debt(?: \(\w\))?"
by = {p["quarter"]: p for p in sheet["prints"]}
out = []


def has(s, label):
    return any(re.fullmatch(label, norm(l).split(" | ")[0]) for l in ROWS[s[0]][s[1]:s[2]])


def eps_row(s, n):
    """Diluted EPS from continuing operations; from Q3 2016 the releases print one line, basic and diluted (nothing discontinued in those columns, or named)."""
    if has(s, ONE):
        dis = [l for l in ROWS[s[0]][s[1]:s[2]] if re.match(LI + r" from discontinued", norm(l))]
        assert not dis or s[0] == "HL64" and all(num(norm(l).split(" | ")[1]) == 0 for l in dis), (s, dis)
        return row(s, ONE, n)
    return row(s, IC, n, DIL)


def charges(s, n):
    """The lines of charges printed below corporate costs (from Q1 2015), added up."""
    t, on = [0.0] * n, False
    for l in ROWS[s[0]][s[1]:s[2]]:
        c = [norm(x) for x in l.split(" | ")]
        on = on or c[0].startswith("Operating income") or c[0].startswith("Operating loss")
        if c[0].startswith("Total operating"):
            break
        if on and re.fullmatch(CHARGE, c[0]):
            need(s[0], l)
            v = [num(x) for x in c[1:] if is_num(x)][:n]
            t = [a + b for a, b in zip(t, v)]
    return t


def adjusted(sid):
    """The table of operating income without items, by region (the first in a release: the quarter's): [this quarter, year-ago] segments and corporate costs."""
    s = sec(sid, ADJ, 0)
    y = re.findall(r"\| (20\d\d)", norm(ROWS[sid][s[1]]))
    c_, d_ = row(s, "Total", 2, r"^Completion and Production:"), row(s, "Total", 2, r"^Drilling and Evaluation:")
    for part, tot in (("^Completion and Production:", c_), ("^Drilling and Evaluation:", d_)):        # the regions add to each segment
        v = [row(s, n, 2, part) for n in AREAS4]
        assert [sum(x[i] for x in v) for i in (0, 1)] == tot, (sid, part, v, tot)
    cp, tl = row(s, CORP, 2), row(s, r"(?:Adjusted total|Total adjusted) operating income(?: \(\w\))?|Total(?: adjusted)? operating income", 2)
    assert tl == [c_[i] + d_[i] + cp[i] for i in (0, 1)], (sid, "total without items", tl)
    return [int(v) for v in y[:2]], [c_[i] + d_[i] for i in (0, 1)], cp


def adj_eps(sid):
    """The rows of EPS as reported and without items, in the release's order (the quarter's, then the year's)."""
    G = r"As[ -]reported (?:income|loss|income \(loss\)|\(loss\)) from continuing operations per diluted share"
    res = []
    for lab in (r"Adjusted (?:income|loss|income \(loss\)) from continuing operations per diluted share", G):
        ls = [l for l in ROWS[load(sid)] if re.fullmatch(lab + r"(?: \(\w\))?", norm(l).split(" | ")[0])]
        for l in ls:
            need(sid, l)
        res.append([[num(norm(c)) for c in l.split(" | ")[1:] if is_num(norm(c)) and not re.fullmatch(r"\(\w\)", norm(c))] for l in ls])
    return res


for qn, sid, issued, mode, cols, eps_co, ago_col, outlook, items, quotes in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, STM, 0, ENDS)
    rev, op, corp = row(s, "Total revenue", 2), row(s, r"Total operating (?:income|loss|income \(loss\))", 2), row(s, CORP, 2)
    r2, o2 = (row(s, "Completion and Production", 2, "^Revenue:"), row(s, "Drilling and Evaluation", 2, "^Revenue:")), (row(s, "Completion and Production", 2, "^Operating income"), row(s, "Drilling and Evaluation", 2, "^Operating income"))
    seg, ch = [o2[0][i] + o2[1][i] for i in (0, 1)], charges(s, 2)
    assert all(r2[0][i] + r2[1][i] == rev[i] and seg[i] + corp[i] + ch[i] == op[i] for i in (0, 1)), (sid, "segments", seg, corp, ch, op)
    assert fy >= 2015 or ch == [0, 0], (sid, "the lines of charges start in 2015")
    pt, ge, sh = row(s, PRE, 2), eps_row(s, 2), row(s, SHR, 1)[0]
    g = sec(sid, r"^(?:Total (?:by )?revenue by region:|By geographic region:)", 0)
    ar = {n: row(g, n, 2) for n in AREAS4}
    na = ar["North America"]
    assert all(sum(v[i] for v in ar.values()) == rev[i] for i in (0, 1)), (sid, "regions")
    ago = by[f"Q{q} {fy - 1}"]
    ar_ = ago["raw"]
    seam = 55 if qn == "Q2 2014" else 0           # the contribution of 2013 that the 10-Q of 2013-07-26 booked after the release
    # the year-ago quarter is that quarter's own release; from Q4 2015 its charges stand on their own lines, so its segments are printed without them
    assert ar_["rev_m"] == rev[1] and ar_["na_m"] == na[1] and ar_["op_m"] - seam == op[1] and seg[1] == (ar_["seg_adj_m"] if ch[1] else ar_["seg_m"]), (qn, "year-ago")
    assert ge[1] == ago["eps_gaap"] or seam and (ge[1], ago["eps_gaap"]) == (0.69, 0.73), (qn, ge, ago["eps_gaap"])
    seg_a, op_a = [seg[0], ar_["seg_adj_m"]], [op[0], ar_["op_adj_m"]]
    if mode == "Y":
        yy, sa, cp = adjusted(sid)
        assert yy == [fy, fy - 1], (sid, yy)
        assert sa[1] == seg_a[1] and sa[1] + cp[1] == op_a[1], (sid, "the year-ago quarter without items", sa, cp, seg_a, op_a)
        seg_a[0], op_a[0] = sa[0], sa[0] + cp[0]
    elif mode == "T":
        t_ = sec(sid, r"^Reconciliation of As Reported Operating Income(?: \(Loss\))? to Adjusted Operating Income", 0)
        n = max(c for c in cols if c is not None) + 1
        a_, g_ = row(t_, r"Adjusted operating income(?: \(\w\))?", n), row(t_, r"As reported operating (?:income|income \(loss\))", n)
        if cols[0] is not None:
            assert g_[cols[0]] == op[0], (sid, g_)
            op_a[0] = a_[cols[0]]
        if cols[1] is not None:
            assert g_[cols[1]] == op[1] and a_[cols[1]] == op_a[1], (sid, a_, g_, op_a)
        assert cols[0] is None or op_a[0] - op[0] == -ch[0] + (54 if qn == "Q4 2016" else 0), (sid, "the items equal the lines of charges (and the class action settlement in corporate costs)")
    else:
        assert not [l for l in ROWS[sid] if re.search(ADJ, norm(l)) or "Adjusted operating income" in l], (sid, "a table without items")
    e, e0 = eps_co if eps_co is not None else ge[0], ago["eps_q"]
    A, G = adj_eps(sid)
    if eps_co is not None:
        assert A[0][0] == eps_co and G[0][0] == ge[0], (qn, A, G)
    if ago_col is not None:
        assert A[0][ago_col] == e0 and G[0][ago_col] == ge[1], (qn, A, G, e0)
    if eps_co is None and ago_col is None:
        assert not A or f"{QEND[q]}, {fy}" not in " ".join(ROWS[sid][i] for i in range(sec(sid, r"^As[ -]reported .* per diluted share")[1] - 12, sec(sid, r"^As[ -]reported .* per diluted share")[1])), (qn, "a figure without items?")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "na_m": na[0], "na_prior_m": na[1], "seg_m": seg[0], "seg_prior_m": seg[1], "seg_adj_m": seg_a[0], "op_m": op[0], "op_prior_m": op[1], "op_adj_m": op_a[0],
           "pt_m": pt[0], "pt_prior_m": pt[1]}
    ci = [(op_a[i] - op[i]) - (seg_a[i] - seg[i]) for i in (0, 1)]
    if seg_a[1] != seg[1] or op_a[1] != op[1]:
        raw.update(seg_prior_adj_m=seg_a[1], op_prior_adj_m=op_a[1])
    raw.update({k: v for k, v in (("corp_items_m", ci[0]), ("corp_items_prior_m", ci[1])) if v})
    m = lambda x, r: x / r * 100
    b = sec(sid, r"^Condensed Consolidated Balance Sheets", 0, r"^Condensed Consolidated Statements")
    assert not has(b, "Investments in marketable securities") and not has(b, "Short-term notes payable") and not has(b, "Short-term borrowings"), sid
    debt = row(b, "Long-term debt", 1)[0] + (row(b, CUR, 1)[0] if has(b, CUR) else 0)
    cash = row(b, "Cash and equivalents", 1)[0]
    cx = row(sec(sid, r"^Condensed Consolidated Statements of Cash Flows"), "Capital expenditures", 2)
    per = f"{PERIOD[q]} {fy}" if q in PERIOD else f"{fy}" if q == 4 else qn
    for k in quotes + [outlook, issued] + [d[sid] for d in (TARGET, BUY, QUARTER_GUIDE) if sid in d]:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"8-K {SOURCES[sid]['filed']}; the release was issued {issued[0].lower() + issued[1:]}", "raw": raw,
         "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(na[1], na[0]), "intl_pct": pct(rev[1] - na[1], rev[0] - na[0]),
         "seg_margin": round(m(seg_a[0], rev[0]), 2), "seg_margin_bp": round((m(seg_a[0], rev[0]) - m(seg_a[1], rev[1])) * 100 + 0.0, 1),
         "op_margin": round(m(op_a[0], rev[0]), 2), "op_margin_bp": round((m(op_a[0], rev[0]) - m(op_a[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "areas_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in ar.items() if n != "North America"),
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "outlook": outlook, "buyback_quote": BUY.get(sid, ""),
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if sid in TARGET:
        p["target_quote"] = TARGET[sid]
    if sid in QUARTER_GUIDE:
        p["quarter_guide"] = QUARTER_GUIDE[sid]
    if q == 4:
        y = sec(sid, STM, 1, ENDS)
        yr, yp = row(y, "Total revenue", 2), row(y, PRE, 2)
        yt = row(y, r"(?:Provision for income taxes|Income tax benefit(?: \(provision\))?)(?: \(\w\))?", 2)
        ye, ys = eps_row(y, 2) if fy != 2016 else row(y, IC, 2, DIL), row(y, SHR, 2)
        g1, g2 = row(y, "Completion and Production", 2, "^Revenue:"), row(y, "Drilling and Evaluation", 2, "^Revenue:")
        ytd = [by[f"Q{i} {fy}"] for i in (1, 2, 3)]
        off = 55 if fy == 2013 else 0
        assert sum(x["raw"]["rev_m"] for x in ytd) + rev[0] == yr[0] and sum(x["raw"]["op_m"] for x in ytd) + op[0] - off == row(y, r"Total operating (?:income|loss|income \(loss\))", 1)[0], (qn, "the quarters and the year")
        assert g1[0] + g2[0] == yr[0]
        # the full year without items: the company's own row, its second table (Q4 2016: the last two columns of one table)
        av, gv = (A[0][2:], G[0][2:]) if fy == 2016 else (A[1], G[1])
        assert gv == ye and av[1] == {2013: 3.00, 2014: 3.15, 2015: 4.02, 2016: 1.56}[fy], (qn, av, gv, ye)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": av[0] if av[0] > 0 else None, "eps_reported": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
                          "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"income from continuing operations before income taxes as reported, its items included, {musd(yp[0])} on ${yr[0]:,.0f}M of revenue",
                          "tax_rate": r4(-yt[0] / yp[0]), "tax_note": f"{musd(-yt[0])} on the same income",
                          "groups": [["Completion and Production", g1[0], pct(g1[1], g1[0])], ["Drilling and Evaluation", g2[0], pct(g2[1], g2[0])]],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
        if av[0] <= 0:
            p["fy_actual"]["excluded_note"] = f"a loss even on the company's figure, {usd(av[0])} before its items and {usd(ye[0])} with them"
        if fy == 2013:
            p["restates"] = {"2012": {"eps_normalized": av[1], "eps_reported": gv[1]}}
            p["restates_note"] = f"2012 ${av[1]:.2f} before the items the company lists (reported $2.78), first published in the {qn} release ({sid})"
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends ──
sheet["dividends"] += [
    {"published": pub("HL44"), "source": "HL44", "quarterly": 0.15,
     "quote": need("HL44", "In November, Halliburton's Board of Directors approved a 20 percent increase of the quarterly dividend from $0.125 to $0.15 per share."),
     "note": "$0.15 a quarter, raised from $0.125 in November 2013"},
    {"published": pub("HL48"), "source": "HL48", "quarterly": 0.18,
     "quote": need("HL48", "This is evidenced by our 20% dividend increase announced today, which means our quarterly dividend has doubled in the last two years"),
     "note": "$0.18 a quarter, $0.15 raised by 20% in October 2014 (the release gives the raise in percent)"}]
for acc in sorted(os.listdir(os.path.join(DIR, "tenq"))):                      # each 10-Q repeats the release's EPS and the dividend in force
    if os.path.isdir(os.path.join(DIR, "tenq", acc)):
        SRC[acc] = (acc, "tenq", "", "")
        load(acc)
        k = next(i for i, l in enumerate(ROWS[acc]) if norm(l).startswith("Total revenue |"))      # in the statement of operations, the first table
        s = (acc, k, k + 36)
        rep = ACC[acc][0]
        p = next(p for p in reversed(out) if p["published"] <= rep and p["q"] < 4)
        v = row(s, ONE, 1) if has(s, ONE) else row(s, IC, 1, DIL)
        assert v[0] == p["eps_gaap"], (acc, rep, p["quarter"], v, p["eps_gaap"], "the 10-Q moves the quarter")
        assert not has(s, "Cash dividends per share") or row(s, "Cash dividends per share", 1)[0] == (0.15 if p["fy"] == 2014 else 0.18), acc
        assert row(s, r"Total revenue", 1)[0] == p["raw"]["rev_m"] and row(s, r"Operating (?:income|loss|income \(loss\))", 1)[0] == p["raw"]["op_m"], (acc, "10-Q")
CHECK = {k: v for k, v in CHECK.items() if os.sep + "tenq" + os.sep not in k}      # not sources of the sheet

# ── notes: display only, no input of any rule ──
sheet["notes"] = [
    {"published": pub("HL49"), "source": "HL49", "topic": "deal", "text": "the agreed purchase of Baker Hughes, whose business is in none of these figures",
     "quote": need("HL49", "stockholders of Baker Hughes will receive, for each Baker Hughes share, a fixed exchange ratio of 1.12 Halliburton shares plus $19.00 in cash")},
    {"published": pub("HL57"), "source": "HL57", "topic": "quarter", "quarter": "Q1 2016", "text": "its operational update on Q1 2016, before the results",
     "quote": need("HL57", "Total company revenue of $4.2 billion for the first quarter of 2016 represents a 17% decline sequentially, compared to a 21% decline in the worldwide rig count.")},
    {"published": pub("HL59"), "source": "HL59", "topic": "deal", "ends": True, "text": "the purchase of Baker Hughes has ended",
     "quote": need("HL59", "the parties agreed that the Company will pay Baker Hughes a termination fee of $3.5 billion")}]

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; 2012 and later at the company's own figure ──
DEMAND = "Demand for our services and products is particularly sensitive to the level of exploration, development, and production activity of, and the corresponding capital spending by, oil and natural gas companies"
WORLD = "We are one of the world’s largest diversified energy services companies."
COMP = "Our services and products are sold in highly competitive markets throughout the world."
GREEN = "Changes in environmental requirements related to greenhouse gases and climate change may negatively impact demand for our services."
RANGE_ = {2014: "a comprehensive range of services and products for the exploration, development, and production of oil and natural gas",
          2015: "a comprehensive range of services and products for the exploration, development, and production of oil and natural gas",
          2016: "a comprehensive range of services and products to the upstream oil and natural gas industry"}
CO = {"2012": (3.00, "HL44"), "2013": (3.15, "HL44"), "2014": (4.02, "HL50"), "2015": (1.56, "HL55")}      # asserted against the releases' rows above
for sid, y in (("HL45", 2013), ("HL51", 2014), ("HL56", 2015), ("HL63", 2016)):
    s = sec(sid, r"Selected Financial Data\s*\(", -1, r"Quarterly Data and Market Price")
    wide = y < 2015                                # from FY2015 the table is shorter: income, taxes and shares come from the statement of operations
    rev = row(s, "Total revenue" if wide else "Revenue", 5)
    eps = row(s, IC, 5, r"^Diluted income per share") if wide else row(s, r"Diluted income \(loss\) per share from continuing operations", 5)
    n = 5 if wide else 3
    t = s if wide else sec(sid, r"HALLIBURTON COMPANY\s*Consolidated Statements of Operations", -1, r"Consolidated Statements of Comprehensive")
    pt, tx = row(t, PRE, n), row(t, r"(?:Provision for income taxes|Income tax benefit \(provision\))", n)
    sh = row(t, "Diluted weighted average common shares outstanding", n)
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    excluded = {}
    for i in range(5):
        k = str(y - i)
        H["revenue_usd_b"][k] = r4(rev[i] / 1000)
        if k in v0["revenue_usd_b"]:               # no 10-K of the range moves an earlier year
            assert v0["revenue_usd_b"][k] == H["revenue_usd_b"][k] and v0["eps_detail"][k]["gaap"] == eps[i], (sid, k)
        if i < n:
            assert k not in v0["diluted_shares_m"] or v0["diluted_shares_m"][k] == sh[i], (sid, k, "shares")
            H["diluted_shares_m"][k], H["shares_detail"][k] = sh[i], {"printed_m": sh[i], "source": sid, "times": 1}
        if k == "2016":
            excluded[k] = next(p for p in out if p["quarter"] == "Q4 2016")["fy_actual"]["excluded_note"] + " (HL62)"
            assert eps[i] == -6.69
        elif k in CO:
            H["eps_normalized"][k] = CO[k][0]
            H["eps_detail"][k] = {"printed": CO[k][0], "source": CO[k][1], "divided_by": 1, "gaap": eps[i], "gaap_source": sid, "basis": "before the items the company lists, as its Q4 release published it"}
        else:
            H["eps_normalized"][k] = eps[i]
            H["eps_detail"][k] = {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "gaap_source": sid, "basis": "GAAP"}
    keep = [str(z) for z in range(y - 9, y + 1)]
    H = {k: {z: v[z] for z in keep if z in v} for k, v in H.items()}
    a = next(p for p in out if p["quarter"] == f"Q4 {y}")["fy_actual"]
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and eps[0] == a["eps_reported"] and H["diluted_shares_m"][str(y)] == a["diluted_shares_m"], (sid, a)
    assert H["eps_normalized"].get(str(y)) == a["eps_normalized"]
    assert round(pt[0] / rev[0] * 100, 2) == a["pretax_margin"] and r4(-tx[0] / pt[0]) == a["tax_rate"]
    g = sec(sid, r"^REVENUE", 0)
    c_, e_ = row(g, "Completion and Production", 2), row(g, "Drilling and Evaluation", 2)
    grp = [["Completion and Production", c_[0], pct(c_[1], c_[0])], ["Drilling and Evaluation", e_[0], pct(e_[1], e_[0])]]
    assert c_[0] + e_[0] == rev[0] and c_[1] + e_[1] == rev[1] and grp == a["groups"], (sid, grp)
    load(sid)
    assert (re.search(r"\bcyclical", TXT[sid], re.I) is not None) == (y == 2016), (sid, "the word cyclical")
    ws = [need(sid, x) for x in (WORLD, DEMAND, COMP)]
    ids = {d["source"] for D in ("eps_detail", "shares_detail") for d in H[D].values()} | {d["gaap_source"] for d in H["eps_detail"].values()} | ({"HL62"} if excluded else set())
    co = [k for k in CO if k in H["eps_normalized"]]
    doc = SRC[sid][2].replace(" Form", "")
    sells = "Halliburton sells none of the products in that scope"
    reads = {"CLOUD": f"does not apply: the {doc} does not contain the word 'cloud', and {sells}",
             "ECOMMERCE": f"does not apply: the {doc} does not contain the word 'e-commerce', and Halliburton has no retail or distribution business"}
    assert not re.search(r"(?i)\b(?:clouds?|e-?commerce|streaming)\b", TXT[sid]), sid
    if y >= 2014:                                  # STREAMING goes live on 2015-08-04 and ENERGY_TRANSITION on 2015-12-12, on the FY2014 10-K
        need(sid, GREEN), need(sid, RANGE_[y])
        reads["STREAMING"] = f"does not apply: the {doc} does not contain the word 'streaming', and Halliburton has no television business"
        reads["ENERGY_TRANSITION"] = (f"does not apply: Halliburton provides '{RANGE_[y]}', and the reserves and the refineries belong to its customers; the {doc} names the "
                                      f"climate rules as a risk to their activity, not to assets of its own ('{GREEN.rstrip('.')}')")
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(ids - {sid}, key=lambda x: int(x[2:]), reverse=True), "fy_label": f"FY{y % 100:02d}", "company": "Halliburton Company", "exchange": "NYSE", "symbol": "HAL",
           "business_line": "oilfield services (Completion and Production; Drilling and Evaluation)", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
           **({"eps_excluded": excluded} if excluded else {}),
           "normalization": "GAAP diluted EPS from continuing operations, but " + ", ".join(f"{k} {usd(CO[k][0])} (reported {usd(H['eps_detail'][k]['gaap'])})" for k in co)
                            + (" are the company's own figures" if len(co) > 1 else " is the company's own figure") + " before the items it lists" + "".join(f"; {k} is excluded: {v}" for k, v in excluded.items()),
           "pe_window_start": None, "one_off_test": {k: v for k, v in v0["one_off_test"].items() if k in keep and k not in CO},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"{musd(-tx[0])} on the same income ({sid})", "groups": grp, "groups_basis": f"FY{y % 100:02d} revenue by segment, $M ({sid})",
           "why": "CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '" + ws[2].rstrip(".") + "'", "theme_reads": reads}
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the 10-Ks' quarterly highs and lows against Yahoo's ──
Q_ = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]
pc, off_ = 0, []
for sid, years in (("HL51", (2014, 2013)), ("HL63", (2016, 2015))):
    sx = sec(sid, r"Quarterly Data and Market Price", -1)
    for y in years:
        hi, lo = row(sx, "High", 5, rf"^{y}$"), row(sx, "Low", 5, rf"^{y}$")
        for i, (a, b) in enumerate(Q_):
            ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
            for v, w in ((hi[i], max(PX[d][0] for d in ds_)), (lo[i], min(PX[d][1] for d in ds_))):
                pc += 1
                if abs(v / w - 1) > 0.012:
                    off_.append((y, i + 1, v, round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
