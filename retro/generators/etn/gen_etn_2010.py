#!/usr/bin/env python3
"""
Extend retro/facts/ETN.json (Eaton Corporation, from 2012-11-30 Eaton Corporation plc, NYSE: ETN) with 2010-2013, asserting every 2008-2009
fact unchanged (retro/README.md, "ETN 2010-2013"). The readers are gen_etn.py's own code, taken from its source.

    python3 retro/tools/edgar.py index 31277 DIR
    python3 retro/tools/edgar.py fetch 31277 DIR --from 2010-01-01 --to 2012-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py index 1551182 PLC            # the successor registrant
    python3 retro/tools/edgar.py fetch 1551182 PLC --from 2012-06-01 --to 2013-12-31 --forms 8-K 8-K/A 8-K12G3 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 1551182 PLC --from 2012-11-30 --to 2012-11-30 --forms S-8
    python3 -I retro/generators/etn/gen_etn_2010.py DIR PLC   # -> retro/facts/ETN.json, DIR/checklist_etn_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_etn_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_etn.py writes. To rebuild from
nothing, run gen_etn.py, then this file. Every figure is read from its own row by label. Asserted: the lines of each statement add to pre-tax
income; the segments add to net sales; each year-ago quarter equals that quarter's own release (halved across the split of 2011); the quarters add
to the year; each ten-year summary agrees with the statements of its own 10-K; each full year agrees between the release and the 10-K; and the
10-Ks' quarterly high and low prices equal Yahoo's on the basis of the 10-K. Only filings dated to 2013-12-31 are read.

The 2-for-1 split. A per-share figure is stored as published. Its share basis is its own date, except where 'split_basis' names the split whose
basis it is already on (the FY2010 10-K). The builder converts it to the basis of the date built.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_etn.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = lambda a, b: exec(compile(_part(a, b), os.path.join(HERE, "gen_etn.py"), "exec"), globals())
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "e2870aeaad2fc2a5ab57c9dbe8d6c18869d97b13d2f08c49ad43789dc152362e"
_run("import datetime as dt", "# ── sources: accession")
PLC = sys.argv[2]
ACC.update({r[3]: r for r in json.load(open(os.path.join(PLC, "allrows.json")))})
R8 = "results (8-K)"
SRC = {   # id: accession, registrant's folder, form folder, title, what it supports
    "ET28": ("0001157523-10-000271", DIR, "eightk", f"Q4 and full-year 2009 {R8}", "the Q4 FY2009 print, the FY2009 figures and the FY2010 guide"),
    "ET29": ("0000950123-10-018180", DIR, "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: 2000-2009; the business and risk sentences; the FY2010 outlook"),
    "ET30": ("0001157523-10-002127", DIR, "eightk", f"Q1 2010 {R8}", "the Q1 FY2010 print and the FY2010 guide"),
    "ET31": ("0001157523-10-004119", DIR, "eightk", f"Q2 2010 {R8}", "the Q2 FY2010 print, the FY2010 guide and the $0.58 dividend"),
    "ET32": ("0001157523-10-005901", DIR, "eightk", f"Q3 2010 {R8}", "the Q3 FY2010 print and the FY2010 guide"),
    "ET33": ("0001157523-11-000401", DIR, "eightk", f"Q4 and full-year 2010 {R8}", "the Q4 FY2010 print, the FY2010 figures, the FY2011 guide, the 17 percent dividend increase and the 2-for-1 split"),
    "ET34": ("0000950123-11-018511", DIR, "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: 2001-2010; the business and risk sentences; the FY2011 outlook"),
    "ET35": ("0001157523-11-002120", DIR, "eightk", f"Q1 2011 {R8}", "the Q1 FY2011 print, the FY2011 guide and the $0.34 dividend"),
    "ET36": ("0000031277-11-000005", DIR, "eightk", f"Q2 2011 {R8}", "the Q2 FY2011 print and the FY2011 guide"),
    "ET37": ("0000031277-11-000013", DIR, "eightk", f"Q3 2011 {R8}", "the Q3 FY2011 print and the FY2011 guide"),
    "ET38": ("0000031277-12-000004", DIR, "eightk", f"Q4 and full-year 2011 {R8}", "the Q4 FY2011 print, the FY2011 figures, the FY2012 guide and the $0.38 dividend"),
    "ET39": ("0000031277-12-000008", DIR, "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: 2002-2011; the business and risk sentences; the FY2012 outlook"),
    "ET40": ("0000031277-12-000012", DIR, "eightk", f"Q1 2012 {R8}", "the Q1 FY2012 print and the FY2012 guide"),
    "ET41": ("0001193125-12-241958", DIR, "eightk", "agreement to buy Cooper Industries plc (8-K)", "the agreed purchase of Cooper Industries plc (display only)"),
    "ET42": ("0000031277-12-000020", DIR, "eightk", f"Q2 2012 {R8}", "the Q2 FY2012 print and the FY2012 guide"),
    "ET43": ("0000031277-12-000025", DIR, "eightk", f"Q3 2012 {R8}", "the Q3 FY2012 print and the FY2012 end-market outlook"),
    "ET44": ("0001193125-12-487405", PLC, "other", "registration of plan shares (S-8)", "the Cooper purchase completed; Eaton Corporation plc in place of Eaton Corporation"),
    "ET45": ("0001193125-13-012943", PLC, "eightk", "pro forma statements for the Cooper purchase (8-K/A)", "the diluted shares with those issued for Cooper"),
    "ET46": ("0001551182-13-000002", PLC, "eightk", f"Q4 and full-year 2012 {R8}", "the Q4 FY2012 print, the FY2012 figures and the FY2013 guide"),
    "ET47": ("0001551182-13-000005", PLC, "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: 2003-2012; the business and risk sentences; the FY2013 outlook; the $0.42 dividend"),
    "ET48": ("0001551182-13-000007", PLC, "eightk", f"Q1 2013 {R8}", "the Q1 FY2013 print and the FY2013 guide"),
    "ET49": ("0001551182-13-000021", PLC, "eightk", f"Q2 2013 {R8}", "the Q2 FY2013 print and the FY2013 guide"),
    "ET50": ("0001551182-13-000035", PLC, "eightk", "FY2012 statements on the new segments (8-K)", "2010-2012 net sales on the segments reported from the first quarter of 2013"),
    "ET51": ("0001551182-13-000042", PLC, "eightk", f"Q3 2013 {R8}", "the Q3 FY2013 print and the FY2013 guide"),
}
PATS = {"ET41": "8-K__*", "ET44": "S-8__*", "ET45": "EX-99.2__*", "ET50": "EX-99.1__*"}      # the document read where it is not the 10-K or the release
MAIN = set()
_run("FILE, TXT, ROWS, CHECK", "def load(doc)")


def load(doc):
    """The filing's document (the 10-K, the release or the one PATS names), converted to rows."""
    if doc not in TXT:
        acc, reg, folder = SRC[doc][:3]
        fs = glob.glob(os.path.join(reg, folder, acc, PATS.get(doc, "10-K__*" if folder == "tenk" else "EX-99__*") + ".rows.txt"))
        assert len(fs) == 1, (doc, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[doc], TXT[doc], ROWS[doc], NATIVE[doc] = fs[0], norm(t), t.splitlines(), False
    return doc


_run("def need(doc, s)", "PX = prices()")
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
assert hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_etn.py's sheet"

SOURCES = {}
for sid, (acc, reg, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET_)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    co, cik = ("Eaton Corporation plc", 1551182) if reg == PLC else ("Eaton Corporation", 31277)
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{co}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{r[4]}", "supports": supports}
    assert RANGE_START <= day <= RANGE_END, (sid, day)
seen = [v["published"] for v in SOURCES.values()]
assert seen == sorted(seen)
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # over a year-ago loss's absolute value (the CAT rule)
m = lambda x, s: x / s * 100
SPLIT2 = "2011-03-01"                       # the first day Yahoo books the 2-for-1 split; the additional shares were distributed on 2011-02-28
assert abs(PX["2011-02-28"][2] / PX[SPLIT2][2] - 2) < 0.1, "the split day"

# ── the ten-year summaries ──
TEN, TEN_K = {}, {"ET29": 2009, "ET34": 2010, "ET39": 2011, "ET47": 2012}
for sid, last in TEN_K.items():
    s = sec(sid, r"^TEN-YEAR CONSOLIDATED FINANCIAL SUMMARY(?: \(unaudited\))?$", -1)
    ys = [last - i for i in range(10)]
    head = next(l for l in ROWS[sid][s[1]:s[1] + 5] if "illions except" in l)
    assert [int(x) for x in re.findall(r"\b20\d\d\b", head)] == ys, (sid, head)
    sales, pt, inc = get(s, "Net sales", 10), get(s, "Income before income taxes", 10), get(s, "Income after income taxes", 10)
    eps = get(s, "Continuing operations", 10, r"^Net income per (?:common|ordinary) share (?:-|—) diluted$")
    sh = get(s, r"(?:Average number of common shares outstanding - )?diluted", 10, r"^Continuing operations \| [\d.]+")
    TEN[sid] = {y: dict(sales=sales[i], pt=pt[i], inc=inc[i], eps=eps[i], sh=sh[i]) for i, y in enumerate(ys)}
for sid, k in (("ET34", 2), ("ET39", 1), ("ET47", 1)):          # the years two 10-Ks share agree, across the split of 2011 too
    p = TEN[{"ET34": "ET29", "ET39": "ET34", "ET47": "ET39"}[sid]]
    for y in set(p) & set(TEN[sid]):
        a, b = p[y], TEN[sid][y]
        assert (a["sales"], a["pt"], a["inc"]) == (b["sales"], b["pt"], b["inc"]) and abs(a["eps"] / k - b["eps"]) < 0.0051 and abs(a["sh"] * k - b["sh"]) < 0.11, (sid, y)

# ── the statements of income of the 10-Ks (and of the 8-K that repeats the FY2012 ones) ──
STM = {}
for sid, last in (*TEN_K.items(), ("ET50", 2012)):
    load(sid)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Cost of products sold \| [\d,]+ \| [\d,]+ \| [\d,]+$", norm(l)))
    g = lambda lab: get((sid, i0 - 2), lab, 3, None, 14)
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling (?:&|and) administrative expense"), rd=g("Research (?:&|and) development expense"),
             int=g(r"Interest expense ?- ?net"), oth=g(r"Other \(?(?:income|expense)\)?(?: \(?(?:income|expense)\)?)? ?- ?net"),
             pt=g(r"Income (?:from continuing operations )?before income taxes"), tax=g(r"Income tax (?:\(benefit\) expense|expense(?: \(benefit\))?)"))
    for i in range(3):
        y = last - i
        assert abs(d["sales"][i] - sum(d[k][i] for k in ("cogs", "sga", "rd", "int", "oth")) - d["pt"][i]) <= 1, (sid, y, d)
        t = TEN["ET47" if sid == "ET50" else sid][y]
        assert (d["sales"][i], d["pt"][i]) == (t["sales"], t["pt"]), (sid, y, "the statement against the ten-year summary")
        STM.setdefault(sid, {})[y] = dict(sales=d["sales"][i], op=d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i], pt=d["pt"][i], tax=d["tax"][i])
assert STM["ET50"] == STM["ET47"]

# ── one-off test (the AAPL FY2002 rule and its mirror): the charges the company's operating earnings leave out, against the year's income ──
ONE_OFF = dict(sheet["history_vintages"][-1]["one_off_test"])
for sid, last, lab in (("ET29", 2009, "After-tax charges"), ("ET34", 2010, "After-tax integration charges"), ("ET39", 2011, "After-tax integration charges")):
    c = next(num(l.split("|")[1]) for l in ROWS[sid] if re.fullmatch(rf"{lab} \| [\d]+ \| [\d]+ \| [\d]+", norm(l)) and need(sid, l))
    ONE_OFF[str(last)] = {"source": sid, "item_m": -c, "income_m": TEN[sid][last]["inc"], "note": "acquisition integration charges"}
need("ET46", "Excluding acquisition integration charges and transaction costs (after-tax) | 137 | 4 | 167 | 10")
ONE_OFF["2012"] = {"source": "ET46", "item_m": -167.0, "income_m": TEN["ET47"][2012]["inc"], "note": "acquisition integration charges and transaction costs, mostly for Cooper"}
for y, x in ONE_OFF.items():
    assert 0.5 < x["income_m"] / (x["income_m"] - x["item_m"]) < 2, (y, x)

# ── prints ──
UQ = {   # organic growth and end-market growth of the quarter, as the release states them, and its own sentence on the outlook of its markets
    "ET28": ("The sales decline in the fourth quarter of 10 percent consisted of a 15 percent decline in core sales offset by 5 percent growth due to foreign exchange.", -15, "End markets in the fourth quarter declined by 15 percent.", -15,
             "We estimate our markets for all of 2010 will grow 5 percent, and we expect to outgrow our end markets in 2010 by approximately $300 million,"),
    "ET30": ("The sales growth in the first quarter of 10 percent consisted of 5 percent organic growth and 5 percent growth due to higher foreign exchange rates.", 5, "Our end markets grew 4 percent in the first quarter compared to the first quarter of 2009.", 4,
             "We now anticipate our end markets for all of 2010 will grow by 6 percent,"),
    "ET31": ("The 16 percent sales growth was comprised of 12 percent growth in end markets and 4 percent outgrowth, with no impact from foreign exchange.", 16, "12 percent growth in end markets", 12,
             "We now anticipate our overall end markets will grow by 8 percent versus our earlier forecast of 6 percent."),
    "ET32": ("Our 18 percent sales increase in the quarter was due entirely to an increase in core sales, with a 1 percent increase from acquisitions offset by a 1 percent decline from exchange rates,", 18, "Our end markets increased 14 percent in the quarter.", 14,
             "As we look at our end markets, we believe the growth patterns we have experienced so far this year will continue,"),
    "ET33": ("Sales growth in the fourth quarter of 17 percent consisted of 16 percent growth in core sales and 2 percent growth from acquisitions, offset slightly by a 1 percent decline due to foreign exchange.", 16, "End markets in the fourth quarter grew by 13 percent,", 13,
             "We estimate our markets for all of 2011 will grow 8 percent, with the markets in all six segments registering growth, the first year since 2006 in which the markets for all of our segments have grown."),
    "ET35": ("The sales growth in the first quarter of 23 percent consisted of 19 percent organic growth, 2 percent from acquisitions, and 2 percent from higher foreign exchange rates.", 19, "increasing 14 percent compared to the first quarter of 2010.", 14,
             "As a result, we now anticipate our markets for all of 2011 will grow by 10 percent."),
    "ET36": ("Sales growth was comprised of 14 percent core growth, 6 percent from foreign exchange, and 1 percent from acquisitions.", 14, "End markets grew 12 percent in the quarter.", 12,
             "We now anticipate our overall end markets will grow by 11 percent versus our earlier forecast of 10 percent."),
    "ET37": ("The 15 percent sales growth was comprised of 11 percent core growth, 2 percent from acquisitions, and 2 percent from foreign exchange.", 11, "End markets grew 11 percent in the quarter.", 11,
             "our business is continuing to perform well despite the uncertainty affecting the world economy and a number of our end markets."),
    "ET38": ("Sales growth in the fourth quarter of 10 percent consisted of 9 percent growth in core sales and 1 percent growth from acquisitions.", 9, "End markets in the fourth quarter grew by 8 percent,", 8,
             "We estimate our markets for 2012 will grow 5 percent, with U.S. markets a bit stronger than markets outside the U.S."),
    "ET40": ("The 4 percent sales growth in the first quarter consisted of 4 percent organic growth and 1 percent growth from acquisitions, partially offset by a 1 percent decline from lower foreign exchange rates.", 4, "increasing 4 percent over the first quarter of 2011,", 4,
             "We continue to believe that for the full year markets will grow 5 percent, but we now believe the rate of growth in our U.S. markets will be higher than originally expected and the rate of growth in our non-U.S. markets will be lower than originally expected."),
    "ET42": ("Core sales grew 3 percent and acquisitions added 1 percent of growth, which were offset by a negative 5 percent from foreign exchange, largely from the lower value of the euro and the Brazilian real.", 3, "End markets grew 3 percent in the quarter.", 3,
             "We now believe our end markets for the year are likely to grow by 3 to 4 percent, a reduction from the 5 percent growth we had forecast in April."),
    "ET43": ("This reduction in sales was comprised of declines of 2 percent from core growth and 4 percent from foreign exchange, offset by 2 percent growth from acquisitions.", -2, "End markets declined 1 percent in the quarter.", -1,
             "As a result, we expect our markets for full year 2012 will show less growth than we had anticipated earlier in the year, with our markets for the year now estimated to grow between 1 to 2 percent."),
    "ET46": ("Sales growth in the fourth quarter of 7 percent consisted of a decline of 6 percent in core sales and a reduction of 1 percent from foreign exchange, offset by an increase of 14 percent from acquisitions.", -6, "End markets in the fourth quarter declined by 5 percent,", -5,
             "In 2013, we anticipate our revenues will grow approximately 42 percent,"),
    "ET48": ("Our 34 percent sales growth in the first quarter consisted of a decline of 5 percent in core sales and a 1 percent decline from currency translation, offset by 40 percent growth from acquisitions,", -5, None, None,
             "We continue to believe our markets will grow 2 to 3 percent in 2013, most likely toward the lower end of the range."),
    "ET49": ("Our 38 percent sales growth in the second quarter consisted of a decline of 2 percent in core sales, offset by 40 percent growth from acquisitions,", -2, None, None,
             "With global economic growth coming in lower than our earlier expectations, we now believe our markets will grow just 1 percent in 2013."),
    "ET51": ("Growth was comprised of 40 percent from acquisitions and 3 percent from core growth, partially offset by a 1 percent decline from currency.", 3, None, None,
             "Due to the recent softness in the NAFTA Class 8 truck market and continued weakness in the global hydraulics markets, we now believe our overall markets in 2013 are likely to be flat,"),
}
S3 = ["Electrical Americas", "Electrical Rest of World", "Hydraulics", "Aerospace", "Truck", "Automotive"]
S4 = S3[:2] + ["Cooper"] + S3[2:]
S5 = ["Electrical Products", "Electrical Systems and Services", "Hydraulics", "Aerospace", "Vehicle"]
PRINTS = [("Q4 FY09", "ET28", S3), ("Q1 FY10", "ET30", S3), ("Q2 FY10", "ET31", S3), ("Q3 FY10", "ET32", S3), ("Q4 FY10", "ET33", S3), ("Q1 FY11", "ET35", S3), ("Q2 FY11", "ET36", S3),
          ("Q3 FY11", "ET37", S3), ("Q4 FY11", "ET38", S3), ("Q1 FY12", "ET40", S3), ("Q2 FY12", "ET42", S3), ("Q3 FY12", "ET43", S3), ("Q4 FY12", "ET46", S4), ("Q1 FY13", "ET48", S5),
          ("Q2 FY13", "ET49", S5), ("Q3 FY13", "ET51", S5)]
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def statement(sid, j, n):
    """A release's statement of income, columns j (the period) and j + 1 (the year-ago one) of n."""
    s = sec(sid, r"^(?:Consolidated Statements of Income|Statements of Consolidated Income)$")
    g = lambda lab, after=None: get(s, lab, n, after, 45)[j:j + 2]
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling (?:&|and) administrative expense"), rd=g("Research (?:&|and) development expense"),
             int=g(r"Interest expense ?- ?net"), oth=g(r"Other \(?(?:income|expense)\)?(?: \(?(?:income|expense)\)?)? ?- ?net"),
             pt=g(r"Income(?: \(loss\))? (?:from continuing operations )?before income taxes"), ni=g(r"Net income(?: \(loss\))? attributable to (?:Eaton )?(?:common|ordinary) shareholders"))
    lab = next((l for l in ROWS[sid][s[1]:s[1] + 45] if re.match(r"Net income(?: \(loss\))? per (?:common|ordinary) share", norm(l))), None)
    if "|" in lab:                                       # one line of diluted net income per share
        d["eps"] = g(r"Net income(?: \(loss\))? per common share ?- ?diluted")
    else:
        d["eps"] = g("Continuing operations|Diluted", r"^Net income per (?:common|ordinary) share")
    d["sh"] = g(r"(?:Average number of common shares outstanding ?- ?)?diluted", None if any("outstanding - diluted" in l for l in ROWS[sid][s[1]:s[1] + 45]) else r"^Weighted-average number of")
    for i in (0, 1):
        assert abs(d["sales"][i] - sum(d[k][i] for k in ("cogs", "sga", "rd", "int", "oth")) - d["pt"][i]) <= 1, (sid, j, i, d)
        assert abs(d["ni"][i] / d["sh"][i] - d["eps"][i]) < 0.03, (sid, j, i, d)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] for i in (0, 1)]
    return d


def segments(sid, names, j, n):
    s = sec(sid, r"^Business Segment Information$")
    g = {x: get(s, re.escape(x), n, r"^Net sales$", 16)[j:j + 2] for x in names}
    return g


gro = lambda v: pct(v[1], v[0]) if v[1] else None        # no sales a year earlier: a new segment
seg = lambda g: ", ".join(f"{x} {gro(v):+.1f}%" if v[1] else f"{x} ${v[0]:,.0f}M (new)" for x, v in g.items())
out, by = [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid, names in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4
    d = statement(sid, 0, n)
    sg = segments(sid, names, 0, n)
    assert all(abs(sum(v[i] for v in sg.values()) - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments", sg)
    oq, og, eq, eg, ol = UQ[sid]
    need(sid, oq), eq and need(sid, eq), need(sid, ol)
    tr = "ET46" <= sid
    ic = get(sec(sid, r"^Reconciliation of net income"), r"Excluding acquisition integration charges" + (" and transaction costs" if tr else "") + r" \(after-tax\)", 2, None, 12)
    if tr:
        need(sid, "Excluding acquisition integration charges and transaction costs (after-tax)")
    what = "acquisition integration charges" + (" and transaction costs" if tr else "")
    b = sec(sid, r"^(?:Condensed )?Consolidated Balance Sheets$")
    cash, sti, std, cpl, ltd = (get(b, x, 2)[0] for x in ("Cash", "Short-term investments", "Short-term debt", "Current portion of long-term debt", "Long-term debt"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["organic_pct"] = og
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "organic_pct": og, "organic_quote": oq, "markets_pct": eg,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]), "segments_note": seg(sg),
         "items_note": (f"end markets {eg:+g}%; " if eq else "") + f"{what} ${ic[0]:.0f}M after tax vs ${ic[1]:.0f}M", "integration_m": ic, "integration_label": what,
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + cpl + ltd - cash - sti, "net_debt_date": f"{QEND[q]}, {fy}",
         "outlook": ol.rstrip(","), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by[f"Q{q} FY{(fy - 1) % 100:02d}"]
    k = 2 if fy == 2011 else 1                           # releases of 2011 restate the year before for the split
    for x, v in (("sales", d["sales"][1]), ("pt", d["pt"][1])):
        assert abs(ago["raw"][x] - v) <= (5 if fy == 2009 and x == "pt" else 1), (qn, "year-ago", x, ago["raw"][x], v)      # 2008's is before the new basis (noncontrolling interests)
    assert abs(ago["eps_q"] / k - d["eps"][1]) < 0.0101, (qn, "year-ago EPS", ago["eps_q"], d["eps"][1])
    if q == 4:
        a = statement(sid, 2, 4)
        ag = segments(sid, names, 2, 4)
        assert all(abs(sum(v[i] for v in ag.values()) - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        tax = get(sec(sid, r"^(?:Consolidated Statements of Income|Statements of Consolidated Income)$"), r"Income tax (?:\(benefit\) expense|expense(?: \(benefit\))?)", 4, None, 45)[2]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"income before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(tax / a["pt"][0]), "tax_note": f"{'-' if tax < 0 else ''}${abs(tax):,.0f}M on the same income",
                          "groups": [[x, v[0], gro(v)] for x, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment net sales, $M ({sid})"}
        ytd = [by[f"Q{i} FY{fy % 100:02d}"] for i in (1, 2, 3)] + [p]
        assert abs(sum(x["raw"]["sales"] for x in ytd) - a["sales"][0]) <= 2 and abs(sum(x["raw"]["pt"] for x in ytd) - a["pt"][0]) <= 2, (qn, "the quarters add to the year")
    by[qn] = p
    out.append(p)


# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


NI = "net income per share"
less = lambda op, c: [r4(x - c) for x in op]
opn = lambda lo, hi, c: f"operating earnings of ${lo:.2f} to ${hi:.2f} less the ${c:.2f} of integration charges the release states"
S = {y: TEN[k][y]["sales"] for k, y in TEN_K.items()}

# 2013: the releases guide operating earnings per share only, and the charges they leave out in millions of dollars before tax. The charge per share is
# that amount less tax at the rate the same release books on such charges (its year to date), over the diluted shares with those issued for Cooper:
# the pro forma count of the 8-K/A until a release has them in its own quarter (the KMI rule: the release's diluted shares)
PF = get(sec("ET45", r"^Weighted-average number of common shares outstanding$"), "Diluted", 3, None, 3)
assert PF == [339.7, 128.1, 467.8], PF      # 339.7 + 128.1 issued for Cooper
TOT = {"ET46": (222, 167), "ET48": (31, 22), "ET49": (70, 47), "ET51": (108, 73)}      # before and after tax: the year, the quarter, six and nine months
for sid, (a, b) in TOT.items():
    assert any(re.match(rf"Total acquisition integration charges and transaction costs before income taxes \| {a} \|", norm(l)) and need(sid, l) for l in ROWS[load(sid)]), (sid, a)
    assert re.search(rf"^Excluding acquisition integration charges and transaction costs \(after-tax\) \|.*(?<!\d){b}(?!\d)", "\n".join(ROWS[sid]), re.M), (sid, b)
SHR = {"ET46": PF[2], **{s: by[q]["diluted_shares_m"] for q, s in (("Q1 FY13", "ET48"), ("Q2 FY13", "ET49"), ("Q3 FY13", "ET51"))}}
chg = lambda sid, mm: round(mm * TOT[sid][1] / TOT[sid][0] / SHR[sid], 2)
C46, C48, C49, C51 = chg("ET46", 145), chg("ET48", 145), chg("ET49", 145), round(0.15 + chg("ET51", 40), 2)
need("ET51", "Excluding per share impact of acquisition integration charges and transaction costs (after-tax) | 0.05 | 0.05 | 0.15 | 0.09")
chn = lambda sid, lo, hi, c, how: f"operating earnings of ${lo:.2f} to ${hi:.2f} less ${c:.2f} of integration charges: {how}"
how = lambda sid, w: f"$145M before tax{w}, taxed as the release's own charges are (${TOT[sid][0]}M before tax, ${TOT[sid][1]}M after), over {SHR[sid]:g}M diluted shares{' with those issued for Cooper (ET45)' if sid == 'ET46' else ''}"
CORE = round(0.42 * S[2012] - 6000)
OUT13 = round(900 - 0.025 * S[2012])

GUIDES = [
    guide("ET28", 2010, "Q4 FY09 release", ["We estimate our markets for all of 2010 will grow 5 percent, and we expect to outgrow our end markets in 2010 by approximately $300 million,", "In total, we anticipate our revenues in 2010 will likely grow by 11 percent compared to 2009.",
          "For the full year 2010, we estimate that operating earnings per share, which exclude an estimated $0.20 of charges to integrate our recent acquisitions, will be between $3.70 and $4.00."],
          eps_guide=less([3.70, 4.00], 0.20), eps_note=opn(3.70, 4.00, 0.20), op_eps_guide=[3.70, 4.00], markets=[5, 5], outgrow_m=300, outgrow_base_m=S[2009], reported=[11, 11]),
    guide("ET29", 2010, "FY2009 10-K", ["Eaton estimates that its end markets for all of 2010 will grow by between 5% and 6%, and expects to outgrow end markets in 2010 by approximately $300 in net sales.", "In total, it is anticipated that net sales in 2010 will likely grow by approximately 10% compared to 2009."],
          markets=[5, 6], outgrow_m=300, outgrow_base_m=S[2009], reported=[10, 10]),
    guide("ET30", 2010, "Q1 FY10 release", ["We now anticipate our end markets for all of 2010 will grow by 6 percent,", "we are raising our full-year guidance for net income per share to between $4.15 and $4.45 and operating earnings per share to between $4.30 and $4.60."],
          eps_guide=[4.15, 4.45], eps_note=NI, op_eps_guide=[4.30, 4.60], markets=[6, 6]),
    guide("ET31", 2010, "Q2 FY10 release", ["We now anticipate our overall end markets will grow by 8 percent versus our earlier forecast of 6 percent.", "We now anticipate 2010 net income per share of between $4.75 and $4.95, and 2010 operating earnings per share of between $4.90 and $5.10."],
          eps_guide=[4.75, 4.95], eps_note=NI, op_eps_guide=[4.90, 5.10], markets=[8, 8]),
    guide("ET32", 2010, "Q3 FY10 release", ["For the full year, we now believe our end markets will increase 10 percent", "We now anticipate that net income per share will be between $5.30 and $5.40, and operating earnings per share will be between $5.45 and $5.55."],
          eps_guide=[5.30, 5.40], eps_note=NI, op_eps_guide=[5.45, 5.55], markets=[10, 10]),
    guide("ET33", 2011, "Q4 FY10 release", ["We estimate our markets for all of 2011 will grow 8 percent", "We expect to outgrow our end markets in 2011 by approximately $450 million,", "In total, we anticipate our revenues in 2011 will grow by 12 percent compared to 2010.",
          "For the full year 2011, we estimate that operating earnings per share, which exclude an estimated $0.08 of charges to integrate our recent acquisitions, will be between $7.00 and $7.60.", "Note that the per share guidance for 2011 in the preceding paragraph is stated on a pre-split basis."],
          eps_guide=less([7.00, 7.60], 0.08), eps_note=opn(7.00, 7.60, 0.08), op_eps_guide=[7.00, 7.60], markets=[8, 8], outgrow_m=450, outgrow_base_m=S[2010], reported=[12, 12]),
    guide("ET34", 2011, "FY2010 10-K", ["Eaton estimates its end markets for all of 2011 will grow 9%, with markets in all six segments registering growth", "The Company expects to outgrow its end markets in 2011 by approximately $450 in net sales.", "In total, Eaton anticipates its revenues in 2011 will grow by 13% compared to 2010."],
          markets=[9, 9], outgrow_m=450, outgrow_base_m=S[2010], reported=[13, 13]),
    guide("ET35", 2011, "Q1 FY11 release", ["As a result, we now anticipate our markets for all of 2011 will grow by 10 percent.", "we are raising our full year guidance by $0.15 for net income per share to between $3.66 and $3.96 and for operating earnings per share to between $3.70 and $4.00."],
          eps_guide=[3.66, 3.96], eps_note=NI, op_eps_guide=[3.70, 4.00], markets=[10, 10]),
    guide("ET36", 2011, "Q2 FY11 release", ["We now anticipate our overall end markets will grow by 11 percent versus our earlier forecast of 10 percent.", "resulting in net income per share of between $3.86 and $4.06 and operating earnings per share of between $3.90 and $4.10."],
          eps_guide=[3.86, 4.06], eps_note=NI, op_eps_guide=[3.90, 4.10], markets=[11, 11]),
    guide("ET37", 2011, "Q3 FY11 release", ["Our guidance for net income per share is between $3.91 and $4.01 and for operating earnings per share is between $3.95 and $4.05."],
          eps_guide=[3.91, 4.01], eps_note=NI, op_eps_guide=[3.95, 4.05]),
    guide("ET38", 2012, "Q4 FY11 release", ["We estimate our markets for 2012 will grow 5 percent", "We expect to outgrow our end markets in 2012 by approximately $320 million,", "Overall, we anticipate our revenues in 2012 will grow by 4 percent compared to 2011.",
          "For the full year 2012, we estimate that operating earnings per share, which exclude an estimated $0.05 of charges to integrate our recent acquisitions, will be between $4.15 and $4.55."],
          eps_guide=less([4.15, 4.55], 0.05), eps_note=opn(4.15, 4.55, 0.05), op_eps_guide=[4.15, 4.55], markets=[5, 5], outgrow_m=320, outgrow_base_m=S[2011], reported=[4, 4]),
    guide("ET39", 2012, "FY2011 10-K", ["Eaton estimates its end markets for all of 2012 will grow 5%", "The Company anticipates that it will outgrow its end markets in 2012 by approximately $320 in Net sales.", "Overall, Eaton anticipates its revenues in 2012 will grow by 6% compared to 2011."],
          markets=[5, 5], outgrow_m=320, outgrow_base_m=S[2011], reported=[6, 6]),
    guide("ET40", 2012, "Q1 FY12 release", ["We continue to believe that for the full year markets will grow 5 percent", "we are now raising our guidance by an additional $0.10 to between $4.30 and $4.70, and for net income per share to between $4.23 and $4.63.", "we expect another record year, with revenue growth of 7½ percent"],
          eps_guide=[4.23, 4.63], eps_note=NI, op_eps_guide=[4.30, 4.70], markets=[5, 5], reported=[7.5, 7.5]),
    guide("ET42", 2012, "Q2 FY12 release", ["We now believe our end markets for the year are likely to grow by 3 to 4 percent", "Absent any impact from the completion of the Cooper transaction, our guidance for operating earnings per share, which exclude charges to integrate our recent acquisitions, is between $4.20 and $4.50 and for net income per share is between $4.09 and $4.39.", "Our sales are projected to be 4 percent above 2011"],
          eps_guide=[4.09, 4.39], eps_note=f"{NI}, absent any impact from the completion of the Cooper transaction", op_eps_guide=[4.20, 4.50], markets=[3, 4], reported=[4, 4]),
    guide("ET43", 2012, "Q3 FY12 release", ["with our markets for the year now estimated to grow between 1 to 2 percent."], markets=[1, 2]),
    guide("ET46", 2013, "Q4 FY12 release", ["In 2013, we anticipate our revenues will grow approximately 42 percent,", "Acquisitions completed in 2012 are expected to add $6 billion of revenues.", "For the full year 2013, we estimate that operating earnings per share, which exclude an estimated $145 million of charges to integrate our recent acquisitions, will be between $4.05 and $4.45 per share,"],
          eps_guide=less([4.05, 4.45], C46), eps_note=chn("ET46", 4.05, 4.45, C46, how("ET46", "")), op_eps_guide=[4.05, 4.45], core_m=CORE, core_base_m=S[2012], reported=[42, 42], extra_sources=["ET45"],
          core_note=f"growth of 42% on ${S[2012]:,.0f}M less the $6 billion that acquisitions add"),
    guide("ET47", 2013, "FY2012 10-K", ["Eaton anticipates that its end markets for 2013 will grow 2% to 3%. Eaton anticipates that core sales in 2013 will grow by approximately $900 compared to 2012. The incremental sales in 2013 from recent acquisitions of businesses are expected to total $6 billion. Overall, Eaton anticipates its Net sales in 2013 will grow by 42% compared to 2012."],
          markets=[2, 3], outgrow_m=OUT13, outgrow_base_m=S[2012], outgrow_note=f"plus ${OUT13}M, what is left of the $900M by which it expects core sales to grow after 2.5% of ${S[2012]:,.0f}M", reported=[42, 42]),
    guide("ET48", 2013, "Q1 FY13 release", ["We continue to believe our markets will grow 2 to 3 percent in 2013, most likely toward the lower end of the range.", "We are maintaining our guidance for full year operating earnings per share of between $4.05 and $4.45,"],
          eps_guide=less([4.05, 4.45], C48), eps_note=chn("ET48", 4.05, 4.45, C48, how("ET48", " (Q4 FY12 release)")), op_eps_guide=[4.05, 4.45], markets=[2, 3]),
    guide("ET49", 2013, "Q2 FY13 release", ["we now believe our markets will grow just 1 percent in 2013.", "we now expect full year operating earnings per share to be between $4.05 and $4.25, a 2 percent reduction at the midpoint compared to our previous guidance range of between $4.05 and $4.45."],
          eps_guide=less([4.05, 4.25], C49), eps_note=chn("ET49", 4.05, 4.25, C49, how("ET49", " (Q4 FY12 release)")), op_eps_guide=[4.05, 4.25], markets=[1, 1]),
    guide("ET51", 2013, "Q3 FY13 release", ["we now believe our overall markets in 2013 are likely to be flat,", "We expect operating earnings per share in the fourth quarter, after excluding an estimated $40 million to integrate our recent acquisitions, to be between $1.00 and $1.10.", "for all of 2013 we are narrowing our range for operating earnings per share from between $4.05 and $4.25 to between $4.05 and $4.15."],
          eps_guide=less([4.05, 4.15], C51), markets=[0, 0], op_eps_guide=[4.05, 4.15],
          eps_note=chn("ET51", 4.05, 4.15, C51, f"$0.15 booked in nine months and $40M before tax in the fourth quarter, taxed as the release's own charges are, over {SHR['ET51']:g}M diluted shares")),
]
print("2013 integration charges per share:", C46, C48, C49, C51, "| core", CORE, "outgrowth", OUT13)

# ── the purchase of Cooper Industries: display only, from the agreement to its completion ──
NOTES = [{"published": pub("ET41"), "source": "ET41", "topic": "deal", "text": "The agreed purchase of Cooper Industries plc",
          "quote": need("ET41", "announcing that Eaton and Cooper have reached agreement on the terms of an acquisition of Cooper")},
         {"published": pub("ET44"), "source": "ET44", "topic": "deal", "text": "Cooper Industries plc acquired", "ends": True,
          "quote": need("ET44", "the Company acquired Cooper pursuant to a scheme of arrangement under the Irish Companies Act of 1963")}]
NAMES = [{"published": pub("ET44"), "source": "ET44", "name": "Eaton Corporation plc", "shares": "ordinary shares", "registrant": "CIK 1551182, the holding company in place of Eaton Corporation (CIK 31277)",
          "quote": need("ET44", "Turlock merged with and into Eaton, with Eaton as the surviving corporation in the merger (collectively, the “Transactions”). As a result of the Transactions, both Eaton and Cooper became")}]

# ── the 2-for-1 split ──
SPLITS = [{"published": pub("ET33"), "source": "ET33", "effective": SPLIT2, "ratio": 2, "quote": need("ET33", "we are announcing a two-for-one stock split."),
           "note": "the additional shares were distributed on 2011-02-28; prices are on the new basis from the next trading day"}]
need("ET34", "The record date for the stock split was February 7, 2011, and the additional shares will be distributed on February 28, 2011.")
need("ET35", "Accordingly, all per share amounts and average shares outstanding presented in this earnings release have been adjusted retroactively to reflect the stock split.")

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": norm(need(s, t)), "note": f"${money(q)} a quarter, {w}"} for s, q, t, w in (
    ("ET31", 0.58, "we are increasing our quarterly dividend by 16 percent, from $0.50 per share to $0.58 per share,", "raised in July 2010"),
    ("ET33", 0.68, "we are increasing our quarterly dividend by 17 percent,", "raised by 17 percent from $0.58 in January 2011"),
    ("ET35", 0.34, "Cash dividends paid per common share | 0.34 | 0.25", "as paid in the first quarter of 2011"),
    ("ET38", 0.38, "raising the quarterly dividend from $0.34 per share to $0.38 per share,", "raised in January 2012"),
    ("ET47", 0.42, "On February 27, 2013, Eaton's Board of Directors declared a quarterly dividend of $0.42 per ordinary share", "raised in February 2013"))]
assert round(0.58 * 1.17, 2) == 0.68 == 2 * DIV[2]["quarterly"]

# ── vintages ──
PM = "diversified power management company"
COMP = "Principal methods of competition in these segments are performance of products and systems, technology, customer service and support, and price."
RISK = "Future downturns in any of the markets{} could adversely affect {}revenues, operating results{} and profitability."
WHY = {"ET29": (f"Eaton Corporation is a {PM} with 2009 sales of $11.9 billion.", RISK.format(" that Eaton serves", "the Company’s ", "")),
       "ET34": (f"Eaton Corporation is a {PM} with 2010 sales of $13.7 billion.", RISK.format("", "the Company’s ", "")),
       "ET39": (f"Eaton Corporation (Eaton or Company) is a {PM} with 2011 net sales of $16.0 billion.", RISK.format("", "", "")),
       "ET47": (f"Eaton is a {PM} providing energy-efficient solutions that help its customers effectively manage electrical, hydraulic and mechanical power.", RISK.format("", "", ","))}
LINE = {k: f"{PM} ({v})" for k, v in {**dict.fromkeys(("ET29", "ET34", "ET39"), "; ".join(S3)), "ET47": "; ".join(S4), "ET50": "; ".join(S5)}.items()}
need("ET29", "Shares repurchased in millions | 0 | 1.420 | 4.092")
need("ET34", "No common shares were repurchased")
need("ET39", "In 2011, 8.3 million common shares were repurchased under the 2007 Program in the open market at a total cost of $343.")
need("ET47", "In 2012 and 2011, no ordinary or common shares were repurchased under the 2011 Program.")
BUY = {"ET29": "no common shares repurchased in 2009", "ET34": "no common shares repurchased in 2010", "ET39": "$343M of common shares repurchased in 2011", "ET47": "no ordinary or common shares repurchased in 2012"}
CLOUD = {}
for sid, fyl in (("ET39", "FY2011"), ("ET47", "FY2012")):
    assert not re.search(r"\bcloud\b", TXT[load(sid)], re.I), (sid, "cloud")
    q = next(x for x in re.findall(r"[^.|]*IT data center electronics\.", TXT[sid]))
    CLOUD[sid] = {"CLOUD": f"is not applied: the {fyl} 10-K does not mention the cloud, and what it sells to data centers is power equipment, '{need(sid, q[q.index('to store, power'):]).rstrip('.')}'"}
VINT = []
for sid, y in TEN_K.items():
    assert not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
    T = TEN[sid]
    names = S4 if sid == "ET47" else S3
    ws = [need(sid, x).rstrip(".") for x in (WHY[sid][0], COMP, WHY[sid][1])]
    i = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(r"Electrical Americas \| \d,\d+ \| \d,\d+ \| \d,\d+", norm(l)) and num(l.split("|")[1]) > 3000)
    gr = {x: get((sid, i), re.escape(x), 3 if x != "Cooper" else 1, None, 9) for x in names}
    gr = {x: v if len(v) == 3 else v + [0.0, 0.0] for x, v in gr.items()}
    assert all(sum(v[i] for v in gr.values()) == T[y - i]["sales"] for i in range(3)), (sid, "segments", gr)
    z = STM[sid][y]
    v = {"published": pub(sid), "doc": SRC[sid][3], "sources": [sid], "fy_label": f"FY{y % 100:02d}", "company": "Eaton Corporation" if y < 2012 else "Eaton Corporation plc", "exchange": "NYSE", "symbol": "ETN",
         "business_line": LINE[sid], "eps_normalized": {str(x): T[x]["eps"] for x in range(y - 9, y + 1)}, "revenue_usd_b": {str(x): r4(T[x]["sales"] / 1000) for x in range(y - 9, y + 1)},
         "diluted_shares_m": {str(x): T[x]["sh"] for x in range(y - 9, y + 1)},
         "normalization": f"GAAP diluted EPS from continuing operations, the ten-year summary of the FY{y} 10-K; charges to integrate acquired businesses, booked in every year read, stay in" + (", and so do 2012's transaction costs for Cooper" if y == 2012 else ""),
         "pe_window_start": None, "one_off_test": {k: v for k, v in sorted(ONE_OFF.items()) if y - 9 <= int(k) <= y},
         "prev_fy_sales_growth": pct(T[y - 1]["sales"], T[y]["sales"]), "prev_fy_op_margin": round(m(z["op"], z["sales"]), 2), "prev_fy_pretax_margin": round(m(z["pt"], z["sales"]), 2),
         "prev_fy_pretax_margin_note": f"income before income taxes, ${z['pt']:,.0f}M on ${z['sales']:,.0f}M of net sales",
         "tax_rate": r4(z["tax"] / z["pt"]), "tax_note": f"{'-' if z['tax'] < 0 else ''}${abs(z['tax']):,.0f}M on the same income ({sid})", "buyback_note": BUY[sid],
         "groups": [[x, v[0], gro(v)] for x, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment net sales, $M ({sid})",
         "why": f"DURABLE: the FY{y} 10-K does not call its business cyclical. The business: '{ws[0]}'; '{ws[1]}' (the Electrical segments); the risk: '{ws[2]}'"}
    if sid == "ET34":
        v["split_basis"] = SPLIT2
    if sid in CLOUD:
        v["theme_reads"] = CLOUD[sid]
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        k = 2 if v.get("split_basis") else 1
        assert v["revenue_usd_b"][str(a["fy"])] == a["revenue_usd_b"] and abs(v["eps_normalized"][str(a["fy"])] - a["eps_normalized"] / k) < 1e-9 and abs(v["diluted_shares_m"][str(a["fy"])] - a["diluted_shares_m"] * k) < 0.11, p["quarter"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]
# the 8-K of 2013-09-06 repeats the FY2012 statements on the segments reported from the first quarter of 2013: a vintage from its own day, which moves
# the segment lines only
i = next(i for i, l in enumerate(ROWS[load("ET50")]) if re.fullmatch(r"Electrical Products \| \d,\d+ \| \d,\d+ \| \d,\d+", norm(l)))
gr = {x: get(("ET50", i), re.escape(x), 3, None, 8) for x in S5}
assert all(sum(v[j] for v in gr.values()) == TEN["ET47"][2012 - j]["sales"] for j in range(3)), gr
for lab in (r"Diluted \| 3\.46 \| 3\.93 \| 2\.73", r"Diluted \| 350\.9 \| 342\.8 \| 339\.5"):
    assert any(re.fullmatch(lab, norm(l)) and need("ET50", l) for l in ROWS["ET50"]), lab
VINT.append({**VINT[-1], "published": pub("ET50"), "doc": SRC["ET50"][3], "sources": ["ET47", "ET50"], "business_line": LINE["ET50"],
             "groups": [[x, v[0], gro(v)] for x, v in gr.items()], "groups_basis": "FY12 segment net sales, $M (ET50)"})

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's on the 10-K's share basis ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31"), ("07-01", "09-30"), ("04-01", "06-30"), ("01-01", "03-31")]
for sid, y in TEN_K.items():
    ln = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Market price per (common|ordinary) share", l)][0]
    v = {w: get((sid, ln), w, 8, None, 5) for w in ("High", "Low")}
    for i in range(8):
        yy, (a, b) = y - i // 4, Q_[i % 4]
        ds_ = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
        px = lambda d, j: PX[d][j] / (2 if sid != "ET29" and d < SPLIT2 else 1)
        for x, j, f in ((v["High"][i], 0, max), (v["Low"][i], 1, min)):
            pc += 1
            w = f(px(d, 2 if yy == 2008 else j) for d in ds_)         # 2008's are closing prices (the FY2008 10-K), trading prices from 2009
            if abs(x / w - 1) > 0.002:
                off_.append((sid, yy, 4 - i % 4, round(x, 2), round(w, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 64 and not off_

sheet["sources"].update(SOURCES)
for k, v in (("history_vintages", VINT), ("prints", out), ("guides", GUIDES), ("notes", NOTES), ("dividends", DIV), ("company_names", NAMES), ("splits", SPLITS)):
    sheet[k] += v
assert all(RANGE_START <= x["published"] <= RANGE_END for k, v in (("a", VINT), ("b", out), ("c", GUIDES), ("d", NOTES), ("e", DIV), ("f", NAMES), ("g", SPLITS)) for x in v)
if "--check" in sys.argv:
    cur = json.load(open(OUT, encoding="utf-8"))
    cut = {**cur, "sources": {k: v for k, v in cur["sources"].items() if v["published"] <= RANGE_END}, **{k: [x for x in cur[k] if x["published"] <= RANGE_END] for k in LISTS}}
    same = cut == json.loads(json.dumps(sheet))
    print("fact sheet to", RANGE_END, "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_etn_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
