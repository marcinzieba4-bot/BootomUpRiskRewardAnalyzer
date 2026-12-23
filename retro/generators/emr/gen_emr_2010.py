#!/usr/bin/env python3
"""
Extend retro/facts/EMR.json (Emerson Electric Co., NYSE: EMR, CIK 32604) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "EMR 2010-2013"). The readers and the older 10-Ks' tables are gen_emr.py's own code, taken from its source.

    (gen_emr.py's downloads into DIR first: the ten-year histories reach back to FY2001)
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2010-03-01 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/emr/gen_emr_2010.py DIR       # -> retro/facts/EMR.json, DIR/checklist_emr_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_emr_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_emr.py writes. To rebuild from
nothing, run gen_emr.py, then this file. Every figure is read from its own row by label. Asserted: the segments less eliminations add to net
sales; the lines of each statement add to pre-tax earnings; each year-ago quarter equals that quarter's own release, except where the motors
businesses left (fiscal 2010, from its fourth quarter's release on); the quarters add to the year; the margins equal the ones the releases print;
each full year agrees between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

Goodwill impairments. EPS is the company's own figure without them where its release gives one (the ACN rule): Q4 FY12, Q3 FY13, Q4 FY13, FY12 and
FY13. The pre-tax margin of those periods is taken before the impairment, a line of its own in the statement; raw 'pt' stays as reported.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_emr.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "2599837f3586963bfe2c0a5860c369556e4c60b2ff9b85d839e54af1a2eda552"
exec(compile(_part("import datetime as dt", "FILE, TXT, ROWS, CHECK"), os.path.join(HERE, "gen_emr.py"), "exec"))
OLD = set(SRC)
R8 = "results (8-K)"
NEW = {
    "EM29": ("0001144204-10-004808", "eightk", f"Q1 FY2010 {R8}", "the Q1 FY2010 print and the FY2010 guide; December 2009 orders; Avocent completed"),
    "EM30": ("0000950138-10-000316", "eightk", f"Q2 FY2010 {R8}", "the Q2 FY2010 print and the FY2010 guide; March 2010 orders"),
    "EM31": ("0001144204-10-024596", "tenq", "Q2 FY2010 Form 10-Q", "the proposal to buy Chloride (display only)"),
    "EM32": ("0001144204-10-028962", "eightk", "FY2010 outlook slides (8-K)", "the FY2010 guide"),
    "EM33": ("0001144204-10-040779", "eightk", f"Q3 FY2010 {R8}", "the Q3 FY2010 print and the FY2010 guide; June 2010 orders"),
    "EM34": ("0001144204-10-041096", "tenq", "Q3 FY2010 Form 10-Q", "the FY2010 underlying sales outlook"),
    "EM35": ("0001144204-10-048691", "eightk", "Chloride and the pending divestitures (8-K)", "Chloride completed; two sales pending (display only)"),
    "EM36": ("0001144204-10-056777", "eightk", f"Q4 and full-year FY2010 {R8}", "the Q4 FY2010 print, the FY2010 figures, FY2009 without the motors businesses and the FY2011 guide"),
    "EM37": ("0001144204-10-063258", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: FY2006-FY2010; the business and risk sentences; the FY2011 outlook; the $0.345 dividend"),
    "EM38": ("0001144204-11-005115", "eightk", f"Q1 FY2011 {R8}", "the Q1 FY2011 print and the FY2011 guide"),
    "EM39": ("0001144204-11-025635", "eightk", f"Q2 FY2011 {R8}", "the Q2 FY2011 print and the FY2011 guide"),
    "EM40": ("0001144204-11-043261", "eightk", f"Q3 FY2011 {R8}", "the Q3 FY2011 print and the FY2011 guide"),
    "EM41": ("0001144204-11-060418", "eightk", f"Q4 and full-year FY2011 {R8}", "the Q4 FY2011 print, the FY2011 figures, the FY2012 guide and the $0.40 dividend"),
    "EM42": ("0001144204-11-066373", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: FY2007-FY2011; the business and risk sentences; the FY2012 outlook"),
    "EM43": ("0001144204-12-006233", "eightk", f"Q1 FY2012 {R8}", "the Q1 FY2012 print and the FY2012 guide"),
    "EM44": ("0001144204-12-025137", "eightk", f"Q2 FY2012 {R8}", "the Q2 FY2012 print and the FY2012 guide"),
    "EM45": ("0001144204-12-043187", "eightk", f"Q3 FY2012 {R8}", "the Q3 FY2012 print and the FY2012 guide"),
    "EM46": ("0001144204-12-059592", "eightk", f"Q4 and full-year FY2012 {R8}", "the Q4 FY2012 print, the FY2012 figures, the FY2013 guide and the $0.41 dividend"),
    "EM47": ("0000032604-12-000012", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: FY2008-FY2012; the business and risk sentences; the FY2013 outlook"),
    "EM48": ("0001144204-13-005942", "eightk", f"Q1 FY2013 {R8}", "the Q1 FY2013 print and the FY2013 guide"),
    "EM49": ("0000032604-13-000013", "eightk", f"Q2 FY2013 {R8}", "the Q2 FY2013 print and the FY2013 guide"),
    "EM50": ("0000032604-13-000028", "eightk", f"Q3 FY2013 {R8}", "the Q3 FY2013 print and the FY2013 guide; the agreed sale of the embedded computing and power business"),
    "EM51": ("0000032604-13-000040", "eightk", f"Q4 and full-year FY2013 {R8}", "the Q4 FY2013 print, the FY2013 figures, the FY2014 guide and the $0.43 dividend"),
    "EM52": ("0000032604-13-000044", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage: FY2009-FY2013; the business and risk sentences; the FY2014 outlook"),
}
# the monthly order 8-Ks (item 7.01); three months come in the main document of a results 8-K
ORD = """2010-01 0001144204-10-009590|2010-02 0000950138-10-000190|2010-04 0000950138-10-000360|2010-05 0000950138-10-000467|2010-07 0001144204-10-046314
2010-08 0000950138-10-000588|2010-09 0000950138-10-000695|2010-10 0000950138-10-000769|2010-11 0000950138-10-000786|2010-12 0000950138-11-000038
2011-01 0001144204-11-009987|2011-02 0000950138-11-000151|2011-03 0000950138-11-000247|2011-04 0000950138-11-000313|2011-05 0000950138-11-000406
2011-06 0000950138-11-000421|2011-07 0000950138-11-000462|2011-08 0000950138-11-000494|2011-09 0000950138-11-000557|2011-10 0000950138-11-000657
2011-11 0001144204-11-070856|2011-12 0000950138-12-000021|2012-01 0000950138-12-000160|2012-02 0001144204-12-016253|2012-03 0000950138-12-000238
2012-04 0000950138-12-000293|2012-05 0000950138-12-000321|2012-06 0000950138-12-000348|2012-07 0000950138-12-000405|2012-08 0001144204-12-052737
2012-09 0000950138-12-000503|2012-10 0000950138-12-000551|2012-11 0000950138-12-000595|2012-12 0001144204-13-003234|2013-01 0000032604-13-000005
2013-02 0000032604-13-000007|2013-03 0000032604-13-000011|2013-04 0000032604-13-000018|2013-05 0000032604-13-000020|2013-06 0000032604-13-000025
2013-07 0000032604-13-000034|2013-08 0000032604-13-000036|2013-09 0000032604-13-000038|2013-10 0000032604-13-000046|2013-11 0000032604-13-000048"""
MON = lambda ym: dt.date.fromisoformat(ym + "-01").strftime("%B %Y")
GUIDE_MONTHS = {"2010-11", "2011-11", "2011-12", "2012-05", "2012-08", "2013-03"}      # these 8-Ks also state the year's guide in numbers
ORDERS_NEW, EMO = [("EM29m", "2009-12"), ("EM30m", "2010-03"), ("EM33m", "2010-06")], {}
for i, x in enumerate(ORD.replace("\n", "|").split("|")):
    ym, acc = x.split()
    sid = EMO[ym] = f"EMO{18 + i}"
    NEW[sid] = (acc, "eightk", f"{MON(ym)} orders (8-K)", "trailing three-month orders (display only)" + ("; the year's guide" if ym in GUIDE_MONTHS else ""))
    ORDERS_NEW.append((sid, ym))
SRC.update(NEW)
exec(compile(_part("FILE, TXT, ROWS, CHECK", "# one-off test"), os.path.join(HERE, "gen_emr.py"), "exec"))
CHECK.clear()
_load = load


def load(doc):
    """gen_emr.py's reader, and id + 'm' for the main document of an 8-K whose release is an exhibit; EM30's release is an exhibit 99, not 99.1."""
    if doc in TXT or not (doc.endswith("m") or doc == "EM30"):
        return _load(doc)
    fs = [f for f in glob.glob(os.path.join(DIR, "eightk", SRC[doc.rstrip("m")][0], "8-K__*" if doc.endswith("m") else "EX-99__*")) if not f.endswith(".htm")]
    assert len(fs) == 1, (doc, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[doc], TXT[doc], ROWS[doc] = fs[0], norm(t), t.splitlines()
    return doc


# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_emr.py's sheet"
assert {k: v for k, v in SOURCES.items() if k in OLD} == sheet["sources"]
assert all(RANGE_START <= pub(k) <= RANGE_END for k in NEW)
sheet["sources"] = SOURCES
seen = [pub(s) for s in NEW if not s.startswith("EMO")]
assert seen == sorted(seen)

# ── the 10-Ks: Item 6, average diluted shares, statements ──
NK = {"EM37": 2010, "EM42": 2011, "EM47": 2012, "EM52": 2013}
STAT = r"^Net sales \| [\d,]+ \| [\d,]+ \| [\d,]+$"
STM = {}
for sid, last in NK.items():
    s = sec(sid, r"^(?:Item 6\.|ITEM 6 -) (?i:Selected Financial Data)", 0, r"^(?:Item 7\.|ITEM 7 -)")
    sales, eps = row(s, "Net sales", 5), row(s, "Diluted earnings per common share from continuing operations", 5)
    FIVE[sid] = {last - 4 + i: dict(sales=sales[i], eps=eps[i]) for i in range(5)}
    SH[sid] = dict(zip(range(last - 2, last + 1), row(sec(sid + "x", r"^Basic earnings per common share consider only"), "Diluted shares outstanding", 3)))
    s = sec(sid + "x", STAT)
    s = (s[0], s[1], s[1] + 16)
    g = lambda lab: row(s, lab, 3)
    d = {k: g(v) for k, v in dict(sales="Net sales", cogs="Cost of sales", sga="Selling, general and administrative expenses", oth="Other deductions, net", int=r"Interest expense, net.*",
                                  pt="Earnings from continuing operations before income taxes", tax="Income taxes").items()}
    d["imp"] = g("Goodwill impairment") if last >= 2012 else [0, 0, 0]
    for i in range(3):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["imp"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (sid, i)
        STM.setdefault(sid, {})[last - 2 + i] = {k: v[i] for k, v in d.items()}
TEN_K.update(NK)
ORDER[:0] = list(NK)[::-1]
SHORD[:0] = list(NK)[::-1]
WI, WC = "without the goodwill impairment", "without the goodwill impairments and the tax on repatriated cash"
CO[2012], CO[2013] = ("EM46", 3.39, WI), ("EM51", 3.54, WC)
need("EM46", "Normalized earnings per share of $3.39, excluding $0.72 impairment charge")
need("EM46", "Normalized Earnings Per Share* | 1.04 | 1.11 | 3.30 | 3.39")
need("EM51", "Earnings per share of $3.54 excluding impairment and income tax repatriation charges; reported earnings per share of $2.76")
need("EM51", "Earnings per share excl. charges* | 3.39 | 3.54 | 4%")
need("EM52x", "goodwill impairment and income tax charges totaling $508 or $0.70 per share in the third quarter of 2013, goodwill impairment and income tax charges totaling $58 or $0.08 per share in the fourth quarter of 2013")
need("EM47x", "requiring a noncash goodwill impairment charge of $592 million ($528 million after-tax, or $0.72 per share)")
# one-off test (the AAPL FY2002 rule and its mirror) on every year kept or restated: items after tax against the year's income from continuing operations
ONE_OFF = {k: (v["source"], v["item_m"], v["income_m"], v["note"]) for k, v in sheet["history_vintages"][-1]["one_off_test"].items()}
ONE_OFF["2012"] = ("EM47", -528, 1968, "the goodwill impairment, after tax")
ONE_OFF["2013"] = ("EM52", -566, 2004, "the goodwill impairments and the tax on repatriated cash, after tax")
for y, (_, c, i, _) in ONE_OFF.items():
    assert 0.5 < i / (i - c) < 2, y

# ── prints ──
SEG = lambda tools: ["Process Management", "Industrial Automation", "Network Power", "Climate Technologies", tools]
AT, TS, CR = SEG("Appliance and Tools"), SEG("Tools and Storage"), SEG("Commercial & Residential Solutions")
# quarter, source, segments, underlying growth and its sentence, the release's sentence on its markets or on what comes next
PRINTS = [
    ("Q1 FY10", "EM29", AT, -13, "Underlying sales in the quarter declined 13 percent",
     "To successfully manage through the uncertain -more- Page Two economic conditions that remain in most of our markets, we are focused on accelerating new product programs, investing in emerging markets, and making strategic acquisitions in our core and adjacent markets."),
    ("Q2 FY10", "EM30", AT, -6, "For the quarter, underlying sales declined 6 percent", "We believe that industrial markets around the world have bottomed and are beginning to recover"),
    ("Q3 FY10", "EM33", AT, 7, "Underlying sales increased 7 percent", "“Global markets continue to recover, at a slower pace than previous economic cycles, but in-line with our expectations."),
    ("Q4 FY10", "EM36", TS, 12, "Underlying sales in the quarter increased 12 percent", "“Our fourth quarter results reflect continued strengthening in the global economy and improved demand for Emerson’s products"),
    ("Q1 FY11", "EM38", TS, 11, "Underlying sales increased 11 percent in the quarter", "“Emerson performed well in the first quarter as economies around the world continued to recover"),
    ("Q2 FY11", "EM39", TS, 14, "Underlying sales increased 14 percent", "The global economy is growing and our proven business strategy will again drive us through these complexities and uncertainties."),
    ("Q3 FY11", "EM40", TS, 10, "Underlying sales increased 10 percent", "The industrial-led recovery will continue, although the pace and momentum have slowed, with a weakening trend in general business conditions in the U.S. and Europe in June and July and confidence within the business community dampening."),
    ("Q4 FY11", "EM41", TS, 9, "Underlying sales remained strong and increased 9 percent", "We do not expect another U.S. recession, but instead anticipate slow, uneven growth."),
    ("Q1 FY12", "EM43", TS, -4, "Underlying sales also declined 4 percent", "The good news is that most of these -more- Page 2 challenges are temporary, and our businesses and end markets remain fundamentally solid."),
    ("Q2 FY12", "EM44", CR, 2, "Underlying sales increased 2 percent", "Underlying growth will accelerate in the second half, but Europe and China will not improve to the degree we expected 90 days ago."),
    ("Q3 FY12", "EM45", CR, 6, "Underlying sales grew 6 percent", "Economies around the world are slowing as uncertainty builds and visibility deteriorates, resulting in many consumers and businesses becoming less confident."),
    ("Q4 FY12", "EM46", CR, 5, "Underlying sales grew 5 percent", "Orders have slowed as near-term business investment has become more cautious and market visibility has deteriorated due to economic uncertainty in the U.S., China and Europe."),
    ("Q1 FY13", "EM48", CR, 6, "Underlying sales grew 6 percent", "Business investment remains slow and cautious globally, particularly in Europe, but there have been indications of thawing demand in certain markets."),
    ("Q2 FY13", "EM49", CR, 2, "Underlying sales grew 2 percent", "There is no clear catalyst to improve global economic growth over the next six to nine months."),
    ("Q3 FY13", "EM50", CR, -1, "Underlying sales declined 1 percent", "Business investment remains cautious but appears to be improving, supported by orders growth resuming in June after being down since February."),
    ("Q4 FY13", "EM51", CR, 1, "Underlying sales grew 1 percent", "Global economic indicators remain mixed and uncertain, but momentum appears to be on a slightly favorable trend."),
]
# EPS of the quarter and of the year-ago one as the company states them without the charges, the row that prints them, and the words for the model
WITHOUT = {
    "Q4 FY12": (1.11, 1.04, "Normalized Earnings Per Share* | 1.04 | 1.11 | 3.30 | 3.39",
                "EPS as the company states it without the $592M goodwill impairment ($0.39 reported; the year-ago $1.04 is without a $19M one and holds $0.03 of a divested business), and the pre-tax margins before them"),
    "Q3 FY13": (0.97, 1.04, "Third quarter earnings per share including and excluding these charges were $0.27 and $0.97, respectively.",
                "EPS as the company states it without the $503M goodwill impairment and a $33M tax charge ($0.27 reported), and the pre-tax margin before the impairment"),
    "Q4 FY13": (1.18, 1.11, "Earnings per share excl. charges* | 1.11 | 1.18 | 6%",
                "EPS as the company states it without a $25M goodwill impairment and a $37M tax charge ($1.10 reported; the year-ago $1.11 is without a $592M impairment), and the pre-tax margins before the impairments")}
QEND = {1: "December 31", 2: "March 31", 3: "June 30", 4: "September 30"}
SPAN = {1: "three", 2: "six", 3: "nine", 4: "twelve"}
m = lambda x, s: x / s * 100


def statement(doc, nth):
    """The nth table of operating results of a release: this period first, then the year-ago one."""
    s = sec(doc, r"^Net [Ss]ales \| [\d,]+ \| [\d,]+ \| ", nth)
    s = (s[0], s[1], s[1] + 34)
    g = lambda lab, after=None: row(s, lab, 2, after)[::-1]
    d = dict(sales=g("Net [Ss]ales"), cogs=g("Cost of sales"), sga=g("SG&A expenses"), oth=g("Other deductions, net"), int=g("Interest expense, net"),
             pt=g(r"(?:Earnings from continuing operations before income taxes|Earnings before income taxes|income taxes)"), tax=g("Income taxes"),
             sh=g(r"Diluted (?:avg\.|average) shares outstanding"))
    lines = [norm(l) for l in ROWS[doc][s[1]:s[1] + 16]]
    d["imp"] = g(r"Goodwill impairment\*?") if any(l.startswith("Goodwill impairment") for l in lines) else [0.0, 0.0]
    per = [norm(l) for l in ROWS[doc][s[1]:s[2]] if norm(l).startswith("Diluted earnings per ")]
    d["eps"] = g("Earnings from continuing operations", r"^Diluted earnings per share") if per[0].startswith("Diluted earnings per share") else g("Diluted earnings per common share")
    for i in (0, 1):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["imp"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (doc, nth, i)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] for i in (0, 1)]
    return d


def segments(doc, nth, names):
    s = sec(doc, r"^Process Management \| (?:\$ )?[\d,]+ \| (?:\$ )?[\d,]+$", nth)
    s = (s[0], s[1], s[1] + 9)
    return {n: row(s, re.escape(n), 2)[::-1] for n in names}, row(s, "Eliminations", 2)[::-1]


out, by = [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid, names, und, uq, outlook in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    d = statement(sid, 0)
    sg, el = segments(sid, 0, names)
    assert all(abs(sum(v[i] for v in sg.values()) + el[i] - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments")
    need(sid, uq), need(sid, outlook)
    outlook = re.sub(r" -more- Page (?:Two|2) ", " ", outlook)
    od = sec(sid, r"^Other deductions, net$")
    rat, gains = row(od, "Rationalization of operations", 2)[::-1], [f"${abs(x):.0f}M" if x <= 0 else f"a ${x:.0f}M loss" for x in row(od, r"(?:Gains(?:, net)?|\(Gains\)/losses, net)", 2)[::-1]]
    b = sec(sid, r"^CONSOLIDATED BALANCE SHEETS$")
    cash, std, ltd = (row(b, x, 2)[1] for x in ("Cash and equivalents", "(?:Short-term borrowings and current )?maturities of long-term debt", "Long-term debt"))
    cf = sec(sid, r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS?$")
    cx, bb = (abs(row(cf, x, 2)[1]) for x in ("Capital expenditures", "Purchases of treasury stock"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["underlying_pct"] = und
    note, imp = "", [0.0, 0.0]
    if qn in WITHOUT:
        e, e0, quote, note = WITHOUT[qn]
        need(sid, quote)
        raw.update(eps=e, eps_prior=e0, impairment=d["imp"][0], impairment_prior=d["imp"][1])
        imp, note = d["imp"], "; " + note
    else:
        assert d["imp"] == [0.0, 0.0], (qn, "an impairment with no encoding")
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i] + imp[i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "underlying_pct": und, "underlying_quote": uq,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": raw["eps"], "eps_q_prior": raw["eps_prior"], "eps_pct": pct(raw["eps_prior"], raw["eps"]),
         "segments_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in sg.items()),
         "items_note": f"rationalization of operations ${rat[0]:.0f}M vs ${rat[1]:.0f}M; gains in other deductions {gains[0]} vs {gains[1]}{note}",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + ltd - cash, "net_debt_date": f"{QEND[q]}, {fy - (q == 1)}",
         "capex_note": f"${cx:,.0f}M in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}", "buyback_note": f"${bb:,.0f}M of shares bought in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "outlook": outlook, "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by[f"Q{q} FY{(fy - 1) % 100:02d}"]
    if qn not in ("Q4 FY10", "Q1 FY11", "Q2 FY11", "Q3 FY11"):       # those year-ago quarters are without the motors businesses
        nci = 0                                                     # from fiscal 2010 pre-tax earnings are before noncontrolling interests: the year-ago figure too
        if fy == 2010:
            t = sec(sid, r"^Net [Ss]ales \| [\d,]+ \| [\d,]+ \| ")
            nci = row((t[0], t[1], t[1] + 20), r"Less: [Nn]oncontrolling interests in earnings of subsidiaries", 2)[0]
        assert ago["raw"]["sales"] == d["sales"][1] and abs(ago["raw"]["pt"] + nci - d["pt"][1]) <= (2 if nci else 0) and (qn == "Q4 FY12" or ago["eps_q"] == raw["eps_prior"]), (qn, "year-ago")
    if q == 4:
        a = statement(sid, 1)
        ag, ae = segments(sid, 3, names)
        assert all(abs(sum(v[i] for v in ag.values()) + ae[i] - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        im = a["imp"][0] if fy in CO else 0.0
        extra, tax, tn = {}, a["tax"][0], f"${a['tax'][0]:,.0f}M on the same earnings"
        if fy == 2012:                                              # the impairment is $592M before tax and $528M after
            tax += 592 - 528
            tn = f"${tax:,.0f}M on the same earnings: ${a['tax'][0]:,.0f}M and the $64M of tax the impairment saved"
        if fy == 2013:                                              # Q3: $503M before tax, $475M after, and $33M of tax; Q4: $37M of tax and $25M before tax
            tax += (503 - 475) - 33 - 37
            tn = f"${tax:,.0f}M on the same earnings: ${a['tax'][0]:,.0f}M, less $70M of tax charges, plus the $28M of tax the third quarter's impairment saved"
        if fy in CO:
            extra = {"eps_gaap": a["eps"][0], "eps_basis": CO[fy][2]}
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": CO[fy][1] if fy in CO else a["eps"][0], **extra, "revenue_usd_b": r4(a["sales"][0] / 1000),
                          "diluted_shares_m": a["sh"][0], "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0] + im, a["sales"][0]), 2),
                          "pretax_margin_note": f"earnings from continuing operations before income taxes{' and goodwill impairment' if im else ''}, ${a['pt'][0] + im:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(tax / (a["pt"][0] + im)), "tax_note": tn,
                          "groups": [[n, v[0], pct(v[1], v[0])] for n, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment sales before eliminations, $M ({sid})"}
        parts = [by[f"Q{i} FY{fy % 100:02d}"]["raw"] for i in (1, 2, 3)] + [raw]
        if fy > 2010:
            assert all(abs(sum(x[k] for x in parts) - a[k][0]) <= 2 for k in ("sales", "cogs", "sga", "pt")), (qn, "the quarters add to the year")
    if qn == "Q4 FY11":                                             # fiscal 2010 on its last basis: the year-ago columns of fiscal 2011's releases
        prior = [by[f"Q{i} FY11"]["raw"] for i in (1, 2, 3)] + [raw]
        assert all(abs(sum(x[k + "_prior"] for x in prior) - a[k][1]) <= 2 for k in ("sales", "cogs", "sga", "pt")), "the recast quarters add to fiscal 2010"
    by[qn] = p
    out.append(p)
# the operating and pre-tax margins the releases print, one decimal
for qn, a, b in (("Q1 FY10", 14.8, 11.7), ("Q2 FY10", 15.0, 11.9), ("Q3 FY10", 18.0, 15.7), ("Q4 FY10", 17.4, 14.3), ("Q1 FY11", 15.4, 12.9), ("Q2 FY11", 16.9, 14.2), ("Q3 FY11", 18.1, 15.8),
                 ("Q4 FY11", 19.1, 16.7), ("Q1 FY12", 13.2, 10.4), ("Q2 FY12", 16.5, 13.8), ("Q3 FY12", 19.9, 17.8), ("Q4 FY12", 20.4, None), ("Q1 FY13", None, 12.1), ("Q2 FY13", None, 13.9)):
    assert (a is None or abs(by[qn]["op_margin"] - a) < 0.0551) and (b is None or abs(by[qn]["pt_margin"] - b) < 0.0551), (qn, by[qn]["op_margin"], by[qn]["pt_margin"])
sheet["prints"] += out

# ── a recast between two 10-Ks: FY2009 without the motors businesses, from the Q4 FY2010 release ──
a = statement("EM36", 1)
sheet["recasts"].append({"published": pub("EM36"), "source": "EM36", "fy": 2009, "eps_normalized": a["eps"][1], "revenue_usd_b": r4(a["sales"][1] / 1000),
                         "note": f"2009 ${a['eps'][1]:.2f} without the appliance motors and U.S. commercial and industrial motors businesses, from the Q4 FY2010 release"})
need("EM36", "a negative $0.05 impact from the reclassification of the appliance motors and U.S. commercial and industrial motors businesses (“Motors”) to discontinued operations")
assert (a["eps"][1], a["sales"][1]) == (FIVE["EM37"][2009]["eps"], FIVE["EM37"][2009]["sales"]) and SH["EM37"][2009] == SH["EM28"][2009] == a["sh"][1], "FY2009 recast against the FY2010 10-K"


# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


def base(sid, y, imp=False):
    d = STM[sid][y]
    o = d["pt"] + d["int"] + d["imp"] if imp else d["sales"] - d["cogs"] - d["sga"]
    return [round(m(o, d["sales"]), 2), f"FY{y % 100:02d}'s{' without the goodwill impairment' if imp else ''}, ${o:,.0f}M on ${d['sales']:,.0f}M"]


o9 = {k: row(sec("EM28x", STAT), v, 3)[2] for k, v in dict(sales="Net sales", cogs="Cost of sales", sga="Selling, general and administrative expenses").items()}
STM["EM28"] = {2009: o9}
B09, B10, B11, B12 = base("EM28", 2009), base("EM37", 2010), base("EM42", 2011), base("EM47", 2012, True)
assert [round(b[0], 1) for b in (B09, B10, B11, B12)] == [15.1, 16.7, 17.5, 16.1]
need("EM36", "Operating Profit Margin % (Non-GAAP) | 15.6% | 16.7%"), need("EM41", "Operating Profit Margin % (Non-GAAP) | 17.4% | 19.1% | 16.7% | 17.5%")
growth = lambda lo, hi, b: [r4(b * (1 + lo / 100)), r4(b * (1 + hi / 100))]
FYE, CTO, EBIT = "full-year earnings per share", "continuing operations", "EBIT margin without the goodwill impairment"
WO = "the company's figure without the charges"
G12 = dict(eps_guide=growth(8, 12, 3.24), eps_note="8 to 12 percent above FY11's $3.24 from continuing operations", underlying=[5, 7], reported=[4, 6], op_margin=[18, 18], op_margin_base=B11)
E13, S13 = dict(op_margin=[16.2, 16.3], op_margin_base=B12, margin_name=EBIT), dict(op_margin=[B12[0]] * 2, op_margin_base=B12, margin_name=EBIT)
GUIDES = [
    guide("EM29", 2010, "Q1 FY10 release", ["Emerson expects full year earnings per share in the range of $2.20 to $2.40, which includes the impact of the Avocent acquisition. This estimate is based on an anticipated underlying sales decline in the range of negative 3 percent to negative 6 percent.",
          "resulting in reported sales which are flat to up 3 percent, or $20.9 to $21.5 billion. Operating profit margin and pretax margin are expected to be in the range of 15.1 to 15.6 percent and 11.7 to 12.3 percent respectively."],
          eps_guide=[2.20, 2.40], eps_note=FYE, underlying=[-6, -3], reported=[0, 3], op_margin=[15.1, 15.6], op_margin_base=B09),
    guide("EM30", 2010, "Q2 FY10 release", ["Emerson now expects full year earnings per share in the range of $2.40 to $2.55. This estimate is based on anticipated underlying sales that are flat to down 3 percent.",
          "resulting in net sales that are up 2 percent to 5 percent, or $21.3 to $21.9 billion. Operating profit margin and pretax margin are expected to be in the range of 15.7 to 16.0 percent and 12.5 to 12.8 percent, respectively."],
          eps_guide=[2.40, 2.55], eps_note=FYE, underlying=[-3, 0], reported=[2, 5], op_margin=[15.7, 16.0], op_margin_base=B09),
    guide("EM32", 2010, "8-K of 2010-05-19", ["$2.40 to $2.60", "~15.7-16.1%", "(3%)-0%", "+2% to +5%"],
          eps_guide=[2.40, 2.60], eps_note=FYE, underlying=[-3, 0], reported=[2, 5], op_margin=[15.7, 16.1], op_margin_base=B09),
    guide("EM33", 2010, "Q3 FY10 release", ["Emerson now expects full year earnings per share in the range of $2.60 to $2.70. This does not include any impact from the recently announced offer to purchase Chloride Group PLC or any potential divestitures of LANDesk or our North American motors and controls businesses.",
          "For the year, underlying sales are expected to be approximately flat.", "resulting in net sales that are up approximately 4 to 5 percent. Operating profit margin and pretax margin are expected to be in the range of 16.2 to 16.5 percent and 13.3 to 13.7 percent, respectively."],
          eps_guide=[2.60, 2.70], eps_note=FYE, underlying=[0, 0], reported=[4, 5], op_margin=[16.2, 16.5], op_margin_base=B09),
    guide("EM34", 2010, "Q3 FY10 10-Q", ["Underlying sales are expected to be flat to negative 1 percent"], underlying=[-1, 0]),
    guide("EM36", 2011, "Q4 FY10 release", ["Underlying sales growth 7 to 10 percent", "Reported sales growth 12 to 15 percent", "Operating profit margin in the range of 17.2 to 17.5 percent"],
          underlying=[7, 10], reported=[12, 15], op_margin=[17.2, 17.5], op_margin_base=B10),
    guide("EM37", 2011, "FY2010 10-K", ["Underlying sales for fiscal year 2011 are expected to increase in the range of positive 7 percent to 10 percent", "Net sales for the year are forecast to be in the range of positive 12 percent to 15 percent compared with 2010 sales of $21 billion.",
          "The Company also expects operating profit margin in the range of 17.2 percent to 17.5 percent"], underlying=[7, 10], reported=[12, 15], op_margin=[17.2, 17.5], op_margin_base=B10),
    guide(EMO["2010-11"], 2011, "8-K of 2010-12-17", ["Underlying sales growth 7 to 10 percent", "Reported sales growth 12 to 15 percent", "Operating profit margin in the range of 17.2 to 17.5 percent"],
          underlying=[7, 10], reported=[12, 15], op_margin=[17.2, 17.5], op_margin_base=B10),
    guide("EM38", 2011, "Q1 FY11 release", ["Emerson expects full-year fiscal 2011 earnings per share in the range of $3.15 to $3.30, with earnings per share from continuing operations growth of 21 to 27 percent",
          "Reported sales are expected to be approximately $24 to $24.5 billion, an increase of 14 to 17 percent compared with fiscal year 2010 sales of $21.0 billion. Underlying sales are expected to grow 10 to 13 percent. Operating profit margin and pretax margin are expected to be in the range of 17.4 to 17.7 percent and 14.8 to 15.1 percent, respectively."],
          eps_guide=[3.15, 3.30], eps_note=CTO, underlying=[10, 13], reported=[14, 17], op_margin=[17.4, 17.7], op_margin_base=B10),
    guide("EM39", 2011, "Q2 FY11 release", ["Emerson expects underlying sales to increase 10 to 13 percent and now expects net sales to increase 15 to 18 percent. Earnings per share is expected to be in the range of $3.20 to $3.30 for fiscal 2011, representing earnings per share from continuing operations growth of 23 to 27 percent over last year."],
          eps_guide=[3.20, 3.30], eps_note=CTO, underlying=[10, 13], reported=[15, 18]),
    guide("EM40", 2011, "Q3 FY11 release", ["Emerson still expects earnings per share to be in the range of $3.20 to $3.30, underlying sales to increase 10 to 13 percent and net sales to increase 15 to 18 percent for fiscal 2011.",
          "Operating profit margin and pretax margin are expected to be in the range of 17.4 to 17.6 percent and 14.8 to 15.0 percent, respectively."],
          eps_guide=[3.20, 3.30], eps_note=CTO, underlying=[10, 13], reported=[15, 18], op_margin=[17.4, 17.6], op_margin_base=B10),
    guide("EM41", 2012, "Q4 FY11 release", ["Underlying sales and orders increasing 5 to 7 percent", "Reported sales growth of 4 to 6 percent", "Operating profit margin approximately 18 percent and pretax margin approximately 15.5 percent", "Earnings per share growth of 8 to 12 percent"], **G12),
    guide("EM42", 2012, "FY2011 10-K", ["Underlying sales for fiscal year 2012 are expected to increase in the range of 5 percent to 7 percent", "Net sales for the year are forecast to be in the range of positive 4 percent to 6 percent compared with 2011 sales of $24.2 billion.",
          "The Company also expects operating profit margin of approximately 18 percent", "Earnings per share growth is expected in the range of 8 percent to 12 percent."], **G12),
    guide(EMO["2011-11"], 2012, "8-K of 2011-12-21", ["Underlying sales* and orders up 5 to 7 percent", "Reported sales up 4 to 6 percent", "Operating profit margin* ~18 percent and pretax margin ~15.5 percent", "Earnings per share up 8 to 12 percent",
          "Sales are expected to be down 3 to 5 percent compared to the prior year quarter"], **G12),
    guide(EMO["2011-12"], 2012, "8-K of 2012-01-25", ["Expectations for underlying sales growth in 2012 remain at 5 to 7 percent."], underlying=[5, 7]),
    guide("EM43", 2012, "Q1 FY12 release", ["Underlying sales and orders growth 4 to 6 percent", "Reported sales growth 2 to 4 percent", "Operating profit margin approximately 18 percent, and pretax margin approximately 15.5 percent", "Earnings per share $3.45 to $3.60"],
          eps_guide=[3.45, 3.60], eps_note=FYE, underlying=[4, 6], reported=[2, 4], op_margin=[18, 18], op_margin_base=B11),
    guide("EM44", 2012, "Q2 FY12 release", ["Underlying sales and orders growth rates reduced to 3 to 5 percent", "Reported sales growth 2 to 4 percent", "Operating profit margin 17.5 to 17.8 percent, and pretax margin 15.0 to 15.3 percent", "Earnings per share of $3.35 to $3.50"],
          eps_guide=[3.35, 3.50], eps_note=FYE, underlying=[3, 5], reported=[2, 4], op_margin=[17.5, 17.8], op_margin_base=B11),
    guide(EMO["2012-05"], 2012, "8-K of 2012-06-26", ["Full year EPS guidance remains within the previously communicated range of $3.35 to $3.50."], eps_guide=[3.35, 3.50], eps_note=FYE),
    guide("EM45", 2012, "Q3 FY12 release", ["Underlying sales growth 3 to 4 percent", "Reported sales growth 1 to 2 percent", "Operating profit margin 17.5 to 17.8 percent, and pretax margin 15.0 to 15.3 percent", "Earnings per share of $3.35 to $3.40"],
          eps_guide=[3.35, 3.40], eps_note=FYE, underlying=[3, 4], reported=[1, 2], op_margin=[17.5, 17.8], op_margin_base=B11),
    guide(EMO["2012-08"], 2012, "8-K of 2012-09-25", ["This means full year underlying sales growth will be approximately 2.5 percent."], underlying=[2.5, 2.5]),
    guide("EM46", 2013, "Q4 FY12 release", ["reported and underlying sales in 2013 are expected to grow at a rate in a low-single-digit range of 0 to 5 percent. Excluding the goodwill impairment, EBIT margin is expected to improve 10 to 20 basis points",
          "which would result in earnings per share growth in the mid-to-high single digits from $3.39 in 2012.", "EBIT Excl. Goodwill Impairment* | 16.1% | 16.2-16.3% | 10-20 bps"],
          underlying=[0, 5], reported=[0, 5], eps_words="growth in the mid-to-high single digits from $3.39 in 2012", **E13),
    guide("EM47", 2013, "FY2012 10-K", ["reported and underlying sales in 2013 are expected to grow at a rate in a low single-digit range of 0 to 5 percent", "Excluding the 2012 goodwill impairment charge, EBIT margin is expected to improve 10 to 20 basis points",
          "which would result in earnings per share growth in the mid-to-high single digits from $3.39 in 2012."], underlying=[0, 5], reported=[0, 5], eps_words="growth in the mid-to-high single digits from $3.39 in 2012", **E13),
    guide("EM48", 2013, "Q1 FY13 release", ["reported and underlying sales in 2013 are expected to grow 2 to 5 percent, with EBIT margin expansion of 10 to 20 basis points", "Earnings per share are expected to be between $3.53 and $3.63"],
          eps_guide=[3.53, 3.63], eps_note=FYE, underlying=[2, 5], reported=[2, 5], **E13),
    guide(EMO["2013-03"], 2013, "8-K of 2013-04-23", ["The previously communicated full year 2013 earnings per share range of $3.53 to $3.63 remains intact", "underlying and reported sales growth is now expected to be at the low end of the 2 to 5 percent range previously provided"],
          eps_guide=[3.53, 3.63], eps_note=FYE, underlying=[2, 5], reported=[2, 5]),
    guide("EM49", 2013, "Q2 FY13 release", ["reported and underlying sales growth is now expected to be only 1.5 to 2.5 percent, with EBIT and pretax margin approximately equal to the prior year. Earnings per share are expected to be between $3.48 and $3.58",
          "(Prior year comparisons exclude the impact of the goodwill impairment in 2012.)"], eps_guide=[3.48, 3.58], eps_note=FYE, underlying=[1.5, 2.5], reported=[1.5, 2.5], **S13),
    guide("EM50", 2013, "Q3 FY13 release", ["Reported and underlying sales growth are expected to be approximately 1 percent, slightly lower than previous expectations, with EBIT and pretax margin approximately equal to prior year (excluding goodwill impairments). Earnings per share are trending toward the lower end of the range of $3.48 to $3.55, excluding the goodwill and tax charges related to the embedded computing and power business, or $2.78 to $2.85 including charges."],
          eps_guide=[3.48, 3.55], eps_note=WO, underlying=[1, 1], reported=[1, 1], **S13),
    guide("EM51", 2014, "Q4 FY13 release", ["Emerson underlying sales are expected to grow 3 to 5 percent in 2014, with reported sales expected to change (1) to 1 percent", "resulting in only slight underlying margin expansion. Excluding impairments and repatriation charges, earnings per share are expected to increase 4 to 7 percent",
          "Earnings per share excl. charges* | 3.54 | $3.68-3.80 | 4-7%"], eps_guide=[3.68, 3.80], eps_note="4 to 7 percent above FY13's $3.54 without the charges", underlying=[3, 5], reported=[-1, 1], margin_words="only slight underlying margin expansion"),
    guide("EM52", 2014, "FY2013 10-K", ["Emerson underlying sales are expected to grow 3 to 5 percent in 2014", "Earnings per share are expected to increase 4 to 7 percent excluding an approximate 30 percent impact from impairment and repatriation charges"], underlying=[3, 5]),
]
assert [round(x, 2) for x in growth(4, 7, 3.54)] == [3.68, 3.79]
sheet["guides"] += GUIDES

# ── the monthly orders and the deals: display only ──
NOTES = []
for doc, ym in ORDERS_NEW:
    sid, month = doc.rstrip("m"), MON(ym)
    s = sec(doc, r"^Total Emerson\*? \| ")
    line = need(doc, ROWS[doc][s[1]].strip())
    i = next(i for i in range(s[1], 0, -1) if ROWS[doc][i].startswith("Process Management |"))
    last = [x.strip() for x in norm(ROWS[doc][i - 1]).split("|")][-1]
    assert last.startswith(month.split()[0][:3]) and last.endswith(ym[2:4]), (doc, last)
    assert re.search(r"trailing 3-month averages?", ROWS[doc][i - 2], re.I), (doc, ROWS[doc][i - 2])
    cells = [c.strip().replace("–", "-") for c in line.split(" | ")]
    assert len(cells) == 4, (doc, line)
    ex = ""
    if cells[0].endswith("*"):
        need(doc, "*Excludes the embedded computing and power business")
        ex = " and without the embedded computing and power business"
    NOTES.append({"published": pub(sid), "source": sid, "topic": "orders", "month": month, "total": cells[3],
                  "text": f"Emerson's orders in the three months to {month}, currency included{ex}, against a year earlier (percent): {cells[3]}, after {cells[2]} the month before"})
deal = lambda sid, doc, text, q, **k: NOTES.append({"published": pub(sid), "source": sid, "topic": "deal", "text": text, "quote": norm(need(doc, q)), **k})
deal("EM29", "EM29", "The purchase of Avocent, completed", "The acquisition of Avocent Corporation was completed on December 11, 2009 and it is being integrated into the Network Power business.", ends=True)
deal("EM31", "EM31", "A proposal to buy Chloride Group, which its board rejected", "On April 23, 2010, Emerson made an indicative proposal to the Board of Directors of Chloride Group PLC, a provider of uninterruptible power supply systems, which could lead to an offer to acquire Chloride for 275 pence per share in cash, or approximately £723 million ($1.1 billion).")
deal("EM35", "EM35m", "The purchase of Chloride, completed, and two sales pending", "Based on the completed Chloride acquisition and the expected completion of these dispositions by September 30, 2010, reported FY2010 earnings per share is now expected to be in the range of $2.70 to $2.85, a $0.10 to $0.15 positive net impact from the transactions over the previous guidance of $2.60 to $2.70.")
deal("EM36", "EM36", "The motors sale, completed", "Net earnings per share increased 25 percent to $2.84, and includes a $0.20 gain from the sale of Motors and a positive $0.04 impact from the results of divested businesses.", ends=True)
deal("EM50", "EM50", "The agreed sale of 51 percent of the embedded computing and power business", "In a separate news release today, Emerson announced an agreement to sell a 51 percent stake in the embedded computing and power business to Platinum Equity.")
deal(EMO["2013-10"], EMO["2013-10"], "The sale of 51 percent of the embedded computing and power business, completed", "*Excludes the embedded computing and power business, 51 percent of which was divested as of November 22, 2013.", ends=True)
NOTES.sort(key=lambda x: x["published"])
sheet["notes"] += NOTES

# ── dividends ──
sheet["dividends"] += [{"published": pub(s.rstrip("x")), "source": s.rstrip("x"), "quarterly": q, "quote": need(s, t), "note": f"${money(q)} a quarter, {w}"} for s, q, t, w in (
    ("EM37x", 0.345, "In November 2010, the Board of Directors voted to increase the quarterly cash dividend 3 percent to an annualized rate of $1.38 per share.", "raised in November 2010"),
    ("EM41", 0.40, "the Board of Directors voted to increase the quarterly cash dividend from thirty-four and one-half cents ($0.345) to forty cents ($0.40) per share of common stock", "raised in November 2011"),
    ("EM46", 0.41, "the Board of Directors voted to increase the first quarter cash dividend from forty cents ($0.40) to forty-one cents ($0.41) per share of common stock, representing an annual rate of $1.64 per share.", "raised in November 2012"),
    ("EM51", 0.43, "the Board of Directors voted to increase the first quarter cash dividend to 43 cents from 41 cents, representing an annual rate of $1.72.", "raised in November 2013"))]

# ── vintages ──
BIZ = "Having expanded its product lines through internal growth and acquisitions, Emerson today "
AR = " in a wide range of industrial, commercial and consumer markets around the world."
RISK = "Segment revenues, operating results and cash flows have varied in the past and may be exposed to significant volatility from quarter to quarter in the future due to changes in general economic conditions, recessions or adverse conditions in the end markets we serve."
WHY = {"EM37": BIZ + "is designing and supplying product technology and delivering engineering services and solutions" + AR, "EM42": BIZ + "is designing and supplying products and technology, and delivering engineering services and solutions" + AR,
       "EM52": BIZ + "designs and supplies products and technology, and delivers engineering services and solutions around the world in a wide range of industrial, commercial and consumer markets."}
WHY["EM47"] = WHY["EM42"]
NP = "The Network Power segment designs, manufactures, installs and maintains products providing “grid to chip” electric power conditioning, power reliability and environmental control for telecommunications networks, data centers and other critical applications"
VINT = []
for sid, y in NK.items():
    for doc in (sid, sid + "x"):
        assert not re.search(r"\bcyclical", TXT[load(doc)], re.I) and not re.search(r"\bcloud", TXT[doc], re.I), (doc, "the words cyclical or cloud")
    names = TS if y < 2012 else CR
    eps, rev, sh, de, ds, srcs = history(sid)
    a, a0 = STM[sid][y], STM[sid][y - 1]
    s = sec(sid + "x", r"^Process Management \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ", 0)
    s = (s[0], s[1], s[1] + 14)
    gr = {n: row(s, r"(?:Commercial & )?Residential Solutions" if n == CR[4] else n, 3) for n in names}
    el = row(s, r"Sales eliminations(?: ?/ ?Interest)?", 3)
    assert all(abs(sum(v[i] for v in gr.values()) + el[i] - STM[sid][y - 2 + i]["sales"]) <= 1 for i in range(3)), (sid, "segments")
    im = a["imp"] if y in CO else 0
    tax, tn = a["tax"], f"${a['tax']:,.0f}M on the same earnings ({sid})"
    if y == 2012:
        tax += 64
        tn = f"${tax:,.0f}M on the same earnings: ${a['tax']:,.0f}M and the $64M of tax the impairment saved ({sid})"
    if y == 2013:                                                   # the charges are $566M after tax, $528M of them before tax
        tax -= 566 - 528
        tn = f"${tax:,.0f}M on the same earnings: ${a['tax']:,.0f}M less the $38M by which the charges after tax exceed the impairments ({sid})"
    own = {k: v for k, v in de.items() if v["basis"] != "GAAP"}
    said = {"2001": "without the repositioning charge", "2005": "without the tax on repatriated earnings", "2012": WI, "2013": WC}
    texts = [f"{k} (${money(eps[k])}, reported ${v['gaap']:.2f}) is the company's own figure {said[k]}" for k, v in own.items()]
    s_ = "; figures printed before the 2-for-1 split of 2006-12-12 are halved"
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Emerson Electric Co.", "exchange": "NYSE", "symbol": "EMR",
                 "business_line": f"industrial technology ({'; '.join(names)})",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": f"GAAP diluted EPS from continuing operations{' before the 2002 accounting change' if '2002' in eps else ''}, but " + ", and ".join(texts) + s_,
                 "pe_window_start": None, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps},
                 "prev_fy_sales_growth": pct(a0["sales"], a["sales"]), "prev_fy_op_margin": round(m(a["sales"] - a["cogs"] - a["sga"], a["sales"]), 2), "prev_fy_pretax_margin": round(m(a["pt"] + im, a["sales"]), 2),
                 "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes{' and goodwill impairment' if im else ''}, ${a['pt'] + im:,.0f}M on ${a['sales']:,.0f}M of net sales",
                 "tax_rate": r4(tax / (a["pt"] + im)), "tax_note": tn,
                 "groups": [[n, v[2], pct(v[1], v[2])] for n, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment sales before eliminations, $M ({sid})",
                 "why": "DURABLE: the 10-K does not call its business cyclical. The business: '" + need(sid, WHY[sid]).rstrip(".") + "'; the risk: '" + need(sid, RISK).rstrip(".") + "'"})
    if y >= 2011:                                                   # CLOUD goes live on 2012-10-30, under the FY2011 10-K
        need(sid, NP)
        VINT[-1]["theme_reads"] = {"CLOUD": f"does not apply: the FY{y} 10-K does not contain the word 'cloud', and Emerson's own part in data centers is electric power conditioning, power reliability and environmental control"}
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert a.get("eps_gaap", a["eps_normalized"]) == v["eps_detail"][str(a["fy"])]["gaap"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["groups"] == a["groups"], p["quarter"]
        assert abs(v["tax_rate"] - a["tax_rate"]) < (0.002 if a["fy"] == 2013 else 1e-9), p["quarter"]
sheet["history_vintages"] += VINT

# ── prices: the fiscal quarters' highs and lows the 10-Ks print, against Yahoo's highs and lows of the day ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0), ("07-01", "09-30", 0)]
for sid, y in (("EM37", 2010), ("EM47", 2012), ("EM52", 2013)):
    sx = sec(sid + "x", r"^Common stock prices:?")
    hi, lo = row(sx, "High", 8), row(sx, "Low", 8)
    for i, (a, b, dy) in enumerate(Q_):
        for j, yy in ((0, y - 1), (1, y)):
            ds_ = [d for d in DAYS if f"{yy + dy}-{a}" <= d <= f"{yy + dy}-{b}"]
            for v, c in ((hi[2 * i + j], [max(PX[d][k] for d in ds_) for k in (0, 2)]), (lo[2 * i + j], [min(PX[d][k] for d in ds_) for k in (1, 2)])):
                pc += 1
                if min(abs(v / w - 1) for w in c) > 0.002:
                    off_.append((yy, i + 1, v, [round(w, 2) for w in c]))
print("price checks:", pc, "off by more than 0.2% from both the intraday and the closing extreme:", off_)

for k in LISTS:
    ds_ = [x["published"] for x in sheet[k] if not early(x["published"])]
    assert ds_ == sorted(ds_) and all(d <= RANGE_END for d in ds_), k
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_emr_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {len(sheet['notes'])} notes, {sum(map(len, CHECK.values()))} strings on the checklist")
