#!/usr/bin/env python3
"""
Extend retro/facts/GLW.json (Corning Incorporated, NYSE: GLW, CIK 24741) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "GLW 2014-2017"). The constants, readers, tables and helpers are those of gen_glw.py and gen_glw_2010.py: the latter's source is run
up to the point where it writes the sheet, so this needs the same DIR with their downloads and

    python3 retro/tools/edgar.py fetch 24741 DIR --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 -I retro/generators/glw/gen_glw_2014.py DIR        # -> retro/facts/GLW.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_glw_2010.py writes, and equal what its
source computes here. Asserted besides the older checks: core net sales less net sales are the reconciliation's constant-yen and constant-won lines alone;
the EPS of each reconciliation is the statement's; which years meet a one-off test (2016 alone, by its benefits); no release states a range of company
sales. Only filings dated to 2017-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END), or run this one's source up to its last section.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src10 = open(os.path.join(HERE, "gen_glw_2010.py"), encoding="utf-8").read()
exec(compile(_src10[:_src10.index("# ── the sheet: the old one, with the new facts appended ──")], os.path.join(HERE, "gen_glw_2010.py"), "exec"))
CHECK.clear()                                    # the older checklists are the older generators' own
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "7e807a37f1c209bb6498f4b8d6f84361018d34442c5434275c13e9c6f5b5b6aa"
P8 = "Form 8-K of {}, press release"
NEW = {
    "GL70": ("0001193125-14-012112", ("eightk", "EX-99.1__*"), P8.format("January 15, 2014"), "the acquisition of the rest of Samsung Corning Precision Materials completed; convertible preferred shares issued"),
    "GL71": ("0000024741-14-000003", EX, f"Q4 and full-year 2013 {R8}", "the Q4 2013 print, the 2013 figures and their special items; Q4 2013 sales growth without the yen's change"),
    "GL72": ("0001308179-14-000032", K10, "2013 Form 10-K", "the 2013 history vintage"),
    "GL73": ("0001299933-14-000333", EX, P8.format("March 4, 2014"), "the accelerated repurchase of $1.25 billion of common stock"),
    "GL74": ("0000024741-14-000019", EX, f"Q1 2014 {R8}", "the Q1 2014 print"),
    "GL75": ("0000024741-14-000022", TQ, f"Q1 2014 {RQ}", "Q1 2014 sales growth without the yen's change"),
    "GL76": ("0000024741-14-000036", EX, f"Q2 2014 {R8}", "the Q2 2014 print"),
    "GL77": ("0000024741-14-000042", TQ, f"Q2 2014 {RQ}", "Q2 2014 sales growth without currency"),
    "GL78": ("0001299933-14-001519", ("eightk", "8-K__*"), "Form 8-K of October 1, 2014", "the Pittsburgh Corning plan of reorganization affirmed by the district court"),
    "GL79": ("0000024741-14-000050", EX, f"Q3 2014 {R8}", "the Q3 2014 print"),
    "GL80": ("0000024741-14-000054", TQ, f"Q3 2014 {RQ}", "Q3 2014 sales growth without currency"),
    "GL81": ("0001299933-14-001929", ("eightk", "8-K__*"), "Form 8-K of December 17, 2014", "Dow Corning's implant liability reduced and a polysilicon plant abandoned"),
    "GL82": ("0000024741-15-000003", EX, f"Q4 and full-year 2014 {R8}", "the Q4 2014 print, the 2014 figures and their special items; Q4 2014 sales growth without currency"),
    "GL83": ("0000024741-15-000015", K10, "2014 Form 10-K", "the 2014 history vintage"),
    "GL84": ("0000024741-15-000020", EX, f"Q1 2015 {R8}", "the Q1 2015 print"),
    "GL85": ("0000024741-15-000026", TQ, f"Q1 2015 {RQ}", "Q1 2015 sales growth without currency"),
    "GL86": ("0000024741-15-000040", EX, f"Q2 2015 {R8}", "the Q2 2015 print; a further $2 billion of repurchases"),
    "GL87": ("0000024741-15-000045", TQ, f"Q2 2015 {RQ}", "Q2 2015 sales growth without currency"),
    "GL88": ("0000024741-15-000054", EX, f"Q3 2015 {R8}", "the Q3 2015 print; a further $4 billion of repurchases authorized"),
    "GL89": ("0000024741-15-000058", TQ, f"Q3 2015 {RQ}", "Q3 2015 sales growth without currency"),
    "GL90": ("0001299933-15-001560", EX, P8.format("October 29, 2015"), "the accelerated repurchase of $1.25 billion of common stock"),
    "GL91": ("0000024741-15-000063", EX, P8.format("December 11, 2015"), "the agreement to exchange the interest in Dow Corning"),
    "GL92": ("0001193125-16-422594", ("eightk", "8-K__*"), "Form 8-K of January 6, 2016", "the appeals against the Pittsburgh Corning plan withdrawn"),
    "GL93": ("0000024741-16-000068", EX, f"Q4 and full-year 2015 {R8}", "the Q4 2015 print, the 2015 figures and their special items; Q4 2015 sales growth without currency"),
    "GL94": ("0000024741-16-000077", K10, "2015 Form 10-K", "the 2015 history vintage"),
    "GL95": ("0000024741-16-000082", EX, f"Q1 2016 {R8}", "the Q1 2016 print"),
    "GL96": ("0001299933-16-002354", ("eightk", "8-K__*"), "Form 8-K of April 27, 2016", "the Pittsburgh Corning plan of reorganization effective"),
    "GL97": ("0000024741-16-000086", TQ, f"Q1 2016 {RQ}", "Q1 2016 sales growth without currency"),
    "GL98": ("0001299933-16-002472", ("eightk", "8-K__*"), "Form 8-K of May 16, 2016", "a plea agreement and a fine of $66.5 million"),
    "GL99": ("0000024741-16-000090", ("eightk", "EX-99.2__*"), "Form 8-K of June 3, 2016, press release of June 1", "the exchange of the interest in Dow Corning completed"),
    "GL100": ("0000024741-16-000102", EX, f"Q2 2016 {R8}", "the Q2 2016 print"),
    "GL101": ("0000024741-16-000105", TQ, f"Q2 2016 {RQ}", "Q2 2016 sales growth without currency"),
    "GL102": ("0001193125-16-662357", ("eightk", "8-K__*"), "Form 8-K of July 28, 2016", "the accelerated repurchase of $2 billion of common stock"),
    "GL103": ("0000024741-16-000113", EX, f"Q3 2016 {R8}", "the Q3 2016 print"),
    "GL104": ("0000024741-16-000118", TQ, f"Q3 2016 {RQ}", "Q3 2016 sales growth without currency"),
    "GL105": ("0000024741-17-000006", EX, f"Q4 and full-year 2016 {R8}", "the Q4 2016 print, the 2016 figures and their special items; Q4 2016 sales growth without currency"),
    "GL106": ("0000024741-17-000011", K10, "2016 Form 10-K", "the 2016 history vintage"),
    "GL107": ("0000024741-17-000022", EX, f"Q1 2017 {R8}", "the Q1 2017 print"),
    "GL108": ("0000024741-17-000026", TQ, f"Q1 2017 {RQ}", "Q1 2017 sales growth without currency"),
    "GL109": ("0000024741-17-000047", EX, f"Q2 2017 {R8}", "the Q2 2017 print"),
    "GL110": ("0000024741-17-000050", TQ, f"Q2 2017 {RQ}", "Q2 2017 sales growth without currency"),
    "GL111": ("0000024741-17-000057", EX, f"Q3 2017 {R8}", "the Q3 2017 print"),
    "GL112": ("0000024741-17-000060", TQ, f"Q3 2017 {RQ}", "Q3 2017 sales growth without currency"),
}

# ── the 2008-2013 sheet: as gen_glw_2010.py writes it, and as its source computes it here ──
LISTS = {"history_vintages": VINT, "prints": PR, "guides": GUIDES, "fx_effects": FX, "notes": NOTES, "dividends": DIVIDENDS, "events": [], "company_names": []}
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in LISTS:
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2013 fact differs from gen_glw_2010.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
assert sheet["sources"] == SOURCES and sheet["rule_t"] == json.loads(json.dumps(RT)) and all(sheet[k_] == json.loads(json.dumps(v)) for k_, v in LISTS.items())
N0 = {k_: len(v) for k_, v in LISTS.items()}

SRC.update(NEW)
for sid, (acc, doc, title, supports) in NEW.items():
    r = ACC[acc]
    t = WHEN[sid] = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Corning Incorporated, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/24741/{acc.replace('-', '')}/{r[4]}", "supports": supports}
    PUB[sid] = day

# ── the prints: later releases word some rows anew ──
IS_ = r"CONSOLIDATED STATEMENTS OF (?:\(LOSS\) INCOME|INCOME \(LOSS\)|INCOME) \(Unaudited; in millions, except per share amounts\)"
QL.update(oi="Operating income", eps="Diluted")
CUR_DEBT = r"Current portion of long-term debt(?: and short-term borrowings)?"
SHARES_ = r"(?:Weighted-average common shares outstanding [-–] diluted|(?<=2013 \| 2012 Basic \| 1,414 \| 1,471 \| 1,452 \| 1,494 )Diluted)"
# year-ago columns that a later release reclassifies: the lines that move (selling expenses take in or give up the asbestos line and small items; see README)
RECLASS.update({("GL71", "Q4 FY12"): PENSION, ("GL84", "Q1 FY14"): {"sga"}, ("GL86", "Q2 FY14"): {"sga"}, ("GL88", "Q3 FY14"): {"sga"}, ("GL105", "Q4 FY15"): {"sga"}})


def inventory(s):
    return int(nums(s, r"Inventories(?:, net of inventory reserves(?: - \$\d+ and \$\d+)?)?", 1, after=BS)[0])


def cash_of(s):
    """Cash as the release totals it: with short-term investments to the end of 2015, without them after (most later releases have none)."""
    if re.search(r"Total cash, cash equivalents and short-term investments", load(s)):
        return "cash and short-term investments", int(nums(s, "Total cash, cash equivalents and short-term investments", 1, after=BS)[0])
    return "cash and cash equivalents", int(nums(s, "Cash and cash equivalents", 1, after=BS)[0])


def core_eps(s, eps):
    """The company's core EPS, this year's and the year-ago quarter's; the reconciliation it closes must start from the EPS of the statement."""
    m = re.search(r"As reported(?: [-–] GAAP)? \|(?: \(?-?[\d,.]+%?\)?%? \|)+ (\(?\d+\.\d\d\)?)", load(s))
    assert m and num(m[1]) == eps, (s, "the reconciliation starts from another EPS", m and m[0], eps)
    check(s, m[0])
    return nums(s, r"Core Earnings EPS" if s == "GL71" else "Core diluted earnings per common share", 2)


variant("add_new", [
    ("spec = nums(s, SPEC, 1)[0]", 'spec, was = core_eps(s, me["eps"])'),
    ('total = nums(s, r"Total EPS(?: and net (?:income|loss|income \\(loss\\)))?", 1)[0] if s != "GL17" else me["eps"]', 'total = me["eps"]'),
    ("the company's figure excluding special items, which also leaves out the asbestos settlement's change in value, is {usd(spec)}", "the company's core figure, which also leaves out {CORE}, is {usd(spec)} against {usd(was)}"),
    ('cash = int(nums(s, "Total cash, cash equivalents and short-term investments", 1, after=BS)[0])', "cname, cash = cash_of(s)"), ("cash and short-term investments of {mil(cash)}", "{cname} of {mil(cash)}"),
    ('("Current portion of long-term debt", "Long-term debt")', '(CUR_DEBT, "Long-term debt")'),
    ('sh = nums(s, r"Diluted", 1, after=r"Basic \\| [\\d,]+ \\|")[0]', "sh = nums(s, SHARES_, 1)[0]"),
    ("'{clean(sentence(s, DISP))}'; '{clean(sentence(s, volume or VOL))}'", "'{need(s, volume[0])}'; '{need(s, volume[1])}'")])
CORE = "currency, the results of a polysilicon business and the asbestos settlement's change in value"
add_new("Q4 FY13", "GL71", "Corning anticipates that glass volume in its Display Technologies segment will be down slightly sequentially, in line with normal seasonality.",
        volume=("Display Technologies segment core sales were $665 million*, a 5% decline from sales of $699 million* for the year-ago period.", "Total LCD glass volume was at record levels, improving 4% over the year-ago period."),
        notes=("To better reflect the strategic focus of the business, Corning has changed the segment name to Optical Communications.",))
CORE = "currency, the hedges of it, items of an acquisition and the asbestos settlement's change in value"
add_new("Q1 FY14", "GL74", "In the second quarter, Corning expects its LCD glass volume to be up by a high single-digit percentage sequentially.",
        volume=("Display Technologies segment core sales were $1 billion*, a 58% increase from core sales of $650 million* a year ago, primarily as a result of the consolidation of Corning Precision Materials during the quarter.",
                "Total LCD glass volume grew by low single digits on a year-over-year basis."),
        notes=("The new share repurchase program includes a $1.25 billion accelerated stock repurchase.",))
add_new("Q2 FY14", "GL76", "In the third quarter, the company anticipates its LCD glass volume will be up by a mid-single digit percentage, sequentially.",
        volume=("Display Technologies segment core sales were $1.1 billion*, a 62% increase over core sales of $670 million a year ago.", "LCD glass volume grew in the low teens percentage sequentially and was higher than anticipated."))
add_new("Q3 FY14", "GL79", "In the fourth quarter, Corning LCD glass volume is expected to be even-to-down slightly from the previous quarter, and in line or slightly better than the overall glass market volume.",
        volume=("Display Technologies segment core sales were $1.1 billion*, a 62% increase over core sales of $689 million* a year ago.", "LCD glass volume grew by a high-single-digit percentage sequentially."))
CORE = "currency, the hedges of it, items of an acquisition and legal matters (the asbestos settlement's change in value among them)"
add_new("Q4 FY14", "GL82", "In the first quarter, Corning anticipates LCD glass volume in its Display Technologies segment will be consistent to down slightly on a sequential basis, following a very strong fourth-quarter performance.",
        volume=("Core sales in the Display Technologies segment were $1.1 billion*, a 69% increase from $665 million* in last year’s fourth quarter, driven by the Corning Precision Materials acquisition.",
                "Sustained retail demand for larger LCD television sizes drove stronger-than-expected glass volume in the quarter"))
add_new("Q1 FY15", "GL84", "In the second quarter, Corning expects its LCD glass volume to increase by a low single-digit percentage sequentially.",
        volume=("Display Technologies segment core sales were $972 million*, up slightly from last year’s first quarter.", "Total LCD glass volume grew at a high-teen percentage on a year-over-year basis."))
add_new("Q2 FY15", "GL86", "LCD glass volume is expected to increase by a low single-digit percentage sequentially.",
        volume=("Core sales were $963 million*, with sequential glass volume growth of a low single-digit percentage, as expected.", "Our Optical Communications segment had a spectacular quarter with exceptionally strong demand for fiber-to-the-home and data center solutions."))
add_new("Q3 FY15", "GL88", "Corning expects its fourth-quarter LCD glass volume to be down slightly sequentially.",
        volume=("Core sales in the third quarter were $936 million*, an 11% decrease from $1,053 million* in the comparable period a year ago.", "Sequential LCD glass volume declined slightly, and sequential LCD glass price declines remained moderate, as expected."))
add_new("Q4 FY15", "GL93", "the overall glass market and Corning’s LCD glass volume are expected to decline by a mid-to-high single-digit percentage sequentially.",
        volume=("Display Technologies: Core sales in the fourth quarter were $903 million, compared with $1,055 million in the same period a year ago.", "Sequential LCD glass volume declined slightly, as expected."))
add_new("Q1 FY16", "GL95", "The overall glass market and Corning’s volume are expected to increase by a high single-digit percentage sequentially.",
        volume=("Display Technologies: Core sales were $829 million, compared with $972 million in the same period a year ago.", "Consistent with guidance, sequential LCD glass volume declined by a mid-single-digit percentage."),
        notes=("Corning’s GAAP net income for the first quarter reflects a non-cash, mark-to-market loss associated with the company’s currency-hedging contracts, which extend through 2022.",
               "Corning announced an agreement to acquire Alliance Fiber Optic Products (Nasdaq: AFOP), broadening its access to the high-growth cloud data-center market."))
add_new("Q2 FY16", "GL100", "In the third quarter, demand for Corning’s LCD glass is expected to increase by a mid-single-digit percentage sequentially",
        volume=("the worldwide glass market and Corning’s volume increased in the high-single-digit percent range sequentially in the second quarter.", "Corning’s LCD glass price declines were smaller than those experienced in the first quarter."),
        notes=("Q2 GAAP EPS up $2.23 sequentially to $1.87, reflecting a one-time $2.7 billion non-taxable gain on strategic realignment of Dow Corning",))
CORE = "currency, the hedges of it, items of an acquisition and legal matters"
add_new("Q3 FY16", "GL103", "Sequentially, fourth-quarter volume is expected to be consistent to slightly down, in line with the glass market",
        volume=("glass market volume was up by a high-single digit percentage sequentially, above expectations.", "Corning’s LCD glass volume was up slightly more than the market due to customer mix."))
add_new("Q4 FY16", "GL105", "In the first quarter of 2017, the company expects Corning's volume to increase by mid-teen percentage year over year, and decline by mid-single digit percentage sequentially.",
        volume=("In the fourth quarter, Display Technologies reported strong results, with core sales of $904 million, consistent with a year ago, and core earnings of $276 million, up 18%.", "Corning's sequential glass price declines remained moderate throughout 2016."))
add_new("Q1 FY17", "GL107", "In the second quarter, the overall LCD glass market and Corning’s volume are expected to increase by a low single-digit percentage sequentially",
        volume=("In the first quarter, Display Technologies reported strong results, with core sales of $846 million and core earnings of $256 million.", "The LCD glass market and Corning’s volume were up by a mid-teen percentage year over year."),
        notes=("Verizon has committed to purchase at least $1.05 billion of optical fiber and associated solutions from Corning as they reinvent their network to support 5G and new services.",))
add_new("Q2 FY17", "GL109", "In the third quarter, the overall LCD glass market and Corning’s volume are expected to increase by a low single-digit percentage sequentially.",
        volume=("In the second quarter, Display Technologies reported strong results, with core sales of $841 million and core earnings of $240 million.", "Compared with the first quarter, the LCD glass market and Corning’s volume were up by a low-single digit percentage."),
        notes=("Second-quarter 2016 GAAP Net Income and EPS included a one-time $2.7 billion non-taxable gain on strategic realignment of Dow Corning.",))
add_new("Q3 FY17", "GL111", "For the fourth quarter, the LCD glass market and Corning volume are expected to be consistent with the previous quarter",
        volume=("In the third quarter, Display Technologies reported core sales of $860 million and core earnings of $227 million.", "The LCD glass market and Corning’s volume were slightly better than expected."))
assert [p["quarter"] for p in PR[-16:]] == [f"Q{(i + 3) % 4 + 1} FY{13 + (i + 3) // 4:02d}" for i in range(16)]

# ── the special items: both one-off tests, every listed item counted, on each year's own Q4 release ──
OUT_YEARS = []
for y, s, gaap, core in ((2013, "GL71", 1.34, 1.23), (2014, "GL82", 1.73, 1.53), (2015, "GL93", 1.00, 1.40), (2016, "GL105", 3.23, 1.55)):
    m = re.search(rf"Year Ended December 31, {y} \(Unaudited; amounts in millions, except (?:percentages and )?per share amounts\).{{0,200}}?(As reported \| [^A-Za-z]+)", load(s))
    c = re.search(r"Core performance measures \| [^A-Za-z]+", load(s)[m.end():])[0]
    tail = lambda z: [num(q) for q in re.findall(r"\(?\d[\d,]*\.?\d*\)?(?=%? ?(?:\||$))", z.strip())]
    a, b = tail(check(s, m[1].strip()))[:6], tail(check(s, re.sub(r" \(1\) \|.*", "", c.strip(" ("))))[:6]
    assert len(a) == len(b) == 6 and a[5] == gaap and b[5] == core, (y, a, b, m[1], c)
    TESTS[y] = {"without": core, "reported": gaap, "ratio": round(gaap / core, 3), "ni_without": b[3], "ni": a[3]}
    if not 0.5 < gaap / core < 2:
        OUT_YEARS.append(y)
print("one-off tests:", {y: v for y, v in TESTS.items() if y >= 2013})
assert OUT_YEARS == [2016]
# 2016: the listed benefits alone (the gain, tax items, equity earnings, the acquisition's items) against net income without them
GAIN16 = -k("GL105", r"Gain on realignment of equity investment \(7\)", 2, after=r"Year Ended December 31, 2016 \(Unaudited")[1]
BEN16 = GAIN16 - sum(k("GL105", lab, n, after=r"Year Ended December 31, 2016 \(Unaudited")[-1] for lab, n in (
    (r"Discrete tax items and other tax-related adjustments \(4\)", 1), (r"Equity in earnings of affiliated companies \(8\)", 3), (r"Impacts from the Acquisition of Samsung Corning Precision Materials \(9\)", 2)))
assert GAIN16 == 2676 and GAIN16 > 3695 - GAIN16 and BEN16 > 3695 - BEN16, (GAIN16, BEN16)
SP16 = ("listed one-off benefits exceed the year's income without them: $3.23 as reported, on a $2,676M non-taxable gain on the exchange of the interest in Dow Corning, against $1.55 on the company's core figure (Q4 FY16 release). Reported EPS is more "
        "than double, so the year is distorted (the mirror of the AAPL FY2002 test). The core figure also leaves out currency and the hedges of it, which recur, so it does not take the year's place")

# ── full years ──
YSRC2 = {2013: "GL72", 2014: "GL83", 2015: "GL94", 2016: "GL106"}
SEL_ = r"Selected Financial Data \(Unaudited\) \(In millions, except per share amounts and number"
MOVED = {2009: (1.27, 5395, 1568), 2010: (2.26, 6632, 1581), 2011: (1.78, 7890, 1583), 2012: (1.09, 8012, 1506)}      # restated for the change in pension accounting: 2010-2012 as in the 8-K of April 2013, 2009 first here
BLANK = {(2015, "restr"): ("Restructuring, impairment and other charges (Note 2) | 71 | 67 Asbestos", (0, 71, 67)), (2016, "restr"): ("Restructuring, impairment and other charges (Note 2) | 77 | 71 Operating income", (77, 0, 71)),
         (2016, "asb"): ("Restructuring, impairment and other charges (Note 2) | 77 | 71 Operating income", (0, 0, 0))}        # rows with an empty cell, or none: the columns are fixed by the sum below
for y, s in YSRC2.items():
    VSRC[y] = s
    rv, sh, ep = k(s, "Net sales", 5, after=SEL_), k(s, r"Diluted earnings per common share", 5, after=SEL_), nums(s, r"Diluted\*?", 5, after=SEL_)
    SEL5[s] = {y - i: (ep[i], rv[i], sh[i]) for i in range(5)}
    for yy, v in SEL5[s].items():
        if yy < y:
            o = next(x for x in [VSRC[z] for z in sorted(VSRC, reverse=True) if z < y] if yy in SEL5[x])
            assert v == (MOVED[yy] if y == 2013 else SEL5[o][yy]), (s, yy, v, SEL5[o][yy])
    g = lambda lab, n=3: k(s, lab, n, after=IS10)
    c = {}
    for x, lab in COST.items():
        if (y, x) in BLANK:
            need(s, BLANK[(y, x)][0])
            c[x] = BLANK[(y, x)][1]
        else:
            c[x] = g(lab if x != "asb" else r"Asbestos litigation (?:charge|\(credit\) charges)(?: \(Note \d+\))?")
    rev, cor, oi = g("Net sales"), g("Cost of sales"), g("Operating income")
    assert all(rev[i] - cor[i] - sum(v[i] for v in c.values()) == oi[i] for i in range(3)), (s, rev, cor, c, oi)
    pt, tx = g("Income before income taxes")[0], -g(r"(?:Provision|Benefit \(provision\)) for income taxes(?: \(Note \d+\))?")[0]
    eq, ni = g(r"Equity in earnings of affiliated companies(?: \(Note \d+\))?")[0], g("Net income attributable to Corning Incorporated")[0]
    ocf, cx = k(s, "Net cash provided by operating activities", 3)[0], -k(s, "Capital expenditures", 3, after=r"Cash Flows from Operating Activities")[0]
    IS[y] = dict(rev=rev[0], revp=rev[1], gp=rev[0] - cor[0], oi=oi[0], pt=pt - eq, tax=tx, eq=eq, ni=ni, ocf=ocf, capex=cx)
    assert rev[0] == rv[0] and pt - tx == ni and cx > 0 and ep[0] == {2013: 1.34, 2014: 1.73, 2015: 1.00, 2016: 3.23}[y], (y, IS[y], ep)
for y, s in ((2013, "GL71"), (2014, "GL82"), (2015, "GL93"), (2016, "GL105")):
    x = lines(s, 2, 4)
    pt = k(s, r"Income before income taxes", 4, after=IS_)[2]
    tx = -k(s, r"(?:Benefit \(provision\)|Provision|\(Provision\) benefit) for income taxes", 4, after=IS_)[2]
    x.update(revp=lines(s, 3, 4)["sales"], pt=pt - x["eq"], tax=tx, shares=nums(s, SHARES_, 3)[2])
    assert all(x[a] == IS[y][b] for a, b in (("sales", "rev"), ("revp", "revp"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tax", "tax"), ("eq", "eq"))), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (SEL5[YSRC2[y]][y][0], SEL5[YSRC2[y]][y][2]), (y, x)
    for z in ("sales", "oi", "gp", "rde", "sga", "eq"):
        d = sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z]
        if d:
            print("quarters less year:", y, z, d)
        assert abs(d) <= (6 if z == "sga" else 2), (y, z, d)        # 2013: $4M moved between lines; 2015: a $6M asbestos credit of the first nine months has its own line in the year
    FYA[y] = x
    next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"] = fya(y, s)

for s in YSRC2.values():
    assert not re.search(r"\bcyclical|\bcloud|e-commerce|\bonline\b|streaming", load(s), re.I), (s, "a word the kind or a theme's reading turns on: read it again")
SEGN = "Display Technologies, Optical Communications, Environmental Technologies, Specialty Materials and Life Sciences"
HEAD.update({2013: f"Corning operates in five reportable segments: {SEGN}.", 2014: f"Corning operates in five reportable segments: {SEGN}.",
             2015: f"Corning operates in five reportable segments: {SEGN}, and manufactures and processes products at approximately 89 plants in 17 countries.",
             2016: f"Corning operates in five reportable segments: {SEGN}, and manufactures products at 98 plants in 17 countries."})
BIG.update({2013: "We believe Corning, including Samsung Corning Precision Materials, is the largest worldwide producer of glass substrates for active matrix LCD displays.",
            2014: "We believe Corning is the largest worldwide producer of glass substrates for active matrix LCD displays.",
            2015: "We believe Corning is the largest worldwide producer of glass substrates for LCD displays.", 2016: "We believe Corning is the largest worldwide producer of glass substrates for LCD displays."})
FIBS.update({2013: "Corning is a leading competitor in the segment’s principal product groups, which include carrier network and enterprise network.", 2014: "Corning is a leading competitor in the segment’s principal product groups, which include carrier network and enterprise network.",
             2015: "Corning is a leading competitor in the segment’s principal product groups, which include carrier and enterprise networks.",
             2016: "Corning believes it maintains a leadership position in the segment's principal product groups, which include carrier and enterprise networks."})
CUST.update({y: f"In {y}, Corning’s ten largest customers accounted for {p}% of our sales." for y, p in ((2013, 50), (2014, 48), (2015, 45))})
CUST[2016] = "A relatively small number of customers accounted for a high percentage of net sales in our reportable segments."
EQS.update({2013: "For the year ended December 31, 2013, we recognized $547 million of equity earnings, of which approximately 94% came from our two largest investments: Dow Corning (which makes silicone and high purity polycrystalline products) and Samsung Corning Precision Materials (which primarily makes LCD glass).",
            2014: "For the year ended December 31, 2014, we recognized $266 million of equity earnings, of which approximately 95% came from Dow Corning (which makes silicone and high purity polycrystalline products).",
            2015: "For the year ended December 31, 2015, we recognized $299 million of equity earnings, of which approximately 94% came from Dow Corning (which makes silicone and high purity polycrystalline products).",
            2016: "Results include equity earnings for Dow Corning, which includes the silicones business and Hemlock Semiconductor business, through May 31, 2016, the date of the realignment of our ownership interest in Dow Corning."})
_d = "which increased the quarterly dividend from {} to {} per {}, beginning with the dividend to be paid in the first quarter of {}."
DIVQ.update({2013: ("increasing Corning’s quarterly dividend from $0.09 per share to $0.10 per share of common stock.", 0.10), 2014: (_d.format("$0.10", "$0.12", "common share", 2015), 0.12),
             2015: (_d.format("$0.12", "$0.135", "share of common stock", 2016), 0.135), 2016: (_d.format("$0.135", "$0.155", "share of common stock", 2017), 0.155)})
AUTH.update({2013: ("On April 24, 2013, we publicly announced authorization to repurchase up to $2 billion of our common stock by December 31, 2014.", None),
             2014: ("On December 3, 2014, Corning’s Board of Directors authorized the repurchase of up to $1.5 billion of our common stock between the date of announcement and December 31, 2016.", None),
             2015: ("On October 26, 2015, Corning’s Board of Directors supplemented this program with the authorization to repurchase an additional $4 billion worth of shares of common stock.", None),
             2016: ("On December 7, 2016, Corning's Board of Directors authorized a share repurchase program with no expiration for the repurchase of up to $4 billion of common stock", None)})
LEFT.update({2013: ("Total at December 31, 2013 | 51,334,416 | 16.79 | 51,288,807 | 683,751,648", "$684 million"), 2014: ("Total at December 31, 2014 | 9,389,243 | $19.56 | 9,349,111 | $1,500,000,000", "$1,500 million"),
             2015: ("Total at December 31, 2015 | 54,665,545 | $18.77 | 54,500,524 | $4,521,528,007", "$4,522 million"), 2016: ("Total at December 31, 2016 | 26,783,986 | 26,711,622 | $4,026,996,347", "$4,027 million")})
OPT = tuple("Optical Communications" if z == "Telecommunications" else z for z in SIX)
ROW.update({2013: "Net sales | 2,545 | 2,326 | 919 | 1,170 | 851 | 8 | 7,819", 2014: "Net sales | 3,851 | 2,652 | 1,092 | 1,205 | 862 | 53 | 9,715", 2015: "Net sales | 3,086 | 2,980 | 1,053 | 1,107 | 821 | 64 | 9,111", 2016: "Net sales | 3,238 | 3,005 | 1,032 | 1,124 | 839 | 152 | 9,390"})
SEGS.update({y: (YSRC2[y], OPT, ROW[y], ROW[y - 1]) for y in YSRC2})

# ── the themes, read on the 10-K then current: none of their words occurs in any of the four (asserted above) ──
DC16 = "Enterprise network sales grew by $170 million, primarily due to the impact of an acquisition completed in 2015 and an increase in data center product sales."
VID = {y: f"As global bandwidth demand driven by video usage grows exponentially, {'' if y < 2015 else 'telecommunications '}networks continue to migrate from copper to optical-based systems" for y in YSRC2}
GAS = "We have taken steps to control the amount of greenhouse gases created by our manufacturing operations"


def reads(y):
    s, d = YSRC2[y], f"the FY{y} 10-K"
    return {"CLOUD": f"has no footing in {d}, which never uses the word: it names data centers as a use of the company's products ('{need(s, DC if y < 2016 else DC16)}')",
            "ECOMMERCE": f"has no footing in {d}, which never uses the words 'e-commerce' or 'online': the company sells to panel makers, carriers, vehicle makers and laboratories and runs no stores",
            "STREAMING": f"has no footing in {d}, which never uses the word: the company runs no network or channel, and calls video a source of demand for fiber ('{need(s, VID[y])}')",
            "ENERGY_TRANSITION": f"has no footing in {d}: the company owns no oil, gas or coal reserves and no refinery, and says of its own emissions: '{need(s, GAS)}'"}


def vintage14(y):
    s, doc, f = YSRC2[y], f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [VSRC[z] for z in sorted(VSRC) if z <= y]
    eps, rev, sh, es = {}, {}, {}, {}
    gone = {2008: SP08, **({2016: SP16} if y >= 2016 else {})}
    for yy in range(max(2006, y - 9), y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        rev[str(yy)], sh[str(yy)], es[str(yy)] = round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
        if yy not in gone:
            eps[str(yy)] = SEL5[o][yy][0]
    x = IS[y]
    for q_ in (HEAD[y], BIG[y], FIBS[y], CUST[y], EQS[y], DIVQ[y][0], AUTH[y][0], LEFT[y][0], "Corning Incorporated common stock is listed on the New York Stock Exchange"):
        need(s, q_)
    rate = DIVQ[y][1]
    rs = f"{rate:.3f}".removesuffix("0")
    lab = {VSRC[z]: f"FY{z} 10-K" for z in VSRC}
    p_, mn, tn = x["pt"] + x["eq"], "", ""
    if y == 2016:
        p_ -= GAIN16
        mn = tn = f" without the {mil(GAIN16)} non-taxable gain on the exchange of the interest in Dow Corning"
    m = margin(p_, x["rev"])
    t = round(x["tax"] / p_, 4)
    mn = f"{f} income before income taxes {mil(x['pt'] + x['eq'])}, equity earnings of {mil(x['eq'])} included,{mn and ' ' + mil(p_) + mn + ','} over net sales {mil(x['rev'])}"
    tn = f"{f} {'benefit' if x['tax'] < 0 else 'provision'} for income taxes {mil(abs(x['tax']))} / income before income taxes {mil(p_)}{tn}"
    ex = ", ".join(f"FY{z % 100:02d}" for z in gone if z >= y - 9)
    used = list(dict.fromkeys([s] + [es[z] for z in es] + (["GL13", "GL12", "GL9"] if y <= 2015 else []) + ["GL25"] + (["GL105"] if y >= 2016 else [])))
    return {"published": PUB[s], "sources": used, "fy_label": f, "kind": "DURABLE",
            "why": f"'{HEAD[y]}' '{BIG[y]}' '{FIBS[y]}' '{CUST[y]}' '{EQS[y]}' ({doc}). The 10-K does not call its business cyclical, so the kind is the default (the MU, CAT and PPG rule)",
            "eps_normalized": eps, "eps_sources": {z: es[z] for z in eps}, "eps_excluded": {str(z): n for z, n in gone.items() if z >= y - 9}, "eps_first_excluded": FIRST if y <= 2015 else {},
            "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31", "2005": "2005-12-31"},
            "normalization": "diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items()) + f", {ex} left out as distorted",
            "margin_signal_name": "Operating margin change", "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating income {mil(x['oi'])} / net sales {mil(x['rev'])} ({doc})",
            "prev_fy_pretax_margin": m, "prev_fy_pretax_margin_note": f"{mn} ({doc})", "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": t, "tax_note": f"{tn} ({doc})",
            "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
            "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rs} a quarter ({doc})", "cash_return_text": f"dividend of ${rs} a quarter: '{DIVQ[y][0]}' ({doc}); on share repurchases: '{AUTH[y][0]}', {LEFT[y][1]} left at the end of {y} ({doc})",
            "business_line": "specialty glass and ceramics: LCD glass, optical fiber and ceramic substrates", "groups": groups(y), "groups_basis": f"{f} net sales by segment ({doc})",
            "company": "Corning Incorporated", "exchange": "NYSE", "symbol": "GLW", "pe_window_start": "2006-01-01", "theme_reads": reads(y)}


VINT += [vintage14(y) for y in YSRC2]
for y in YSRC2:
    p = next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")
    v, a = next(v for v in VINT if v["published"] == PUB[YSRC2[y]]), p["fy_actual"]
    if y == 2016:
        a.update(eps_normalized=None, excluded_note=SP16, normalization_note=a["normalization_note"] + ", left out as distorted", pretax_margin=v["prev_fy_pretax_margin"], tax_rate=v["tax_rate"])
    assert (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["gross_margin"], a["sales_growth"], a["eps_normalized"]) == (v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_gross_margin"], v["prev_fy_sales_growth"], v["eps_normalized"].get(str(y)))
    a.update(pretax_margin_note=v["prev_fy_pretax_margin_note"].replace(f"(FY{y} 10-K)", f"(Q4 FY{y % 100:02d} release)"), tax_note=v["tax_note"].replace(f" (FY{y} 10-K)", ""))

# ── no outlook of the company's sales in numbers in any release of the range ──
for s in [p["source"] for p in PR[-16:]]:
    assert not re.search(r"(?i)(?<!segment )(?<!glass )\b(?:sales|revenues?) (?:are|is) expected (?:to be )?(?:in the range of|between) \$|(?:expects?|anticipates?) (?:core |total |company )*(?:(?:first|second|third|fourth)[- ]quarter |full-year )?(?:core )?(?:sales|revenue)s? (?:of|between|in the range)", load(s)), (s, "a company sales guide?")

# ── currency: 'core net sales' leave out the yen's change and, from Q2 2014, the won's; from the 10-Q's day, and for a fourth quarter, which has no 10-Q, from the release's ──
QUOTE = {
    "GL75": "Core net sales in the first quarter of 2014 and 2013, which excludes the impact of changes in the Japanese yen, totaled $2,389 million and $1,814 million, respectively, an increase of $575 million, or 32%",
    "GL77": "Core net sales in the second quarter of 2014, which excludes the impact of changes in the Japanese yen, Korean won and other certain items, totaled $2,577 million, an increase of $556 million, or 28%, when compared to the same period in 2013",
    "GL80": "Core net sales in the third quarter of 2014, which excludes the impact of changes in the Japanese yen, Korean won and other certain items, totaled $2,649 million, an increase of $541 million, or 26%, when compared to the same period in 2013",
    "GL85": "Core net sales in the first quarter of 2015 and 2014 totaled $2,430 million and $2,326 million, respectively, an increase of $104 million, or 4%",
    "GL87": "Core net sales increased $5 million and $109 million in the three and six months ended June 30, 2015, respectively, when compared to the same periods in 2014",
    "GL89": "Core net sales decreased by $132 million and $23 million, respectively, in the three and nine months ended September 30, 2015 when compared to the same periods in 2014",
    "GL97": "Core net sales in the first quarter of 2016 totaled $2,171 million, a decrease of $259 million, or 11%, when compared to the first quarter of 2015",
    "GL101": "Core net sales decreased by $77 million and $336 million in the three and six months ended June 30, 2016, respectively, when compared to the same periods in 2015",
    "GL104": "Core net sales increased by $97 million and decreased by $239 million in the three and nine months ended September 30, 2016, respectively, when compared to the same periods in 2015",
    "GL108": "Core net sales increased by $314 million in the three months ended March 31, 2017, when compared to the same period in 2016",
    "GL110": "Core net sales increased by $150 million and $464 million in the three and six months ended June 30, 2017, when compared to the same periods in 2016",
    "GL112": "Core net sales increased by $152 million, or 6%, and $616 million, or 9%, in the three months and nine months ended September 30, 2017, respectively, when compared to the same periods in 2016",
    "GL71": "Core sales were $2 billion*, a 2% decline from the comparable period last year.", "GL82": "Core sales were $2.6 billion*, a 30% increase from the comparable period last year.",
    "GL93": "For the fourth quarter of 2015, Corning reported core sales* of $2.4 billion and core earnings per share of $0.34, compared with $2.5 billion and $0.42, respectively, in 2014.",
    "GL105": "Our very strong finish to the year was highlighted by year-over-year core sales growth of 6%"}
TQS = {"Q1 FY14": "GL75", "Q2 FY14": "GL77", "Q3 FY14": "GL80", "Q1 FY15": "GL85", "Q2 FY15": "GL87", "Q3 FY15": "GL89", "Q1 FY16": "GL97", "Q2 FY16": "GL101", "Q3 FY16": "GL104", "Q1 FY17": "GL108", "Q2 FY17": "GL110", "Q3 FY17": "GL112"}
for p in PR[-16:]:
    q, rel, r = p["quarter"], p["source"], p["raw"]
    s = TQS.get(q, rel)
    if s != rel:
        now, was = k(s, "Core net sales", 2)
    elif s in ("GL71", "GL82"):
        now, was = k(s, "Core Net Sales", 2)
    else:
        now, was = (k(s, "Core performance measures", 1, after=rf"Three Months Ended December 31, {y} \(Unaudited; amounts in millions, except per share amounts\)")[0] for y in (p["fy"], p["fy"] - 1))
    # the difference from net sales, both years, is the reconciliation's currency lines and nothing else
    cy = [(num(m[1]), num(m[2] or "0")) for m in re.finditer(r"Constant-yen \(1\)(?: \*)? \| (\(?[\d,]+\)?)[^A-Za-z]*(?:Constant-won \(1\) \| (\(?[\d,]+\)?))?", load(rel))]
    d0, d1 = now - r["sales_m"], was - r["sales_prior_m"]          # an empty first cell of the won's row makes its figure another column's
    assert d0 in (cy[0][0], sum(cy[0])) and (d1 == 0 and q == "Q1 FY14" or any(d1 in (z[0], sum(z)) for z in cy[1:])), (q, d0, d1, cy)
    FX.append({"published": PUB[s], "source": s, "doc": f"{q} {'10-Q' if s != rel else 'release'}: core net sales of {mil(now)} against {mil(was)}, both without {'the yen' if q in ('Q4 FY13', 'Q1 FY14') else 'currency'}'s change",
               "quarter": q, "fx_m": (r["sales_m"] - r["sales_prior_m"]) - (now - was), "sales_pct_ex_fx": r1(pct(was, now)), "quote": need(s, QUOTE[s]), **({"stated_in": "release"} if s == rel else {})})
    print(q, "sales", p["sales_pct"], "without currency", FX[-1]["sales_pct_ex_fx"])
# what the consolidation of Samsung Corning Precision Materials added to net sales (for the note and for sens_glw_2014.py)
need("GL75", "the consolidation of Corning Precision Materials added $428 million to Net sales")
need("GL77", "the consolidation of Corning Precision Materials, which increased sales by $447 million")
need("GL80", "the consolidation of Corning Precision Materials, which increased sales by $463 million")
need("GL83", "the consolidation of Corning Precision Materials, which increased sales by $1.8 billion")

# ── notes ──
_n = lambda s, topic, *t: {"published": PUB[s], "source": s, "topic": topic, "text": "".join(t)}
NOTES += [
    _n("GL70", "action", f"on January 15, 2014 Corning '{need('GL70', 'completed the previously announced plan to obtain full ownership of Samsung Corning Precision Materials, Co., Ltd. (SCP)')}' and '{need('GL70', 'issued new convertible preferred shares to Samsung Display with an aggregate face amount of $1.9 billion.')}'"),
    _n("GL73", "buyback", f"on March 4, 2014: '{need('GL73', 'Corning has agreed to repurchase in total $1.25 billion of its common stock from Citibank, N.A.')}' (an accelerated repurchase under the $2 billion program announced in October 2013)"),
    _n("GL75", "action", f"from the first quarter of 2014 sales hold those of the former equity company: '{need('GL75', 'the consolidation of Corning Precision Materials added $428 million to Net sales')}' in that quarter (Q1 FY14 10-Q)"),
    _n("GL78", "action", f"on September 30, 2014 a court '{need('GL78', 'issued a memorandum opinion and order affirming the confirmation of the Modified Third Amended Plan of Reorganization for Pittsburgh Corning Corporation')}' (the asbestos settlement)"),
    _n("GL81", "action", f"'{need('GL81', 'On December 12, 2014, Dow Corning reduced its Implant Liability by approximately $1.3 billion.')}' Three days later it decided to abandon a polysilicon plant"),
    _n("GL82", "buyback", f"'{need('GL82', 'In the fourth quarter, Corning announced a new $1.5 billion share repurchase program to be completed by the end of 2016')}'"),
    _n("GL86", "buyback", f"in July 2015 '{need('GL86', 'a new $2 billion share repurchase program')}'"),
    _n("GL88", "buyback", f"in October 2015 the Board '{need('GL88', 'increased the company’s share repurchase authorization by $4 billion')}'"),
    _n("GL90", "buyback", f"on October 29, 2015: '{need('GL90', 'Corning has agreed to repurchase in total $1.25 billion of its common stock from Morgan Stanley & Co. LLC')}' (an accelerated repurchase)"),
    _n("GL91", "action", f"on December 11, 2015 Corning announced '{need('GL91', 'that it will exchange its 50% interest in Dow Corning Corporation for 100% of the stock of a newly formed entity that will become a wholly owned subsidiary of Corning Incorporated.')}' "
                         f"'{need('GL91', 'The newly formed entity will hold approximately 40% ownership in Hemlock Semiconductor Group and approximately $4.8 billion in cash.')}'"),
    _n("GL92", "action", f"'{need('GL92', 'As of January 6, 2016, all pending appeals of the Modified Third Amended Plan of Reorganization for Pittsburgh Corning Corporation (the “Amended Plan”) have been withdrawn.')}'"),
    _n("GL96", "action", f"the Pittsburgh Corning plan, asbestos injunction included, '{need('GL96', 'became effective on April 27, 2016.')}' '{need('GL96', 'The Amended Plan also requires Corning to contribute $290 million in a fixed series of payments')}'"),
    _n("GL98", "action", f"on May 16, 2016 a Japanese subsidiary '{need('GL98', 'entered a plea agreement with the DOJ as of May 16, 2016 and agreed to pay a fine of $66.5 million.')}'"),
    _n("GL99", "action", f"on June 1, 2016: '{need('GL99', 'Corning has exchanged its 50% interest in Dow Corning for a newly formed company that holds approximately a 40% interest in Hemlock Semiconductor Group and $4.8 billion in cash.')}'"),
    _n("GL102", "buyback", f"on July 28, 2016 Corning agreed with a bank '{need('GL102', 'to repurchase $2 billion of Corning’s common stock in two tranches of $1.5 billion and $500 million')}' (an accelerated repurchase)"),
]

# ── prices: the 10-Ks' quarterly ranges against Yahoo's ──
W3 = 0.0
for s, y in (("GL72", 2013), ("GL83", 2014), ("GL94", 2015), ("GL106", 2016)):
    m = re.search(rf"Price range High((?:[\s|$]*\d+\.\d+){{4}})[\s|$-]*Low((?:[\s|$]*\d+\.\d+){{4}})", load(s))
    assert m, (s, "no price ranges")
    check(s, m[0])
    hi, lo = ([float(z) for z in re.findall(r"\d+\.\d+", g_)] for g_ in m.groups())
    d = []
    for i in range(4):
        ds = [z for z in DAYS if z[:4] == str(y) and (int(z[5:7]) - 1) // 3 == i]
        d += [hi[i] / max(PX[z][0] for z in ds) - 1, lo[i] / min(PX[z][1] for z in ds) - 1]
    print("  ", s, y, " ".join(f"{x * 100:+.1f}" for x in d))
    W3 = max([W3] + [abs(z) for z in d])
print("largest difference 2013-2016:", f"{W3 * 100:.2f}%")
assert W3 < 0.02

# ── the sheet: the old one, with the new facts appended ──
facts = {**sheet, "sources": SOURCES, **{key: v for key, v in LISTS.items()}}
for key, n in N0.items():
    assert json.loads(json.dumps(facts[key][:n])) == sheet[key], (key, "an earlier fact changed")
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in facts[key][n:]) and [x["published"] for x in facts[key]] == sorted(x["published"] for x in facts[key]), (key, [x["published"] for x in facts[key][n:]])
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(FX)} currency effects, {sum(map(len, CHECK.values()))} strings on the checklist")
