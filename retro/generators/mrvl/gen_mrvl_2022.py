#!/usr/bin/env python3
"""
Extend retro/facts/MRVL.json (Nasdaq: MRVL) with 2022-2026, asserting every 2008-2021 fact unchanged (retro/README.md, "MRVL 2022-2026"). The filer is
Marvell Technology, Inc. (CIK 1835632). The constants, readers, fill(), prices() and the guide helpers are those of gen_mrvl.py, gen_mrvl_2014.py and
gen_mrvl_2018.py, taken from their source.

    python3 retro/tools/edgar.py index 1058057 DIR
    python3 retro/tools/edgar.py index 1835632 DIR/new
    python3 retro/tools/edgar.py fetch 1835632 DIR/new --from 2021-04-01 --to 2026-12-23 --forms 8-K 8-K/A 8-K12B 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/mrvl/gen_mrvl_2022.py DIR     # -> retro/facts/MRVL.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_mrvl_2018.py writes. Every figure is
read by its row label from its own filing, every quotation is asserted word for word. The filings print thousands to the FY2022 10-K and millions to one
decimal after it; the sheet keeps thousands. Asserted: each column's gross profit, operating income and net income from its lines; the prior-quarter and
year-ago columns against those quarters' own releases, within the rounding to $0.1 million (RESTATED: the one exception); quarters adding to each year;
each Q4 release against the 10-K after it; the 10-Ks repeating earlier years; end markets adding to revenue; the one-off test of each year; 10-Qs against
their releases; the closing prices on the covers of the 10-Ks and the officers' purchases of 2025-09-25 against Yahoo's. Only filings dated to
2026-12-18 are read.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src14, _src18 = (open(os.path.join(HERE, n), encoding="utf-8").read() for n in ("gen_mrvl.py", "gen_mrvl_2014.py", "gen_mrvl_2018.py"))
_part = lambda a, b, src=_src: src[src.index(a):src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_mrvl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "1f699cbba5b8e7c7aac454f754d776fbfd4f3f2195c9ce57461390f60aac6101"
NEW_CIK_FROM = "2021-04-20"          # filings from this day sit under the new registrant
ACC.update({r[3]: r for r in json.load(open(os.path.join(DIR, "new", "allrows.json"))) if r[0] >= NEW_CIK_FROM})
TK, TQ, REL, K8, K8A = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "8-K_A__*")
R8 = "results (8-K)"
O_ = lambda n, y: f"the outlook for the {n} quarter of fiscal {y}"
SRC = {
    "MV141": ("0001835632-22-000006", REL, f"Q4 and full-year FY22 {R8}", f"the Q4 FY22 print, the FY2022 figures and {O_('first', 2023)}"),
    "MV142": ("0001835632-22-000016", TK, "FY2022 Form 10-K", "the FY2022 history vintage; the business, industry, cloud, dividend, repurchase and acquisition sentences; revenue by five end markets"),
    "MV143": ("0001835632-22-000021", REL, f"Q1 FY23 {R8}", f"the Q1 FY23 print and {O_('second', 2023)}"),
    "MV144": ("0001835632-22-000028", TQ, "Q1 FY23 Form 10-Q", "the resumed repurchases"),
    "MV145": ("0001835632-22-000038", REL, f"Q2 FY23 {R8}", f"the Q2 FY23 print and {O_('third', 2023)}"),
    "MV146": ("0001835632-22-000050", REL, f"Q3 FY23 {R8}", f"the Q3 FY23 print and {O_('fourth', 2023)}"),
    "MV147": ("0001193125-23-006474", REL, "Form 8-K of January 11, 2023", "the narrower range of revenue for the quarter ending January 28, 2023"),
    "MV148": ("0001835632-23-000007", REL, f"Q4 and full-year FY23 {R8}", f"the Q4 FY23 print, the FY2023 figures and {O_('first', 2024)}"),
    "MV149": ("0001835632-23-000013", TK, "FY2023 Form 10-K", "the FY2023 history vintage; the business, industry, cloud, dividend, repurchase and settlement sentences"),
    "MV150": ("0001835632-23-000022", REL, f"Q1 FY24 {R8}", f"the Q1 FY24 print and {O_('second', 2024)}"),
    "MV151": ("0001835632-23-000036", REL, f"Q2 FY24 {R8}", f"the Q2 FY24 print and {O_('third', 2024)}"),
    "MV152": ("0001835632-23-000044", REL, f"Q3 FY24 {R8}", f"the Q3 FY24 print and {O_('fourth', 2024)}"),
    "MV153": ("0001835632-24-000004", REL, f"Q4 and full-year FY24 {R8}", f"the Q4 FY24 print, the FY2024 figures and {O_('first', 2025)}"),
    "MV154": ("0001835632-24-000005", REL, "Form 8-K of March 7, 2024", "the $3 billion addition to the repurchase program"),
    "MV155": ("0001835632-24-000009", TK, "FY2024 Form 10-K", "the FY2024 history vintage; the business, industry, cloud, artificial intelligence, dividend, repurchase and restructuring sentences"),
    "MV156": ("0001835632-24-000060", REL, f"Q1 FY25 {R8}", f"the Q1 FY25 print and {O_('second', 2025)}"),
    "MV157": ("0001835632-24-000140", REL, f"Q2 FY25 {R8}", f"the Q2 FY25 print and {O_('third', 2025)}"),
    "MV158": ("0001835632-24-000193", REL, "Form 8-K of December 2, 2024", "the five-year agreement with Amazon Web Services"),
    "MV159": ("0001835632-24-000197", REL, f"Q3 FY25 {R8}", f"the Q3 FY25 print and {O_('fourth', 2025)}"),
    "MV160": ("0001835632-25-000051", REL, f"Q4 and full-year FY25 {R8}", f"the Q4 FY25 print, the FY2025 figures and {O_('first', 2026)}"),
    "MV161": ("0001835632-25-000057", TK, "FY2025 Form 10-K", "the FY2025 history vintage; the business, industry, cloud, artificial intelligence, dividend, repurchase and restructuring sentences"),
    "MV162": ("0001193125-25-074816", REL, "Form 8-K of April 7, 2025", "the agreement to sell the automotive ethernet business to Infineon"),
    "MV163": ("0001193125-25-113881", REL, "Form 8-K of May 6, 2025", "the narrower range of revenue for the quarter ended May 3, 2025"),
    "MV164": ("0001835632-25-000115", REL, f"Q1 FY26 {R8}", f"the Q1 FY26 print and {O_('second', 2026)}"),
    "MV165": ("0001193125-25-180425", REL, "Form 8-K of August 14, 2025", "the completed sale of the automotive ethernet business"),
    "MV166": ("0001835632-25-000187", REL, f"Q2 FY26 {R8}", f"the Q2 FY26 print and {O_('third', 2026)}"),
    "MV167": ("0001193125-25-214314", REL, "Form 8-K of September 24, 2025", "the $5 billion addition to the repurchase program and the accelerated repurchase"),
    "MV168": ("0001835632-25-000193", REL, f"Q3 FY26 {R8}", f"the Q3 FY26 print and {O_('fourth', 2026)}"),
    "MV169": ("0001193125-25-305289", K8, "Form 8-K of December 2, 2025", "the agreement to acquire Celestial AI Inc."),
    "MV170": ("0001193125-26-032861", REL, "Form 8-K/A of February 2, 2026", "the completed acquisition of Celestial AI"),
    "MV171": ("0001835632-26-000006", REL, f"Q4 and full-year FY26 {R8}", f"the Q4 FY26 print, the FY2026 figures and {O_('first', 2027)}"),
    "MV172": ("0001835632-26-000011", TK, "FY2026 Form 10-K", "the FY2026 history vintage; the business, industry, cloud, artificial intelligence, dividend, repurchase and sale sentences; revenue by two end markets"),
    "MV173": ("0001193125-26-134462", K8, "Form 8-K of March 31, 2026", "the $2 billion of preferred stock sold to NVIDIA"),
    "MV174": ("0001835632-26-000014", REL, f"Q1 FY27 {R8}", f"the Q1 FY27 print and {O_('second', 2027)}"),
    "MV175": ("0001193125-26-356217", K8, "Form 8-K of August 19, 2026", "the commercial agreement with Google and its warrant"),
    "MV176": ("0001835632-26-000022", REL, f"Q2 FY27 {R8}", f"the Q2 FY27 print and {O_('third', 2027)}"),
    "MV177": ("0001193125-26-442714", REL, "Form 8-K of November 2, 2026", "the agreement to acquire Lumentum Holdings Inc. and the narrower range of revenue for the quarter ended October 31, 2026"),
    "MV178": ("0001104659-26-133339", REL, f"Q3 FY27 {R8}", f"the Q3 FY27 print and {O_('fourth', 2027)}"),
}
# read for the check against the release only (MV144 is one of them and a source)
TENQ = {"MV143": "0001835632-22-000028", "MV145": "0001835632-22-000041", "MV146": "0001835632-22-000053", "MV150": "0001835632-23-000029", "MV151": "0001835632-23-000038", "MV152": "0001835632-23-000046",
        "MV156": "0001835632-24-000063", "MV157": "0001835632-24-000142", "MV159": "0001835632-24-000200", "MV164": "0001835632-25-000117", "MV166": "0001835632-25-000189", "MV168": "0001835632-25-000197",
        "MV174": "0001835632-26-000019", "MV176": "0001835632-26-000025", "MV178": "0001835632-26-000034"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_mrvl.py (readers, prices)", "exec"))
folder = lambda acc: os.path.join(DIR, "new") if ACC[acc][0] >= NEW_CIK_FROM else DIR
exec(compile(_part("def load(sid):", "exec(compile(_part(\"pct = lambda a, b\"", _src18), "gen_mrvl_2018.py (load)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_mrvl.py (helpers)", "exec"))
exec(compile(_part("NEXT = {1:", 'for q, s in (("Q2 FY07"').split("GP_L, INV_L")[0], "gen_mrvl.py (next prints)", "exec"))
exec(compile(_part("def fill(p, me, old):", "def add_print("), "gen_mrvl.py (fill)", "exec"))
qt = lambda s, x: f"'{need(s, x)}'"
exec(compile(_part('REV_L, COGS_L, GP_L', "LS_L, RS_L =", _src18), "gen_mrvl_2018.py (labels)", "exec"))
LS_L, RS_L = r"Legal settlement(?: \(a\))?", r"Restructuring related charges(?: \(gains?\))?(?:, net)?"
exec(compile(_part("WORD = r", "SO, BSH = r", _src18), "gen_mrvl_2018.py (labels)", "exec"))
exec(compile(_part("SO, BSH = r", "KEYS = (", _src18), "gen_mrvl_2018.py (anchors)", "exec"))
WA = r"Weighted[ -]average shares(?: outstanding - common stock and preferred stock assuming conversion)?:"
KEYS = ("sales", "gp", "rd", "sga", "oi", "eps")
CONT = "from continuing operations"


def km(sid, label, n, after=None, nth=0):
    """n figures of a row in thousands of dollars: the filings print thousands to the FY2022 10-K, millions after it."""
    v = nums(sid, label, n, after, nth)
    return [int(x) for x in v] if sid in ("MV141", "MV142") else [round(x * 1000) for x in v]


NEAR = lambda a, b, tol=100: abs(a - b) <= tol          # two figures for one thing, the later one rounded to $0.1 million (and made to add)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
sheet.pop("fiscal_calendar_2022_2026", None)
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_mrvl_2018.py's sheet"

WHEN = {}
for sid, (acc, doc, title, supports) in SRC.items():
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
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Marvell Technology, Inc., {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1835632/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)

# ── the quarters already in the sheet ──
Q = {}
for p in sheet["prints"]:
    x = {**p, **{a: v for y in sheet["print_revisions"] if y["quarter"] == p["quarter"] for a, v in y.items()}}
    r = x["raw"]
    Q[p["quarter"]] = dict(sales=r["sales_k"], gp=r["gross_profit_k"], rd=r["rd_k"], sga=r["sga_k"], oi=r["op_income_k"], eps=x["eps_q"], inv=r["inventory_k"], source=p["source"], ni=None)
END = {"Q4 FY22": "2022-01-29", "Q1 FY23": "2022-04-30", "Q2 FY23": "2022-07-30", "Q3 FY23": "2022-10-29", "Q4 FY23": "2023-01-28", "Q1 FY24": "2023-04-29", "Q2 FY24": "2023-07-29", "Q3 FY24": "2023-10-28",
       "Q4 FY24": "2024-02-03", "Q1 FY25": "2024-05-04", "Q2 FY25": "2024-08-03", "Q3 FY25": "2024-11-02", "Q4 FY25": "2025-02-01", "Q1 FY26": "2025-05-03", "Q2 FY26": "2025-08-02", "Q3 FY26": "2025-11-01",
       "Q4 FY26": "2026-01-31", "Q1 FY27": "2026-05-02", "Q2 FY27": "2026-08-01", "Q3 FY27": "2026-10-31"}


def column(s, n, j):
    """The j-th of n columns of a release's statement of operations, checked against its own subtotals."""
    t = load(s)
    body = t[re.search(SO, t).end():re.search(BSH, t).start()]         # the statement alone
    has = lambda lab: bool(re.search(lab + r" \| [\d(—]", body))
    c = lambda lab, f=km: f(s, lab, n, after=SO)[j]
    x = dict(sales=c(REV_L), cogs=c(COGS_L), gp=c(GP_L), rd=c(RD_L), sga=c(SGA_L), restr=c(RS_L), legal=c(LS_L) if has(LS_L) else 0, oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), eps=c(EPS_L, nums), source=s)
    x["sh"] = km(s, "Diluted", n, after=WA)[j]
    assert x["sales"] - x["cogs"] == x["gp"] and x["gp"] - x["rd"] - x["sga"] - x["restr"] - x["legal"] == x["oi"] and x["pt"] - x["tax"] == x["ni"], (s, j, x)
    assert abs(x["ni"] / x["sh"] - x["eps"]) < 0.0056, (s, j, x)
    return x


PR = []
RESTATED = {("Q2 FY23", "prev"): "a legal settlement of $15.0M taken out of selling, general and administrative expense onto a line of its own"}
exec(compile(_part("def debt_words(s):", "def add_print(q, s, quote, n=3", _src18).replace("v = k(s,", "v = km(s,"), "gen_mrvl_2018.py (debt)", "exec"))


def compare(q, which, was, own):
    """A column for an earlier quarter against that quarter's own figures, within the rounding to $0.1 million."""
    same = all(NEAR(was[z], own[z]) for z in KEYS if z != "eps") and was["eps"] == own["eps"]
    assert same != ((q, which) in RESTATED), (q, which, {z: (was[z], own[z]) for z in KEYS})
    assert own["ni"] is None or NEAR(was["ni"], own["ni"]), (q, which, "net income")
    return same


def add_print(q, s, quote, n=3, note=None):
    """One release: this quarter, the quarter before and the year-ago quarter, each as this release prints it."""
    qn, y = int(q[1]), 2000 + int(q[-2:])
    me, before, was = column(s, n, 0), column(s, n, 1), column(s, n, 2)
    ago_q, prev_q = f"Q{qn} FY{(y - 1) % 100:02d}", f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"
    prev, old = Q[prev_q], Q[ago_q]
    compare(q, "prev", before, prev)
    assert compare(q, "ago", was, old)
    t = WHEN[s]
    inv2 = km(s, "Inventories", 2, after=BSH)
    me["inv"] = inv2[0]
    assert not re.search(r"Short-term investments \| [\d—]", load(s)[re.search(BSH, load(s)).end():])
    cash = km(s, "Cash and cash equivalents", 2, after=BSH)[0]
    if qn == 4:                 # the year-ago balance sheet is in the release
        assert NEAR(inv2[1], old["inv"]), (q, inv2, old["inv"])
    raw = dict(sales_k=me["sales"], sales_prior_k=was["sales"], sales_prev_q_k=before["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=was["gp"], op_income_k=me["oi"],
               op_income_prior_k=was["oi"], rd_k=me["rd"], rd_prior_k=was["rd"], sga_k=me["sga"], sga_prior_k=was["sga"], inventory_k=me["inv"], inventory_prior_k=inv2[1] if qn == 4 else old["inv"])
    Q[q] = me
    assert t.hour >= 16, (s, "not after the close")
    p = {"quarter": q, "fy": y, "q": qn, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
         "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": END[q], "raw": raw,
         "extra_sources": list(dict.fromkeys(x for x in (old["source"], prev["source"]) if x != s))}
    fill(p, me, was)
    act = f"restructuring related charges {mil(me['restr'])} on a line of their own" if me["restr"] > 0 else f"a restructuring related gain of {mil(-me['restr'])} on a line of its own"
    if me["legal"]:
        act = f"a legal settlement {mil(me['legal'])} and " + act.replace("on a line of their own", "on lines of their own").replace("on a line of its own", "on lines of their own")
    p.update(diluted_shares_m=round(me["sh"] / 1000, 3), cash_text=f"cash and cash equivalents {mil(cash)}", debt_note=debt_words(s),
             activity_note=act, next_print=NEXT[qn].format(f"{(y + (qn == 4)) % 100:02d}"), note=note, outlook=need(s, quote))
    PR.append(p)
    return p


OTH = lambda s, n: km(s, r"(?:Other income \(expense\)|Other expense|Interest income and other|Other income), net", n, after=SO)
FVC, FVF = "Change in fair value of contingent consideration liability", "Change in fair value of forward stock purchase contract"


def fair(s, n):
    """The two changes in fair value of the cash-flow statement, this quarter's."""
    a, b = km(s, FVC, n)[0], km(s, FVF, n)[0]
    m = lambda v, up, dn: f"{up if v > 0 else dn} of {mil(abs(v))}"
    return f"other income and expense hold {m(a, 'a loss', 'a gain')} on the fair value of contingent consideration and {m(b, 'a loss', 'a gain')} on a forward stock purchase contract"


add_print("Q4 FY22", "MV141", "Revenue grew in all five of our end markets in the fourth quarter, with strong contributions from cloud, 5G and auto, which together represented 40% of total revenue", n=5,
          note="the year-ago quarter holds no revenue of Inphi, acquired on April 20, 2021, or of Innovium, acquired on October 5, 2021")
add_print("Q1 FY23", "MV143", "We are guiding for growth to continue in the second quarter, projecting revenue at the midpoint to grow 5 percent sequentially and 41 percent year over year",
          note=f"the year-ago quarter holds Inphi from April 20, 2021 alone; provision for income taxes {mil(column('MV143', 3, 0)['tax'])} on income before taxes of {mil(column('MV143', 3, 0)['pt'])}")
add_print("Q2 FY23", "MV145", "Looking ahead, we expect sequential revenue growth to accelerate in the fourth quarter as supply constraints begin to ease", n=5,
          note=f"the settlement {qt('MV145', 'Relates to a settlement in principle of a contractual dispute')}; this release takes {mil(column('MV145', 5, 1)['legal'])} of it out of the selling, general and administrative expense of the quarter before")
add_print("Q3 FY23", "MV146", "Inventory reductions, in particular at our storage customers, are impacting our near-term results and guidance", n=5)
add_print("Q4 FY23", "MV148", "While inventory corrections and resulting changes in product mix are impacting our guidance for fiscal first quarter revenue and gross margin, we expect these headwinds to subside later in fiscal 2024", n=5)
add_print("Q1 FY24", "MV150", "While we are still in the early stages of our AI ramp, we are forecasting our AI revenue in fiscal 2024 to at least double from the prior year")
add_print("Q2 FY24", "MV151", "Our strategy to focus on data infrastructure across a diverse set of end markets is serving us well despite the backdrop of a softening macroenvironment", n=5)
add_print("Q3 FY24", "MV152", "Revenue from our datacenter end market grew over 20% sequentially in the third quarter, and we expect growth of over 30% sequentially in our fourth quarter", n=5)
add_print("Q4 FY24", "MV153", "While we are forecasting soft demand impacting consumer, carrier infrastructure, and enterprise networking in the near term, we expect revenue declines in these end markets to be behind us after the first quarter", n=5,
          note=f"a 14-week quarter, the fiscal year ended {qt('MV153', 'February 3,2024')} having 53 weeks by the calendar rule each 10-K states; provision for income taxes {mil(column('MV153', 5, 0)['tax'])} on a loss before taxes")
add_print("Q1 FY25", "MV156", "Our data center revenue grew 87% year over year, with the start of a ramp in our custom AI programs complementing our substantial base of electro-optics revenue")
add_print("Q2 FY25", "MV157", "Next quarter, we expect our combined enterprise networking and carrier end markets to return to growth, while our data center end market growth accelerates", n=5)
add_print("Q3 FY25", "MV159", "The exceptional performance in the third quarter, and our strong forecast for the fourth quarter, are primarily driven by our custom AI silicon programs, which are now in volume production", n=5,
          note=f"restructuring and other related items of {mil(km('MV159', r'Restructuring related charges ?[(]a[)]', 5)[0])} in the release's reconciliation, cost of goods sold included")
add_print("Q4 FY25", "MV160", "We expect first-quarter revenue growth of over 60 percent year-over-year at the mid-point of guidance, and we anticipate strong revenue growth for the full fiscal year", n=5,
          note="the year-ago quarter has 14 weeks")
add_print("Q1 FY26", "MV164", "This momentum is being fueled by strong AI demand in the data center end market, where our revenue is benefiting from the rapid scaling of our custom silicon programs and robust shipments of our electro-optics products")
add_print("Q2 FY26", "MV166", "Our custom AI design activity is at an all-time high, with the Marvell team now engaged in over 50 new opportunities across more than 10 customers", n=5)
GAIN = -km("MV168", "Gain on sale of business", 4)[0]
add_print("Q3 FY26", "MV168", "We are guiding for robust growth in the fourth quarter and are on track for a strong finish to the fiscal year, with full-year revenue growth forecasted to exceed 40%", n=5,
          note=f"the quarter's income holds the gain of {mil(GAIN)} before taxes on the business sold to Infineon; "
               + qt("MV168", "Marvell's results for the third quarter of fiscal 2026 include the results of the automotive ethernet business through the sale date, while prior periods presented include the results of the automotive ethernet business for the entire period"))
add_print("Q4 FY26", "MV171", "We expect year-over-year revenue growth to accelerate each quarter in fiscal 2027, driven by continued strength in our data center business, with bookings continuing to grow at a record pace", n=5,
          note="the year-ago quarter holds the automotive ethernet business, sold on August 14, 2025")
add_print("Q1 FY27", "MV174", "We are seeing exceptional AI-related bookings, and as a result, we are significantly raising Marvell’s revenue outlook for both fiscal 2027 and fiscal 2028 compared with the guidance we provided last quarter",
          note=qt("MV174", "Marvell’s financial results include the results of Celestial and XConn for the period from the dates of acquisition through the first quarter of fiscal 2027") + "; " + fair("MV174", 2))
add_print("Q2 FY27", "MV176", "Given this strength, we are again raising our revenue outlook for both fiscal 2027 and fiscal 2028 compared with the guidance we provided last quarter", n=5, note=fair("MV176", 4))
add_print("Q3 FY27", "MV178", "AI-related bookings remain exceptionally strong, and we expect our revenue growth to accelerate further in the fourth fiscal quarter, with our Data Center business more than doubling year over year", n=5,
          note=fair("MV178", 4))
assert [len([p for p in PR if p["fy"] == y]) for y in range(2022, 2028)] == [1, 4, 4, 4, 4, 3]

# each 10-Q repeats its release
for s, acc in TENQ.items():
    q = next(p["quarter"] for p in PR if p["source"] == s)
    f = glob.glob(os.path.join(folder(acc), "tenq", acc, "10-Q__*.rows.txt"))
    assert len(f) == 1, (acc, f)
    t = open(f[0], encoding="utf-8", errors="replace").read()
    first = lambda lab: round(num(re.search(rf"^{lab} \| \$?\s*(\(?[\d,.]+\)?)", t, re.M)[1]) * 1000)
    got = {z: first(lab) for z, lab in (("sales", REV_L), ("gp", GP_L), ("rd", RD_L), ("sga", SGA_L), ("oi", OI_L), ("inv", r"Inventories(?:, net)?"), ("ni", NI_L))}
    assert got == {z: Q[q][z] for z in got}, (q, got, {z: Q[q][z] for z in got}, "the 10-Q differs from the release")

# ── full years: the vintages and the Q4 releases ──
FYS = {"MV142": 2022, "MV149": 2023, "MV155": 2024, "MV161": 2025, "MV172": 2026}
NAME = {s: f"FY{y} 10-K" for s, y in {"MV100": 2017, "MV107": 2018, "MV115": 2019, "MV127": 2020, "MV134": 2021, **FYS}.items()}
OLD = sheet["history_vintages"][-1]
GONE = {2016: -1.45, 2017: 0.14, 2019: -0.30, 2020: 2.34, 2021: -0.41}
KNOWN = {int(y): (OLD["eps_normalized"].get(y, GONE.get(int(y))), round(OLD["revenue_usd_b"][y] * 1e6), OLD["diluted_shares_m"][y], s) for y, s in OLD["eps_sources"].items()}
CSO = r"CONSOLIDATED STATEMENTS OF OPERATIONS(?: AND COMPREHENSIVE (?:INCOME \(LOSS\)|LOSS))? \("
SEL, IS = {}, {}
for s, y in FYS.items():
    c = lambda lab, i=0: km(s, lab, 3, after=CSO)[i]
    e, rv, sh = nums(s, EPS_L, 3, after=CSO), km(s, REV_L, 3, after=CSO), km(s, "Diluted", 3, after="Weighted[ -]average shares:")
    SEL[s] = {y - i: (e[i], rv[i], sh[i] / 1000, s) for i in range(3)}
    ls = c(LS_L) if y < 2026 else 0
    x = IS[y] = dict(rev=c(REV_L), revp=c(REV_L, 1), gp=c(GP_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), legal=ls, restr=c(RS_L),
                     ocf=km(s, "Net cash provided by operating activities", 3)[0], capex=-km(s, "Purchases of property and equipment", 3)[0])
    assert abs(x["ni"] / 1000 / SEL[s][y][2] - SEL[s][y][0]) < 0.0051 and x["pt"] - x["tax"] == x["ni"] and x["rev"] - c(COGS_L) == x["gp"], (y, x, SEL[s][y])
    assert x["gp"] - c(RD_L) - c(SGA_L) - ls - x["restr"] == x["oi"], (y, x)
for y in range(2022, 2027):
    for z in ("sales", "oi", "gp", "ni"):
        q4 = [Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)]
        if None not in q4:       # the sheet keeps no net income for fiscal 2022's first three quarters
            assert NEAR(sum(q4), IS[y][{"sales": "rev"}.get(z, z)], 0 if y == 2022 else 100), (y, z, sum(q4), IS[y])
FYA = {}
for s, nx in (("MV141", "MV142"), ("MV148", "MV149"), ("MV153", "MV155"), ("MV160", "MV161"), ("MV171", "MV172")):
    y, c, b = FYS[nx], column(s, 5, 3), column(s, 5, 4)
    x = FYA[y] = dict(rev=c["sales"], revp=b["sales"], gp=c["gp"], oi=c["oi"], pt=c["pt"], tax=c["tax"], ni=c["ni"], eps=c["eps"], sh=c["sh"] / 1000)
    assert all(x[z] == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")) and x["eps"] == SEL[nx][y][0] and x["sh"] == SEL[nx][y][2], (y, x, IS[y])
    need(s, "Non-GAAP diluted net income per share")
exec(compile(_part("NOFIG = ", "# the one-off test", _src18), "gen_mrvl_2018.py (words)", "exec"))

# the one-off test (the AAPL FY2002 test and its AVGO mirror), $ thousands: a loss with or without the restructuring and settlement lines; fiscal 2023 would
# be a profit without its remeasured deferred taxes too, but no company figure says so (the FY2007 and FY2016 reading); fiscal 2026 without its gain
assert all(IS[y]["ni"] < 0 and IS[y]["ni"] + IS[y]["restr"] + IS[y]["legal"] < 0 for y in (2022, 2023, 2024, 2025)), IS
SG = km("MV149", "Singapore incentive rate extension", 3)[0]
need("MV149", "resulting in a $213.6 million reduction to our net deferred tax assets in Singapore")
assert SG == 213600 and round((IS[2023]["ni"] + IS[2023]["restr"] + IS[2023]["legal"] + SG) / 1000, 1) == 171.7
assert GAIN == 1830400 == -km("MV171", "Gain on sale of business", 4)[2] and IS[2026]["ni"] - GAIN < GAIN and IS[2026]["ni"] - GAIN * 0.79 < GAIN * 0.79, "distorted before and after tax at 21%"
need("MV172", "we recorded a pre-tax gain on sale of $1.8 billion, which is included in interest income and other, net in the Consolidated Statements of Operations")
exec(compile(_part("W = {2016:", "assert (IS[2020]", _src18), "gen_mrvl_2018.py (excluded years)", "exec"))
LOSS_ = f"; {NOFIG}, so no P/E (the XOM FY2020 rule); excluded as the latest year, it leaves only itself"
W.update({
    2022: lambda doc: f"a loss: $(0.53) a diluted share as reported ({doc}), after $32.3M of restructuring related charges{LOSS_}",
    2023: lambda doc: f"a loss: $(0.19) a diluted share as reported ({doc}), after a legal settlement of $100.0M, $21.6M of restructuring related charges and $213.6M of tax expense on deferred taxes remeasured in Singapore{LOSS_}",
    2024: lambda doc: f"a loss: $(1.08) a diluted share as reported ({doc}), after $131.1M of restructuring related charges and income taxes of $174.7M{LOSS_}",
    2025: lambda doc: f"a loss: $(1.02) a diluted share as reported ({doc}), after $353.9M of restructuring related charges{LOSS_}",
    2026: lambda doc: f"distorted by one-off benefits: $3.07 a diluted share as reported ({doc}), $2,670.1M, with a gain of $1,830.4M before taxes on the automotive ethernet business sold to Infineon: more than the $839.7M left without it "
                      f"(the AVGO FY2018 mirror of the AAPL FY2002 test), and {NOFIG}, so the year is excluded; as the latest year it leaves only itself (the NKE FY2018 rule)"})
assert (IS[2022]["restr"], IS[2023]["legal"], IS[2023]["restr"], IS[2024]["restr"], IS[2024]["tax"], IS[2025]["restr"], IS[2026]["ni"]) == (32342, 100000, 21600, 131100, 174700, 353900, 2670100)
margin = lambda a, b: round(a / b * 100 + 0.0, 2)
exec(compile(_part("def fya(y):", "for p in PR:\n    if p[\"q\"] == 4:"), "gen_mrvl.py (full-year actuals)", "exec"))
TAXW = lambda x: "" if x["pt"] > 0 and 0 <= x["tax"] < x["pt"] else " (more than the year's income before taxes)" if x["pt"] > 0 < x["tax"] else " (a benefit)" if x["pt"] > 0 else f" (a {'benefit' if x['tax'] < 0 else 'charge'} on a loss)"
for p in PR:
    if p["q"] == 4:
        a = fya(p["fy"])
        a["tax_note"] = a["tax_note"].replace(" (a charge on a loss)", "") + TAXW(FYA[p["fy"]])
        if p["fy"] == 2026:
            a.update(eps_normalized=None, excluded_note=W[2026]("Q4 FY26 release"), normalization_note="FY26 excluded: distorted by one-off benefits (Q4 FY26 release)")
        p["fy_actual"] = a

FABLESS = {**{s: "a fabless semiconductor supplier of high-performance standard and semi-custom products" for s in ("MV142", "MV149", "MV155")}, **{s: "a fabless supplier of high-performance semiconductor products" for s in ("MV161", "MV172")}}
COMP = "The markets for our products are intensely competitive, and are characterized by rapid technological change"
CYC = "business cycles and seasonal trends of the computing, infrastructure, semiconductor and related industries and end markets"
DIVS = {s: f"quarterly cash dividends of $0.06 per share payable to holders of our common stock in each quarter of fiscal {y}" for s, y in FYS.items()}
BB = {"MV142": "Although stock repurchases are temporarily suspended, we have $564.5 million of repurchase authority remaining under our current stock repurchase program",
      "MV149": "there was $449.5 million remaining available for future stock repurchases", "MV155": "$3.3 billion remains available for future stock repurchases as of March 6, 2024",
      "MV161": "there was $2.6 billion remaining available for future stock repurchases", "MV172": "there was $5.5 billion remaining available for future stock repurchases"}
CAL = "fiscal year is the 52- or 53-week period ending on the Saturday closest to January 31"
CLOUD = ("high-speed optical communication semiconductor solutions for inside cloud data centers", "high-speed interconnect semiconductor solutions for inside cloud data centers")
RX = {"ECOMMERCE": (r"(?i)e-commerce|online retail", "names no online retailing"), "STREAMING": (r"(?i)\bstreaming\b", None), "CRYPTO": (r"(?i)crypto(?:currenc|\b)|bitcoin|blockchain|digital currenc", "names no digital currencies"),
      "ENERGY_TRANSITION": (r"(?i)renewable energy|fossil|climate policy|solar (?:power|energy)", None), "EV": (r"(?i)electric(?:al)? vehicle|electrification|\bEVs?\b", "names no electric vehicles"),
      "GLP1": (r"(?i)GLP-?1|obesity|semaglutide", "names no such drugs"), "GENAI": (r"(?i)generative|\bGenAI\b|ChatGPT", None)}
CLIM = {"MV142": "Marvell recognizes that climate change may pose potential risks and may create potential opportunities to our organization", "MV149": "We recognize that climate change may pose potential risks and may create potential",
        "MV155": "We are working on climate change mitigation and adaptation strategies in our direct operations and supply chain", **{s: "Addressing climate change-related issues is an important priority for Marvell and our stakeholders" for s in ("MV161", "MV172")}}
AI = {"MV142": "Cloud and on-premise Artificial intelligence (AI) systems", "MV149": "Cloud and on-premise Artificial intelligence (AI) systems", "MV155": "Cloud and on-premise Artificial intelligence (“AI”) systems",
      "MV161": "Cloud and on-premise Artificial intelligence (“AI”) systems", "MV172": "Cloud and on-premise Artificial intelligence (“AI”) systems"}


def reads(s):
    """Each theme live while the vintage stands, on the 10-K's own words: Marvell's market, or no word of it."""
    doc, t = NAME[s], load(s)
    hit = lambda th: re.search(RX[th][0], t)
    out = {"CLOUD": f"is Marvell's own market in the {doc}: '{need(s, CLOUD[s in ('MV161', 'MV172')])}' describes its chips; it names no loss of business to the cloud, so out of scope (the MU, AMD and NVDA reading)"}
    for th in ("ECOMMERCE", "ENERGY_TRANSITION", "STREAMING", "EV", "CRYPTO"):
        what = RX[th][1]
        if th == "ENERGY_TRANSITION":
            assert not hit(th), (s, th, hit(th)[0])
            out[th] = f"is not in the {doc}, which speaks of climate alone ('{need(s, CLIM[s])}') and names no fuel: out of scope"
        elif th == "EV" and hit(th):
            assert s in ("MV155", "MV161")
            out[th] = f"is a market for Marvell's own chips in the {doc} (its products are used in '{need(s, 'battery electric vehicles')}' and in '{need(s, 'internal combustion engine')}' vehicles alike): out of scope"
        else:
            assert not hit(th), (s, th, hit(th)[0])
            out[th] = f"has no word in the {doc}" + (f", which {what}" if what else "") + ": out of scope"
    own = f"is Marvell's own market in the {doc}: '{need(s, AI[s])}' is among the uses it lists for its data center chips"
    if s == "MV172":
        assert hit("GENAI")
        own += (f"; under its risks it says that AI tools '{need(s, 'could fundamentally alter the semiconductor industry and disrupt our business model and operations')}' and, by letting customers design their own chips, '{need(s, 'could reduce demand for our products and erode our market share')}': "
                "a risk to who designs the chips, not a substitute for them")
    else:
        assert not hit("GENAI"), (s, hit("GENAI")[0])
        own += ", and it has no word on generative AI"
    out["GENAI"] = own + "; the theme covers software seats, services and content, so out of scope (the MU, AMD and NVDA reading)"
    if FYS[s] >= 2023:                  # live from 2023-08-08, while the FY2023 10-K stands
        assert not hit("GLP1"), (s, hit("GLP1")[0])
        out["GLP1"] = f"has no word in the {doc}, which {RX['GLP1'][1]}: out of scope"
    return out


ACTION = {
    "MV142": f"{qt('MV142', 'On April 20, 2021, we completed our acquisition of Inphi Corporation')}; {qt('MV142', 'On October 5, 2021, we completed our acquisition of Innovium, Inc.')} (FY2022 10-K)",
    "MV149": f"{qt('MV149', 'We recorded a charge of $100.0 million in fiscal year 2023 related to the settlement of a contractual dispute')}; "
             f"{qt('MV149', 'We resumed our stock repurchase program in the first quarter of fiscal 2023, which had been temporarily suspended in fiscal 2021 to preserve cash during the COVID-19 pandemic')} (FY2023 10-K)",
    "MV155": f"{qt('MV155', 'We recorded total restructuring related charges of $131.1 million in fiscal 2024 as a result of our restructuring plan to streamline our organization and optimize resources')} (FY2024 10-K)",
    "MV161": f"{qt('MV161', 'a restructuring plan was initiated during the third quarter of fiscal 2025 to increase research and development investment in the data center end market')}; "
             f"{qt('MV161', 'During fiscal 2025, the Company issued a warrant to a customer for the purchase of up to 4.2 million shares')} (FY2025 10-K)",
    "MV172": f"{qt('MV172', 'On August 14, 2025, we completed the sale of our automotive ethernet business to Infineon Technologies AG for $2.5 billion in cash')}; "
             f"{qt('MV172', 'On February 2, 2026, we completed our acquisition of Celestial AI, Inc. and on February 10, 2026, we completed our acquisition of XConn Technologies')} (FY2026 10-K)"}
FIVE_M = ("Data center", "Enterprise networking", "Carrier infrastructure", "Consumer", "Automotive/industrial")
VINT = []
for s, y in FYS.items():
    doc, tag, x = NAME[s], f"FY{y % 100:02d}", IS[y]
    for yy, v in SEL[s].items():       # a later 10-K repeats the year as the one before printed it, but for the rounding to $0.1 million
        if yy in KNOWN:
            assert v[0] == KNOWN[yy][0] and NEAR(v[1], KNOWN[yy][1]) and abs(v[2] - KNOWN[yy][2]) < 0.051, (s, yy, v, KNOWN[yy])
        KNOWN[yy] = v
    allv = {yy: KNOWN[yy] for yy in range(y - 9, y + 1)}
    out_ = [yy for yy, v in allv.items() if v[0] < 0 or yy in (2017, 2020, 2026)]
    excluded = {str(yy): W[yy](NAME[allv[yy][3]]).replace("; excluded as the latest year, it leaves only itself", "; excluded, a gap") if yy < y else W[yy](NAME[allv[yy][3]]) for yy in out_}
    excluded = {yy: t.replace("; as the latest year it leaves only itself (the NKE FY2018 rule)", ", a gap") if int(yy) < y else t for yy, t in excluded.items()}
    eps = {str(yy): v[0] for yy, v in allv.items() if yy not in out_}
    srcs = {str(yy): v[3] for yy, v in allv.items()}
    names = ("Data center", "Communications and other") if y == 2026 else FIVE_M
    g, unit = {}, 1 if y == 2022 else 1000
    for n in names:
        m = re.search(rf"(?<![\w-]){n} \| ([\d,.]+) \| \d+% \| ([\d,.]+) \| \d+% \| [\d,.]+ \| \d+%", load(s))
        check(s, m[0])
        g[n] = [round(float(m[i].replace(",", "")) * unit) for i in (1, 2)]
    assert abs(sum(v[0] for v in g.values()) - x["rev"]) < 150 and abs(sum(v[1] for v in g.values()) - x["revp"]) < 150, (s, g)
    for z in (FABLESS[s], COMP, CYC, CAL):
        need(s, z)
    assert re.search(r"(?i)one reportable segment|operates in one|single reportable segment|one operating segment", load(s))
    ITEMS = {2013: "a litigation matter $5.7M and costs of earlier acquisitions $4.9M", 2014: "litigation settlements $14.7M, an impaired intangible asset $8.1M and restructuring $4.7M, against a gain of $7.0M",
             2015: "restructuring $13.8M and costs of a surety bond $7.3M, against a gain of $8.8M", 2018: "a litigation settlement $74.4M and restructuring $5.3M"}
    pe_text = "; ".join(f"FY{int(yy) % 100:02d} {ITEMS[int(yy)]}" for yy in eps)
    v = {"published": PUB[s], "sources": [s] + [o for o in dict.fromkeys(srcs.values()) if o != s], "fy_label": tag, "kind": "DURABLE",
         "why": f"Marvell calls itself '{FABLESS[s]}'. '{COMP}'; among the risks it cannot control the {doc} names '{CYC}': the cycle named is the industries'",
         "eps_normalized": eps, "eps_sources": srcs, "eps_excluded": excluded, "eps_first_excluded": {},
         "revenue_usd_b": {str(yy): round(v_[1] / 1e6, 6) for yy, v_ in allv.items()}, "revenue_sources": srcs, "diluted_shares_m": {str(yy): v_[2] for yy, v_ in allv.items()}, "shares_sources": srcs,
         "fiscal_year_ends": {str(y): END[f"Q4 {tag}"]},
         "normalization": "GAAP diluted EPS, from continuing operations where the 10-K reports that line (the LOW and UNP rule), each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAME[srcs[yy]]})" for yy, e in eps.items())
                          + f"; {NOFIG}, and the listed items are small beside each year's income ({pe_text})",
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
         "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc}){TAXW(x)}",
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": tag,
         "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less purchases of property and equipment {mil(x['capex'])}",
         "dividend_annual": 0.24, "dividend_note": f"$0.06 a quarter: '{need(s, DIVS[s])}' ({doc})",
         "cash_return_text": f"a dividend of $0.06 a quarter ('{DIVS[s]}', {doc}); on share repurchases: '{need(s, BB[s])}' ({doc})", "business_line": "integrated circuits for data infrastructure",
         "groups": [[n, round(v_[0] / 1e6, 6), r1(pct(v_[1], v_[0]))] for n, v_ in sorted(g.items(), key=lambda t: -t[1][0])],
         "groups_basis": f"{tag} revenue by end market ({doc}; one reportable segment)", "company": "Marvell Technology, Inc.", "exchange": "Nasdaq", "symbol": "MRVL",
         "pe_window_start": "2004-02-01", "theme_reads": reads(s), "action_text": ACTION[s]}
    assert x["ocf"] > 0
    VINT.append(v)
assert [sorted(v["eps_normalized"]) for v in VINT] == [["2013", "2014", "2015", "2018"], ["2014", "2015", "2018"], ["2015", "2018"], ["2018"], ["2018"]]

# ── the guides in filings: next-quarter revenue as a dollar range against the year-ago quarter ──
exec(compile(_part("fy_of = lambda q", 'LIT = lambda s:', _src14), "gen_mrvl_2014.py (guides)", "exec"))
exec(compile(_part("pm = lambda mid, p", "day = lambda s", _src18), "gen_mrvl_2018.py (outlook lines)", "exec"))
load("MV178"), TXT.update(MV178B=TXT["MV178"].replace("· |", "•"))          # the last release prints another bullet
lines18, lines = lines, lambda s: lines18(s + "B" if s == "MV178" else s)
day = lambda s: f"release of {WHEN[s]:%B} {WHEN[s].day}, {WHEN[s].year}"
TAIL = {"MV166": "; the year-ago quarter holds the automotive ethernet business, sold on August 14, 2025", "MV168": "; the year-ago quarter holds the automotive ethernet business, sold on August 14, 2025",
        "MV171": f"; {qt('MV171', 'The financial outlook for the first quarter of fiscal 2027 includes expected results of Celestial AI and XConn Technologies')}, and the year-ago quarter holds the automotive ethernet business"}


def G(s, q, stated, mid, p):
    quote = f"Net revenue is expected to be {stated} billion +/- {p}%"
    lv = pm(mid, p)
    return outlook(s, q, quote, *lv, lines(s), day(s), TAIL.get(s, ""))


D8 = lambda s: f"8-K of {WHEN[s]:%B} {WHEN[s].day}, {WHEN[s].year}"
GUIDES = [
    G("MV141", "Q1 FY23", "$1.425", 1425000, 3), G("MV143", "Q2 FY23", "$1.515", 1515000, 3), G("MV145", "Q3 FY23", "$1.560", 1560000, 3), G("MV146", "Q4 FY23", "$1.400", 1400000, 5),
    level("MV147", "Q4 FY23", "Net revenue is now expected to be $1.400 billion +/- 3% versus the prior +/- 5%", pm(1400000, 3), f"{seq('Q4 FY23', pm(1400000, 3))}; given 17 days before the quarter ended", D8("MV147")),
    G("MV148", "Q1 FY24", "$1.300", 1300000, 5), G("MV150", "Q2 FY24", "$1.330", 1330000, 5), G("MV151", "Q3 FY24", "$1.400", 1400000, 5), G("MV152", "Q4 FY24", "$1.420", 1420000, 5),
    G("MV153", "Q1 FY25", "$1.150", 1150000, 5), G("MV156", "Q2 FY25", "$1.250", 1250000, 5), G("MV157", "Q3 FY25", "$1.450", 1450000, 5), G("MV159", "Q4 FY25", "$1.800", 1800000, 5),
    G("MV160", "Q1 FY26", "$1.875", 1875000, 5),
    level("MV163", "Q1 FY26", "Net revenue is now expected to be approximately $1.875 billion, within a range of +/- 2%, compared to the prior range of +/- 5%", pm(1875000, 2), f"{seq('Q1 FY26', pm(1875000, 2))}; given after the quarter ended", D8("MV163")),
    G("MV164", "Q2 FY26", "$2.000", 2000000, 5), G("MV166", "Q3 FY26", "$2.060", 2060000, 5), G("MV168", "Q4 FY26", "$2.200", 2200000, 5), G("MV171", "Q1 FY27", "$2.400", 2400000, 5),
    G("MV174", "Q2 FY27", "$2.700", 2700000, 5), G("MV176", "Q3 FY27", "$3.150", 3150000, 5),
    level("MV177", "Q3 FY27", "maintaining the midpoint of its prior guidance while narrowing the expected range to plus or minus 2%, compared with the original range of plus or minus 5%", pm(3150000, 2),
          f"{seq('Q3 FY27', pm(3150000, 2))}; given after the quarter ended, {qt('MV177', 'preliminary revenue for the third quarter of fiscal 2027')}, on the midpoint of $3,150.0M in the release of August 27, 2026", D8("MV177")),
    G("MV178", "Q4 FY27", "$3.900", 3900000, 5)]
assert END["Q4 FY23"] > PUB["MV147"] and END["Q1 FY26"] < PUB["MV163"] and END["Q3 FY27"] < PUB["MV177"]

# ── deals, warrants, share repurchases ──
note = lambda s, topic, text: {"published": PUB[s], "source": s, "topic": topic, "text": text}
D_ = lambda s: f"(8-K{'/A' if SRC[s][2].startswith('Form 8-K/A') else ''} of {WHEN[s]:%B} {WHEN[s].day}, {WHEN[s].year})"
NOTES = [
    note("MV144", "buyback", f"{qt('MV144', 'The Company resumed its stock repurchase program in the first quarter of fiscal 2023')} (Q1 FY23 10-Q)"),
    note("MV154", "buyback", f"on March 7, 2024 the board {qt('MV154', 'has authorized a $3 billion addition to the balance of its existing stock repurchase program')}"),
    note("MV158", "action", f"{qt('MV158', 'a five-year, multi-generational agreement that includes collaboration across multiple AWS products and the use of AWS cloud infrastructure')} {D_('MV158')}"),
    note("MV162", "action", f"an agreement to sell the automotive ethernet business to Infineon Technologies AG {qt('MV162', 'in an all-cash transaction valued at $2.5 billion')}; {qt('MV162', 'This business in fiscal 2026 is expected to generate revenue in the range of $225-250 million')} {D_('MV162')}"),
    note("MV165", "action", f"the company {qt('MV165', 'has completed the sale of its Automotive Ethernet business to Infineon Technologies AG')} {D_('MV165')}"),
    note("MV167", "buyback", f"on September 24, 2025 the board {qt('MV167', 'has authorized a new $5 billion stock repurchase program')}, and the company entered {qt('MV167', 'into an accelerated share repurchase (ASR) agreement with a leading financial institution to repurchase $1 billion of its common stock')}"),
    note("MV169", "action", f"an agreement to acquire Celestial AI Inc. for {qt('MV169', 'approximately $1.0 billion payable in cash and approximately 27.2 million shares')}, with as many shares again {qt('MV169', 'upon achievement of certain revenue-based performance milestones')} {D_('MV169')}"),
    note("MV170", "action", f"the company {qt('MV170', 'has completed its previously announced acquisition of Celestial AI')} {D_('MV170')}"),
    note("MV173", "action", f"on March 31, 2026 the company sold to NVIDIA Corporation 2,000,000 shares of convertible preferred stock {qt('MV173', 'for an aggregate purchase price of $2,000,000,000.00 in cash')}, {qt('MV173', 'initially convertible in the aggregate into a maximum of 21,778,000 shares')} of common stock {D_('MV173')}"),
    note("MV175", "action", f"a commercial agreement with Google LLC on custom products, and a warrant for Google {qt('MV175', 'to purchase up to an aggregate of 58,970,907 shares of common stock')}, {qt('MV175', 'at an exercise price of $206.58 per share')}, most of which vests with Google's purchases {D_('MV175')}"),
    note("MV177", "action", f"an agreement to acquire Lumentum Holdings Inc. {qt('MV177', 'in an all-stock transaction')}: {qt('MV177', 'Lumentum stockholders will receive a fixed exchange ratio of 4.500 shares of Marvell common stock for each share of Lumentum common stock they own')} {D_('MV177')}"),
]

# ── prices: the closing prices on the covers of the 10-Ks and the officers' purchases of September 25, 2025, against Yahoo's ──
for s, x, on in (("MV142", "60.51", "2021-07-30"), ("MV149", "55.68", "2022-07-29"), ("MV155", "64.91", "2023-07-28"), ("MV161", "59.25", "2024-08-02"), ("MV172", "74.45", "2025-08-01")):
    need(s, f"closing price of ${x} per share on the")
    print("price check", on, x, round(PX[on][2], 3))
    assert abs(PX[on][2] - float(x)) < 0.0051, (s, on, PX[on])
assert PX["2025-09-25"][1] <= 77.09 <= 78.03 <= PX["2025-09-25"][0], PX["2025-09-25"]           # 8-K 0001193125-25-217311

for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new) and [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
sheet["fiscal_calendar_2022_2026"] = (f"FY2024 had 53 weeks ('{need('MV155', 'Fiscal 2024 had a 53-week period')}', FY2024 10-K); FY2022 and FY2023 ('{need('MV155', 'Fiscal 2023 and fiscal 2022 each had a 52-week period')}', FY2024 10-K), "
                                     f"FY2025 and FY2026 52 each ('{need('MV172', 'Fiscal 2026 and fiscal 2025 each had a 52-week period')}', FY2026 10-K)")
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"+{len(SRC)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes; {sum(map(len, CHECK.values()))} strings on the checklist")
for p in PR:
    print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["inventory_gap_pp"], p["op_margin_bp"], p["eps_q"], p["cash_text"][-12:], p["debt_note"])
for v in VINT:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["fcf_b"], v["groups"])
for g in GUIDES:
    print(g["published"], g["quarter"], g["level_k"], g["yoy_pct"], g["display"][:260])
