#!/usr/bin/env python3
"""
Extend retro/facts/GLW.json (Corning Incorporated, NYSE: GLW, CIK 24741) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "GLW 2018-2021"). The constants, readers, tables and helpers are those of the three older generators: gen_glw_2014.py's source is run
up to the point where it writes the sheet, so this needs the same DIR with their downloads and

    python3 retro/tools/edgar.py fetch 24741 DIR --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 -I retro/generators/glw/gen_glw_2018.py DIR        # -> retro/facts/GLW.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_glw_2014.py writes, and equal what its
source computes here. Asserted besides the older checks: the constant-currency lines of each reconciliation against the 10-Q's; which years meet the
one-off test (2017, a loss on the Tax Act's charges, and 2020, under half); the full-year sales guide's own "up 10%" against the recast base; that no
other release states a range of company sales. Only filings dated to 2021-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END), or run this one's source up to its last section.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src14 = open(os.path.join(HERE, "gen_glw_2014.py"), encoding="utf-8").read()
exec(compile(_src14[:_src14.rindex("# ── the sheet: the old one, with the new facts appended ──")], os.path.join(HERE, "gen_glw_2014.py"), "exec"))
CHECK.clear()                                    # the older checklists are the older generators' own
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "6576d2a67d21edf6577c20a20b78bd16c5ddd9b412887834710bf91a594ac18a"
K8 = ("eightk", "8-K__*")
CC = "sales growth without currency"
NEW = {
    "GL113": ("0000024741-18-000004", EX, f"Q4 and full-year 2017 {R8}", f"the Q4 2017 print, the 2017 figures and their special items; the sales guide for 2018; Q4 2017 {CC}"),
    "GL114": ("0000024741-18-000006", EX, "Form 8-K of January 30, 2018, recast core figures", "2017 core sales at 107 yen, the base of the sales guide for 2018"),
    "GL115": ("0000024741-18-000010", K10, "2017 Form 10-K", "the 2017 history vintage; the sales guide for 2018"),
    "GL116": ("0000024741-18-000014", EX, f"Q1 2018 {R8}", "the Q1 2018 print; the sales guide for 2018"),
    "GL117": ("0000024741-18-000018", TQ, f"Q1 2018 {RQ}", f"Q1 2018 {CC}; a further $2 billion of repurchases authorized"),
    "GL118": ("0000024741-18-000041", EX, f"Q2 2018 {R8}", "the Q2 2018 print; the raised sales guide for 2018"),
    "GL119": ("0000024741-18-000045", TQ, f"Q2 2018 {RQ}", f"Q2 2018 {CC}; the purchase of 3M's Communications Market Division"),
    "GL120": ("0000024741-18-000050", EX, f"Q3 2018 {R8}", "the Q3 2018 print"),
    "GL121": ("0000024741-18-000053", TQ, f"Q3 2018 {RQ}", f"Q3 2018 {CC}"),
    "GL122": ("0000024741-19-000010", EX, f"Q4 and full-year 2018 {R8}", f"the Q4 2018 print, the 2018 figures and their special items; Q4 2018 {CC}"),
    "GL123": ("0000024741-19-000016", K10, "2018 Form 10-K", "the 2018 history vintage"),
    "GL124": ("0000024741-19-000020", EX, f"Q1 2019 {R8}", "the Q1 2019 print"),
    "GL125": ("0000024741-19-000026", TQ, f"Q1 2019 {RQ}", f"Q1 2019 {CC}"),
    "GL126": ("0000024741-19-000048", EX, f"Q2 2019 {R8}", "the Q2 2019 print"),
    "GL127": ("0000024741-19-000052", TQ, f"Q2 2019 {RQ}", f"Q2 2019 {CC}; $5 billion of repurchases authorized"),
    "GL128": ("0000024741-19-000057", EX, f"Q3 2019 {R8}", "the Q3 2019 print"),
    "GL129": ("0000024741-19-000061", TQ, f"Q3 2019 {RQ}", f"Q3 2019 {CC}"),
    "GL130": ("0000024741-20-000009", EX, f"Q4 and full-year 2019 {R8}", f"the Q4 2019 print, the 2019 figures and their special items; Q4 2019 {CC}"),
    "GL131": ("0000024741-20-000014", K10, "2019 Form 10-K", "the 2019 history vintage"),
    "GL132": ("0000024741-20-000022", EX, f"Q1 2020 {R8}", "the Q1 2020 print; the full-year 2020 guidance withdrawn"),
    "GL133": ("0000024741-20-000029", TQ, f"Q1 2020 {RQ}", f"Q1 2020 {CC}"),
    "GL134": ("0001193125-20-146615", K8, "Form 8-K of May 20, 2020", "temporary pay cuts in the pandemic"),
    "GL135": ("0000024741-20-000050", EX, f"Q2 2020 {R8}", "the Q2 2020 print"),
    "GL136": ("0000024741-20-000055", TQ, f"Q2 2020 {RQ}", f"Q2 2020 {CC}"),
    "GL137": ("0000024741-20-000061", EX, f"Q3 2020 {R8}", "the Q3 2020 print"),
    "GL138": ("0000024741-20-000065", TQ, f"Q3 2020 {RQ}", f"Q3 2020 {CC}; control of Hemlock Semiconductor"),
    "GL139": ("0000024741-21-000007", EX, f"Q4 and full-year 2020 {R8}", f"the Q4 2020 print, the 2020 figures and their special items; the Q1 2021 sales guide; Q4 2020 {CC}"),
    "GL140": ("0001562762-21-000023", K10, "2020 Form 10-K", "the 2020 history vintage"),
    "GL141": ("0001193125-21-105621", K8, "Form 8-K of April 5, 2021", "the preferred shares converted and 35 million common shares repurchased from Samsung Display"),
    "GL142": ("0001437749-21-009849", EX, f"Q1 2021 {R8}", "the Q1 2021 print; the Q2 2021 sales guide"),
    "GL143": ("0001437749-21-010366", TQ, f"Q1 2021 {RQ}", f"Q1 2021 {CC}"),
    "GL144": ("0001437749-21-017620", EX, f"Q2 2021 {R8}", "the Q2 2021 print; the Q3 2021 sales guide"),
    "GL145": ("0001437749-21-017671", TQ, f"Q2 2021 {RQ}", f"Q2 2021 {CC}"),
    "GL146": ("0001437749-21-024260", EX, f"Q3 2021 {R8}", "the Q3 2021 print; the Q4 2021 sales guide"),
    "GL147": ("0001437749-21-024640", TQ, f"Q3 2021 {RQ}", f"Q3 2021 {CC}"),
}

# ── the 2008-2017 sheet: as gen_glw_2014.py writes it, and as its source computes it here ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in LISTS:
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2017 fact differs from gen_glw_2014.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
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

# ── the prints: labels that carry the sign of the quarter, and new titles ──
BS = r"CONSOLIDATED BALANCE SHEETS"
QL.update(oi=r"Operating (?:income \(loss\)|\(loss\) income|income)", eq=r"Equity in (?:\(losses\) earnings|earnings \(losses\)|earnings) of affiliated companies")
SHARES_ = r"Weighted-average common shares outstanding [-–] diluted"
# the new rule on pension cost (from Q1 2018) moves its non-service part out of operating income, in the year-ago columns too
PEN18 = {"cor", "gp", "sga", "rde", "oi"}
RECLASS.update({("GL116", "Q1 FY17"): PEN18, ("GL118", "Q2 FY17"): PEN18, ("GL120", "Q3 FY17"): PEN18, ("GL122", "Q4 FY17"): PEN18})


def inventory(s):
    return int(nums(s, r"Inventories(?:, net(?: of inventory reserves)?)?", 1, after=BS)[0])


CORE = "currency, the hedges of it, the Tax Cuts and Jobs Act, items of an acquisition and legal matters"
add_new("Q4 FY17", "GL113", "The company expects Corning’s volume to grow faster than the market as Corning supports the ramp-up of the world’s first Gen 10.5 fab.",
        volume=("Fourth-quarter core sales were $847 million, and core earnings were $221 million.", "In the fourth quarter, volume was up slightly sequentially, in line with the market."),
        notes=("Full-year and fourth-quarter 2017 core results have been adjusted to exclude $1.8 billion in non-cash items related to tax reform",))
CORE = "currency, the hedges of it, acquisition costs, restructuring and legal matters"
add_new("Q1 FY18", "GL116", "The company expects Corning’s volume to grow faster than the market as Corning ramps production in tandem with BOE’s Gen 10.5 demand in Hefei, China.",
        volume=("First-quarter Display Technologies net sales were $745 million and net income was $185 million.",
                "In the first quarter, LCD glass volume declined by a low-single digit percentage sequentially, in line with the market and normal seasonality."),
        notes=("GAAP loss per share of $0.72 reflected a non-cash, mark-to-market loss associated with the company’s currency-hedging contracts",))
add_new("Q2 FY18", "GL118", "The company expects Corning’s volume to grow faster than the market, driven by the Gen 10.5 ramp up in Hefei, China.",
        volume=("Second-quarter Display Technologies net sales were $780 million, up sequentially and year over year.", "The second-quarter pricing environment was the most favorable in more than a decade."))
add_new("Q3 FY18", "GL120", "Corning expects fourth-quarter display glass market volume to grow by a low-single-digit percentage sequentially",
        volume=("Third-quarter Display Technologies net sales were $852 million and net income was $218 million, both up sequentially and year over year.",
                "Corning reached the important milestone of annual display glass price declines improving to a mid-single digit percentage in the third quarter."),
        notes=("Company now expects sales to exceed $11.3 billion for the full year and 42% gross margin in the fourth quarter as strength continues in all businesses",))
add_new("Q4 FY18", "GL122", "Volume is expected to be down by a mid-single digit percentage sequentially, consistent with the market, which typically declines in the first quarter.",
        volume=("Fourth-quarter sales were $899 million, and net income was $240 million.", "In the fourth quarter, display glass market volume grew by a low-single-digit percentage sequentially and Corning’s volume grew more."))
add_new("Q1 FY19", "GL124", "The company expects its own display glass volume to grow faster than the market, driven by the ramp of its Gen 10.5 facility production.",
        volume=("Display glass market first-quarter volume grew by a mid-single digit percentage year over year and Corning’s volume grew faster, as expected.",
                "First-quarter Display Technologies sequential glass price declines were moderate and the most favorable first quarter in well over a decade."))
add_new("Q2 FY19", "GL126", "Third-quarter glass prices are expected to be consistent with the second quarter.",
        volume=("The display glass market second-quarter volume grew by a mid-single digit percentage year over year, and Corning’s glass volume grew significantly faster due to the ramp of Corning’s Gen 10.5 manufacturing capacity.",
                "Second-quarter Display Technologies sequential glass price declines were moderate and more favorable than expected."))
add_new("Q3 FY19", "GL128", "Corning continues to expect full-year Display glass volume to grow slightly, with fourth-quarter Display glass volume expected to decline by a mid-single digit percentage sequentially.",
        volume=("Display Technologies third-quarter sales were $793 million and net income was $185 million.", "Display glass volume declined by a high-single digit percentage sequentially, consistent with the Sept. 16 update."))
add_new("Q4 FY19", "GL130", "In the first quarter, Corning’s display glass volume is expected to be down low-single digits sequentially.",
        volume=("Fourth-quarter sales were $795 million, and net income was $180 million.", "In the fourth-quarter Corning’s display glass volume grew low-single digits sequentially."),
        notes=("Through 2023, Corning expects to deliver 6% to 8% compound annual sales growth and 12% to 15% compound annual earnings per share growth",))
add_new("Q1 FY20", "GL132", "Given the economic uncertainty and disruption created by COVID-19, the company is withdrawing its full-year 2020 guidance.",
        volume=("In Display Technologies, first-quarter sales were $751 million, and net income was $152 million.",
                "Display glass market first-quarter volume grew by a low-single digit percentage sequentially, and Corning’s volume was down by a low-single digit percentage, both as expected."),
        notes=("We plan to maintain our dividend and have paused share buybacks.",))
add_new("Q2 FY20", "GL135", "As a result, the company expects sequential sales and profit growth in the third quarter.",
        volume=("In Display Technologies, second-quarter sales were $753 million, and net income was $152 million, both consistent sequentially.", "Corning’s volume grew by a low-single digit percentage sequentially."),
        notes=("The difference between GAAP and core results stemmed primarily from non-cash restructuring charges, including the reassessment and reprioritization of R&D programs",))
add_new("Q3 FY20", "GL137", "Corning expects sequential growth for the fourth quarter.",
        volume=("In Display Technologies, third-quarter sales were $827 million, up 10% sequentially, and net income was $196 million, up 29% sequentially.", "Corning’s volume grew approximately 10% sequentially."),
        notes=("Corning recognized $31 million of third-quarter sales from the newly consolidated Hemlock.",))
add_new("Q4 FY20", "GL139", "We expect year-over-year growth to accelerate in the first quarter of 2021.",
        volume=("In Display Technologies, fourth-quarter sales were $841 million, up 2% sequentially and 6% year over year, and net income was $217 million, up 11% sequentially and 21% year over year.",
                "Corning’s volume grew by a low-single digit percentage sequentially."),
        notes=("Organic sales, which exclude $163 million in consolidated sales from Hemlock Semiconductor, grew 11% year over year",))
add_new("Q1 FY21", "GL142", "Corning anticipates strong demand and positive momentum across its businesses to continue throughout 2021.",
        volume=("In Display Technologies, first-quarter sales were $863 million, up 3% sequentially and 15% year over year.", "The company announced a moderate increase to its display glass substrate prices for the second quarter."),
        notes=("Profitability was impacted by approximately $50 million due to elevated freight and logistic costs and global supply chain disruptions",))
add_new("Q2 FY21", "GL144", "Corning increased glass substrate prices in the second quarter and implemented an additional moderate price increase for the third quarter.",
        volume=("In Display Technologies, second-quarter sales were $939 million, up 9% sequentially and 25% year over year.", "5G, fiber-to-the-home, and cloud computing continue to drive strong growth across this segment."),
        notes=("The difference between GAAP and core EPS was primarily due to a one-time accounting treatment resulting from the Samsung Display Co., Ltd. preferred share transaction, which reduced fully diluted share count by 35 million.",))
add_new("Q3 FY21", "GL146", "Profitability is expected to decline slightly on a sequential basis due to further reductions in automotive industry-related sales",
        volume=("In Display Technologies, third-quarter sales were $956 million, up 2% sequentially and 16% year over year.", "Sequentially, volume was up slightly and glass prices increased moderately, as expected."),
        notes=("Lower production levels in the automotive industry due to the semiconductor chip shortage reduced sales by approximately $40 million and EPS by $0.02.",))
assert [p["quarter"] for p in PR[-16:]] == [f"Q{(i + 3) % 4 + 1} FY{17 + (i + 3) // 4:02d}" for i in range(16)]

# ── the special items: both one-off tests, every listed item counted, on each year's own Q4 release ──
QREL = {2017: "GL113", 2018: "GL122", 2019: "GL130", 2020: "GL139"}
YTAB = {}
for y, gaap, core in ((2017, -0.66, 1.72), (2018, 1.13, 1.78), (2019, 1.07, 1.76), (2020, 0.54, 1.39)):
    s = QREL[y]
    YTAB[y] = rf"Year [Ee]nded December 31, {y} [^|]*\|? ?(?:[A-Za-z]|\|).{{0,400}}?(?=As reported \|)"
    m = re.search(YTAB[y] + r"(As reported \| [^A-Za-z]+)", load(s))
    assert m, (y, "no reconciliation of the year")
    c = re.search(r"Core performance measures \| [^A-Za-z]+", load(s)[m.end():])[0]
    tail = lambda z: [num(q) for q in re.findall(r"\(?\d[\d,]*\.?\d*\)?(?=%? ?(?:\||$))", z.strip())]
    a, b = tail(check(s, m[1].strip()))[:6], tail(check(s, re.sub(r" \(1\) \|.*", "", c.strip(" (\ufeff"))))[:6]
    assert len(a) == len(b) == 6 and a[5] == gaap and b[5] == core, (y, a, b, m[1], c)
    TESTS[y] = {"without": core, "reported": gaap, "ratio": round(gaap / core, 3), "ni_without": b[3], "ni": a[3]}
    if not 0.5 < gaap / core < 2:
        OUT_YEARS.append(y)
print("one-off tests:", {y: v for y, v in TESTS.items() if y >= 2017})
assert OUT_YEARS == [2016, 2017, 2020]
# 2017: the Tax Act alone makes the loss; without it the year is a profit, so it is out as distorted, not as a loss on the company's own figure
TAXACT, TAXEPS = 1755, 1.96
need("GL113", "and Job Act (13) | 1,755 | 1.96")
assert TESTS[2017]["ni"] + TAXACT == 1258 and TESTS[2017]["ni"] < 0
# 2020: the lines that are one-offs in the plain sense alone (no currency, hedges, pension mark, tax or acquisition lines), a share
ONE20 = {lab: nums("GL139", lab, n, after=YTAB[2020])[-1] for lab, n in ((r"Litigation, regulatory and other legal matters \(6\)", 3), (r"Restructuring, impairment and other charges and credits \(7\)", 3),
         (r"Cumulative adjustment related to customer contract \(8\)", 4), (r"Equity in losses of affiliated company \(9\)", 4), (r"Transaction-related gain, net \(11\)", 3), (r"Bond redemption loss \(12\)", 3), (r"Gain on investment \(13\)", 3))}
PLAIN20 = round(0.54 + sum(ONE20.values()), 2)
print("2020 without the plain one-offs alone:", PLAIN20, ONE20)
assert 0.54 < PLAIN20 / 2
CUR = "The core figure also leaves out currency and the hedges of it, which recur, so it does not take the year's place"
SP17 = (f"listed one-off charges exceed the year's income: a loss of $(0.66) as reported, on {mil(TAXACT)} of charges for the Tax Cuts and Jobs Act, against $1.72 on the company's core figure (Q4 FY17 release). "
        f"The year is distorted (the AAPL FY2002 test). {CUR}")
SP20 = (f"listed one-off items take more than half of the year's income: $0.54 as reported, on $0.80 a share of restructuring and impairment charges, against $1.39 on the company's core figure (Q4 FY20 release). "
        f"Reported EPS is under half, so the year is distorted (the AAPL FY2002 test). {CUR}")
SPX = {2016: SP16, 2017: SP17, 2020: SP20}

# ── full years ──
YSRC3 = {2017: "GL115", 2018: "GL123", 2019: "GL131", 2020: "GL140"}
Z_ = r"[\s\ufeff\u200e]*"       # invisible characters the later filings hold between words
SEL_ = rf"Selected Financial Data \(Unaudited\){Z_}\(In millions, except per share amounts and number"
IS18 = r"Consolidated Statements of (?:\(Loss\) Income|Income \(Loss\)|Income)[\s|\ufeff]*Corning Incorporated and Subsidiary Companies"
RESTR = {2017: ("Restructuring, impairment and other charges (Note 2) | 77", (0, 77, 0)), 2018: ("Restructuring, impairment and other charges | 77", (0, 0, 77))}
EPSY = {2017: -0.66, 2018: 1.13, 2019: 1.07, 2020: 0.54}
for y, s in YSRC3.items():
    VSRC[y] = s
    g = lambda lab, n=3: k(s, lab, n, after=IS18)
    if y < 2020:
        rv = k(s, "Net sales", 5, after=SEL_)
        ep = nums(s, r"Diluted(?: earnings \(loss\) per common share)?", 5, after=SEL_)
        sh = nums(s, r"Diluted earnings per common share" if y < 2019 else r"(?<=1,219 )Diluted", 5, after=SEL_)
    else:           # the FY2020 10-K prints no five-year table: the three years of its statement, the earlier ones stay as last reported
        assert "Selected Financial Data" not in load(s)
        rv, ep, sh = g("Net sales"), nums(s, r"Diluted \(Note \d+\)", 3, after=IS18), nums(s, SHARES_, 3)
    SEL5[s] = {y - i: (ep[i], rv[i], sh[i]) for i in range(len(rv))}
    for yy, v in SEL5[s].items():
        if yy < y:
            o = next(x for x in [VSRC[z] for z in sorted(VSRC, reverse=True) if z < y] if yy in SEL5[x])
            assert v == SEL5[o][yy], (s, yy, v, SEL5[o][yy])
    c = {x: g(COST[x]) for x in ("sga", "rde", "amort")}
    if y in RESTR:
        need(s, RESTR[y][0])
        c["restr"] = RESTR[y][1]
    rev, cor, oi = g("Net sales"), g("Cost of sales"), g("Operating income")
    assert all(rev[i] - cor[i] - sum(v[i] for v in c.values()) == oi[i] for i in range(3)), (s, rev, cor, c, oi)
    pt, tx = g("Income before income taxes")[0], -g(r"(?:Provision|\(Provision\) benefit) for income taxes(?: \(Note \d+\))?")[0]
    eq, ni = g(r"Equity in (?:\(losses\) )?earnings of affiliated companies(?: \(Note \d+\))?")[0], g(r"Net (?:income|\(loss\) income|income \(loss\)) attributable to Corning Incorporated")[0]
    ocf, cx = k(s, "Net cash provided by operating activities", 3)[0], -k(s, "Capital expenditures", 3, after=r"Cash Flows from Investing Activities")[0]
    IS[y] = dict(rev=rev[0], revp=rev[1], gp=rev[0] - cor[0], oi=oi[0], pt=pt - eq, tax=tx, eq=eq, ni=ni, ocf=ocf, capex=cx)
    assert rev[0] == rv[0] and pt - tx == ni and cx > 0 and ep[0] == EPSY[y], (y, IS[y], ep)
for y, s in QREL.items():
    x = lines(s, 2, 4)
    pt = k(s, r"Income before income taxes", 4, after=IS_)[2]
    tx = -k(s, r"(?:Provision|\(Provision\) benefit|Benefit \(provision\)) for income taxes", 4, after=IS_)[2]
    x.update(revp=lines(s, 3, 4)["sales"], pt=pt - x["eq"], tax=tx, shares=nums(s, SHARES_, 3)[2])
    assert all(x[a] == IS[y][b] for a, b in (("sales", "rev"), ("revp", "revp"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tax", "tax"), ("eq", "eq"))), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (SEL5[YSRC3[y]][y][0], SEL5[YSRC3[y]][y][2]), (y, x)
    for z in ("sales", "oi", "gp", "rde", "sga", "eq"):
        d = sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z]
        if d:
            print("quarters less year:", y, z, d)
        assert abs(d) <= (5 if z == "sga" else 3), (y, z, d)
    FYA[y] = x
    p = next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")
    p["fy_actual"] = fya(y, s)

for y, s in YSRC3.items():
    assert not re.search(r"\bcyclical|e-commerce|\bonline\b|streaming|electric vehicle|\bbatter(?:y|ies)\b|electrif|crypto|bitcoin|blockchain", load(s), re.I), (s, "a word the kind or a theme's reading turns on: read it again")
    assert len(re.findall(r"\bcloud", load(s), re.I)) == (0 if y == 2017 else 2) == len(re.findall(r"cloud-based services", load(s)))
for y, n_, c_ in ((2017, 105, "LCD displays"), (2018, 108, "high performance display glass"), (2019, 116, "high-performance display glass"), (2020, 122, "flat panel display glass")):
    HEAD[y] = f"Corning operates in five reportable segments: {SEGN}, and manufactures products at {n_} plants in 15 countries."
    BIG[y] = f"Corning is the largest worldwide producer of glass substrates for {c_}."
    FIBS[y] = "Corning believes it maintains a leadership position in the segment’s principal product groups, which include carrier and enterprise networks."
    CUST[y] = f"A relatively small number of {'customers' if y == 2017 else 'end-customers' if y == 2018 else 'end customers'} accounted for a high percentage of net sales in {'our' if y == 2017 else 'each of our'} reportable segments."
EQS.update({2017: "Prior to realignment, HSG, a consolidated subsidiary of Dow Corning, was an indirect equity investment of Corning.", 2018: "Prior to realignment, HSG, a consolidated subsidiary of Dow Corning, was an indirect equity investment of Corning.",
            2019: "Corporate Investments Hemlock Semiconductor Group (“HSG”) In 2016, Corning realigned its ownership interest in Dow Corning",
            2020: "The Company obtained a controlling interest in Hemlock Semiconductor Group (“HSG”) during the third quarter of 2020 and has consolidated results in “All Other” as of September 9, 2020."})
_d = "which increased the quarterly dividend from {} to {} per share of common stock, beginning with the dividend paid in the first quarter of {}."
DIVQ.update({2017: (_d.format("$0.155", "$0.18", 2018), 0.18), 2018: (_d.format("$0.18", "$0.20", 2019), 0.20), 2019: (_d.format("$0.20", "$0.22", 2020), 0.22), 2020: (_d.format("$0.22", "$0.24", 2021), 0.24)})
AUTH.update({2017: ("On December 7, 2016, Corning’s Board of Directors authorized a share repurchase program with no expiration for the repurchase of up to $4 billion of common stock", None),
             2018: ("On April 26, 2018, Corning’s Board of Directors approved a $2 billion share repurchase program with no expiration", None),
             2019: ("On July 17, 2019, Corning’s Board of Directors authorized $5 billion in share repurchases with no expiration date", None), 2020: ("On July 17, 2019, Corning’s Board of Directors authorized $5 billion in share repurchases with no expiration date", None)})
LEFT.update({2017: ("Total at December 31, 2017 | 12,619,654 | 31.42 | 12,541,177 | 1,578,548,148", "$1,579 million"), 2018: ("Total | 11,458,186 | 31.49 | 11,375,357 | 1,348,213,211", "$1,348 million"),
             2019: ("Total | 7,697,560 | 29.04 | 7,640,100 | 5,423,181,765", "$5,423 million"), 2020: ("Total | 45,141 | 35.10 | — | 5,318,357,636", "$5,318 million")})
# from 2018 the segments are measured at constant currency (and, in 2020, without a contract adjustment): their total is the company's core sales, tied to net sales by the 10-K's own reconciliation
R5 = ("Display Technologies", "Optical Communications", "Specialty Materials", "Environmental Technologies", "Life Sciences", "All other")
ROW.update({2017: "Net sales | 2,997 | 3,545 | 1,106 | 1,403 | 879 | 186 | 10,116", "2017c": "Segment net sales | 3,137 | 3,545 | 1,403 | 1,106 | 879 | 188 | 10,258", 2018: "Segment net sales | 3,276 | 4,192 | 1,479 | 1,289 | 946 | 216 | 11,398",
            2019: "Segment net sales | 3,254 | 4,064 | 1,594 | 1,499 | 1,015 | 230 | 11,656", 2020: "Segment net sales | 3,172 | 3,563 | 1,884 | 1,370 | 998 | 465 | 11,452"})
RECON = {2018: "Net sales of reportable segments and All Other | 11,398 | 10,258 | 9,440 Impact of foreign currency movements (1) | (108) | (142) | (50) Net sales | 11,290 | 10,116 | 9,390",
         2019: "Net sales of reportable segments and All Other | 11,656 | 11,398 | 10,258", 2020: "Net sales of reportable segments and All Other | 11,452 | 11,656 | 11,398"}


def groups18(y):
    if y == 2017:
        SEGS[y] = (YSRC3[y], OPT, ROW[y], "Net sales | 3,238 | 3,005 | 1,032 | 1,124 | 839 | 152 | 9,390")
        return groups(y)
    s = YSRC3[y]
    a, b = ([int(z.replace(",", "")) for z in need(s, r_).split(" | ")[1:]] for r_ in (ROW[y], ROW["2017c" if y == 2018 else y - 1]))
    t_ = [int(z.replace(",", "")) for z in re.findall(r"[\d,]+", need(s, RECON[y]))[:2]]
    assert sum(a[:-1]) == a[-1] == t_[0] and sum(b[:-1]) == b[-1] == t_[1] and a[-1] == round(nums(QREL[y], "Core performance measures", 1, after=YTAB[y])[0]), (y, a, b, t_)
    return [[n, round(v / 1e3, 6), r1(pct(w, v))] for n, v, w in sorted(zip(R5, a, b), key=lambda t: -t[1])]


# ── the themes, read on the 10-K then current ──
OWNIT = "including cloud-based services"
HYPER = "including hyperscale data centers"
WASTE = "Some of our manufacturing processes generate chemical waste, waste water, other industrial waste or greenhouse gases"
EMIS = "manufactures ceramic substrates and filter products for emissions control in mobile applications around the world"
SHARE_ET = {2018: (1289, 11398), 2019: (1499, 11656), 2020: (1370, 11452)}
VID.update({y: "As global bandwidth demand driven by video usage grows exponentially, telecommunications networks continue to migrate from copper to optical-based systems" for y in YSRC3})


def reads18(y):
    s, d = YSRC3[y], f"the FY{y} 10-K"
    dcq = need(s, "which provides high-density pre-connectorized solutions for data center applications" if y < 2019 else HYPER)
    o = {"CLOUD": f"has no footing in {d}, which " + ("never uses the word" if y == 2017 else f"uses the word only for the company's own information systems ('{need(s, OWNIT)}')") + f": it names data centers as a use of the company's products ('{dcq}')",
         "ECOMMERCE": f"has no footing in {d}, which never uses the words 'e-commerce' or 'online': the company sells to panel makers, carriers, vehicle makers and laboratories and runs no stores",
         "STREAMING": f"has no footing in {d}, which never uses the word: the company runs no network or channel, and calls video a source of demand for fiber ('{need(s, VID[y])}')",
         "ENERGY_TRANSITION": f"has no footing in {d}: the company owns no oil, gas or coal reserves and no refinery, and says of its own plants: '{need(s, WASTE)}'"}
    if y >= 2018:
        a, b = SHARE_ET[y]
        assert f"{a:,}" in ROW[y] and f"{b:,}" in ROW[y]
        o["EV"] = (f"has no footing in {d}, which names no electric or battery vehicle: the Environmental Technologies segment, {a / b * 100:.0f}% of segment sales, '{need(s, EMIS)}', a product of engines that burn fuel, "
                   "and the 10-K states no risk from their displacement")
    if y >= 2019:
        o["CRYPTO"] = f"has no footing in {d}, which never uses the words 'crypto', 'bitcoin' or 'blockchain': the company runs no payments, bank or exchange"
    return o


def vintage18(y):
    s, doc, f = YSRC3[y], f"FY{y} 10-K", f"FY{y % 100:02d}"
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
    p_, tax, tn = x["pt"] + x["eq"], x["tax"], ""
    if y == 2017:
        tax -= TAXACT
        tn = f", {mil(tax)} without the {mil(TAXACT)} of the Tax Cuts and Jobs Act"
    mn = f"{f} income before income taxes {mil(p_)}, equity earnings of {mil(x['eq'])} included, over net sales {mil(x['rev'])}"
    tn = f"{f} provision for income taxes {mil(x['tax'])}{tn} / income before income taxes {mil(p_)}"
    ex = ", ".join(f"FY{z % 100:02d}" for z in gone)
    used = list(dict.fromkeys([s] + [es[z] for z in es] + (["GL25"] if 2008 in gone else []) + ["GL105", "GL113"] + (["GL139"] if y == 2020 else [])))
    gb = f"{f} net sales by segment ({doc})" if y == 2017 else f"{f} segment net sales at the company's constant exchange rates{' and before a customer contract adjustment' if y == 2020 else ''} ({doc})"
    return {"published": PUB[s], "sources": used, "fy_label": f, "kind": "DURABLE",
            "why": f"'{HEAD[y]}' '{BIG[y]}' '{FIBS[y]}' '{CUST[y]}' '{EQS[y]}' ({doc}). The 10-K does not call its business cyclical, so the kind is the default (the MU, CAT and PPG rule)",
            "eps_normalized": eps, "eps_sources": {z: es[z] for z in eps}, "eps_excluded": {str(z): n for z, n in gone.items()}, "eps_first_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31", "2005": "2005-12-31"},
            "normalization": "diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items()) + f", {ex} left out as distorted",
            "margin_signal_name": "Operating margin change", "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating income {mil(x['oi'])} / net sales {mil(x['rev'])} ({doc})",
            "prev_fy_pretax_margin": margin(p_, x["rev"]), "prev_fy_pretax_margin_note": f"{mn} ({doc})", "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
            "tax_rate": round(tax / p_, 4), "tax_note": f"{tn} ({doc})",
            "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
            "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rs} a quarter ({doc})", "cash_return_text": f"dividend of ${rs} a quarter: '{DIVQ[y][0]}' ({doc}); on share repurchases: '{AUTH[y][0]}', {LEFT[y][1]} left at the end of {y} ({doc})",
            "business_line": "specialty glass and ceramics: display glass, optical fiber and ceramic substrates", "groups": groups18(y), "groups_basis": gb,
            "company": "Corning Incorporated", "exchange": "NYSE", "symbol": "GLW", "pe_window_start": "2006-01-01", "theme_reads": reads18(y)}


VINT += [vintage18(y) for y in YSRC3]
for y in YSRC3:
    p = next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")
    v, a = next(v for v in VINT if v["published"] == PUB[YSRC3[y]]), p["fy_actual"]
    if y in SPX:
        a.update(eps_normalized=None, excluded_note=SPX[y], normalization_note=a["normalization_note"] + ", left out as distorted")
    if y == 2017:
        a.update(tax_rate=v["tax_rate"])
    assert (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["gross_margin"], a["sales_growth"], a["eps_normalized"]) == (v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_gross_margin"], v["prev_fy_sales_growth"], v["eps_normalized"].get(str(y))), (y, a, v)
    a.update(pretax_margin_note=v["prev_fy_pretax_margin_note"].replace(f"(FY{y} 10-K)", f"(Q4 FY{y % 100:02d} release)"), tax_note=v["tax_note"].replace(f" (FY{y} 10-K)", ""))

# ── guides: 2018 gives the year's sales, 2021 the next quarter's, both on the core basis (constant exchange rates), so each is read against core sales of the year before ──
B17 = k("GL114", r"Core net sales @ ¥107 and ₩1,175", 1, after=r"Year ended December 31, 2017")[0]
assert B17 == 10258 and need("GL122", "11,398 | 10,258 | 11%")
OPT10 = "2018 full-year Optical Communications sales are expected to increase by about 10%, excluding any contribution from the pending acquisition of 3M’s Communications Markets Division."


def guide(s, q, lv, prior, ps, label, quote, display):
    y = 2000 + int(q[-2:])
    GUIDES.append({"fy": y, "published": PUB[s], "source": s, "doc": f"{next((p['quarter'] for p in PR if p['source'] == s), None)} release" if s != "GL115" else "FY2017 10-K", "quarter": q, "level_stated": True, "level_m": lv,
                   "prior_label": label, "prior_sales_m": prior, "prior_source": ps, "yoy_pct": [r1(pct(prior, x)) for x in lv], "quote": need(s, quote), "display": display, "basis": "core sales"})
    print("guide", GUIDES[-1]["doc"], q, lv, "against", prior, GUIDES[-1]["yoy_pct"])


L17 = "FY17"
guide("GL113", "FY18", [11000, 11000], B17, "GL114", L17, "2018 highlights expected to include sales of approximately $11 billion", f"'{need('GL113', OPT10)}'")
guide("GL115", "FY18", [11000, 11000], B17, "GL114", L17, "anticipate that core sales will grow to approximately $11 billion", f"'{need('GL115', 'we expect pricing to continue to improve, with year-over-year declines reaching mid-single digits')}'")
guide("GL116", "FY18", [11000, 11000], B17, "GL114", L17, "on track to reach approximately $11 billion in full-year sales as investments pay off with second-half capacity and margin expansion", f"'{need('GL116', 'as annual price declines improve to a mid-single-digit percentage in 2018')}'")
guide("GL118", "FY18", [11300, 11300], B17, "GL114", L17, "reach approximately $11.3 billion in full-year 2018 sales, up from prior guidance of approximately $11 billion, and up 10% year over year", f"'{need('GL118', 'Optical Communications is now expected to grow by a high-teens percentage')}'")
assert round(pct(B17, 11300)) == 10                                  # the company's own "up 10%": the recast core base, not net sales of $10,116M
need("GL117", "anticipate that segment net sales will grow to approximately $11 billion")
need("GL121", "anticipate that segment net sales will exceed $11.3 billion")      # words: the last numeric guide stands
CORE20 = {q: k(s, "Core performance measures", 1, after=r"As reported")[0] for q, s in (("Q1 FY20", "GL132"), ("Q2 FY20", "GL135"), ("Q3 FY20", "GL137"), ("Q4 FY20", "GL139"))}
print("core sales of 2020:", CORE20)
assert sum(CORE20.values()) == 11452
guide("GL139", "Q1 FY21", [3000, 3200], CORE20["Q1 FY20"], "GL132", "Q1 FY20", "We expect core sales of $3.0 billion to $3.2 billion – compared with $2.5 billion in the first quarter last year", f"'{need('GL139', 'EPS of $0.40 to $0.44, which is double last year’s first-quarter EPS at the low end of the range')}' (core)")
guide("GL142", "Q2 FY21", [3300, 3500], CORE20["Q2 FY20"], "GL135", "Q2 FY20", "For the second quarter, the company expects core sales to be in the range of $3.3 billion to $3.5 billion", f"'{need('GL142', 'core EPS in the range of $0.49 to $0.53')}'")
guide("GL144", "Q3 FY21", [3500, 3700], CORE20["Q3 FY20"], "GL137", "Q3 FY20", "Looking ahead to the third quarter, the company expects core sales to be in the range of $3.5 billion to $3.7 billion", f"'{need('GL144', 'core EPS in the range of $0.54 to $0.59')}'")
guide("GL146", "Q4 FY21", [3500, 3700], CORE20["Q4 FY20"], "GL139", "Q4 FY20", "For the fourth quarter, Corning expects core sales to be in the range of $3.5 billion to $3.7 billion", f"'{need('GL146', 'core EPS in the range of $0.50 to $0.55')}'")
SEGM = {"GL128": ["expect full-year sales to decline", "expects full-year sales to be"], "GL130": ["expects first quarter sales to be"], "GL120": ["expects sales to exceed"]}      # a segment's, or the words of October 2018
for p in PR[-16:]:          # no other release gives the company's sales as a figure
    if p["source"] not in {g_["source"] for g_ in GUIDES}:
        h_ = [m[0] for m in re.finditer(r"(?i)\b(?:expects?|anticipates?|outlook)\b[^.|]{0,60}?\bsales (?:of (?:about |approximately )?\$|between|in the range|to (?:be|reach|grow|decline|increase|exceed))", load(p["source"]))]
        assert all(any(x_ in z for x_ in SEGM.get(p["source"], [])) or re.search(r"Technologies|Communications|Materials|Life Sciences|GPF", z) for z in h_), (p["source"], "a company sales guide?", h_)

# ── currency: the reconciliation's constant-currency lines, as the 10-Q (or a fourth quarter's release) states them ──
TQ18 = {"Q1 FY18": "GL117", "Q2 FY18": "GL119", "Q3 FY18": "GL121", "Q1 FY19": "GL125", "Q2 FY19": "GL127", "Q3 FY19": "GL129", "Q1 FY20": "GL133", "Q2 FY20": "GL136", "Q3 FY20": "GL138", "Q1 FY21": "GL143", "Q2 FY21": "GL145", "Q3 FY21": "GL147"}
CLINE = r"Constant-currency adjustment \(1\) \| (\(?[\d,]+\)?)"
for p in PR[-16:]:
    q, rel, r = p["quarter"], p["source"], p["raw"]
    s = TQ18.get(q, rel)
    if q == "Q4 FY17":
        now, was = 2739, 2551
        quote = need(s, "Fourth-quarter core sales of $2.7 billion, up 7% year over year")
        need(s, "Core Sales* | 2,739 | 2,700 | 1% | 2,551 | 7%")
        d0, d1 = 102, 74 + 1
        need(s, "Constant-yen (1) | 102 |"), need(s, "Constant-yen (1) | 74 |"), need(s, "Constant-won (1) | 1 |")
    else:
        cy = [num(z) for z in re.findall(CLINE, load(rel))]
        if q in ("Q4 FY18", "Q4 FY19", "Q4 FY20"):
            m = re.search(r"Core Sales\*? \| ([\d,]+) \| [\d,]+ \| \(?\d+%\)? \| ([\d,]+)(?: \| \(?\d+%\)?)?", load(s))
            now, was = int(m[1].replace(",", "")), int(m[2].replace(",", ""))
            quote = check(s, m[0])
        elif p["fy"] < 2020:
            now, was = k(s, "Core net sales", 2)
            quote = check(s, re.search(rf"Core net sales \| {now:,} \| {was:,} \| \(?\d+%?\)?%?", load(s))[0])
        else:
            m = next(m for m in re.finditer(r"Impact of foreign currency movements \(\d\) \| (\(?[\d,]+\)?) \| (\(?[\d,]+\)?)", load(s)) if num(m[1]) in (cy[0], -cy[0]))
            sg = 1 if num(m[1]) == cy[0] else -1
            now, was = int(r["sales_m"] + sg * num(m[1])), int(r["sales_prior_m"] + sg * num(m[2]))
            quote = check(s, m[0])
        d0, d1 = now - r["sales_m"], was - r["sales_prior_m"]
        assert d0 == cy[0] and d1 in cy[1:], (q, now, was, d0, d1, cy)
    assert now - r["sales_m"] == d0 and was - r["sales_prior_m"] == d1, (q, now, was)
    FX.append({"published": PUB[s], "source": s, "doc": f"{q} {'10-Q' if s != rel else 'release'}: core net sales of {mil(now)} against {mil(was)}, both without currency's change" if p["fy"] < 2020 or s == rel else
               f"{q} 10-Q: net sales at constant exchange rates of {mil(now)} against {mil(was)}", "quarter": q, "fx_m": (r["sales_m"] - r["sales_prior_m"]) - (now - was), "sales_pct_ex_fx": r1(pct(was, now)), "quote": quote,
               **({"stated_in": "release"} if s == rel else {})})
    print(q, "sales", p["sales_pct"], "without currency", FX[-1]["sales_pct_ex_fx"])
# what bought and newly consolidated companies added (for the README and sens_glw_2018.py)
need("GL120", "approximately $200 million in sales from the acquisition of 3M’s Communication Markets Division")
need("GL123", "The acquisition of CMD driving $200 million of the increase in sales")
need("GL138", "primarily driven by the consolidation of HSG sales of $31 million as of September 9, 2020")
need("GL140", "primarily driven by the consolidation of HSG on September 9, 2020, which added sales of $194 million")

# ── notes ──
_s = lambda s, x: need(s, x)
NOTES += [
    _n("GL117", "buyback", f"'{_s('GL117', 'On April 26, 2018, Corning’s Board of Directors approved a $2 billion share repurchase program with no expiration')}'"),
    _n("GL119", "action", f"'{_s('GL119', 'On June 1, 2018, Corning acquired substantially all of 3M’s Communications Market Division including a manufacturing facility and certain other assets')}', for approximately $794 million; its sales are in growth from that day"),
    _n("GL127", "buyback", f"'{_s('GL127', 'On July 17, 2019, Corning’s Board of Directors authorized $5 billion in share repurchases with no expiration date')}'"),
    _n("GL134", "action", f"on May 20, 2020 the company '{_s('GL134', 'announced temporary compensation actions in response to the impact of the global COVID-19 pandemic on the Company.')}'"),
    _n("GL138", "action", f"'{_s('GL138', 'On September 9, 2020, Corning obtained a 100% controlling interest in Hemlock Semiconductor LLC')}'; the group's sales are in growth from that day"),
    _n("GL141", "buyback", f"on April 5, 2021 Samsung Display agreed '{_s('GL141', 'to convert its 2,300 shares of Fixed Rate Cumulative Convertible Preferred Stock, Series A of the Company, par value $100.00 per share (the “Preferred Shares”) into 115,000,000 shares of common stock')}' and "
                           f"'{_s('GL141', 'the Company agreed to repurchase 35,000,000 of such Common Shares for an aggregate purchase price of $1,522,150,000')}'"),
]
need("GL119", "for approximately $794 million")

# ── prices: the FY2017 10-K's quarterly range against Yahoo's (the later 10-Ks print none) ──
m = re.search(r"2017 Price range High((?:[\s|$]*\d+\.\d+){4})[\s|$-]*Low((?:[\s|$]*\d+\.\d+){4})", load("GL115"))
check("GL115", m[0])
hi, lo = ([float(z) for z in re.findall(r"\d+\.\d+", g_)] for g_ in m.groups())
for i in range(4):
    ds = [z for z in DAYS if z[:4] == "2017" and (int(z[5:7]) - 1) // 3 == i]
    dd = hi[i] / max(PX[z][0] for z in ds) - 1, lo[i] / min(PX[z][1] for z in ds) - 1
    print("   2017 Q", i + 1, [f"{x_ * 100:+.2f}%" for x_ in dd])
    assert max(abs(x_) for x_ in dd) < 0.002
assert not any(re.search(r"Price range High", load(s)) for s in ("GL123", "GL131", "GL140"))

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
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(FX)} currency effects, {sum(map(len, CHECK.values()))} strings on the checklist")
