#!/usr/bin/env python3
"""
Extend retro/facts/GLW.json (Corning Incorporated, NYSE: GLW, CIK 24741) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "GLW 2010-2013"). The constants, readers, tables and helpers are gen_glw.py's own: its source is run up to the point where it
writes the sheet, so it needs the same DIR with gen_glw.py's downloads and

    python3 retro/tools/edgar.py fetch 24741 DIR --from 2009-12-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 -I retro/generators/glw/gen_glw_2010.py DIR        # -> retro/facts/GLW.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_glw.py writes, and equal what gen_glw.py
computes here. Asserted besides gen_glw.py's own checks: sales less every operating cost line equals operating income in each 10-K statement and in the
recast ones; each year-ago column against that quarter's own release (RECLASS2 lists the lines that move); each special-items table's total against
reported EPS; the quarters add to the year; each Q4 release against the 10-K after it; segments add to net sales; no year's listed one-off items meet
either one-off test; the 10-Ks' quarterly price ranges against Yahoo's. Only filings dated to 2013-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END), or run this one's source up to its last section.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_glw.py"), encoding="utf-8").read()
_argv, sys.argv = sys.argv, [a for a in sys.argv if a != "--check"]
exec(compile(_src[:_src.index("facts = {\n")], os.path.join(HERE, "gen_glw.py"), "exec"))
sys.argv = _argv
CHECK.clear()                                    # gen_glw.py's checklist is its own
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "24c628c03b46de9067c1e8094b127fcda1a1075735a525c32e71bb06f18ee2fe"
R8, RQ = "results (8-K)", "Form 10-Q"
NEW = {
    "GL33": ("0000024741-10-000002", REL, f"Q4 and full-year 2009 {R8}", "the Q4 2009 print, the 2009 figures and their special items"),
    "GL34": ("0001193125-10-027165", K10, "2009 Form 10-K", "the 2009 history vintage"),
    "GL35": ("0000024741-10-000007", REL, f"Q1 2010 {R8}", "the Q1 2010 print"),
    "GL36": ("0000024741-10-000018", TQ, f"Q1 2010 {RQ}", "the currency effect in Q1 2010 sales"),
    "GL37": ("0000024741-10-000038", EX, f"Q2 2010 {R8}", "the Q2 2010 print"),
    "GL38": ("0000024741-10-000047", TQ, f"Q2 2010 {RQ}", "the currency effect in Q2 2010 sales"),
    "GL39": ("0000024741-10-000057", EX, f"Q3 2010 {R8}", "the Q3 2010 print"),
    "GL40": ("0000024741-10-000061", TQ, f"Q3 2010 {RQ}", "the currency effect in Q3 2010 sales"),
    "GL41": ("0000024741-11-000005", EX, f"Q4 and full-year 2010 {R8}", "the Q4 2010 print, the 2010 figures and their special items"),
    "GL42": ("0001193125-11-030621", K10, "2010 Form 10-K", "the 2010 history vintage"),
    "GL43": ("0000024741-11-000012", EX, f"Q1 2011 {R8}", "the Q1 2011 print"),
    "GL44": ("0000024741-11-000020", TQ, f"Q1 2011 {RQ}", "the currency effect in Q1 2011 sales"),
    "GL45": ("0000024741-11-000040", EX, f"Q2 2011 {R8}", "the Q2 2011 print"),
    "GL46": ("0000024741-11-000044", TQ, f"Q2 2011 {RQ}", "the currency effect in Q2 2011 sales"),
    "GL47": ("0001299933-11-002952", EX, "Form 8-K of October 5, 2011, press release", "the quarterly dividend of $0.075 declared and $1.5 billion of repurchases authorized"),
    "GL48": ("0000024741-11-000049", EX, f"Q3 2011 {R8}", "the Q3 2011 print"),
    "GL49": ("0000024741-11-000055", TQ, f"Q3 2011 {RQ}", "the currency effect in Q3 2011 sales"),
    "GL50": ("0001299933-11-003449", EX, "Form 8-K of November 29, 2011, press release", "the lowered Q4 2011 outlook for glass volume and equity earnings"),
    "GL51": ("0000024741-12-000004", EX, f"Q4 and full-year 2011 {R8}", "the Q4 2011 print, the 2011 figures and their special items"),
    "GL52": ("0001193125-12-056163", K10, "2011 Form 10-K", "the 2011 history vintage"),
    "GL53": ("0000024741-12-000019", EX, f"Q1 2012 {R8}", "the Q1 2012 print"),
    "GL54": ("0000024741-12-000024", TQ, f"Q1 2012 {RQ}", "the currency effect in Q1 2012 sales"),
    "GL55": ("0000024741-12-000040", EX, f"Q2 2012 {R8}", "the Q2 2012 print"),
    "GL56": ("0000024741-12-000054", EX, f"Q3 2012 {R8}", "the Q3 2012 print"),
    "GL57": ("0000024741-12-000059", TQ, f"Q3 2012 {RQ}", "the quarterly dividend of $0.09 declared"),
    "GL58": ("0000024741-13-000003", EX, f"Q4 and full-year 2012 {R8}", "the Q4 2012 print, the 2012 figures and their special items"),
    "GL59": ("0001308179-13-000024", K10, "2012 Form 10-K", "the 2012 history vintage"),
    "GL60": ("0000024741-13-000016", EX, "Form 8-K of April 5, 2013, press release", "2010 to 2012 restated for the change in pension accounting"),
    "GL61": ("0000024741-13-000021", EX, f"Q1 2013 {R8}", "the Q1 2013 print"),
    "GL62": ("0000024741-13-000027", TQ, f"Q1 2013 {RQ}", "Q1 2013 sales growth without the yen's change; the quarterly dividend of $0.10 declared and $2 billion of repurchases authorized"),
    "GL63": ("0000024741-13-000043", EX, f"Q2 2013 {R8}", "the Q2 2013 print"),
    "GL64": ("0000024741-13-000048", TQ, f"Q2 2013 {RQ}", "Q2 2013 sales growth without the yen's change"),
    "GL65": ("0000024741-13-000050", EX, "preliminary Q3 2013 results (8-K of October 22, 2013)", "preliminary Q3 2013 sales and EPS (text)"),
    "GL66": ("0001299933-13-001832", EX, "Form 8-K of October 22, 2013, press release", "the agreement to acquire the rest of Samsung Corning Precision Materials; a further $2 billion of repurchases authorized"),
    "GL67": ("0000024741-13-000058", EX, f"Q3 2013 {R8}", "the Q3 2013 print"),
    "GL68": ("0000024741-13-000061", TQ, f"Q3 2013 {RQ}", "Q3 2013 sales growth without the yen's change"),
    "GL69": ("0001299933-13-001909", ("eightk", "8-K__*"), "Form 8-K of October 31, 2013", "the accelerated repurchase of about $1 billion of common stock"),
}

# ── the 2008-2009 sheet: as gen_glw.py writes it, and as its source computes it here ──
sheet = json.load(open(OUT, encoding="utf-8"))
LISTS = {"history_vintages": VINT, "prints": PR, "guides": GUIDES, "fx_effects": FX, "notes": NOTES, "dividends": DIVIDENDS, "events": [], "company_names": []}
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in LISTS:
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_glw.py's sheet"
assert sheet["sources"] == SOURCES and sheet["rule_t"] == json.loads(json.dumps(RT)) and all(sheet[k] == json.loads(json.dumps(v)) for k, v in LISTS.items())
N0 = {k: len(v) for k, v in LISTS.items()}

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

# ── the prints ──
# year-ago columns that a later release reclassifies: the lines that move. The Q4 2009 release moves 2008's equity
# earnings by $6M, as the earlier 2009 releases do; from Q1 2013 the 2012 quarters are restated for the change in pension accounting (8-K of April 5, 2013)
PENSION = {"cor", "gp", "sga", "rde", "oi", "eps"}
RECLASS.update({("GL33", "Q4 FY08"): {"eq"}, ("GL61", "Q1 FY12"): PENSION, ("GL63", "Q2 FY12"): PENSION, ("GL67", "Q3 FY12"): PENSION})
NOTE_ = r"(?: \(Note \d+\))?"
QL.update({x: QL[x] + NOTE_ for x in ("cor", "sga", "rde")})        # later releases put note numbers on these rows
_f = _src[_src.index("def add_print("):_src.index("add_print(\"Q2 FY07\"")]


def variant(name, pairs):
    t = _f.replace("def add_print(", f"def {name}(")
    for a, b in pairs:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    exec(compile(t, f"gen_glw.py (add_print as {name})", "exec"), globals())


# 2013: the company's figure is 'core earnings per share' (its 'Core Performance' table), which also leaves out the yen's change and the polysilicon business
variant("add_core", [('spec = nums(s, SPEC, 1)[0]', 'spec, was, gaap = *nums(s, "Core Earnings EPS", 2), nums(s, "EPS", 1, after="GAAP Q")[0]'),
                     ('total = nums(s, r"Total EPS(?: and net (?:income|loss|income \\(loss\\)))?", 1)[0] if s != "GL17" else me["eps"]', "total = gaap"),
                     ("the company's figure excluding special items, which also leaves out the asbestos settlement's change in value, is {usd(spec)}",
                      "the company's core figure, which also leaves out the yen's change, a polysilicon business and the asbestos settlement's change in value, is {usd(spec)} against {usd(was)}")])
add_print("Q4 FY09", "GL33", "The company’s wholly owned business is expected to see a quarterly volume increase of 8% to 12% sequentially, while SCP sequential volume should be flat to up slightly in the first quarter.",
          volume=r"(?<=\| )Display Technologies combined glass volume[^•|]*?year over year\.")
add_print("Q1 FY10", "GL35", "In its Display Technologies segment, Corning expects second-quarter volume will increase in the mid-single digits for both its wholly owned business and SCP.",
          volume=r"(?<=\| )Display Technologies' wholly owned business volume was up[^•|]*?year over year\.")
add_print("Q2 FY10", "GL37", "In the Display Technologies segment, Corning expects the combined glass volume at its wholly owned business and SCP to be consistent sequentially in comparison to a very strong second quarter.",
          volume=r"(?<=\| )Display Technologies’ wholly owned business volume increased[^•|]*?year over year\.")
add_print("Q3 FY10", "GL39", "The company expects the movement in combined glass volume at both its wholly owned business and SCP to be in line with the market in the fourth quarter.",
          volume=r"(?<=\| )Display Technologies’ combined glass volume[^•|]*?year over year\.")
add_print("Q4 FY10", "GL41", "In the display segment, Corning expects sequential glass volume for both its wholly owned business and Samsung Corning Precision to increase by the mid-single digits in the quarter.",
          volume=r"(?<=\| )Display Technologies’ wholly owned business glass volume increased almost 20% sequentially\.",
          notes=("In the quarter, Corning recouped $324 million ($206 million after tax) from a settlement for business interruption and property insurance claims in the Display Technologies segment",))
add_print("Q1 FY11", "GL43", "In the display segment, Corning expects combined glass volume in the second quarter to be consistent with the first quarter.",
          volume=r"(?<=\| )Display Technologies wholly owned business glass volume increased[^•|]*?improved slightly\.")
add_print("Q2 FY11", "GL45", "In the display segment, Corning expects combined glass volume in the third quarter to be consistent with the second quarter.",
          volume=r"(?<=\| )Display Technologies’ wholly owned business volume decreased[^•|]*?a year ago\.")
add_print("Q3 FY11", "GL48", "The company expects LCD glass volume at its wholly owned business to be even or slightly down compared to last quarter.",
          volume=r"(?<=\| )Display Technologies’ wholly owned business volume increased[^•|]*?year over year\.")
add_print("Q4 FY11", "GL51", "Corning is not anticipating much sequential change in the overall glass market in the first quarter. Volume at its wholly owned business should be in line with the glass market.",
          volume=r"(?<=\| )Display Technologies’ wholly owned business glass volume was[^•|]*?expectations\.",
          notes=("In the fourth quarter of 2011, Corning recorded a $130 million ($83 million after-tax) asset impairment charge for certain long-lived assets in our Specialty Materials segment",))
add_print("Q1 FY12", "GL53", "LCD glass volumes are expected to be consistent in the company’s wholly owned business and up slightly in Samsung Corning Precision this quarter",
          volume=r"(?<=\| )Display Technologies’ wholly owned business LCD glass volume increased[^•|]*?quarter\.",
          notes=("Earlier this month, Corning announced it had signed a definitive agreement to purchase the majority of the assets of the BD (Becton, Dickinson and Company) Biosciences Discovery Labware unit for approximately $730 million",))
# the first volume sentence of this release was corrected in an 8-K/A filed after that day's close (2012-07-25, 17:06 ET); the one quoted here stands in both
add_print("Q2 FY12", "GL55", "Corning expects LCD glass volume for the company’s wholly owned business and Samsung Corning Precision to grow in the low double digits sequentially",
          volume=r"Volume at Samsung Corning Precision Materials Co\., Ltd\. increased[^•|]*?a year ago\.")
add_print("Q3 FY12", "GL56", "In Corning’s wholly owned display business and Samsung Corning Precision, total glass volume is expected to be consistent to down low-single digit percentage sequentially",
          volume=r"(?<=\| )Display Technologies total glass volume[^•|]*?as expected\.")
add_print("Q4 FY12", "GL58", "In the Display Technologies segment, Corning expects first-quarter total glass volume from its wholly owned display business and Samsung Corning Precision Materials to increase on a year-over-year basis, but to decline sequentially by mid-single digits.",
          volume=r"(?<=\| )Display Technologies total glass volume[^•|]*?throughout the quarter\.",
          notes=("In the fourth quarter of 2012, Corning recorded a $133 million ($91 million after tax) charge for asset impairments, workforce reductions and asset write-offs and disposals",))
_disp = DISP
DISP = r"(?:Core sales in the Display Technologies segment|Display Technologies segment core sales(?: for the wholly owned LCD glass business)?) were \$[\d,]+ million[^•|]*?\.(?= )"
add_core("Q1 FY13", "GL61", "In the second quarter, Corning expects Display Technologies overall LCD glass share to remain stable and volume to be consistent with the first quarter.",
         volume=r"Total glass volume from Corning’s wholly owned business[^•|]*?basis\.",
         notes=("The company’s economic exposure to further weakening in the yen exchange rate is now capped at 93 Japanese yen to a U.S. dollar",))
add_core("Q2 FY13", "GL63", "The company also anticipates its LCD glass volume should be consistent to up slightly compared with the strong second quarter performance.",
         volume=r"Total glass volume from Corning’s wholly owned business[^•|]*?sequentially[^•|]*?\.(?= )")
add_core("Q3 FY13", "GL67", "The company anticipates fourth-quarter LCD glass volume being down by low single digits on a sequential basis, and sequential price declines will be consistent with recent quarters.",
         volume=r"Total glass volume from Corning’s wholly owned business[^•|]*?improvement\.")
DISP = _disp
assert [p["quarter"] for p in PR[-16:]] == [f"Q{(i + 3) % 4 + 1} FY{9 + (i + 3) // 4:02d}" for i in range(16)]
# the preliminary figures of October 22, 2013 are those of the release of October 30
need("GL65", "Net sales | 2,067 | 2,038 | 5,863 | 5,866")
need("GL65", "Diluted | 0.28 | 0.36 | 1.04 | 0.98")
assert (Q["Q3 FY13"]["sales"], Q["Q3 FY13"]["eps"]) == (2067, 0.28)

# ── the special items: both one-off tests, every listed item counted, on each year's own Q4 release and on the restated basis ──
ASB = {}
for y, s, gaap, i in ((2009, "GL33", 1.28, 3), (2010, "GL41", 2.25, 3), (2011, "GL51", 1.77, 3), (2012, "GL58", 1.15, 3)):
    a = f"Year Ended December 31, {y} "
    sp, _pt, ni = nums(s, SPEC, 3, after=a)
    tot, _pt, nt = nums(s, r"Total EPS and net income", 3, after=a)
    ASB[y] = nums(s, r"Asbestos settlement \([a-c]\)", i, after=a)[-1]          # after tax, $M: the change in value is still among the items every year
    assert tot == gaap and ASB[y] and 0.5 < tot / sp < 2 and abs(nt - ni) < min(abs(nt), abs(ni)), (y, sp, tot)
    TESTS[y] = {"without": sp, "reported": tot, "ratio": round(tot / sp, 3), "ni_without": ni, "ni": nt}
for y, new, gaap in ((2012, 1.38, 1.09), (2011, 1.79, 1.78), (2010, 2.08, 2.26)):
    assert nums("GL60", "New EPS and net income, excluding special items", 1, after=f"Year ended December 31, {y} Per Share")[0] == new and 0.5 < gaap / new < 2
print("one-off tests:", {y: v for y, v in TESTS.items() if y >= 2009}, "asbestos after tax:", ASB)

# ── full years: the vintages, the Q4 releases and the restatement of April 2013 ──
YSRC = {2009: "GL34", 2010: "GL42", 2011: "GL52", 2012: "GL59"}
SEL_ = r"Item 6\. Selected Financial Data \(Unaudited\) \(In millions, except per share amounts and number of employees\)"
IS10 = r"Consolidated Statements of Income(?: \|)? Corning Incorporated and Subsidiary Companies"
COST = {"sga": SGA_, "rde": RDE_, "amort": "Amortization of purchased intangibles", "restr": r"Restructuring, impairment and other (?:charges(?: \(credits\))?|\(credits\) and charges|credits)(?: \(Note \d+\))?",
        "asb": r"Asbestos litigation (?:charge(?: \(credit\))?|\(credit\) charge|credit)(?: \(Note \d+\))?"}
for y, s in YSRC.items():
    VSRC[y] = s
    rv, sh = k(s, "Net sales", 5, after=SEL_), nums(s, r"Diluted earnings per common share", 5, after=SEL_)
    ep = nums(s, "Diluted", 5, after=SEL_)
    SEL5[s] = {y - i: (ep[i], rv[i], sh[i]) for i in range(5)}
    for yy, v in SEL5[s].items():                 # nothing the earlier 10-Ks reported moves
        o = next(x for x in [VSRC[z] for z in sorted(VSRC, reverse=True) if z < y] if yy in SEL5[x]) if yy < y else None
        assert o is None or SEL5[o][yy] == v, (s, yy, v, SEL5[o][yy])
    g = lambda lab, n=3: k(s, lab, n, after=IS10)
    c = {x: g(lab) for x, lab in COST.items()}
    rev, cor, oi = g("Net sales"), g("Cost of sales"), g("Operating income")
    assert all(rev[i] - cor[i] - sum(v[i] for v in c.values()) == oi[i] for i in range(3)), (s, rev, cor, c, oi)
    pt, tx = g("Income before income taxes")[0], -g(r"(?:Provision for income taxes|Benefit \(provision\) for income taxes|\(Provision\) benefit for income taxes)(?: \(Note \d+\))?")[0]
    eq, ni = g(r"Equity in earnings of affiliated companies(?: \(Note \d+\))?")[0], g("Net income attributable to Corning Incorporated")[0]
    ocf, cx = k(s, "Net cash provided by operating activities", 3)[0], -k(s, "Capital expenditures", 3, after=r"Cash Flows from Operating Activities")[0]
    # from the FY2009 10-K pre-tax income includes the equity earnings; IS keeps it without them, as check_of() adds them back
    IS[y] = dict(rev=rev[0], revp=rev[1], gp=rev[0] - cor[0], oi=oi[0], pt=pt - eq, tax=tx, eq=eq, ni=ni, ocf=ocf, capex=cx)
    assert rev[0] == rv[0] and pt - tx == ni and abs(ni / sh[0] - ep[0]) < 0.0051 and cx > 0, (y, IS[y], ep)
for y, s in ((2009, "GL33"), (2010, "GL41"), (2011, "GL51"), (2012, "GL58")):
    x = lines(s, 2, 4)
    pt = k(s, r"Income before incomes? taxes", 4, after=IS_)[2]
    tx = -k(s, r"(?:Benefit|Provision|\(Provision\) benefit) for income taxes(?: \(Note \d+\))?", 4, after=IS_)[2]
    x.update(revp=lines(s, 3, 4)["sales"], pt=pt - x["eq"], tax=tx, shares=nums(s, "Diluted", 3, after=r"Basic \| [\d,]+ \|")[2])
    assert all(x[a] == IS[y][b] for a, b in (("sales", "rev"), ("revp", "revp"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tax", "tax"), ("eq", "eq"))), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (SEL5[YSRC[y]][y][0], SEL5[YSRC[y]][y][2]), (y, x)
    for z in ("sales", "oi", "gp", "rde", "sga", "eq"):
        d = sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z]
        if d:
            print("quarters less year:", y, z, d)
        assert abs(d) <= 2, (y, z, d)
    FYA[y] = x
    next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"] = fya(y, s)
# the restatement: 2010, 2011 and 2012 as adjusted, from the 8-K's three columns (as reported, effect, as adjusted)
REST, ISR = {}, {}
for y in (2012, 2011, 2010):
    a = rf"\(Unaudited; in millions, except per share amounts\) Year ended December 31, {y}"
    col = lambda lab: k("GL60", lab, 3, after=a)
    two = lambda lab: k("GL60", lab, 2, after=a)[0]                         # a line the change leaves alone has an empty middle cell
    gp, oi, pt, tx, ni = (col(x) for x in ("Gross margin", "Operating income", "Income before income taxes", "Provision for income taxes", "Net income attributable to Corning Incorporated"))
    old, _e, eps = nums("GL60", "Diluted", 3, after=a)
    rev, eq = two("Net sales"), two("Equity in earnings of affiliated companies")
    assert all(v[0] + v[1] == v[2] for v in (gp, oi, pt, tx, ni)) and round(old + _e, 2) == eps and old == SEL5[YSRC[y]][y][0] and rev == IS[y]["rev"], (y, gp, oi, old, eps)
    assert (gp[0], oi[0], ni[0]) == (IS[y]["gp"], IS[y]["oi"], IS[y]["ni"]) and abs(ni[2] / SEL5[YSRC[y]][y][2] - eps) < 0.0051, (y, ni)
    REST[y], ISR[y] = eps, {**IS[y], "gp": gp[2], "oi": oi[2], "pt": pt[2] - eq, "tax": -tx[2], "ni": ni[2]}
assert REST == {2012: 1.09, 2011: 1.78, 2010: 2.26}

for s in YSRC.values():
    assert not re.search(r"\bcyclical|\bcloud", load(s), re.I), (s, "the 10-K calls its business cyclical or names the cloud: read it again")
FIVE_ = "Corning is a global, technology-based corporation that operates in five reportable {}segments: Display Technologies, Telecommunications, Environmental Technologies, Specialty Materials and Life Sciences."
HEAD.update({2009: FIVE_.format("business "), 2010: FIVE_.format("business "), 2011: FIVE_.format(""),
             2012: "Corning operates in five reportable segments: Display Technologies, Telecommunications, Environmental Technologies, Specialty Materials and Life Sciences."})
LARGE = "Corning, including Samsung Corning Precision{}, is the largest worldwide producer of glass substrates for active matrix LCD displays."
BIG.update({y: LARGE.format(" Materials" if y == 2012 else "") for y in YSRC})
FIB_, LEAD = ("Corning is the largest producer of optical fiber and cable products, but faces significant competition due to continued excess manufacturing capacity in the market, price pressure and new product innovations.",
              "Corning is a leading competitor in the segment’s principal product lines, which include optical fiber and cable, and hardware and equipment.")
FIBS = {2009: FIB_, 2010: FIB_, 2011: LEAD, 2012: LEAD}
CUST.update({y: f"In {y}, Corning’s ten largest customers accounted for {p}% of our sales." for y, p in ((2009, 52), (2010, 55), (2011, 51), (2012, 50))})
EQS.update({y: f"For the year ended December 31, {y}, we recognized {a} of equity earnings, of which {p}% came from our two largest investments: Dow Corning (which makes silicone and high purity polycrystalline products) "
               f"and Samsung Corning Precision{' Materials' if y == 2012 else ''} (which primarily makes liquid crystal display glass)." for y, a, p in ((2009, "$1.4 billion", 98), (2010, "$2.0 billion", 98), (2011, "$1.5 billion", 98), (2012, "$810 million", 97))})
DIVQ.update({y: (f"Between July 1, 2007 and December 31, {y}, Corning paid a quarterly cash dividend of $0.05 per share on the Company’s common stock.", 0.05) for y in (2009, 2010)})
DIVQ.update({2011: ("Corning’s quarterly dividend increased from $0.05 per share to $0.075 per share of common stock.", 0.075), 2012: ("Corning’s quarterly dividend increased to $0.09 per share of common stock.", 0.09)})
_q = {2009: "The repurchase program expired after December 31, 2009.", 2010: "During the quarter ended December 31, 2010, we did not have a publicly announced program for repurchase of shares of our common stock",
      2012: "The program was finalized in the fourth quarter of 2012."}
AUTH.update({y: (z, f"'{z}' (FY{y} 10-K)") for y, z in _q.items()})
AUTH[2011] = ("On October 5, 2011, we publicly announced authorization to repurchase up to $1.5 billion of our common stock by December 31, 2013.", None)
LEFT[2011] = ("Total at December 31, 2011 | 55,453,748 | 14.10 | 55,343,238 | 719,502,944", "$720 million")
SIX = SEGS[2008][1]
ROW = {2008: "Net sales | 2,724 | 1,799 | 711 | 372 | 326 | 16 | 5,948", 2009: "Net sales | 2,426 | 1,677 | 590 | 331 | 366 | 5 | 5,395", 2010: "Net sales | 3,011 | 1,712 | 816 | 578 | 508 | 7 | 6,632",
       2011: "Net sales | 3,145 | 2,072 | 998 | 1,074 | 595 | 6 | 7,890", 2012: "Net sales | 2,909 | 2,130 | 964 | 1,346 | 657 | 6 | 8,012"}
SEGS.update({y: (YSRC[y], SIX, ROW[y], ROW[y - 1]) for y in YSRC})
# CLOUD (live from 2012-10-30): the reading of the 10-K then current. The word does not occur; data centers are a market for fiber and cable
DC = "the optical fiber, cable and hardware and equipment that enable fiber-to-the-premises, and next generation data centers"
CLOUD = {y: f"has no footing in the FY{y} 10-K, which never uses the word: it names data centers as a use of the company's products ('{need(YSRC[y], DC)}')" for y in (2011, 2012)}


def vintage(y, restated=False):
    s, doc = YSRC[y], f"FY{y} 10-K"
    known = [VSRC[z] for z in sorted(VSRC) if z <= y]
    eps, rev, sh, es, ee = {}, {}, {}, {}, {}
    for yy in range(2006, y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        rev[str(yy)], sh[str(yy)], es[str(yy)] = round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
        if yy != 2008:
            eps[str(yy)], ee[str(yy)] = (REST[yy], "GL60") if restated and yy in REST else (SEL5[o][yy][0], o)
    x = (ISR if restated else IS)[y]
    for q_ in (HEAD[y], BIG[y], FIBS[y], CUST[y], EQS[y], DIVQ[y][0], AUTH[y][0], *([LEFT[y][0]] if y in LEFT else [])):
        need(s, q_)
    need(s, "Corning Incorporated common stock is listed on the New York Stock Exchange")
    rate, R8K = DIVQ[y][1], "8-K of April 5, 2013"
    lab = {**{VSRC[z]: f"FY{z} 10-K" for z in VSRC if z <= y}, "GL60": f"restated, {R8K}"}
    fig = f"{doc}, restated in the {R8K}" if restated else doc
    m = margin(x["pt"] + x["eq"], x["rev"])
    t, f = round(x["tax"] / (x["pt"] + x["eq"]), 4), f"FY{y % 100:02d}"
    mn = f"{f} income before income taxes {mil(x['pt'] + x['eq'])}, equity earnings of {mil(x['eq'])} included, over net sales {mil(x['rev'])}"
    tn = f"{f} {'benefit' if x['tax'] < 0 else 'provision'} for income taxes {mil(abs(x['tax']))} / income before income taxes {mil(x['pt'] + x['eq'])}"
    buy = f"'{AUTH[y][0]}', {LEFT[y][1]} left at the end of {y} ({doc})" if y in LEFT else AUTH[y][1]
    used = list(dict.fromkeys((["GL60"] if restated else []) + [s] + [es[z] for z in es] + ["GL13", "GL12", "GL9", "GL25"]))
    return {"published": PUB["GL60" if restated else s], "sources": used, "fy_label": f, "kind": "DURABLE",
            "why": f"'{HEAD[y]}' '{BIG[y]}' '{FIBS[y]}' '{CUST[y]}' '{EQS[y]}' ({doc}). The 10-K does not call its business cyclical, so the kind is the default (the MU, CAT and PPG rule)",
            "eps_normalized": eps, "eps_sources": ee, "eps_excluded": {"2008": SP08}, "eps_first_excluded": FIRST,
            "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31", "2005": "2005-12-31"},
            "normalization": "diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[ee[z]]})" for z, e in eps.items()) + ", FY08 left out as distorted",
            "margin_signal_name": "Operating margin change", "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating income {mil(x['oi'])} / net sales {mil(x['rev'])} ({fig})",
            "prev_fy_pretax_margin": m, "prev_fy_pretax_margin_note": f"{mn} ({fig})", "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": t, "tax_note": f"{tn} ({fig})",
            "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
            "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:g} a quarter ({doc})" if y >= 2011 else f"${rate:.2f} a quarter ({doc})",
            "cash_return_text": f"dividend of ${rate:g} a quarter: '{DIVQ[y][0]}' ({doc}); on share repurchases: {buy}",
            "business_line": "specialty glass and ceramics: LCD glass, optical fiber and ceramic substrates", "groups": groups(y), "groups_basis": f"{f} net sales by segment ({doc})",
            "company": "Corning Incorporated", "exchange": "NYSE", "symbol": "GLW", "pe_window_start": "2006-01-01",
            **({"theme_reads": {"CLOUD": CLOUD[y]}} if y in CLOUD else {}), **({"notes_since": PUB[s]} if restated else {})}


VINT += [vintage(y) for y in YSRC] + [vintage(2012, restated=True)]
# the Q4 releases' own notes on pre-tax income and tax, in the vintages' words (gen_glw.py's fya() words them for statements that print equity earnings below pre-tax income)
for y in YSRC:
    p = next(p for p in PR if p["quarter"] == f"Q4 FY{y % 100:02d}")
    v, a = next(v for v in VINT if v["published"] == PUB[YSRC[y]]), p["fy_actual"]
    assert (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["gross_margin"], a["sales_growth"], a["eps_normalized"]) == (v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_gross_margin"], v["prev_fy_sales_growth"], v["eps_normalized"][str(y)])
    a.update(pretax_margin_note=v["prev_fy_pretax_margin_note"].replace(f"(FY{y} 10-K)", f"(Q4 FY{y % 100:02d} release)"), tax_note=v["tax_note"].replace(f" (FY{y} 10-K)", ""))

# ── no outlook of the company's sales in numbers in any filing of the range: the phrases that name one are asserted absent ──
for s in [p["source"] for p in PR[-16:]] + ["GL50", "GL65"]:
    assert not re.search(r"(?i)(?<!segment )(?<!glass )\b(?:sales|revenues?) (?:are|is) expected (?:to be )?in the range of \$|(?:expects?|anticipates?) (?:first|second|third|fourth)[- ]quarter (?:sales|revenue)s? (?:of|between|in the range)", load(s)), (s, "a company sales guide?")

# ── currency: the effect a 10-Q states of the quarter's sales; in 2013 its 'core net sales', which leave out the yen's change alone ──
for q, s, quote, m in (("Q1 FY10", "GL36", "In the first quarter of 2010, net sales was favorably impacted by $41 million from the movement in foreign exchange rates", 41),
                       ("Q2 FY10", "GL38", "For the three and six months ended June 30, 2010, net sales were favorably impacted by approximately $34 million and $75 million, respectively, from movements in foreign exchange rates", 34),
                       ("Q3 FY10", "GL40", "For the three and nine months ended September 30, 2010, net sales were favorably impacted by approximately $36 million and $112 million, respectively, from movements in foreign exchange rates", 36),
                       ("Q1 FY11", "GL44", "In the first quarter of 2011, net sales were favorably impacted by $73 million from the movement in foreign exchange rates", 73),
                       ("Q2 FY11", "GL46", "For the three and six months ended June 30, 2011, net sales were favorably impacted by approximately $117 million and $193 million, respectively, from movements in foreign exchange rates", 117),
                       ("Q3 FY11", "GL49", "For the three and nine months ended September 30, 2011, net sales were favorably impacted by approximately $100 million and $293 million, respectively, from movements in foreign exchange rates", 100),
                       ("Q1 FY12", "GL54", "the net positive impact of movements in foreign exchange rates impacted sales in the amount of $19 million", 19)):
    r = next(p for p in PR if p["quarter"] == q)["raw"]
    FX.append({"published": PUB[s], "source": s, "doc": f"{q} 10-Q", "quarter": q, "fx_m": m, "sales_pct_ex_fx": r1(pct(r["sales_prior_m"], r["sales_m"] - m)), "quote": need(s, quote)})
for q, s, quote in (("Q1 FY13", "GL62", "Core net sales in the first quarter of 2013 and 2012, which excludes the impact of changes in the Japanese yen, totaled $1,814 million and $1,820 million, respectively, a decrease of $6 million, or 0.3%"),
                    ("Q2 FY13", "GL64", "Core net sales increased in the three and six months ended June 30, 2013, when compared to the same periods in 2012, driven by an increase of 21% and 14%, respectively, in the Display Technologies segment"),
                    ("Q3 FY13", "GL68", "Core net sales increased by $188 million in the three months ended September 30, 2013, when compared to the same period in 2012")):
    r = next(p for p in PR if p["quarter"] == q)["raw"]
    now, was = k(s, "Core net sales", 2)
    m = (r["sales_m"] - r["sales_prior_m"]) - (now - was)
    FX.append({"published": PUB[s], "source": s, "doc": f"{q} 10-Q: core net sales of {mil(now)} against {mil(was)}, both without the yen's change", "quarter": q, "fx_m": m, "sales_pct_ex_fx": r1(pct(was, now)), "quote": need(s, quote)})

# ── dividends as declared, and notes ──
for s, rate, quote in (("GL47", 0.075, "Corning’s quarterly dividend will rise to $0.075 per share of common stock held, versus $0.05 per share previously"),
                       ("GL57", 0.09, "Corning’s quarterly dividend will increase from $0.075 per share to $0.09 per share of common stock"),
                       ("GL62", 0.10, "Corning’s quarterly dividend will increase from $0.09 per share to $0.10 per share of common stock")):
    DIVIDENDS.append({"published": PUB[s], "source": s, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{need(s, quote)}'" if rate != 0.075 else f"$0.075 a quarter: '{need(s, quote)}'"})
NOTES += [
    {"published": PUB["GL47"], "source": "GL47", "topic": "buyback", "text": f"on October 5, 2011 the Board '{need('GL47', 'authorized a stock repurchase program for purchasing up to $1.5 billion of the company’s common stock from time to time')}'"},
    {"published": PUB["GL50"], "source": "GL50", "topic": "outlook", "text": f"on November 29, 2011: '{need('GL50', 'The company’s combined LCD glass volume, which includes both its wholly owned business and SCP, is now expected to be up slightly sequentially versus previous guidance of up more than 10%.')}' "
                                                                            f"'{need('GL50', 'As a result, consolidated equity earnings are expected to be down 30% versus original guidance of down 5%.')}'"},
    {"published": PUB["GL62"], "source": "GL62", "topic": "buyback", "text": f"on April 24, 2013 the Board '{need('GL62', 'authorized a stock repurchase program for purchasing up to $2 billion of the company’s common stock')}'"},
    {"published": PUB["GL65"], "source": "GL65", "topic": "outlook", "text": f"preliminary third-quarter figures of October 22, 2013: '{need('GL65', 'GAAP earnings per share of $0.28, compared with $0.36 a year ago.')}' "
                                                                            f"'{need('GL65', 'The company expects fourth-quarter results to be lower sequentially, mainly driven by normal seasonality in its Telecommunications, Life Sciences, and Environmental Technologies segments.')}'"},
    {"published": PUB["GL66"], "source": "GL66", "topic": "action", "text": f"on October 22, 2013 Corning announced agreements with Samsung Display that will result in '{need('GL66', 'Corning obtaining full ownership of Samsung Corning Precision Materials Co., Ltd. (SCP), an unconsolidated equity venture with Samsung Display that manufactures LCD glass in Korea.')}' "
                                                                           f"'{need('GL66', 'Corning expects the transactions to close in the first quarter of 2014.')}'"},
    {"published": PUB["GL66"], "source": "GL66", "topic": "buyback", "text": f"on October 22, 2013 the Board '{need('GL66', 'authorized an additional $2 billion of share repurchases through Dec. 31, 2015, dependent upon the transaction closing')}'"},
    {"published": PUB["GL69"], "source": "GL69", "topic": "buyback", "text": f"on October 31, 2013 Corning agreed with a bank '{need('GL69', 'to repurchase approximately $1 billion of Corning’s common stock')}' at once (an accelerated repurchase)"},
]

# ── prices: the 10-Ks' quarterly ranges against Yahoo's ──
W2 = 0.0
for s, y in (("GL34", 2009), ("GL42", 2010), ("GL52", 2011), ("GL59", 2012)):
    m = re.search(rf"Price range High((?:[\s|$]*\d+\.\d+){{4}})[\s|$-]*Low((?:[\s|$]*\d+\.\d+){{4}})", load(s))
    assert m, (s, "no price ranges")
    check(s, m[0])
    hi, lo = ([float(z) for z in re.findall(r"\d+\.\d+", g_)] for g_ in m.groups())
    d = []
    for i in range(4):
        ds = [z for z in DAYS if z[:4] == str(y) and (int(z[5:7]) - 1) // 3 == i]
        d += [hi[i] / max(PX[z][0] for z in ds) - 1, lo[i] / min(PX[z][1] for z in ds) - 1]
    print("  ", s, y, " ".join(f"{x * 100:+.1f}" for x in d))
    W2 = max([W2] + [abs(z) for z in d])
print("largest difference 2009-2012:", f"{W2 * 100:.2f}%")
assert W2 < 0.02

# ── the sheet: the old one, with the new facts appended ──
facts = {**sheet, "sources": SOURCES, **{key: v for key, v in LISTS.items()}}
for key, n in N0.items():
    assert json.loads(json.dumps(facts[key][:n])) == sheet[key], (key, "an earlier fact changed")
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in facts[key][n:]) and [x["published"] for x in facts[key]] == sorted(x["published"] for x in facts[key]), key
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(FX)} currency effects, {sum(map(len, CHECK.values()))} strings on the checklist")
