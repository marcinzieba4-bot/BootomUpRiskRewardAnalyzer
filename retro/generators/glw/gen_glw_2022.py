#!/usr/bin/env python3
"""
Extend retro/facts/GLW.json (Corning Incorporated, NYSE: GLW, CIK 24741) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "GLW 2022-2026"). The constants, readers, tables and helpers are those of the four older generators: gen_glw_2018.py's source is run
up to the point where it writes the sheet, so this needs the same DIR with their downloads and

    python3 retro/tools/edgar.py fetch 24741 DIR --from 2021-12-01 --to 2026-12-18 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 -I retro/generators/glw/gen_glw_2022.py DIR        # -> retro/facts/GLW.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_glw_2018.py writes, and equal what its
source computes here. Asserted besides the older checks: each year-ago core figure against that quarter's own release; the quarters of core sales
against the year; which years meet the one-off test (2023 and 2024, both under half); each guide's own growth rate, where the release prints one,
against the year-ago core sales used here; each recast of the segments against the same total. Only filings dated to 2026-12-18 are read.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src18 = open(os.path.join(HERE, "gen_glw_2018.py"), encoding="utf-8").read()
exec(compile(_src18[:_src18.rindex("# ── the sheet: the old one, with the new facts appended ──")], os.path.join(HERE, "gen_glw_2018.py"), "exec"))
CHECK.clear()                                    # the older checklists are the older generators' own
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "5e2115dbc31b1aeacc35ce990793ab17704b6844786d8a96adda7f797264c0c1"
E1, E2 = ("eightk", "EX-99.1__*"), ("eightk", "EX-99.2__*")
G_ = "the {} print; the {} sales guide"
NEW = {
    "GL148": ("0001437749-22-001651", EX, f"Q4 and full-year 2021 {R8}", "the Q4 2021 print, the 2021 figures and their special items; the Q1 2022 sales guide"),
    "GL149": ("0001437749-22-003247", K10, "2021 Form 10-K", "the 2021 history vintage"),
    "GL150": ("0001437749-22-009689", EX, f"Q1 2022 {R8}", G_.format("Q1 2022", "Q2 2022")),
    "GL151": ("0001437749-22-017731", EX, f"Q2 2022 {R8}", G_.format("Q2 2022", "Q3 2022")),
    "GL152": ("0001437749-22-024657", EX, f"Q3 2022 {R8}", G_.format("Q3 2022", "Q4 2022")),
    "GL153": ("0001437749-23-002082", EX, f"Q4 and full-year 2022 {R8}", "the Q4 2022 print, the 2022 figures and their special items; the Q1 2023 sales guide"),
    "GL154": ("0001437749-23-003123", K10, "2022 Form 10-K", "the 2022 history vintage"),
    "GL155": ("0001437749-23-010959", EX, f"Q1 2023 {R8}", G_.format("Q1 2023", "Q2 2023")),
    "GL156": ("0001437749-23-020585", EX, f"Q2 2023 {R8}", G_.format("Q2 2023", "Q3 2023")),
    "GL157": ("0001437749-23-028803", EX, f"Q3 2023 {R8}", G_.format("Q3 2023", "Q4 2023")),
    "GL158": ("0001437749-24-002506", EX, f"Q4 and full-year 2023 {R8}", "the Q4 2023 print, the 2023 figures and their special items; the Q1 2024 sales guide"),
    "GL159": ("0001437749-24-003735", K10, "2023 Form 10-K", "the 2023 history vintage"),
    "GL160": ("0001437749-24-013839", EX, f"Q1 2024 {R8}", G_.format("Q1 2024", "Q2 2024")),
    "GL161": ("0001206774-24-000650", E1, "Form 8-K of July 8, 2024, press release", "the raised Q2 2024 sales guide"),
    "GL162": ("0001437749-24-023825", EX, f"Q2 2024 {R8}", G_.format("Q2 2024", "Q3 2024")),
    "GL163": ("0001206774-24-000907", E1, "Form 8-K of September 19, 2024, press release", "price increases for display glass and an operating-margin target (text)"),
    "GL164": ("0001437749-24-032360", EX, f"Q3 2024 {R8}", G_.format("Q3 2024", "Q4 2024")),
    "GL165": ("0001628280-25-002912", EX, f"Q4 and full-year 2024 {R8}", "the Q4 2024 print, the 2024 figures and their special items; the Q1 2025 sales guide"),
    "GL166": ("0001628280-25-005347", K10, "2024 Form 10-K", "the 2024 history vintage"),
    "GL167": ("0001628280-25-020470", E1, f"Q1 2025 {R8}", G_.format("Q1 2025", "Q2 2025")),
    "GL168": ("0001628280-25-020470", E2, "Form 8-K of April 29, 2025, recast segments", "2023 and 2024 by segment under the reporting structure of January 1, 2025"),
    "GL169": ("0001628280-25-036303", EX, f"Q2 2025 {R8}", G_.format("Q2 2025", "Q3 2025")),
    "GL170": ("0000024741-25-000109", EX, f"Q3 2025 {R8}", G_.format("Q3 2025", "Q4 2025")),
    "GL171": ("0000024741-26-000034", EX, f"Q4 and full-year 2025 {R8}", "the Q4 2025 print, the 2025 figures and their special items; the Q1 2026 sales guide"),
    "GL172": ("0000024741-26-000124", K10, "2025 Form 10-K", "the 2025 history vintage"),
    "GL173": ("0000024741-26-000198", E1, f"Q1 2026 {R8}", G_.format("Q1 2026", "Q2 2026")),
    "GL174": ("0000024741-26-000198", E2, "Form 8-K of April 28, 2026, recast segments", "2024 and 2025 by segment under the reporting structure of the first quarter of 2026"),
    "GL175": ("0001206774-26-000273", K8, "Form 8-K of May 6, 2026", "warrants issued to NVIDIA and a long-term supply partnership (text)"),
    "GL176": ("0000024741-26-000253", EX, f"Q2 2026 {R8}", G_.format("Q2 2026", "Q3 2026")),
    "GL177": ("0001193125-26-389321", K8, "Form 8-K of September 11, 2026", "a program to sell up to $2 billion of common stock at the market (text)"),
    "GL178": ("0000024741-26-000273", EX, f"Q3 2026 {R8}", G_.format("Q3 2026", "Q4 2026")),
}

# ── the 2008-2021 sheet: as gen_glw_2018.py writes it, and as its source computes it here ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in LISTS:
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2021 fact differs from gen_glw_2018.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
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
print({s: PUB[s] for s in NEW})

# ── the prints: from Q1 2022 the statement has no line for equity earnings, and from 2024 the titles change case ──
IS_ = r"(?i:consolidated statements of (?:\(loss\) income|income \(loss\)|income)) (?:\| Corning Incorporated and Subsidiary Companies )?\(Unaudited; in millions, except per share amounts\)"
BS = r"(?i:consolidated balance sheets)"
QL["oi"] = "Operating income"
EQL = QL.pop("eq")
CORE22 = {}                                      # each quarter's core sales and core EPS, from its own release: the base of the guide a year later


def lines(s, i, n):
    """Column i of a release's statement of income; equity earnings only where the statement prints them (to Q4 2021)."""
    v = {x: int(nums(s, lab, n, after=IS_)[i]) for x, lab in QL.items() if x != "eps"}
    v["eps"] = nums(s, QL["eps"], n, after=IS_)[i]
    if s == "GL148":
        v["eq"] = int(nums(s, r"Equity in earnings \(losses\) of affiliated companies", n, after=IS_)[i])
    assert v["sales"] - v["cor"] == v["gp"], (s, i, v)
    return v


def core_of(s, n, y):
    """The company's core sales and core EPS of a quarter, from the reconciliation of that quarter in the release."""
    t = load(s)
    m = re.search(rf"Three months ended {MON[n]}, {y} (?:(?!Three months ended).){{0,420}}?(As reported(?: ?[-–] ?GAAP)? \| [^A-Za-z]+)", t)
    assert m, (s, n, y, "no reconciliation of the quarter")
    c = re.search(r"Core performance measures \| [^A-Za-z]+", t[m.end():])[0]
    f = lambda z: [num(q_) for q_ in re.findall(r"(?<![\d.%])(?:\(\d[\d,]*\.?\d*\)|\d[\d,]*\.?\d*)(?=%?\)? ?(?:\||$))", check(s, z.strip(" (\ufeff\u200e")).strip())]
    a, b = f(m[1]), f(c)
    return a[0], a[-1], b[0], b[-1]


def core_eps(s, eps):
    q = QNOW[0]
    n, y = int(q[1]), 2000 + int(q[-2:])
    (sr, er, sc, ec), (_, _, sp, ep) = core_of(s, n, y), core_of(s, n, y - 1)
    assert er == eps, (q, er, eps)
    CORE22[q] = (int(sc), ec, s)
    ya = f"Q{n} FY{(y - 1) % 100:02d}"
    was = CORE22[ya][:2] if ya in CORE22 else (CORE21[ya], None)
    if (int(sp), ep) != was:
        print("core of the year-ago quarter:", s, ya, (sp, ep), "own release", was)
    assert int(sp) == was[0], (q, sp, was)
    return ec, ep


def eq_note(me, old):
    return f"; operating income excludes the equity earnings of affiliated companies, {mil(me['eq'])} against {mil(old['eq'])} a year earlier" if "eq" in me else ""


# 2021's core sales a quarter, each from its own release (the later quarters' prior-year base)
CORE21 = {q: k(s, "Core performance measures", 1, after=r"As reported")[0] for q, s in (("Q1 FY21", "GL142"), ("Q2 FY21", "GL144"), ("Q3 FY21", "GL146"))}
CORE21["Q4 FY20"] = CORE20["Q4 FY20"]
QNOW = [None]
variant("add_v22", [
    ("spec = nums(s, SPEC, 1)[0]", 'spec, was = core_eps(s, me["eps"])'),
    ('total = nums(s, r"Total EPS(?: and net (?:income|loss|income \\(loss\\)))?", 1)[0] if s != "GL17" else me["eps"]', 'total = me["eps"]'),
    ("the company's figure excluding special items, which also leaves out the asbestos settlement's change in value, is {usd(spec)}", "the company's core figure, which also leaves out {CORE}, is {usd(spec)} against {usd(was)}"),
    ("; operating income excludes the equity earnings of affiliated companies, {mil(me['eq'])} against {mil(old['eq'])} a year earlier", "{eq_note(me, old)}"),
    ('cash = int(nums(s, "Total cash, cash equivalents and short-term investments", 1, after=BS)[0])', "cname, cash = cash_of(s)"), ("cash and short-term investments of {mil(cash)}", "{cname} of {mil(cash)}"),
    ('("Current portion of long-term debt", "Long-term debt")', '(CUR_DEBT, "Long-term debt")'),
    ('sh = nums(s, r"Diluted", 1, after=r"Basic \\| [\\d,]+ \\|")[0]', "sh = nums(s, SHARES_, 1)[0]"),
    ("'{clean(sentence(s, DISP))}'; '{clean(sentence(s, volume or VOL))}'", "'{need(s, volume[0])}'; '{need(s, volume[1])}'")])


def add22(q, s, outlook, volume, notes=()):
    QNOW[0] = q
    return add_v22(q, s, outlook, volume=volume, notes=notes)


CORE = "currency, the hedges of it, acquisition costs, restructuring and legal matters"
add22("Q4 FY21", "GL148", "Display glass pricing is expected to be flat sequentially in the first quarter of 2022.",
      ("The supply-demand balance for display glass is tight.", "Optical Communications sales grew 22% year over year to $4.3 billion."),
      ("For 2022, management expects sales of approximately $15 billion and profit to grow faster than sales",))
add22("Q1 FY22", "GL150", "Orders continue to be strong, and we expect the benefits of our pricing actions to accelerate in the second quarter.",
      ("core sales grew 15% year over year, driven by strong sales growth in Optical Communications, Display Technologies, and Hemlock’s solar materials.",
       "The improvements were primarily driven by benefits of previously announced pricing actions across all businesses."),
      ("For the full year, management raised its expectations for sales to exceed $15 billion, with sales growing at a high-single digit percentage",))
add22("Q2 FY22", "GL151", "Management expects Display Technologies volume to be down sequentially by a mid-teen percentage, in line with the market and lower panel maker utilization.",
      ("Display Technologies sales declined 8% sequentially as volume declined in line with the market and lower panel maker utilization; glass price was up slightly sequentially.",
       "Sales growth was driven primarily by Optical Communications as well as solar sales in Hemlock and Emerging Growth Businesses"),
      ("Management now expects full-year core sales to slightly exceed $15 billion, growing in a range of 6% to 8%",))
add22("Q3 FY22", "GL152", "Although we believe that panel maker utilization reached the bottom in September, we would like to see more evidence before we guide a significant recovery in glass demand.",
      ("Display Technologies’ sales declined 22% sequentially and 28% year over year, as volume declined in line with the market; glass price was consistent sequentially.",
       "Core gross margin and core operating margin of 36.1% and 16.9%, respectively, were impacted by low volume in Display Technologies."),
      ("As we told investors in early September, panel makers reduced their production levels below our already low expectations.",))
add22("Q4 FY22", "GL153", "Management expects sales to decline more than seasonally due to pandemic-related disruptions in China.",
      ("Display Technologies maintained stable pricing year over year despite a sharp drop in panel maker utilization in the second half.", "Optical Communications’ annual sales surpassed $5 billion, reaching an all-time high."),
      ("The primary differences between GAAP and core EPS stemmed from restructuring charges taken in the fourth quarter",))
add22("Q1 FY23", "GL155", "We expect our results to improve in the second quarter, although conditions remain weak in multiple markets.",
      ("Display Technologies’ sales declined 3% sequentially as both volume and glass price declined slightly.",
       "Optical Communications’ sales decreased 6% sequentially as pricing actions partially offset a greater-than-normal seasonal volume decline associated with the pacing of customer projects."))
add22("Q2 FY23", "GL156", "Looking ahead, we will continue improving profitability and cash generation in the second half despite our current sales outlook.",
      ("Core sales were $3.5 billion, up 3% sequentially, driven by Display Technologies.", "In the second quarter, sales grew 3% sequentially as higher sales in Display Technologies more than offset a decline in Optical Communications."))
add22("Q3 FY23", "GL157", "Despite lower sequential fourth-quarter sales, we expect to deliver a gross margin percentage similar to the third quarter and another quarter of strong free cash flow.",
      ("Core gross margin of 37% increased by 80 basis points sequentially on consistent sales, driven primarily by pricing actions in Display Technologies.", "Core sales were $3.5 billion, consistent with the second quarter, as expected."))
add22("Q4 FY23", "GL158", "We anticipate the first quarter to be the low quarter of the year and to drive profitable, durable growth over the long term.",
      ("Core sales were $3.3 billion, down 5% sequentially, in line with expectations.", "Core sales were $13.6 billion, down 8%."),
      ("Company has an opportunity to add more than $3 billion in annualized sales and deliver strong incremental profit and cash flow as markets normalize",))
add22("Q1 FY24", "GL160", "We continue to expect that the first quarter will be the low quarter for the year.",
      ("Year over year, GAAP and core sales declined by 6% and 3%, respectively.", "Profitability improved despite the lower sales, reflecting the continued benefit of pricing and productivity improvement actions."),
      ("We are executing our plans to add more than $3 billion in annualized sales within the next three years",))
add22("Q2 FY24", "GL162", "The sequential sales increase is driven primarily by the continued adoption of new optical connectivity products for generative AI in Optical Communications more than offsetting the expected slowdown in the North American Class 8 truck market.",
      ("Outperformance was driven primarily by the strong adoption of new optical connectivity products for generative AI",
       "Corning and Lumen Technologies reach an agreement to reserve 10% of Corning’s global fiber capacity for each of the next two years to interconnect AI-enabled data centers"),
      ("Because of our growing confidence in Springboard, we began buying back shares in the second quarter.",))
add22("Q3 FY24", "GL164", "Display Technologies implemented price increases and expects to deliver segment net income of $900 million to $950 million in 2025, and to maintain net income margin of 25%",
      ("Our outperformance was led by Optical Communications, with 36% year-over-year sales growth – and 55% sales growth in the Enterprise portion of the segment, driven by continued strong adoption of our new optical connectivity products for generative AI.",
       "We also recently announced a multiyear supply agreement, valued at more than $1 billion, with AT&T to provide next-generation fiber, cable, and connectivity solutions"),
      ("‘Springboard’ plan to add more than $3 billion in annualized sales – and achieve operating margin of 20% – by the end of 2026.",))
add22("Q4 FY24", "GL165", "Based on our outperformance, we plan to upgrade this high-confidence plan at our investor event in March.",
      ("Continued strong adoption of new optical-connectivity products drove 93% year-over-year growth in Optical Communications’ Enterprise business",
       "We also successfully implemented double-digit price increases in Display Technologies to ensure we can maintain stable U.S. dollar net income in a weaker yen environment"))
YEN25 = "Beginning in the first quarter, the company changed the Japanese yen constant-currency rate to 120 yen from 107 yen, to align with its new hedging instrument rates. Prior-year results are not recast and remain at 107 yen."
add22("Q1 FY25", "GL167", "Our guidance factors in about $0.01 to $0.02 for the impact of currently enacted tariffs, along with $0.03 of temporarily higher cost as we ramp to meet increased demand for our Gen AI and solar products.",
      ("In Optical Communications, sales in our Enterprise business were up 106% year over year on continued strong demand for our new products for Gen AI.",
       "Company is accelerating ramp of its U.S. advanced manufacturing assets to meet strong demand for U.S.- made solar products"), (YEN25,))
add22("Q2 FY25", "GL169", "Looking ahead, we expect our strong Springboard performance to continue.",
      ("Optical Communications’ Enterprise sales grew 81% year over year on continued strong demand for new Gen AI products", "We’re seeing remarkable customer response to both our new Gen AI and U.S.-made solar products."))
add22("Q3 FY25", "GL170", "Additionally, we are on track to achieve our Springboard operating margin target of 20% in the fourth quarter, a year ahead of plan.",
      ("Optical Communications’ Enterprise sales grew 58% year over year in the third quarter, driven by the continued strong adoption of Corning’s new Gen AI products",
       "Apple’s $2.5 billion commitment to make 100% of global iPhone and Apple Watch cover glass in Corning’s Kentucky facility adds to Springboard growth opportunity through 2026 and beyond"))
add22("Q4 FY25", "GL171", "In Q1, we expect year-over-year growth to accelerate, with core sales up approximately 15% to a range of $4.2 billion to $4.3 billion, and core EPS growing to a range of $0.66 to $0.70.",
      ("Core sales were $4.41 billion, up 14% year over year.", "We expanded core operating margin and core ROIC 180 and 120 basis points, respectively."),
      ("Internal plan now adds $11 billion in incremental annualized sales by the end of 2028, up from original $8-billion plan.",))
add22("Q1 FY26", "GL173", "Second-quarter guidance includes an extended maintenance shutdown at Corning’s solar wafer facility",
      ("Optical Communications sales grew 36%, and Solar sales were up 80% year over year.", "Two additional hyperscale customers entered into large, long-term agreements with Corning."),
      ("Deals are similar in size and duration to the recently announced multiyear, up-to-$6 billion agreement with Meta.",))
CORE = "an adjustment for hedged currency exposures and the hedges themselves, acquisition costs, restructuring and legal matters"
add22("Q2 FY26", "GL176", "We also expect an improving impact on earnings from Solar starting in Q3 as our ramp continues, building toward a revenue stream of more than $3 billion with strong profit and cash flow.",
      ("Optical Communications grew sales 32% to $2.07 billion, including a 65% increase in Enterprise Networks, with Gen AI product sales growing significantly faster.",
       "Solar grew sales 90% and completed an extended maintenance shutdown and equipment upgrade at Corning’s solar wafer facility."),
      ("The company’s internal Springboard Plan is to grow sales to an annualized run rate of $20 billion by the end of 2026, $30 billion by the end of 2028, and $40 billion by the end of 2030.",))
add22("Q3 FY26", "GL178", "Looking ahead, we expect our outstanding performance to continue.",
      ("Optical Communications continued to drive powerful growth, with Q3 sales up 44% to $2.38 billion; Enterprise Networks grew sales 84%, with Gen AI product sales growing more than 100% year over year.",
       "Solar grew sales 37% year over year, as production continued to ramp, albeit at a slower pace than anticipated."),
      ("In the third quarter, Corning secured four long-term, multibillion-dollar customer agreements, including with Verizon and AT&T.",))
assert [p["quarter"] for p in PR[-20:]] == [f"Q{(i + 3) % 4 + 1} FY{21 + (i + 3) // 4:02d}" for i in range(20)]
print("core sales and EPS:", {q: v[:2] for q, v in CORE22.items()})

# ── the special items: both one-off tests, every listed item counted, on each year's own Q4 release ──
QREL22 = {2021: "GL148", 2022: "GL153", 2023: "GL158", 2024: "GL165", 2025: "GL171"}
EPS22 = {2021: (1.28, 2.07), 2022: (1.54, 2.09), 2023: (0.68, 1.70), 2024: (0.58, 1.96), 2025: (1.83, 2.52)}
CORESALES, PLAIN = {}, {}
PLAIN_ = r"(?:Restructuring, impairment and other|Litigation, regulatory|Gain on|Loss on|Bond redemption|Contingent|Equity in losses|Preferred stock)"
for y, s in QREL22.items():
    gaap, core = EPS22[y]
    t = load(s)
    m = re.search(rf"Year ended December 31, {y} (?:(?!Year ended).){{0,420}}?(As reported(?: ?[-–] ?GAAP)? \| [^A-Za-z]+)", t)
    e = re.search(r"Core performance measures \| [^A-Za-z]+", t[m.end():])
    f = lambda z: [num(q_) for q_ in re.findall(r"(?<![\d.%])(?:\(\d[\d,]*\.?\d*\)|\d[\d,]*\.?\d*)(?=%?\)? ?(?:\||$))", check(s, z.strip(" (\ufeff\u200e")))]
    a, b = f(m[1]), f(e[0])
    assert a[-1] == gaap and b[-1] == core, (y, a, b)
    items = {}
    for x in re.finditer(r"([A-Z][A-Za-z,\- ]+?) \(\w+\) \| ((?:\(?[\d,]+\.?\d*\)?(?: \| )?)+)", t[m.end():m.end() + e.start()]):
        items[x[1]] = num(x[2].strip(" |").split(" | ")[-1])
    assert abs(gaap + sum(items.values()) - core) <= 0.03, (y, items)      # rounded line by line
    PLAIN[y] = round(gaap + sum(v for lab, v in items.items() if re.match(PLAIN_, lab)), 2)
    CORESALES[y] = int(b[0])
    TESTS[y] = {"without": core, "reported": gaap, "ratio": round(gaap / core, 3), "ni_without": b[-3], "ni": a[-3]}
    print(y, TESTS[y], "without the plain one-offs alone", PLAIN[y], items)
    if not 0.5 < gaap / core < 2:
        OUT_YEARS.append(y)
assert OUT_YEARS == [2016, 2017, 2020, 2023, 2024]
assert 0.5 < 0.68 / PLAIN[2023] and 0.5 < 0.58 / PLAIN[2024]          # on the plain one-offs alone neither year would be out: a call the README discloses
for y in (2022, 2023, 2024, 2025):
    d = sum(CORE22[f"Q{i} FY{y % 100:02d}"][0] for i in (1, 2, 3, 4)) - CORESALES[y]
    assert abs(d) <= 1, (y, d)
SP22 = ("reported EPS is under half of EPS without the items the company lists: {} as reported against {} on its core figure (Q4 FY{} release), the largest of them {} a share of constant-currency adjustment and {} of restructuring, impairment and "
        "other charges. The year is distorted (the AAPL FY2002 test, every listed item counted). The core figure leaves out currency and the hedges of it, which recur, so it does not take the year's place")
need("GL158", "Constant-currency adjustment (1) | 992 | 744 | 550 | 0.64"), need("GL158", "Restructuring, impairment and other charges and credits (6) | 471 | 378 | 0.44")
need("GL165", "Constant-currency adjustment (1) | 1,309 | 989 | 773 | 0.89"), need("GL165", "Restructuring, impairment and other charges and credits (6) | 42 | 407 | 374 | 0.43")
SPX.update({2023: SP22.format("$0.68", "$1.70", 23, "$0.64", "$0.44"), 2024: SP22.format("$0.58", "$1.96", 24, "$0.89", "$0.43")})
GONE_SRC = {2008: "GL25", 2016: "GL105", 2017: "GL113", 2020: "GL139", 2023: "GL158", 2024: "GL165"}

# ── full years: the statements of the 10-Ks, three years each ──
# the GAAP share table: in the 2021 10-K the core one, with 31M preferred shares, comes first
GAAPSH = r"Stock options and other (?:dilutive securities|awards) \| \d+ \| \d+ \| \d+ (?!Series A convertible preferred stock \| )"
YSRC4 = {2021: "GL149", 2022: "GL154", 2023: "GL159", 2024: "GL166", 2025: "GL172"}
for y, s in YSRC4.items():
    VSRC[y] = s
    g = lambda lab, n=3: k(s, lab, n, after=IS18)
    assert "Selected Financial Data" not in load(s)
    rv, ep, sh = g("Net sales"), nums(s, r"Diluted \(Note \d+\)", 3, after=IS18), nums(s, SHARES_, 3, after=GAAPSH)
    SEL5[s] = {y - i: (ep[i], rv[i], sh[i]) for i in range(3)}
    for yy, v in SEL5[s].items():
        if yy < y:
            o = next(x for x in [VSRC[z] for z in sorted(VSRC, reverse=True) if z < y] if yy in SEL5[x])
            assert v == SEL5[o][yy], (s, yy, v, SEL5[o][yy])
    c = {x: g(COST[x]) for x in ("sga", "rde", "amort")}
    rev, cor, oi = g("Net sales"), g("Cost of sales"), g("Operating income")
    assert all(rev[i] - cor[i] - sum(v[i] for v in c.values()) == oi[i] for i in range(3)), (s, rev, cor, c, oi)
    pt, tx = g("Income before income taxes")[0], -g(r"Provision for income taxes(?: \(Note \d+\))?")[0]
    eq = g(r"Equity in earnings \(losses\) of affiliated companies(?: \(Note \d+\))?")[0] if y == 2021 else 0
    nci = -g("Net income attributable to non-controlling interest")[0] if y > 2021 else 0
    ni = g("Net income attributable to Corning Incorporated")[0]
    ocf, cx = k(s, "Net cash provided by operating activities", 3)[0], -k(s, "Capital expenditures", 3, after=r"Cash Flows from Investing Activities")[0]
    IS[y] = dict(rev=rev[0], revp=rev[1], gp=rev[0] - cor[0], oi=oi[0], pt=pt - eq, tax=tx, eq=eq, ni=ni, ocf=ocf, capex=cx)
    assert pt - tx - nci == ni and cx > 0 and ep[0] == EPS22[y][0], (y, IS[y], ep)
for y, s in QREL22.items():
    x = lines(s, 2, 4)
    x.setdefault("eq", 0)
    pt = k(s, r"Income (?:\(loss\) )?before income taxes|\(Loss\) income before income taxes", 4, after=IS_)[2]
    tx = -k(s, r"(?:Provision|\(Provision\) benefit|Benefit \(provision\)) for income taxes", 4, after=IS_)[2]
    x.update(revp=lines(s, 3, 4)["sales"], pt=pt - x["eq"], tax=tx, shares=nums(s, SHARES_, 3)[2])
    assert all(x[a] == IS[y][b] for a, b in (("sales", "rev"), ("revp", "revp"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tax", "tax"), ("eq", "eq"))), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (SEL5[YSRC4[y]][y][0], SEL5[YSRC4[y]][y][2]), (y, x, SEL5[YSRC4[y]][y])
    for z in ("sales", "oi", "gp", "rde", "sga"):
        d = sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z]
        if d:
            print("quarters less year:", y, z, d)
        assert abs(d) <= 5, (y, z, d)
    FYA[y] = x
    next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"] = fya(y, s)

WORDS = r"e-commerce|streaming|electric vehicle|\bbatter(?:y|ies)\b|electrif|crypto|bitcoin|blockchain|obesity|GLP-1"
AIW = r"artificial intelligence|\bAI\b|generative AI"
for y, s in YSRC4.items():
    assert not re.search(WORDS, load(s), re.I), (s, "a word a theme's reading turns on: read it again")
    assert len(re.findall(r"cyclical", load(s), re.I)) == (y == 2024) and bool(re.search(AIW, load(s), re.I)) == (y >= 2023), s
assert "coming online in 2022" in load("GL149") and len(re.findall(r"\bonline\b", load("GL149"), re.I)) == 1 and not any(re.search(r"\bonline\b", load(YSRC4[y]), re.I) for y in range(2022, 2026))
CYC24 = need("GL166", "we expect our businesses to benefit from a convergence of cyclical and secular trends")      # trends that add to demand, not a business called cyclical: the kind stays the default (the CHTR reading)
SEG22 = "Optical Communications, Display Technologies, Specialty Materials, Environmental Technologies and Life Sciences"
HEAD.update({2021: f"Corning operates in five reportable segments: Display Technologies, Optical Communications, Specialty Materials, Environmental Technologies and Life Sciences, and manufactures products at 119 plants in 15 countries.",
             **{y: f"Corning manufactures products at 124 plants in 15 countries and operates in five reportable segments: {SEG22}." for y in (2022, 2023, 2024)},
             2025: "Corning manufactures products in 14 countries and operates in five reportable segments: Optical Communications, Display, Specialty Materials, Automotive and Life Sciences."})
BIG.update({2021: "Corning is the largest worldwide producer of glass substrates for flat panel display glass.", **{y: "We are the largest worldwide producer of glass substrates for flat panel displays." for y in range(2022, 2026)}})
FIBS.update({2021: FIBS[2020], **{y: "We maintain a leadership position in the segment’s principal product groups, which include carrier and enterprise networks." for y in range(2022, 2026)}})
CUST.update({2021: "A relatively small number of end customers accounted for a high percentage of our net sales.", **{y: "A relatively small number of end customers account for a high percentage of our net sales" + ("." if y < 2024 else " in each of our business segments.") for y in range(2022, 2026)}})
EQS.update({2021: "The Company obtained a controlling interest in Hemlock Semiconductor Group (“HSG”) during the third quarter of 2020 and has consolidated results in “All Other” beginning on September 9, 2020.",
            **{y: "This group is primarily comprised of the results of Hemlock Semiconductor Group (“HSG”)" for y in range(2022, 2026)}})
DIVQ.update({2021: (_d.format("$0.24", "$0.27", 2022), 0.27), 2022: ("On February 8, 2023, our Board of Directors declared a quarterly dividend of $0.28 per share of common stock", 0.28),
             2023: ("On February 7, 2024, our Board of Directors declared a quarterly dividend of $0.28 per share of common stock", 0.28), 2024: ("On February 12, 2025, our Board of Directors declared a quarterly dividend of $0.28 per share of common stock", 0.28),
             2025: ("On February 11, 2026, Corning’s Board of Directors declared a quarterly dividend of $0.28 per share common stock", 0.28)})
AUTH.update({2021: ("On July 17, 2019, Corning’s Board of Directors authorized $5 billion in share repurchases with no expiration date", None),
             **{y: ("In 2019, the Board authorized the repurchase of up to $5.0 billion of additional common stock", None) for y in range(2022, 2026)}})
LEFT.update({2021: ("Total | 6,695,004 | 37.56 | 6,619,426 | 3,522,218,861", "$3,522 million"), 2022: ("Total | 145,573 | 31.16 | — | 3,301,085,426", "$3,301 million"), 2023: ("Total | 125,097 | 29.38 | — | 3,301,085,426", "$3,301 million"),
             2024: ("Total | 769,428 | 47.96 | 619,867 | 3,135,661,048", "$3,136 million"), 2025: ("Total | 188,453 | 85.50 | 59,207 | 2,972,667,460", "$2,973 million")})

# ── the segments, at the company's constant exchange rates: their total is the year's core sales ──
N21 = ("Display Technologies", "Optical Communications", "Specialty Materials", "Environmental Technologies", "Life Sciences", "All other")
N22 = ("Optical Communications", "Display Technologies", "Specialty Materials", "Environmental Technologies", "Life Sciences", "Hemlock and Emerging Growth Businesses")
N25 = ("Optical Communications", "Display", "Specialty Materials", "Automotive", "Life Sciences", "Hemlock and Emerging Growth Businesses")
SROW = {2021: (N21, [3700, 4349, 2008, 1586, 1234, 1243, 14120], [3172, 3563, 1884, 1370, 998, 465, 11452]), 2022: (N22, [5023, 3306, 2002, 1584, 1228, 1662, 14805], [4349, 3700, 2008, 1586, 1234, 1243, 14120]),
        2023: (N22, [4012, 3532, 1865, 1766, 959, 1446, 13580], [5023, 3306, 2002, 1584, 1228, 1662, 14805]), 2024: (N22, [4657, 3872, 2018, 1665, 979, 1278, 14469], [4012, 3532, 1865, 1766, 959, 1446, 13580]),
        2025: (N25, [6274, 3697, 2211, 1794, 972, 1460, 16408], None)}


def group_list(names, a, b):
    return [[n, round(v / 1e3, 6), r1(pct(w, v))] for n, v, w in sorted(zip(names, a, b), key=lambda t: -t[1])]


def recast(s, y, names):
    """A year and the year before by segment, from the recast tables of an 8-K."""
    out = []
    for yy in (y, y - 1):
        v = [k(s, rf"{n}(?: \(1\))? Net Sales", 5, after=rf"Recast for Changes in the Segments {yy} \(in millions\)") for n in names]
        assert all(abs(sum(x[:4]) - x[4]) <= 1 for x in v) and sum(x[4] for x in v) == CORESALES[yy], (s, yy, v)
        out.append([x[4] for x in v])
    return group_list(names, *out)


def groups22(y):
    names, a, b = SROW[y]
    row = lambda v: need(YSRC4[y], "Segment net sales | " + " | ".join(f"{z:,}" for z in v))
    row(a)
    if b is None:
        b = [int(z.replace(",", "")) for z in need("GL172", "Segment net sales | 4,657 | 3,872 | 2,018 | 1,846 | 979 | 1,097 | 14,469").split(" | ")[1:]]
    else:
        row(b)
    assert sum(a[:-1]) == a[-1] == CORESALES[y] and sum(b[:-1]) == b[-1], (y, a, b)
    return group_list(names, a, b)


# ── the themes, read on the 10-K then current ──
CLOUDQ = {2021: "primarily driven by strong growth of 5G, broadband and cloud computing", 2022: "primarily driven by higher sales volumes of carrier and enterprise products for 5G, broadband and the cloud",
          2023: "key industry growth drivers are intact: specifically, wireless, broadband, 5G, cloud computing and advanced artificial intelligence in Optical communications"}
AI24 = "the rapid acceleration of artificial intelligence (“AI”) is driving strong demand for fiber and connectivity products inside and between data centers"
WASTE22 = "Some of our manufacturing processes generate chemical waste, wastewater, other industrial waste or greenhouse gases"
VID22 = "As global demand driven by video usage grows exponentially, telecommunications networks continue to migrate from copper to optical-based systems"


def reads22(y):
    s, d = YSRC4[y], f"the FY{y} 10-K"
    own = need(s, "cloud-based services")
    cl = f"names the cloud as a source of demand for its fiber ('{need(s, CLOUDQ[y])}') and otherwise only in the company's own information systems" if y in CLOUDQ else f"uses the word only for the company's own information systems ('{own}')"
    o = {"CLOUD": f"has no footing in {d} as a threat: it {cl}, and names data centers as a use of the company's products ('{need(s, HYPER)}')",
         "ECOMMERCE": f"has no footing in {d}, which never uses the word 'e-commerce': the company sells to panel makers, carriers, vehicle makers and laboratories and runs no stores",
         "STREAMING": f"has no footing in {d}, which never uses the word: the company runs no network or channel, and calls video a source of demand for fiber ('{need(s, VID22)}')",
         "ENERGY_TRANSITION": f"has no footing in {d}: the company owns no oil, gas or coal reserves and no refinery, and says of its own plants: '{need(s, WASTE22)}'"}
    names, a, _ = SROW[y]
    seg = "Automotive" if y == 2025 else "Environmental Technologies"
    o["EV"] = (f"has no footing in {d}, which names no electric or battery vehicle: the {seg} segment, {a[names.index(seg)] / a[-1] * 100:.0f}% of segment sales, '{need(s, EMIS)}', a product of engines that burn fuel, "
               "and the 10-K states no risk from their displacement")
    o["CRYPTO"] = f"has no footing in {d}, which never uses the words 'crypto', 'bitcoin' or 'blockchain': the company runs no payments, bank or exchange"
    if y < 2023:
        o["GENAI"] = f"has no footing in {d}, which never uses the words 'artificial intelligence': the company sells glass, fiber and ceramics, no software, services or content that such models could write"
    elif y == 2023:
        o["GENAI"] = f"has no footing in {d} as a threat: it names artificial intelligence only as a source of demand ('{need(s, CLOUDQ[y])}'), and the company sells no software, services or content that such models could write"
    else:
        o["GENAI"] = f"has no footing in {d} as a threat to its products: it names artificial intelligence as a source of demand ('{need(s, AI24)}') and as a complication for its defences against cyber events, and the company sells no software, services or content that such models could write"
    if y >= 2022:
        o["GLP1"] = f"has no footing in {d}, which names no obesity drug: the company sells no food, drink or medical device; its Life Sciences segment sells laboratory products"
    return o


def vintage22(y, rec=None):
    """The history vintage of a 10-K; rec = (source, names, label): the same with the segments recast by a later 8-K, a vintage of its own day."""
    s, doc, f = YSRC4[y], f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [VSRC[z] for z in sorted(VSRC) if z <= y]
    eps, rev, sh, es = {}, {}, {}, {}
    gone = {z: t for z, t in {2008: SP08, **SPX}.items() if y - 9 <= z <= y}
    for yy in range(y - 9, y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        rev[str(yy)], sh[str(yy)], es[str(yy)] = round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
        if yy not in gone:
            eps[str(yy)] = SEL5[o][yy][0]
    x = IS[y]
    for q_ in (HEAD[y], BIG[y], FIBS[y], CUST[y], EQS[y], DIVQ[y][0], AUTH[y][0], LEFT[y][0], "Corning Incorporated common stock is listed on the New York Stock Exchange"):
        need(s, q_)
    rate = DIVQ[y][1]
    rs = f"{rate:.2f}"
    lab = {VSRC[z]: f"FY{z} 10-K" for z in VSRC}
    p_, tax = x["pt"] + x["eq"], x["tax"]
    mn = f"{f} income before income taxes {mil(p_)}, {'equity earnings of ' + mil(x['eq']) + ' included, ' if y == 2021 else ''}over net sales {mil(x['rev'])}"
    tn = f"{f} provision for income taxes {mil(tax)} / income before income taxes {mil(p_)}"
    ex = ", ".join(f"FY{z % 100:02d}" for z in gone)
    used = list(dict.fromkeys([s] + [es[z] for z in es] + [GONE_SRC[z] for z in gone]))
    v = {"published": PUB[s], "sources": used, "fy_label": f, "kind": "DURABLE",
         "why": f"'{HEAD[y]}' '{BIG[y]}' '{FIBS[y]}' '{CUST[y]}' '{EQS[y]}' ({doc}). The 10-K does not call its business cyclical{chr(59) + ' it speaks of ' + chr(39) + 'cyclical and secular trends' + chr(39) + ' that add to demand' if y == 2024 else ''}, so the kind is the default (the MU, CAT and PPG rule)",
         "eps_normalized": eps, "eps_sources": {z: es[z] for z in eps}, "eps_excluded": {str(z): n for z, n in gone.items()}, "eps_first_excluded": {},
         "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31", "2005": "2005-12-31"},
         "normalization": "diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items()) + f", {ex} left out as distorted",
         "margin_signal_name": "Operating margin change", "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating income {mil(x['oi'])} / net sales {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": margin(p_, x["rev"]), "prev_fy_pretax_margin_note": f"{mn} ({doc})", "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
         "tax_rate": round(tax / p_, 4), "tax_note": f"{tn} ({doc})",
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
         "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rs} a quarter ({doc})", "cash_return_text": f"dividend of ${rs} a quarter: '{DIVQ[y][0]}' ({doc}); on share repurchases: '{AUTH[y][0]}', {LEFT[y][1]} left at the end of {y} ({doc})",
         "business_line": "specialty glass and ceramics: display glass, optical fiber and ceramic substrates", "groups": groups22(y), "groups_basis": f"{f} segment net sales at the company's constant exchange rates ({doc})",
         "company": "Corning Incorporated", "exchange": "NYSE", "symbol": "GLW", "pe_window_start": "2006-01-01", "theme_reads": reads22(y)}
    if rec:
        rs_, names, label = rec
        v.update(published=PUB[rs_], sources=[rs_] + used, notes_since=PUB[s], groups=recast(rs_, y, names), groups_basis=f"{f} segment net sales at the company's constant exchange rates, recast ({label})")
    return v


need("GL168", "Unaudited Financial Information Recast for Changes in the Segments"), need("GL173", "Effective in the first quarter of 2026, Corning revised its segment reporting structure to align with its current operating and management structure.")
N26 = ("Optical Communications", "Glass Innovations", "Automotive", "Solar", "Life Sciences and Emerging Growth Businesses")
VINT += [vintage22(2021), vintage22(2022), vintage22(2023), vintage22(2024), vintage22(2024, ("GL168", N25, "8-K of April 29, 2025")), vintage22(2025), vintage22(2025, ("GL174", N26, "8-K of April 28, 2026"))]
for y in YSRC4:
    p = next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")
    v, a = next(v for v in VINT if v["published"] == PUB[YSRC4[y]]), p["fy_actual"]
    if y in SPX:
        a.update(eps_normalized=None, excluded_note=SPX[y], normalization_note=a["normalization_note"] + ", left out as distorted")
    assert (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["gross_margin"], a["sales_growth"], a["eps_normalized"]) == (v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_gross_margin"], v["prev_fy_sales_growth"], v["eps_normalized"].get(str(y))), (y, a, v)
    a.update(pretax_margin_note=v["prev_fy_pretax_margin_note"].replace(f"(FY{y} 10-K)", f"(Q4 FY{y % 100:02d} release)"), tax_note=v["tax_note"].replace(f" (FY{y} 10-K)", ""))

# ── guides: the next quarter's core sales in every release, each read against core sales of the year-ago quarter in that quarter's own release ──
BASE21 = {"Q1 FY21": "GL142", "Q2 FY21": "GL144", "Q3 FY21": "GL146"}


def guide22(s, q, lv, quote, display, says=None, doc=None):
    n, y = int(q[1]), 2000 + int(q[-2:])
    ya = f"Q{n} FY{(y - 1) % 100:02d}"
    prior, ps = (CORE22[ya][0], CORE22[ya][2]) if ya in CORE22 else (CORE21[ya], BASE21[ya])
    doc = doc or f"{next(p['quarter'] for p in PR if p['source'] == s)} release"
    GUIDES.append({"fy": y, "published": PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_m": lv, "prior_label": ya, "prior_sales_m": prior, "prior_source": ps,
                   "yoy_pct": [r1(pct(prior, x)) for x in lv], "quote": need(s, quote), "display": f"'{need(s, display)}'", "basis": "core sales"})
    if says:        # the release's own growth rate, which it takes on the same base
        assert abs(pct(prior, sum(lv) / 2) - says[0]) < 1.01, (q, lv, prior, says)
        need(s, says[1])
    print("guide", doc, q, lv, "against", prior, GUIDES[-1]["yoy_pct"])


guide22("GL148", "Q1 FY22", [3500, 3700], "For the first quarter, Corning expects core sales to be in the range of $3.5 billion to $3.7 billion", "core EPS of $0.48 to $0.53")
guide22("GL150", "Q2 FY22", [3700, 3900], "For the second quarter, Corning expects $3.7 billion to $3.9 billion in core sales", "core EPS of $0.54 to $0.59")
guide22("GL151", "Q3 FY22", [3650, 3850], "For the third quarter, Corning expects $3.65 billion to $3.85 billion in core sales", "core EPS of $0.51 to $0.55")
guide22("GL152", "Q4 FY22", [3450, 3650], "For the fourth quarter, Corning expects $3.45 billion to $3.65 billion in core sales", "core EPS of $0.41 to $0.47")
guide22("GL153", "Q1 FY23", [3200, 3400], "For the first quarter, management expects core sales in the range of $3.2 billion to $3.4 billion", "core EPS in the range of $0.35 to $0.42")
guide22("GL155", "Q2 FY23", [3400, 3600], "Management expects second-quarter sales, EPS, and cash flow to increase sequentially, with core sales in the range of $3.4 billion to $3.6 billion", "core EPS in the range of $0.42 to $0.49")
guide22("GL156", "Q3 FY23", [3500, 3500], "In the third quarter, management expects core sales of approximately $3.5 billion", "core EPS to be about the same or slightly better than in the second quarter")
guide22("GL157", "Q4 FY23", [3250, 3250], "Management expects fourth-quarter core sales of approximately $3.25 billion", "core EPS in the range of $0.37 to $0.42")
guide22("GL158", "Q1 FY24", [3100, 3100], "Management expects first-quarter core sales of approximately $3.1 billion", "core EPS in the range of $0.32 to $0.38")
guide22("GL160", "Q2 FY24", [3400, 3400], "For the second quarter, management expects core sales to grow to approximately $3.4 billion", "core EPS in the range of $0.42 to $0.46")
guide22("GL161", "Q2 FY24", [3600, 3600], "The company now expects core sales of approximately $3.6 billion, compared with previous guidance of approximately $3.4 billion", "core EPS at the high end of or slightly above management’s guided range of $0.42 to $0.46", doc="July 8, 2024 update")
guide22("GL162", "Q3 FY24", [3700, 3700], "For the third quarter, management expects core sales to grow to approximately $3.7 billion", "core EPS in the range of $0.50 to $0.54")
guide22("GL164", "Q4 FY24", [3750, 3750], "with core sales growing about 15%, to approximately $3.75 billion", "core EPS in the range of $0.53 to $0.57", says=(15, "core sales growing about 15%"))
guide22("GL165", "Q1 FY25", [3600, 3600], "In the first quarter, management expects core sales to grow approximately 10% year over year to $3.6 billion", "core EPS growing approximately 30% to a range of $0.48 to $0.52", says=(10, "approximately 10% year over year"))
guide22("GL167", "Q2 FY25", [3850, 3850], "In the second quarter, management expects core sales of approximately $3.85 billion", "core EPS to again grow significantly faster than sales to a range of $0.55 to $0.59")
guide22("GL169", "Q3 FY25", [4200, 4200], "In the third quarter, management expects continued strong performance on its Springboard plan and double-digit sales and earnings growth year over year, with core sales of $4.2 billion", "core EPS in a range of $0.63 to $0.67")
guide22("GL170", "Q4 FY25", [4350, 4350], "In the fourth quarter, the company expects continued growth, with core sales of approximately $4.35 billion", "core EPS again growing faster than sales to a range of $0.68 to $0.72")
guide22("GL171", "Q1 FY26", [4200, 4300], "In Q1, management expects YoY growth to accelerate, with core sales up ~15% to a range of $4.2 billion to $4.3 billion", "core EPS growing to a range of $0.66 to $0.70", says=(15, "core sales up ~15%"))
guide22("GL173", "Q2 FY26", [4600, 4600], "For the second quarter, management expects to grow core sales about 14% year over year to approximately $4.6 billion", "core EPS about 25% year over year to a range of $0.73-$0.77", says=(14, "core sales about 14% year over year"))
guide22("GL176", "Q3 FY26", [4900, 5000], "In the third quarter, management expects core sales to grow approximately 16% year over year to a range of $4.9 billion to $5 billion", "core EPS to grow approximately 28% year over year to a range of $0.85 to $0.89", says=(16, "approximately 16% year over year"))
guide22("GL178", "Q4 FY26", [5200, 5300], "In the fourth quarter, management expects to grow core sales approximately 19% year over year to a range of $5.2 billion to $5.3 billion", "grow core EPS approximately 36% year over year to a range of $0.96 to $1.00", says=(19, "approximately 19% year over year"))
assert [g_["quarter"] for g_ in GUIDES[-21:] if g_["source"] != "GL161"] == [f"Q{i % 4 + 1} FY{22 + i // 4:02d}" for i in range(20)]

# ── notes ──
NOTES += [
    _n("GL163", "outlook", f"on September 19, 2024 the company said it is '{_s('GL163', 'implementing price increases in Display Technologies')}', set an '{_s('GL163', 'operating-margin target of 20% by the end of 2026')}' and repeated its third-quarter figures: '{_s('GL163', 'In the third quarter, we continue to expect sales of $3.7 billion and EPS of $0.50 to $0.54.')}'"),
    _n("GL175", "action", f"on May 6, 2026 the company sold NVIDIA, '{_s('GL175', 'for an aggregate purchase price of $500 million')}', '{_s('GL175', 'a warrant (the “Traditional Warrant”) to purchase up to 15 million shares of common stock of the Company, par value $0.50 per share (the “Common Stock”), at an exercise price of $180.00 per share')}' and a pre-funded warrant for up to 3 million shares, with a long-term supply partnership"),
    _n("GL177", "action", f"on September 11, 2026 the company agreed to sell common stock '{_s('GL177', 'having an aggregate offering price of up to $2,000,000,000, from time to time, through an “at the market” equity offering program')}'"),
]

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
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(FX)} currency effects, {sum(map(len, CHECK.values()))} strings on the checklist")
