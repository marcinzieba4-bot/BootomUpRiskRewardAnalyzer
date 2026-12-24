#!/usr/bin/env python3
"""
Extend retro/facts/ETN.json (Eaton Corporation plc, NYSE: ETN) with 2018-2021, asserting every 2008-2017 fact unchanged (retro/README.md,
"ETN 2018-2021"). The readers are gen_etn.py's own code, taken from its source.

    python3 retro/tools/edgar.py index 1551182 PLC
    python3 retro/tools/edgar.py fetch 1551182 PLC --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/etn/gen_etn_2018.py PLC       # -> retro/facts/ETN.json, PLC/checklist_etn_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py PLC/checklist_etn_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_etn_2014.py writes. To rebuild from
nothing, run gen_etn.py, gen_etn_2010.py, gen_etn_2014.py, then this file. Every figure is read from its own row by label. Asserted: the lines of
each statement add to pre-tax income; the segments add to net sales; each year-ago quarter equals that quarter's own release (2017's within the
$4M by which the inventory accounting change moved a quarter); the quarters add to the year; each summary agrees with the statements of its own
10-K; each full year agrees between the release and the 10-K; the high and low prices of 2016-2017 equal Yahoo's and the average prices of the
fourth-quarter repurchases lie inside Yahoo's range of the month. Only filings dated to 2021-12-31 are read.

Each 10-K prints five years: an older year stays as the last 10-K that reports it prints it.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_etn.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = lambda a, b: exec(compile(_part(a, b), os.path.join(HERE, "gen_etn.py"), "exec"), globals())
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "b78174f47ff9be02ac29a6036625d5e9af4be107e952caba6f2c96375c1e7639"
_run("import datetime as dt", "# ── sources: accession")
R8 = "results (8-K)"
SRC = {   # id: accession, form folder, title, what it supports
    "ET73": ("0001157523-18-000183", "eightk", f"Q4 and full-year 2017 {R8}", "the Q4 FY2017 print, the FY2017 figures with and without the gain and the tax-law income, 2016 on the new inventory basis, and the FY2018 guide"),
    "ET74": ("0001551182-18-000074", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017; the business and risk sentences; the $0.66 dividend"),
    "ET75": ("0001157523-18-000894", "eightk", f"Q1 2018 {R8}", "the Q1 FY2018 print and the FY2018 guide"),
    "ET76": ("0001157523-18-001601", "eightk", f"Q2 2018 {R8}", "the Q2 FY2018 print and the FY2018 guide"),
    "ET77": ("0001157523-18-002192", "eightk", f"Q3 2018 {R8}", "the Q3 FY2018 print without the arbitration decision, and the FY2018 guide"),
    "ET78": ("0001157523-19-000192", "eightk", f"Q4 and full-year 2018 {R8}", "the Q4 FY2018 print, the FY2018 figures with and without the arbitration decision, and the FY2019 guide"),
    "ET79": ("0001551182-19-000045", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; the business and risk sentences; the $0.71 dividend"),
    "ET80": ("0001157523-19-000951", "eightk", f"Q1 2019 {R8}", "the Q1 FY2019 print, the FY2019 guide and the planned spin-off of the lighting business"),
    "ET81": ("0001157523-19-001615", "eightk", f"Q2 2019 {R8}", "the Q2 FY2019 print, the FY2019 guide and the agreed purchase of Souriau-Sunbank"),
    "ET82": ("0001551182-19-000180", "eightk", "agreement to sell the lighting business (8-K)", "the agreed sale of the lighting business (display only)"),
    "ET83": ("0001157523-19-002116", "eightk", f"Q3 2019 {R8}", "the Q3 FY2019 print and the FY2019 guide"),
    "ET84": ("0001551182-20-000011", "eightk", "agreement to sell the hydraulics business (8-K)", "the agreed sale of the hydraulics business (display only)"),
    "ET85": ("0001157523-20-000141", "eightk", f"Q4 and full-year 2019 {R8}", "the Q4 FY2019 print, the FY2019 figures, the FY2020 guide and the Souriau-Sunbank purchase closed"),
    "ET86": ("0001551182-20-000050", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; the business and risk sentences; the $0.73 dividend"),
    "ET87": ("0001157523-20-000609", "eightk", f"Q1 2020 {R8}", "the Q1 FY2020 print, the FY2020 guide withdrawn and the lighting business sold"),
    "ET88": ("0001157523-20-001051", "eightk", f"Q2 2020 {R8}", "the Q2 FY2020 print"),
    "ET89": ("0001157523-20-001419", "eightk", f"Q3 2020 {R8}", "the Q3 FY2020 print"),
    "ET90": ("0001551182-21-000005", "eightk", "agreement to buy Tripp Lite (8-K)", "the agreed purchase of Tripp Lite (display only)"),
    "ET91": ("0001551182-21-000009", "eightk", "agreement to buy Cobham Mission Systems (8-K)", "the agreed purchase of Cobham Mission Systems (display only)"),
    "ET92": ("0001157523-21-000119", "eightk", f"Q4 and full-year 2020 {R8}", "the Q4 FY2020 print, the FY2020 figures and the FY2021 guide"),
    "ET93": ("0001551182-21-000022", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage: 2016-2020; the business and risk sentences; the $0.76 dividend"),
    "ET94": ("0001157523-21-000572", "eightk", f"Q1 2021 {R8}", "the Q1 FY2021 print, the FY2021 guide and the Tripp Lite purchase closed"),
    "ET95": ("0001157523-21-000971", "eightk", f"Q2 2021 {R8}", "the Q2 FY2021 print, the FY2021 guide, the hydraulics business sold and the Cobham Mission Systems purchase closed"),
    "ET96": ("0001157523-21-001301", "eightk", f"Q3 2021 {R8}", "the Q3 FY2021 print and the FY2021 outlook for organic growth"),
}
MAIN = {"ET82", "ET84", "ET90", "ET91"}      # the 8-K's own document, not its exhibit
_run("FILE, TXT, ROWS, CHECK", "def load(doc)")


def load(doc):
    """The filing's document (the 10-K, the 8-K or the release), converted to rows."""
    if doc not in TXT:
        acc, folder = SRC[doc][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, ("10-K__*" if folder == "tenk" else "8-K__*" if doc in MAIN else "EX-99__*") + ".rows.txt"))
        assert len(fs) == 1, (doc, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[doc], TXT[doc], ROWS[doc], NATIVE[doc] = fs[0], norm(t), t.splitlines(), False
    return doc


_run("def need(doc, s)", "PX = prices()")
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
assert hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_etn_2014.py's sheet"

SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET_)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Eaton Corporation plc, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1551182/{acc.replace('-', '')}/{r[4]}", "supports": supports}
    assert RANGE_START <= day <= RANGE_END, (sid, day)
seen = [v["published"] for v in SOURCES.values()]
assert seen == sorted(seen)
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
m = lambda x, s: x / s * 100


def opt(s, label, n, span):
    """A line the statement has only in some periods: zeros where it is absent."""
    if any(re.fullmatch(label, norm(l.split(" | ")[0]), re.I) for l in ROWS[s[0]][s[1]:s[1] + span]):
        return get(s, label, n, None, span)
    return [0.0] * n


OTH = r"Other \(?(?:income|expense)\)?(?: \(?(?:income|expense)\)?)? ?- ?net"
TAXL = r"Income tax (?:\(benefit\) expense|expense(?: \(benefit\))?)"
GAIN, ARB = r"Gain on sale of business(?:es)?", "Arbitration decision expense"
COST = ("cogs", "sga", "rd", "arb", "int", "oth")

# ── the figures the releases publish without a one-off and nothing else ──
need("ET73", "Excluding the gain on the Cummins JV and the income arising from the new tax bill, net income and adjusted earnings per share were $4.65 per share, up 11 percent and 10 percent, respectively, over 2016.")
need("ET73", "Excluding income in the quarter of $62 million related to the new U.S. tax bill, net income and adjusted earnings per share were $1.29,")
need("ET77", "Earnings per share were $1.43, an increase of 14 percent over the third quarter of 2017, excluding the impact of the 2018 arbitration decision related to the legacy Cooper business and the 2017 gain on the Eaton Cummins joint venture.")
need("ET78", "Earnings per share were $4.91, and excluding the impact of the arbitration decision, earnings per share were $5.39.")
JV, LAW, ARBT = "gain on the joint venture with Cummins, Inc.", "income from the U.S. tax law of December 2017", "arbitration decision on the former Cooper business"
# period -> pre-tax items to take out ($M, a gain positive), reported EPS, EPS without them, their name
APART = {"Q3 FY17": (1077.0, 3.14, 1.25, JV), "Q4 FY17": (0.0, 1.43, 1.29, LAW), "Q3 FY18": (-275.0, 0.95, 1.43, ARBT),
         "FY17": (1077.0, 6.68, 4.65, f"{JV} and the {LAW}"), "FY18": (-275.0, 4.91, 5.39, ARBT)}

# ── the five-year summaries ──
TEN, TEN_K = {}, {"ET74": 2017, "ET79": 2018, "ET86": 2019, "ET93": 2020}
prior = next(v for v in reversed(sheet["history_vintages"]) if v["fy_label"] == "FY16")
KEEP = {int(y): dict(sales=round(prior["revenue_usd_b"][y] * 1000, 1), eps=prior["eps_normalized"][y], sh=prior["diluted_shares_m"][y], src="ET63" if int(y) <= 2011 else "ET68") for y in prior["eps_normalized"]}
for sid, last in TEN_K.items():
    s = sec(sid, r"^FIVE-YEAR CONSOLIDATED FINANCIAL SUMMARY \(unaudited\)$", -1)
    ys = [last - i for i in range(5)]
    head = next(l for l in ROWS[sid][s[1]:s[1] + 5] if "illions except" in l)
    assert [int(x) for x in re.findall(r"\b20\d\d\b", head)] == ys, (sid, head)
    sales, pt, inc = get(s, "Net sales", 5), get(s, "Income before income taxes", 5), get(s, "Net income attributable to Eaton ordinary shareholders", 5)
    eps = get(s, "Diluted", 5, r"^Net income per share attributable to Eaton ordinary shareholders$")
    sh = get(s, "Diluted", 5, r"^Weighted-average number of ordinary shares outstanding$")
    for i, y in enumerate(ys):
        new = dict(sales=sales[i], pt=pt[i], inc=inc[i], eps=eps[i], sh=sh[i], src=sid)
        if y in KEEP:                                     # what a later 10-K changes: the inventory accounting change (2013-2016), nothing else
            assert (KEEP[y]["sales"], KEEP[y]["sh"]) == (new["sales"], new["sh"]) and abs(KEEP[y]["eps"] - new["eps"]) < (0.0201 if sid == "ET74" else 1e-9), (sid, y, KEEP[y], new)
        KEEP[y] = new
    TEN[sid] = {y: dict(KEEP[y]) for y in range(last - 9, last + 1)}
print("restated by the FY2017 10-K:", {y: (prior["eps_normalized"].get(str(y)), TEN["ET74"][y]["eps"]) for y in range(2013, 2017)})

# ── the statements of income of the 10-Ks ──
STM = {}
for sid, last in TEN_K.items():
    load(sid)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Cost of products sold \| [\d,]+ \| [\d,]+ \| [\d,]+$", norm(l)))
    g = lambda lab: get((sid, i0 - 2), lab, 3, None, 14)
    o = lambda lab: opt((sid, i0 - 2), lab, 3, 14)
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"),
             gain=o(GAIN), arb=o(ARB), int=g("Interest expense - net"), oth=g(OTH), pt=g("Income before income taxes"), tax=g(TAXL))
    for i in range(3):
        y = last - i
        assert abs(d["sales"][i] + d["gain"][i] - sum(d[k][i] for k in COST) - d["pt"][i]) <= 1, (sid, y, d)
        assert (d["sales"][i], d["pt"][i]) == (TEN[sid][y]["sales"], TEN[sid][y]["pt"]), (sid, y, "the statement against the summary")
        STM.setdefault(sid, {})[y] = dict(sales=d["sales"][i], op=d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i], pt=d["pt"][i], tax=d["tax"][i])

# ── one-off test (the AAPL FY2002 rule and its mirror) ──
ONE_OFF = dict(prior["one_off_test"])
for sid, y, per, note in (("ET73", 2017, 4.65, f"the {JV} and the {LAW}, $2.03 a share: the release's figure without them is used"),
                          ("ET78", 2018, 5.39, f"the {ARBT}, $0.48 a share: the release's figure without it is used"),
                          ("ET85", 2019, 5.76, "acquisition and divestiture charges ($0.42 a share) and expected vehicle warranty costs ($0.09)"),
                          ("ET92", 2020, 4.24, "acquisition and divestiture charges, net of the gain on the lighting business ($0.33 a share), and the restructuring program ($0.42)")):
    a = TEN[next(k for k, v in TEN_K.items() if v == y)][y]
    ONE_OFF[str(y)] = {"source": sid, "item_m": float(round((a["eps"] - per) * a["sh"])), "income_m": a["inc"], "note": note}
need("ET85", "Excluding charges of $0.42 per share for acquisition and divestiture transaction and integration costs, and $0.09 per share for the expected vehicle warranty costs, earnings per share were $5.76.")
need("ET92", "Excluding charges of $0.33 per share related to acquisitions and divestitures and $0.42 per share related to our multi-year restructuring program, adjusted earnings per share were $4.24,")
for y, x in ONE_OFF.items():
    assert 0.5 < x["income_m"] / (x["income_m"] - x["item_m"]) < 2, (y, x)

# ── prints ──
UQ = {   # organic growth of the quarter, as the release states it, and its own sentence on the outlook
    "ET73": ("The sales increase consisted of 5 percent growth in organic sales and 2 percent increase from positive currency translation.", 5,
             "Looking at 2018, we expect our organic revenues to grow approximately 4 percent,"),
    "ET75": ("The sales increase consisted of 6 percent growth in organic sales and 3 percent increase from positive currency translation,", 6,
             "With the strong orders we have booked over the last nine months, we expect organic growth in the second quarter to markedly accelerate."),
    "ET76": ("The sales increase consisted of 7 percent growth in organic sales and 1 percent increase from positive currency translation,", 7,
             "With the strong orders we have booked over the last nine months, we expect continued sales strength in the second half of the year."),
    "ET77": ("The sales increase consisted of 6 percent growth in organic sales, partially offset by 1 percent negative currency translation", 6,
             "We now expect the midpoint of 2018 earnings per share to be $5.35, up $0.05 from our prior guidance,"),
    "ET78": ("The sales increase consisted of 7 percent growth in organic sales, partially offset by 2 percent negative currency translation.", 7,
             "Looking at 2019, we expect our organic revenues to grow between 4 and 5 percent,"),
    "ET80": ("The sales increase consisted of 4 percent growth in organic sales, partially offset by 3 percent negative currency translation.", 4,
             "Organic growth came in at 4 percent, in line with our guidance."),
    "ET81": ("The sales increase consisted of 2½ percent growth in organic sales, partially offset by 1½ percent negative currency translation.", 2.5,
             "Organic growth came in at 2½ percent, reflecting a moderation of global growth, particularly in Europe and China."),
    "ET83": ("Organic sales were down 1 percent and negative currency translation was 1½ percent,", -1,
             "For full year 2019, we now expect organic sales to grow 1 percent, compared to our previous estimate of 3 percent,"),
    "ET85": ("Organic sales were down 4 percent.", -4, "Looking at 2020, we expect our organic revenues to be between down 1 percent and up 1 percent versus 2019."),
    "ET87": ("Organic sales were down 7 percent, including a reduction of 4 percent from the impact of the COVID-19 pandemic.", -7,
             "the reduction in global growth and economic uncertainty will have a significant impact on our outlook for Q2 and the rest of the year,"),
    "ET88": ("Organic sales were down 22 percent.", -22, "We anticipate that several of our markets will take some time to recover,"),
    "ET89": ("Organic sales were down 9 percent,", -9, "The outlook for the fourth quarter remains uncertain due to how the on-going pandemic will impact activity levels in North America and Europe,"),
    "ET92": ("Organic sales were down 5 percent,", -5, "Looking at 2021, we expect our organic revenues to grow between 4 percent and 6 percent versus 2020, with growth in all segments."),
    "ET94": ("which was partially offset by positive currency translation of 2 percent, 1 percent growth from acquisitions, and organic growth of ½ percent.", 0.5,
             "We are pleased with how rapidly our businesses are recovering towards pre-pandemic levels."),
    "ET95": ("The sales increase consisted of 27% growth in organic sales, 5% growth from acquisitions, and 3% from positive currency translation.", 27,
             "Driven by strong second quarter performance and anticipated higher organic sales for the remainder of the year, we now expect 2021 adjusted earnings per share to be between $6.58 and $6.88,"),
    "ET96": ("The sales increase consisted of 8% growth in organic sales, 7% growth from acquisitions, and 1% from positive currency translation,", 8,
             "For full year 2021, the company now expects organic growth of 9-11%, compared to a previous estimate of 11-13%, due to supply constraints that are expected to continue into the fourth quarter."),
}
S5 = ["Electrical Products", "Electrical Systems and Services", "Hydraulics", "Aerospace", "Vehicle"]
S6 = S5 + ["eMobility"]
SA = ["Electrical Americas", "Electrical Global", "Hydraulics", "Aerospace", "Vehicle", "eMobility"]
SEGS = lambda sid: S5 if sid <= "ET74" else S6 if sid <= "ET86" else SA
PRINTS = [("Q4 FY17", "ET73"), ("Q1 FY18", "ET75"), ("Q2 FY18", "ET76"), ("Q3 FY18", "ET77"), ("Q4 FY18", "ET78"), ("Q1 FY19", "ET80"), ("Q2 FY19", "ET81"), ("Q3 FY19", "ET83"),
          ("Q4 FY19", "ET85"), ("Q1 FY20", "ET87"), ("Q2 FY20", "ET88"), ("Q3 FY20", "ET89"), ("Q4 FY20", "ET92"), ("Q1 FY21", "ET94"), ("Q2 FY21", "ET95"), ("Q3 FY21", "ET96")]
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
IC = r"Excluding acquisition (?:integration |integration and divestiture |and divestiture )charges(?: \(income\))?,? \(?after-tax\)?"
RP, AM = r"Excluding restructuring program charges,? \(?after-tax\)?", r"Excluding intangible asset amortization expense,? \(?after-tax\)?"


def statement(sid, j, n):
    """A release's statement of income, columns j (the period) and j + 1 (the year-ago one) of n."""
    s = sec(sid, r"^Consolidated Statements of Income$")
    g = lambda lab, after=None: get(s, lab, n, after, 45)[j:j + 2]
    o = lambda lab: opt(s, lab, n, 24)[j:j + 2]
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"), gain=o(GAIN), arb=o(ARB),
             int=g("Interest expense - net"), oth=g(OTH), pt=g("Income before income taxes"), ni=g("Net income attributable to Eaton ordinary shareholders"),
             eps=g("Diluted", r"^Net income per share attributable to Eaton ordinary shareholders$"), sh=g("Diluted", r"^Weighted-average number of ordinary shares outstanding$"))
    for i in (0, 1):
        assert abs(d["sales"][i] + d["gain"][i] - sum(d[k][i] for k in COST) - d["pt"][i]) <= 1, (sid, j, i, d)
        assert abs(d["ni"][i] / d["sh"][i] - d["eps"][i]) < 0.0101, (sid, j, i, d)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] for i in (0, 1)]
    return d


def segments(sid, j, n):
    s = sec(sid, r"^Business Segment Information$")
    return {x: get(s, re.escape(x), n, r"^Net sales$", 16)[j:j + 2] for x in SEGS(sid)}


def without(d, i, period):
    """Take the period's one-off out of column i, as a release states the figure; the words for the line on items."""
    if period not in APART:
        return ""
    x, a, b, w = APART[period]
    assert d["eps"][i] == a and (not x or -x == d["arb"][i] or x == d["gain"][i]), (period, d)
    what = f"EPS and pre-tax margin without the ${abs(x):,.0f}M {w}" if x else f"EPS without the {w}"
    rep = f"reported: ${money(a)}" + (f" and {m(d['pt'][i], d['sales'][i]):.2f}%" if x else "")
    d["eps"][i], d["pt"][i] = b, d["pt"][i] - x
    return f"; {'the year-ago ' if i else ''}{what}, as {'its' if not i and period != 'Q3 FY17' else 'that quarter' + chr(39) + 's'} release states it ({rep})"


gro = lambda v: pct(v[1], v[0])
seg = lambda g: ", ".join(f"{x} {gro(v):+.1f}%" for x, v in g.items())
sgn = lambda v: f"${v:.0f}M" if v >= 0 else f"income of ${-v:.0f}M"
out, by = [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    ly = f"Q{q} FY{(fy - 1) % 100:02d}"
    n = 2 if q == 1 else 4
    d = statement(sid, 0, n)
    raw_pt = list(d["pt"])
    sg = segments(sid, 0, n)
    assert all(abs(sum(v[i] for v in sg.values()) - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments", sg)
    oq, og, ol = UQ[sid]
    need(sid, oq), need(sid, ol)
    rs = sec(sid, r"^Reconciliation of net income")
    ic, rp, am = get(rs, IC, 2, None, 12), opt(rs, RP, 2, 12), opt(rs, AM, 2, 12)
    what = "acquisition integration charges" if sid <= "ET78" else "acquisition and divestiture charges"
    extra = f"; restructuring program charges {sgn(rp[0])} after tax vs {sgn(rp[1])}" if any(rp) else ""
    if d["gain"][0]:
        extra += f"; as reported, with a ${d['gain'][0]:,.0f}M pre-tax gain on {'the lighting business' if sid == 'ET87' else 'businesses'} sold"
    elif d["gain"][1] and ly not in APART:
        extra += f"; the year-ago quarter is as reported, with a ${d['gain'][1]:,.0f}M pre-tax gain on the lighting business sold"
    if sid == "ET85":
        extra += f"; as reported, with $50M before tax of expected vehicle warranty costs"
        need(sid, "During the fourth quarter, the company recorded a pre-tax charge of $50 million for expected warranty costs in our Vehicle segment,")
    extra += without(d, 0, qn) + without(d, 1, ly)
    b = sec(sid, r"^Condensed Consolidated Balance Sheets$")
    cash, sti, std, cpl, ltd = (get(b, x, 2)[0] for x in ("Cash", "Short-term investments", "Short-term debt", "Current portion of long-term debt", "Long-term debt"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["organic_pct"] = og
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    head = "Integrating acquired businesses" if sid <= "ET78" else "Acquisitions and divestitures"
    now = f"charges of {sgn(ic[0])} after tax" if ic[0] > 0 else f"net {sgn(ic[0])} after tax" if ic[0] < 0 else "no charges after tax"
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "organic_pct": og, "organic_quote": oq, "markets_pct": None,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]), "segments_note": seg(sg),
         "items_note": f"{what if ic[0] >= 0 else 'acquisitions and divestitures: net'} {sgn(ic[0])} after tax vs {sgn(ic[1])}{' of charges' if ic[0] < 0 else ''}{extra}", "integration_m": ic, "integration_label": what,
         "integration_text": f"{head} — {now} in {qn}, {('charges of ' if ic[0] < 0 else '') + sgn(ic[1]) if ic[1] else 'none'} a year earlier",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + cpl + ltd - cash - sti, "net_debt_date": f"{QEND[q]}, {fy}",
         "outlook": ol.rstrip(","), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by[ly]
    tol = 4 if fy == 2018 else 1                          # 2017's quarters on the new inventory basis
    for x, v in (("sales", d["sales"][1]), ("pt", d["pt"][1])):
        assert abs(ago["raw"][x] - v) <= (tol if x == "pt" else 1), (qn, "year-ago", x, ago["raw"][x], v)
    assert abs(ago["eps_q"] - d["eps"][1]) < 0.0101, (qn, "year-ago EPS", ago["eps_q"], d["eps"][1])
    if q == 4:
        a = statement(sid, 2, 4)
        fyl, whole = f"FY{fy % 100:02d}", list(a["pt"])
        tax = get(sec(sid, r"^Consolidated Statements of Income$"), TAXL, 4, None, 45)[2]
        words = f"income before income taxes, ${whole[0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales"
        if without(a, 0, fyl):
            words = f"income before income taxes, ${a['pt'][0]:,.0f}M without the {JV if fy == 2017 else ARBT} (${whole[0]:,.0f}M reported) on ${a['sales'][0]:,.0f}M of net sales"
        ag = segments(sid, 2, 4)
        assert all(abs(sum(v[i] for v in ag.values()) - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        p["fy_actual"] = {"fy": fy, "fy_label": fyl, "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": words,
                          "tax_rate": r4(tax / whole[0]), "tax_note": f"${tax:,.0f}M on {'the same income' if fyl not in APART else 'the reported income'}",
                          "groups": [[x, v[0], gro(v)] for x, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment net sales, $M ({sid})"}
        ytd = [by[f"Q{i} FY{fy % 100:02d}"] for i in (1, 2, 3)] + [p]          # both sides without the one-offs before tax
        assert abs(sum(x["raw"]["sales"] for x in ytd) - a["sales"][0]) <= 2 and abs(sum(x["raw"]["pt"] for x in ytd) - a["pt"][0]) <= (9 if fy == 2017 else 2), (qn, "the quarters add to the year")
        if fy == 2017:
            r16 = dict(fy=2016, eps=a["eps"][1], sales=a["sales"][1], sh=a["sh"][1])
    by[qn] = p
    out.append(p)

# ── 2016 on the new inventory accounting, from the Q4 2017 release until the FY2017 10-K ──
need("ET73", "*Year and three months ended December 31, 2016 amounts have been adjusted to reflect the change in inventory accounting method, as described in Note 2.")
z = TEN["ET74"][2016]
assert (r16["eps"], r16["sales"], r16["sh"]) == (z["eps"], z["sales"], z["sh"])
RECASTS = [{"published": pub("ET73"), "source": "ET73", "fy": 2016, "eps_normalized": r16["eps"], "revenue_usd_b": r4(r16["sales"] / 1000), "diluted_shares_m": r16["sh"],
            "note": f"2016 ${money(r16['eps'])} on the new inventory accounting, from the Q4 FY2017 release"}]


# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


EPS_ROW = "Net income per share attributable to Eaton ordinary shareholders - diluted"
S = {y: TEN[k][y]["sales"] for k, y in TEN_K.items()}
fxm = lambda mm, y: dict(fx=round(-mm / S[y] * 100, 1), fx_note=f"${mm}M on ${S[y]:,.0f}M")
# 2019: the charges per share the releases have left out of adjusted earnings so far in the year (the rule of the 2015 guides); no release estimates the rest
YTD = {"ET80": 0.03, "ET81": 0.06, "ET83": 0.14}
for sid, c in YTD.items():
    j, n = (0, 2) if sid == "ET80" else (2, 4)
    assert get(sec(sid, r"^Reconciliation of net income"), r"Excluding per share impact of acquisition integration and divestiture charges \(after-tax\)", n, None, 12)[j] == c, (sid, c)
AD = ["adjusted earnings per share", "before acquisition and divestiture charges"]
adj = lambda sid, lo, hi: dict(eps_guide=[r4(lo - YTD[sid]), r4(hi - YTD[sid])], op_eps_guide=[lo, hi], op_words=AD,
                               eps_note=f"adjusted earnings of ${lo:.2f} to ${hi:.2f} less the ${YTD[sid]:.2f} of acquisition and divestiture charges booked in the year to date; the release estimates no others")
A21 = ["adjusted earnings per share", "before intangible amortization and acquisition, divestiture and restructuring charges"]
gaap = lambda lo, hi, alo, ahi: dict(eps_guide=[lo, hi], op_eps_guide=[alo, ahi], op_words=A21, eps_note="net income per share, in the release's reconciliation of its adjusted earnings per share")
GUIDES = [
    guide("ET73", 2018, "Q4 FY17 release", ["Looking at 2018, we expect our organic revenues to grow approximately 4 percent,", "We expect 2018 net income and adjusted earnings per share to be between $5.00 and $5.20,"],
          organic=[4, 4], eps_guide=[5.00, 5.20], eps_note="net income per share"),
    guide("ET75", 2018, "Q1 FY18 release", ["We now expect 2018 earnings per share to be between $5.10 and $5.30, up $0.10 from our prior guidance,"], eps_guide=[5.10, 5.30], eps_note="earnings per share"),
    guide("ET76", 2018, "Q2 FY18 release", ["We now expect 2018 earnings per share to be between $5.20 and $5.40, up $0.10 from our prior guidance,"], eps_guide=[5.20, 5.40], eps_note="earnings per share"),
    guide("ET77", 2018, "Q3 FY18 release", ["We now expect the midpoint of 2018 earnings per share to be $5.35, up $0.05 from our prior guidance, representing a 15 percent increase over 2017, excluding the third quarter 2018 arbitration decision,",
          "resulting in revised guidance of between $5.30 and $5.40."], eps_guide=[5.30, 5.40], eps_note="earnings per share without the arbitration decision"),
    guide("ET78", 2019, "Q4 FY18 release", ["Looking at 2019, we expect our organic revenues to grow between 4 and 5 percent, partially offset by approximately 1 percent from negative currency translation,",
          "We expect 2019 earnings per share to be between $5.70 and $6.00,"], organic=[4, 5], fx=-1, eps_guide=[5.70, 6.00], eps_note="earnings per share"),
    guide("ET80", 2019, "Q1 FY19 release", ["we now expect 2019 adjusted earnings per share to be between $5.72 and $6.02,"], **adj("ET80", 5.72, 6.02)),
    guide("ET81", 2019, "Q2 FY19 release", ["we now expect 2019 adjusted earnings per share to be between $5.77 and $5.97,"], **adj("ET81", 5.77, 5.97)),
    guide("ET83", 2019, "Q3 FY19 release", ["For full year 2019, we now expect organic sales to grow 1 percent, compared to our previous estimate of 3 percent, and we estimate the impact of negative currency translation to be $350 million,",
          "we now expect 2019 adjusted earnings per share to be between $5.67 and $5.77,"], organic=[1, 1], **fxm(350, 2018), **adj("ET83", 5.67, 5.77)),
    guide("ET85", 2020, "Q4 FY19 release", ["Looking at 2020, we expect our organic revenues to be between down 1 percent and up 1 percent versus 2019.",
          "The divestitures of our Lighting and Automotive Fluid Conveyance businesses are expected to reduce our sales by 7½ percent while the acquisitions of Souriau-Sunbank, Ulusoy, Innovative Switchgear, and Power Distribution, Inc. are expected to add approximately 2 percent to sales,",
          "We expect 2020 adjusted earnings per share to be between $5.60 and $5.90,"], organic=[-1, 1], deals=-5.5, deals_note="divestitures -7.5%, acquisitions +2%",
          eps_guide=[5.60, 5.90], eps_name="adjusted earnings per share", eps_note="adjusted earnings per share, without acquisition and divestiture charges, which the release does not estimate"),
    guide("ET87", 2020, "Q1 FY20 release", ["the reduction in global growth and economic uncertainty will have a significant impact on our outlook for Q2 and the rest of the year,",
          "As a result, we are withdrawing our full year 2020 adjusted earnings per share guidance."], withdrawn=["eps_guide", "organic", "deals"]),
    guide("ET92", 2021, "Q4 FY20 release", ["Looking at 2021, we expect our organic revenues to grow between 4 percent and 6 percent versus 2020, with growth in all segments.",
          "The divestitures of our Hydraulics and Lighting businesses are expected to reduce our sales by 8 percent partially offset by positive currency translation of approximately 1 percent,",
          "For full year 2021, we expect adjusted earnings per share to be between $5.40 and $5.80,", f"{EPS_ROW} | 1.07 | $0.87 to 0.97 | 3.49 | $4.26 to 4.66"],
          organic=[4, 6], fx=1, deals=-8, deals_note="the hydraulics and lighting businesses sold", **gaap(4.26, 4.66, 5.40, 5.80)),
    guide("ET94", 2021, "Q1 FY21 release", ["we now expect 2021 adjusted earnings per share to be between $5.90 and $6.30,", f"{EPS_ROW} | 0.13 | $1.08 - $1.18 | 3.49 | $4.56 - $4.96"], **gaap(4.56, 4.96, 5.90, 6.30)),
    guide("ET95", 2021, "Q2 FY21 release", ["we now expect 2021 adjusted earnings per share to be between $6.58 and $6.88,", f"{EPS_ROW} | 1.14 | 1.11 | $1.23 - $1.33 | 3.49 | $4.94 - $5.24"], **gaap(4.94, 5.24, 6.58, 6.88)),
    guide("ET96", 2021, "Q3 FY21 release", ["For full year 2021, the company now expects organic growth of 9-11%, compared to a previous estimate of 11-13%,", f"{EPS_ROW} | 1.18 | $1.28 - $1.38"], organic=[9, 11]),
]

# ── agreed purchases and sales of $500 million or more: display only, from the first filing to the one that reports them closed ──
NOTES = [{"published": pub(s), "source": s, "topic": "deal", "deal": k, "text": t, "quote": need(s, q), **({"ends": True} if e else {})} for s, k, t, q, e in (
    ("ET80", "lighting", "The planned spin-off of the lighting business", "We announced during the first quarter that we will be spinning off to shareholders our Lighting business later this year,", 0),
    ("ET81", "souriau", "The agreed purchase of Souriau-Sunbank", "We were pleased to sign in July a commitment to acquire Souriau-Sunbank Connection Technologies,", 0),
    ("ET82", "lighting", "The agreed sale of the lighting business to Signify for $1.4 billion", "On October 15, 2019, the registrant agreed to sell its lighting business to SIGNIFY N.V., a public company incorporated under the laws of the Netherlands.", 0),
    ("ET84", "hydraulics", "The agreed sale of the hydraulics business to Danfoss for $3.3 billion", "The purchase price is $3.3 Billion, subject to customary post-closing adjustments.", 0),
    ("ET85", "souriau", "Souriau-Sunbank bought", "We closed the acquisition of Souriau-Sunbank near the end of December,", 1),
    ("ET87", "lighting", "The lighting business sold", "We closed the sale of the Lighting business on March 2.", 1),
    ("ET90", "tripp", "The agreed purchase of Tripp Lite", "Under the terms of the agreement, Eaton will pay $1.65 billion for Tripp Lite.", 0),
    ("ET91", "cobham", "The agreed purchase of Cobham Mission Systems", "Under the terms of the agreement, Eaton will pay $2.83 billion for CMS, inclusive of $130 million in tax benefits.", 0),
    ("ET94", "tripp", "Tripp Lite bought", "During the quarter, the company closed the acquisitions of Tripp Lite and Green Motion,", 1),
    ("ET95", "cobham", "Cobham Mission Systems bought", "The company closed the acquisition of Cobham Mission Systems,", 1),
    ("ET95", "hydraulics", "The hydraulics business sold", "The Hydraulics sale to Danfoss closed August 2.", 1))]

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": norm(need(s, f"On {day}, Eaton's Board of Directors declared a quarterly dividend of ${money(q)} per ordinary share")),
        "note": f"${money(q)} a quarter, raised in February {y}"} for s, q, day, y in (
    ("ET74", 0.66, "February 28, 2018", 2018), ("ET79", 0.71, "February 27, 2019", 2019), ("ET86", 0.73, "February 26, 2020", 2020), ("ET93", 0.76, "February 24, 2021", 2021))]

# ── vintages ──
COMP = "Principal methods of competition in these segments are performance of products and systems, technology, customer service and support, and price."
RISK = "Future downturns in any of the markets could adversely affect revenues, operating results, and profitability."
BUY = {"ET74": ("ET73", "making our full year repurchases a total of $850 million,", "$850M of ordinary shares repurchased in 2017"),
       "ET79": ("ET78", "During 2018, share repurchases totaled 17.5 million shares, at a cost of $1.3 billion,", "$1.3 billion of ordinary shares repurchased in 2018"),
       "ET86": ("ET85", "Share repurchases in 2019 totaled $1.0 billion,", "$1.0 billion of ordinary shares repurchased in 2019"),
       "ET93": ("ET92", "share repurchases totaled $1.6 billion,", "$1.6 billion of ordinary shares repurchased in 2020")}
span = lambda ys: f"{min(ys)}" if len(ys) == 1 else f"{min(ys)}-{max(ys)}"
VINT = []
for sid, y in TEN_K.items():
    t = TXT[load(sid)]
    assert not re.search(r"\bcyclical", t, re.I) and not re.search(r"\bcloud\b|e-commerce|electronic commerce|\bonline|streaming|broadcast", t, re.I), (sid, "a word its readings say it lacks")
    retail = re.findall(r"[^.]{0,60}\bretail[^.]{0,20}", t, re.I)
    assert len(retail) == (y == 2020) and (not retail or "data centers, retail outlets, airports" in retail[0]), (sid, retail)
    assert not re.search(r"electric vehicle|electrif|cryptocurrenc|blockchain|bitcoin|digital currenc", t, re.I) and len(re.findall(r"combustion", t, re.I)) == (y == 2020), (sid, "a word its readings say it lacks")
    fyl = f"the FY{y} 10-K"
    pm_ = need(sid, re.search(rf"is a power management company with {y} net sales of \$\d+\.\d billion\.", t).group(0))
    use = need(sid, next(x for x in re.findall(r"These products are used wherever there is a demand for electrical power in [^.|]*\.", t)))
    dist = need(sid, re.search(rf"In {y}, \d+% of these segments' sales were made to \w+ large distributors of electrical products and electrical systems and services\.", t).group(0))
    hyd = need(sid, re.search(r"The principal markets for the Hydraulics segment include [^.|]*?(?=, construction)", t).group(0))
    assert "oil and gas" in hyd and "renewable energy" in hyd
    T = TEN[sid]
    ws = [need(sid, x).rstrip(".") for x in (pm_, COMP, RISK)]
    names = S5 if y == 2017 else SA if y == 2020 else S6
    i = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(rf"{names[0]} \| \d,\d+ \| \d,\d+ \| \d,\d+", norm(l)) and [num(c) for c in l.split("|")[1:]][0] > 6000
             and sum(get((sid, i), re.escape(x), 3, None, 9)[0] for x in names) == T[y]["sales"])
    gr = {x: get((sid, i), re.escape(x), 3, None, 9) for x in names}
    assert all(sum(v[i] for v in gr.values()) == T[y - i]["sales"] for i in range(3)), (sid, "segments", gr)
    z = STM[sid][y]
    fyk = f"FY{y % 100:02d}"
    ex = APART.get(fyk)
    zpt = z["pt"] - (ex[0] if ex else 0)
    need(*BUY[sid][:2])
    from_ = {}
    for x in range(y - 9, y + 1):
        from_.setdefault(T[x]["src"], []).append(x)
    older = [f"{span(v)} from {dict(ET63='the FY2015', ET68='the FY2016', ET74='the FY2017', ET79='the FY2018', ET86='the FY2019')[k]} one" for k, v in from_.items() if k != sid]
    epsn = {str(x): APART[f"FY{x % 100:02d}"][2] if f"FY{x % 100:02d}" in APART else T[x]["eps"] for x in range(y - 9, y + 1)}
    apart = [f"{x} ${money(epsn[str(x)])} without the {APART[f'FY{x % 100:02d}'][3]} (${money(T[x]['eps'])} reported), the figure its Q4 release publishes" for x in (2017, 2018) if x <= y]
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [k for k in from_ if k != sid] + [sid] + [s_ for s_, y_ in (("ET73", 2017), ("ET78", 2018)) if y_ <= y], "fy_label": fyk, "company": "Eaton Corporation plc",
         "exchange": "NYSE", "symbol": "ETN", "business_line": f"power management company ({'; '.join(names)})", "eps_normalized": epsn,
         "revenue_usd_b": {str(x): r4(T[x]["sales"] / 1000) for x in range(y - 9, y + 1)}, "diluted_shares_m": {str(x): T[x]["sh"] for x in range(y - 9, y + 1)},
         "normalization": f"GAAP diluted EPS from continuing operations, the five-year summary of the FY{y} 10-K (" + ", ".join(older) + "); " + "; ".join(apart)
                          + "; charges on " + {2017: "acquisitions", 2018: "acquisitions", 2019: "acquisitions and divestitures", 2020: "acquisitions, divestitures and restructuring"}[y] + " stay in, and so do 2012's transaction costs for Cooper and 2014's legal settlements and gain on the aerospace units sold (no figure without only these is published)",
         "pe_window_start": None, "one_off_test": {k: v for k, v in sorted(ONE_OFF.items()) if y - 9 <= int(k) <= y},
         "prev_fy_sales_growth": pct(T[y - 1]["sales"], T[y]["sales"]), "prev_fy_op_margin": round(m(z["op"], z["sales"]), 2), "prev_fy_pretax_margin": round(m(zpt, z["sales"]), 2),
         "prev_fy_pretax_margin_note": f"income before income taxes, ${zpt:,.0f}M" + (f" without the {JV if y == 2017 else ARBT} (${z['pt']:,.0f}M reported)" if ex else "") + f" on ${z['sales']:,.0f}M of net sales",
         "tax_rate": r4(z["tax"] / z["pt"]), "tax_note": f"${z['tax']:,.0f}M on the {'reported' if ex else 'same'} income ({sid})", "buyback_note": BUY[sid][2],
         "groups": [[x, v[0], gro(v)] for x, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment net sales, $M ({sid})",
         "why": f"DURABLE: the FY{y} 10-K does not call its business cyclical. The business: Eaton '{ws[0]}'; '{ws[1]}' (the Electrical segments); the risk: '{ws[2]}'",
         "theme_reads": {
             "CLOUD": f"is not applied: {fyl} does not mention the cloud, and data centers are one of the places that use its power equipment: '{use.rstrip('.')}'",
             "ECOMMERCE": f"is not applied: {fyl} mentions no online trade{', names retail outlets only among its customers' if retail else ' and no retail trade'}, and the Electrical segments sell through distributors: '{dist.rstrip('.')}'",
             "STREAMING": f"is not applied: {fyl} reports no television network and no pay-television service",
             "ENERGY_TRANSITION": f"is not applied: {fyl} reports no oil, gas or coal reserves and no refining; oil and gas and renewable energy are both customers' markets: '{hyd}'"}}
    if y >= 2018:                                         # the vintages in use when the later themes are live
        car = need(sid, re.search(r"The eMobility segment designs, manufactures, markets, and supplies [^.]*\.", t).group(0))
        ice = need(sid, "with particular weakness in the legacy internal combustion engine platforms") if y == 2020 else ""
        need(sid, "drivetrain, powertrain systems and critical components that reduce emissions and improve fuel economy")
        v["theme_reads"]["EV"] = (f"is not applied: no risk factor of {fyl} names a shift from combustion engines to electric vehicles; the Vehicle segment, {gr['Vehicle'][0] / z['sales'] * 100:.0f}% of FY{y} net sales, sells "
                                  f"'drivetrain, powertrain systems and critical components', and eMobility sells electrical parts for vehicles: '{car.rstrip('.')}'" + (f". It names combustion engines once, for the pandemic's effect on that segment's sales: '{ice}'" if ice else ""))
    if y >= 2019:
        v["theme_reads"]["CRYPTO"] = f"is not applied: {fyl} reports no payments network, bank or exchange and does not mention digital currencies"
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        assert v["revenue_usd_b"][str(a["fy"])] == a["revenue_usd_b"] and v["eps_normalized"][str(a["fy"])] == a["eps_normalized"] and v["diluted_shares_m"][str(a["fy"])] == a["diluted_shares_m"], p["quarter"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (p["quarter"], v["groups"], a["groups"])

# ── prices: the quarterly highs and lows of the FY2017 10-K, and the average prices of the fourth-quarter repurchases in all four ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31"), ("07-01", "09-30"), ("04-01", "06-30"), ("01-01", "03-31")]
ln = [i for i, l in enumerate(ROWS["ET74"]) if re.match(r"Market price per ordinary share", l)][0]
hl = {w: get(("ET74", ln), w, 8, None, 5) for w in ("High", "Low")}
for i in range(8):
    yy, (a, b) = 2017 - i // 4, Q_[i % 4]
    ds_ = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
    for x, j, f in ((hl["High"][i], 0, max), (hl["Low"][i], 1, min)):
        pc += 1
        w = f(PX[d][j] for d in ds_)
        if abs(x / w - 1) > 0.002:
            off_.append(("ET74", yy, 4 - i % 4, round(x, 2), round(w, 2)))
avg = 0
for sid, y in TEN_K.items():
    for mon, mm in (("October", "10"), ("November", "11"), ("December", "12")):
        x = get(sec(sid, r"^Month \| Total number of shares purchased"), mon, 2, None, 5)
        if x[0]:
            avg += 1
            ds_ = [d for d in DAYS if d[:7] == f"{y}-{mm}"]
            if not min(PX[d][1] for d in ds_) <= x[1] <= max(PX[d][0] for d in ds_):
                off_.append((sid, y, mon, x[1]))
print("price checks:", pc, "highs and lows,", avg, "repurchase averages; off:", off_)
assert pc == 16 and avg == 8 and not off_

sheet["sources"].update(SOURCES)
NEW = {"history_vintages": VINT, "recasts": RECASTS, "prints": out, "guides": GUIDES, "notes": NOTES, "dividends": DIV}
for k, v in NEW.items():
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in v), k
    sheet[k] += v
if "--check" in sys.argv:
    cur = json.load(open(OUT, encoding="utf-8"))
    cut = {**cur, "sources": {k: v for k, v in cur["sources"].items() if v["published"] <= RANGE_END}, **{k: [x for x in cur[k] if x["published"] <= RANGE_END] for k in LISTS}}
    same = cut == json.loads(json.dumps(sheet))
    print("fact sheet to", RANGE_END, "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_etn_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
