#!/usr/bin/env python3
"""
Extend retro/facts/MRVL.json (Marvell Technology Group Ltd., Nasdaq: MRVL, CIK 1058057) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "MRVL 2010-2013"). The constants, readers, column(), fill() and prices() are gen_mrvl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1058057 DIR            # and gen_mrvl.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/mrvl/gen_mrvl_2010.py DIR     # -> retro/facts/MRVL.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_mrvl.py writes. To rebuild from
nothing, run gen_mrvl.py, then this file. Every figure is read by its row label from its own filing, every quotation is asserted word for word.
Asserted: revenue less costs gives gross profit and operating income; the prior-quarter column equals that quarter's own release; the year-ago column
does too, except that the releases from March to August 2010 put restructuring inside the year-ago quarter's cost lines (RECAST: the amount moved equals
the restructuring line of the release's own reconciliation, and no other line changes); each 10-Q against its release; the quarters add to the year;
each full year agrees between the release and the 10-K (the FY2010 10-K's diluted share count apart); the 10-Ks repeat the earlier years; end markets
add to revenue; the listed one-off items stay small; the 10-Ks' quarterly price ranges against Yahoo's. Only filings dated to 2013-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_mrvl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_mrvl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "c3dd7800a8cd68481cb20d1dc9f9916eb73d2b173dbed76fdd48c44049823b34"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
R8 = "results (8-K)"
SRC = {
    "MV33": ("0001193125-10-047927", REL, f"Q4 and full-year FY10 {R8}", "the Q4 FY10 print and the FY2010 figures"),
    "MV34": ("0001193125-10-073247", TK, "FY2010 Form 10-K", "the FY2010 history vintage; the business, industry and dividend sentences; words on fiscal 2011"),
    "MV35": ("0001193125-10-125195", REL, f"Q1 FY11 {R8}", "the Q1 FY11 print"),
    "MV36": ("0001193125-10-134950", TQ, "Q1 FY11 Form 10-Q", "words on the second quarter's revenue"),
    "MV37": ("0001193125-10-193118", REL, f"Q2 FY11 {R8}", "the Q2 FY11 print; the $500 million share repurchase program"),
    "MV38": ("0001193125-10-204896", TQ, "Q2 FY11 Form 10-Q", "words on the third quarter's revenue"),
    "MV39": ("0001193125-10-264130", REL, f"Q3 FY11 {R8}", "the Q3 FY11 print"),
    "MV40": ("0001193125-10-267436", TQ, "Q3 FY11 Form 10-Q", "words on the fourth quarter's revenue"),
    "MV41": ("0001193125-11-054992", REL, f"Q4 and full-year FY11 {R8}", "the Q4 FY11 print and the FY2011 figures; the repurchase program raised to $1 billion"),
    "MV42": ("0001193125-11-078410", TK, "FY2011 Form 10-K", "the FY2011 history vintage; the business, industry and dividend sentences; the revenue expected for the first quarter of fiscal 2012"),
    "MV43": ("0001193125-11-151677", REL, f"Q1 FY12 {R8}", "the Q1 FY12 print"),
    "MV44": ("0001193125-11-161240", TQ, "Q1 FY12 Form 10-Q", "words on the second quarter's revenue"),
    "MV45": ("0001193125-11-179426", K8, "Form 8-K of June 30, 2011", "the repurchase program raised to $1.5 billion"),
    "MV46": ("0001193125-11-226517", REL, f"Q2 FY12 {R8}", "the Q2 FY12 print"),
    "MV47": ("0001193125-11-241217", TQ, "Q2 FY12 Form 10-Q", "words on the third quarter's revenue"),
    "MV48": ("0001193125-11-315675", REL, f"Q3 FY12 {R8}", "the Q3 FY12 print"),
    "MV49": ("0001193125-11-327713", TQ, "Q3 FY12 Form 10-Q", "words on the fourth quarter's revenue"),
    "MV50": ("0001193125-11-341683", K8, "Form 8-K of December 15, 2011", "the repurchase program raised to $2 billion"),
    "MV51": ("0001193125-12-026229", REL, "Form 8-K of January 27, 2012", "the revenue expected for the quarter ending January 28, 2012"),
    "MV52": ("0001193125-12-075278", REL, f"Q4 and full-year FY12 {R8}", "the Q4 FY12 print and the FY2012 figures"),
    "MV53": ("0001193125-12-134488", TK, "FY2012 Form 10-K", "the FY2012 history vintage; the business, industry, cloud and dividend sentences; the revenue expected for the first quarter of fiscal 2013"),
    "MV54": ("0001193125-12-238302", REL, f"Q1 FY13 {R8}", "the Q1 FY13 print"),
    "MV55": ("0001193125-12-238302", K8, "Form 8-K of May 17, 2012", "the first dividend; the repurchase program raised to $2.5 billion"),
    "MV56": ("0001193125-12-257291", TQ, "Q1 FY13 Form 10-Q", "the revenue expected for the quarter ending July 28, 2012"),
    "MV57": ("0001193125-12-359094", REL, f"Q2 FY13 {R8}", "the Q2 FY13 print"),
    "MV58": ("0001193125-12-378894", TQ, "Q2 FY13 Form 10-Q", "the revenue expected for the quarter ending October 27, 2012"),
    "MV59": ("0001193125-12-427239", REL, "Form 8-K of October 18, 2012", "the revenue now expected for the quarter ending October 27, 2012"),
    "MV60": ("0001193125-12-472572", REL, f"Q3 FY13 {R8}", "the Q3 FY13 print"),
    "MV61": ("0001193125-12-485900", TQ, "Q3 FY13 Form 10-Q", "the revenue expected for the quarter ending February 2, 2013"),
    "MV62": ("0001193125-12-505809", K8, "Form 8-K of December 18, 2012", "the repurchase program raised to $3 billion"),
    "MV63": ("0001193125-12-515578", K8, "Form 8-K of December 27, 2012", "the jury verdict in the Carnegie Mellon University lawsuit"),
    "MV64": ("0001193125-13-069315", REL, f"Q4 and full-year FY13 {R8}", "the Q4 FY13 print, the FY2013 figures and the outlook for the first quarter of fiscal 2014"),
    "MV65": ("0001193125-13-134707", TK, "FY2013 Form 10-K", "the FY2013 history vintage; the business, industry, cloud, dividend and litigation sentences"),
    "MV66": ("0001193125-13-233487", REL, f"Q1 FY14 {R8}", "the Q1 FY14 print and the outlook for the second quarter"),
    "MV67": ("0001193125-13-343834", REL, f"Q2 FY14 {R8}", "the Q2 FY14 print and the outlook for the third quarter"),
    "MV68": ("0001193125-13-380503", REL, "Form 8-K of September 26, 2013", "the court's opinion of September 23, 2013 in the Carnegie Mellon University lawsuit"),
    "MV69": ("0001193125-13-449855", REL, f"Q3 FY14 {R8}", "the Q3 FY14 print and the outlook for the fourth quarter"),
}
# read for the check against the release only
TENQ = {"MV35": "0001193125-10-134950", "MV37": "0001193125-10-204896", "MV39": "0001193125-10-267436", "MV43": "0001193125-11-161240", "MV46": "0001193125-11-241217",
        "MV48": "0001193125-11-327713", "MV54": "0001193125-12-257291", "MV57": "0001193125-12-378894", "MV60": "0001193125-12-485900", "MV66": "0001193125-13-250176",
        "MV67": "0001193125-13-358404", "MV69": "0001193125-13-465288"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_mrvl.py (readers, prices)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_mrvl.py (helpers)", "exec"))
exec(compile(_part('N_ = r"(?: ?', "FIVE = {1998"), "gen_mrvl.py (labels)", "exec"))
exec(compile(_part("NEXT = {1:", 'for q, s in (("Q2 FY07"'), "gen_mrvl.py (columns)", "exec"))
exec(compile(_part("def fill(p, me, old):", "def add_print("), "gen_mrvl.py (fill)", "exec"))
AM_L = r"Amortization(?: and write-?off)? of (?:acquired of )?acquired intangible assets(?: \(a\))?"      # 'writeoff' in one release
SH_L = r"Shares used in computing diluted earnings (?:\(loss\) )?per share"
TB_L = r"(?:Income \(loss\)|Income) before income taxes(?:, net)?"
TX_L = r"Provision(?: \(benefit\))? for income taxes"
KEYS = ("sales", "gp", "rd", "sga", "oi", "eps")

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
sheet.pop("fiscal_calendar_2010_2013", None)
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_mrvl.py's sheet"

for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Marvell Technology Group Ltd., {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1058057/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)

# ── the quarters already in the sheet, with the figures of a later filing in place of the release's (Q1 FY10) ──
Q = {}
for p in sheet["prints"]:
    x = {**p, **{a: v for y in sheet["print_revisions"] if y["quarter"] == p["quarter"] for a, v in y.items()}}
    r = x["raw"]
    Q[p["quarter"]] = dict(sales=r["sales_k"], gp=r["gross_profit_k"], rd=r["rd_k"], sga=r["sga_k"], oi=r["op_income_k"], eps=x["eps_q"], inv=r["inventory_k"], source=p["source"])
END = {"Q4 FY10": "2010-01-30", "Q1 FY11": "2010-05-01", "Q2 FY11": "2010-07-31", "Q3 FY11": "2010-10-30", "Q4 FY11": "2011-01-29", "Q1 FY12": "2011-04-30", "Q2 FY12": "2011-07-30",
       "Q3 FY12": "2011-10-29", "Q4 FY12": "2012-01-28", "Q1 FY13": "2012-04-28", "Q2 FY13": "2012-07-28", "Q3 FY13": "2012-10-27", "Q4 FY13": "2013-02-02", "Q1 FY14": "2013-05-04",
       "Q2 FY14": "2013-08-03", "Q3 FY14": "2013-11-02"}
RECAST = {"Q4 FY10": 9689, "Q1 FY11": 8336, "Q2 FY11": 4956}      # $ thousands of restructuring, on a line of its own in the year-ago quarter's release
PR = []


def add_print(q, s, quote, note=None):
    """One release: this quarter, the quarter before and the year-ago quarter in its first three columns."""
    qn, y = int(q[1]), 2000 + int(q[-2:])
    me = column(s, 3, 0, inv=0)
    me["shares"] = k(s, SH_L, 3)[0]
    ago_q = f"Q{qn} FY{(y - 1) % 100:02d}"
    prev, old, was = Q[f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"], Q[ago_q], column(s, 3, 2)
    before = column(s, 3, 1)
    assert [before[z] for z in KEYS] == [prev[z] for z in KEYS], (q, "the quarter before")
    moved = was["rd"] + was["sga"] - old["rd"] - old["sga"]
    assert moved == RECAST.get(q, 0) and [was[z] for z in ("sales", "gp", "oi", "eps")] == [old[z] for z in ("sales", "gp", "oi", "eps")], (q, was, old, "the year-ago column")
    if moved:         # the release's own year-ago column is used, like for like (the AMD and MU reading)
        assert k(s, r"Restructuring \([ab]\)", 3)[2] == moved, (q, "the restructuring moved")
        old = {**old, "rd": was["rd"], "sga": was["sga"]}
        note = "; ".join(x for x in (note, f"this release puts {ago_q}'s restructuring of {mil(moved)} inside that quarter's cost lines, where {ago_q}'s own release had a line for it: both quarters are read on the new form") if x)
    else:
        assert [was[z] for z in KEYS] == [old[z] for z in KEYS], (q, was, old)
    raw = dict(sales_k=me["sales"], sales_prior_k=old["sales"], sales_prev_q_k=prev["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=old["gp"], op_income_k=me["oi"],
               op_income_prior_k=old["oi"], rd_k=me["rd"], rd_prior_k=old["rd"], sga_k=me["sga"], sga_prior_k=old["sga"], inventory_k=me["inv"], inventory_prior_k=old["inv"])
    Q[q] = me
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not after the close")
    cash = k(s, r"Cash, cash equivalents,? and short-term investments", 2)[0]
    LEASE = r"Capital lease obligations(?:, net of current portion)?"
    lease = k(s, LEASE, 2)[0] if re.search(LEASE + r" \| [\d—]", load(s)) else None
    p = {"quarter": q, "fy": y, "q": qn, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
         "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": END[q],
         "raw": raw, "extra_sources": list(dict.fromkeys(x for x in (old["source"], prev["source"]) if x != s))}
    fill(p, me, old)
    debt = (f"no long-term portion of a term loan, capital lease obligations beyond a year {mil(lease)}" if lease else
            "no term loan or capital lease obligations beyond a year on the balance sheet")
    p.update(diluted_shares_m=round(me["shares"] / 1000, 3), cash_text=f"cash, cash equivalents and short-term investments {mil(cash)}", debt_note=debt,
             activity_note=f"amortization{' and write-off' if re.search('Amortization and write-?off', load(s)) else ''} of acquired intangible assets {mil(me['amort'])} in operating expenses",
             next_print=NEXT[qn].format(f"{(y + (qn == 4)) % 100:02d}"), note=note, outlook=need(s, quote))
    PR.append(p)
    return p


qt = lambda s, x: f"'{need(s, x)}'"
add_print("Q4 FY10", "MV33", "we continue to be mindful of the challenging economic environment we operate within")
add_print("Q1 FY11", "MV35", "Sales due to new customer programs and of new products, especially our mobile and wireless",
          qt("MV35", "Fiscal quarter ended May 1, 2010 includes an amount representing the portion of an IP litigation settlement related to previous fiscal years from 2003 through 2010"))
add_print("Q2 FY11", "MV37", "Despite the challenges of a softening macroeconomic environment for PCs, we continue to deliver best in class profitability on both operating and cash flow margins")
add_print("Q3 FY11", "MV39", "We delivered significant long term growth in all of our target end-markets")
add_print("Q4 FY11", "MV41", "While the results for our fourth quarter continue to be affected by seasonal declines in our mobile and wireless end markets, we are well positioned with competitive products")
add_print("Q1 FY12", "MV43", "The results for our first quarter reflected the typical seasonality of our consumer centric end markets")
add_print("Q2 FY12", "MV46", "Our second quarter results were at the high-end of our earlier projected range")
add_print("Q3 FY12", "MV48", "we demonstrated solid growth in the quarter driven by our Mobile and Wireless end market, which grew over 20% sequentially")
add_print("Q4 FY12", "MV52", "we endured not only a choppy macro-economic environment but also the effects of an earthquake, massive floods, and product transitions at one of our largest customers")
add_print("Q1 FY13", "MV54", "Our results in the first quarter were better than anticipated driven in part by our TD smartphone products")
add_print("Q2 FY13", "MV57", "Our results in the second quarter were affected primarily by the slowdown in the macro-economic environment that impacted our storage and mobile end markets")
add_print("Q3 FY13", "MV60", "Our results in the third quarter were affected primarily by the slowdown in PC demand")
add_print("Q4 FY13", "MV64", "Fiscal year 2013 was a disappointing year for Marvell",
          f"a quarter of 14 weeks: {qt('MV53', 'Fiscal 2013 will be comprised of a 53-week period')}, and "
          f"{qt('MV53', 'The additional week in a 53-week year is added to the fourth quarter, making such quarter consist of 14 weeks')} (FY2012 10-K); figures as published")
add_print("Q1 FY14", "MV66", "Our results in the first quarter were at the high-end of our guidance mainly due to better than normal seasonal demand and share gains in our storage and networking end markets")
add_print("Q2 FY14", "MV67", "Our results in the second quarter were at the high-end of our guidance mainly due to better demand and share gains in our storage end market")
add_print("Q3 FY14", "MV69", "Our results in the third quarter were above the high-end of our guidance mainly due to better demand from our mobile, wireless and storage customers")
assert [len([p for p in PR if p["fy"] == y]) for y in (2010, 2011, 2012, 2013, 2014)] == [1, 4, 4, 4, 3]

# each 10-Q repeats its release
for s, acc in TENQ.items():
    q = next(p["quarter"] for p in PR if p["source"] == s)
    f = glob.glob(os.path.join(DIR, "tenq", acc, "10-Q__*.rows.txt"))
    assert len(f) == 1, (acc, f)
    t = open(f[0], encoding="utf-8", errors="replace").read()
    first = lambda lab: num(re.search(rf"^{lab} \| \$?\s*(\(?[\d,.]+\)?)", t, re.M)[1])
    got = (first("Net revenue"), first("Research and development"), first("Selling and marketing") + first("General and administrative"), first(OI_L), first("Inventories"),
           first(r"(?:Diluted net income[^|]*per share|Diluted)"))
    assert got == tuple(Q[q][z] for z in ("sales", "rd", "sga", "oi", "inv", "eps")), (q, got, "the 10-Q differs from the release")

# ── full years: the vintages and the Q4 releases ──
FYS = {"MV34": 2010, "MV42": 2011, "MV53": 2012, "MV65": 2013}
NAME = {s: f"FY{y} 10-K" for s, y in {"MV8": 2007, "MV15": 2008, "MV23": 2009, **FYS}.items()}
OLD = sheet["history_vintages"][-1]
SEL5 = {"MV23": {int(y): (e, OLD["revenue_usd_b"][y] * 1e6, OLD["diluted_shares_m"][y]) for y, e in
                 {**OLD["eps_normalized"], "2007": -0.02, "2008": -0.19}.items()}}
assert set(OLD["revenue_sources"].values()) == {"MV23"}
EPS5 = r"Diluted net (?:income \(loss\)|\(loss\) income|income) per share"
for s, y in FYS.items():
    e, rv5, sh = nums(s, EPS5, 5), k(s, REV_L, 5), k(s, "Weighted average shares — diluted", 5)
    SEL5[s] = {y - i: (e[i], rv5[i], sh[i] / 1000) for i in range(5)}
IS = {}
for s, y in FYS.items():
    c = lambda lab, i=0: k(s, lab, 3, after="CONSOLIDATED STATEMENTS OF OPERATIONS")[i]
    IS[y] = dict(rev=c(REV_L), revp=c(REV_L, 1), gp=c(REV_L) - c(COGS_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L),
                 ocf=k(s, "Net cash provided by operating activities", 3)[0], capex=-k(s, "Purchases of property and equipment", 3)[0])
    assert IS[y]["rev"] == SEL5[s][y][1] and round(IS[y]["ni"] / 1000 / SEL5[s][y][2], 2) == SEL5[s][y][0], (y, IS[y], SEL5[s][y])
    for z in ("sales", "oi", "gp"):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) == IS[y][{"sales": "rev"}.get(z, z)], (y, z)
FYA = {}
for s, nx in (("MV33", "MV34"), ("MV41", "MV42"), ("MV52", "MV53"), ("MV64", "MV65")):
    y = FYS[nx]
    c = lambda lab, f=k, i=3: f(s, lab, 5)[i]
    x = dict(rev=c(REV_L), revp=c(REV_L, i=4), gp=c(GP_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), eps=c(EPS_L, nums), sh=c(SH_L) / 1000)
    assert all(x[z] == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")) and x["eps"] == SEL5[nx][y][0], (y, x, IS[y])
    # the FY2010 10-K prints 653,471 thousand diluted shares three times, the release before it and the 10-K after it 653,741: each as published
    assert x["sh"] == SEL5[nx][y][2] or (y, x["sh"], SEL5[nx][y][2], SEL5["MV42"][2010][2]) == (2010, 653.741, 653.471, 653.741), (y, x["sh"])
    FYA[y] = x
exec(compile(_part("margin = lambda a, b", 'need("MV12", "Non-GAAP net income")'), "gen_mrvl.py (words)", "exec"))
exec(compile(_part("W = {2007:", "def fya(y):"), "gen_mrvl.py (loss years)", "exec"))
exec(compile(_part("def fya(y):", "for p in PR:\n    if p[\"q\"] == 4:"), "gen_mrvl.py (full-year actuals)", "exec"))
for s in ("MV33", "MV41", "MV52", "MV64"):
    need(s, "Non-GAAP net income")
for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])

BIZ = "a leading global semiconductor provider of high-performance application-specific standard products"
COMP = "The markets for our products are intensely competitive, characterized by rapid technological change"
CYC = {s: "We operate in the semiconductor industry, which is cyclical and subject to rapid change and evolving industry standards" for s in FYS}
HDD = {"MV34": "A significant portion of our business is dependent on the hard disk drive industry, which is highly cyclical, experiences rapid technological change, and is facing increased competition from alternative technologies",
       "MV42": "A significant portion of our business is dependent on the hard disk drive industry, which is highly cyclical, experiences rapid technological change, is subject to industry consolidation and is facing increased competition from alternative technologies"}
HDD["MV53"] = HDD["MV65"] = HDD["MV42"].replace("hard disk drive industry", "HDD industry")
NEVER_PAID = "We have never declared or paid a cash dividend on our common shares"
DIV = {"MV34": NEVER_PAID + " and do not anticipate paying any cash dividends in the foreseeable future", "MV42": NEVER_PAID, "MV53": NEVER_PAID}
FIRST_DIV = "In May 2012, we announced the initiation of paying our first quarterly dividend of $0.06 per share"
BB = {"MV42": "On March 3, 2011, we announced that our Board of Directors has authorized an increase of $500 million to the existing repurchase authorization, which increases the total authorized to $1 billion",
      "MV53": "This increased the total number of shares authorized for repurchase to $2.0 billion",
      "MV65": "This increases the total available under the repurchase program to $3.0 billion"}
CAL = "Our fiscal year is the 52- or 53-week period ending on the Saturday closest to January 31"
# listed one-off items by year, $ thousands of charges, against the year's net income (the AAPL FY2002 test and its AVGO mirror)
ITEMS = {2005: "licence payments charged to expense $23.5M and facilities consolidation $2.4M", 2006: "acquired in-process research $4.3M",
         2009: "impaired intangible assets $15.6M, the SEC settlement $10.0M and restructuring $9.7M",
         2010: "the class action settlement $72.0M, restructuring $21.7M and impaired intangible assets $1.0M, against tax benefits of $27.3M and $5.3M",
         2011: "litigation settlements $8.5M", 2012: "litigation settlements and payroll taxes $6.7M", 2013: "a litigation matter $5.7M and costs of earlier acquisitions $4.9M"}
for y, (up, down) in {2010: (72000 + 21700 + 1000, 27300 + 5300), 2011: (8500, 0), 2012: (6700, 0), 2013: (5700 + 4900, 0)}.items():
    assert up < IS[y]["ni"] / 3 and down < IS[y]["ni"] / 3, (y, "one-off items are not small")
for s, x in (("MV34", "restructuring charges of $21.7 million"), ("MV34", "we wrote-off $1.0 million of intangible assets that were determined to be impaired"), ("MV42", "Fiscal 2011 includes $8.5 million"),
             ("MV42", "Fiscal 2010 includes a $72.0 million charge in connection with the settlement of a class action litigation. This is offset by a $27.3 million benefit in fiscal 2010"), ("MV42", "$5.3 million income tax benefit"),
             ("MV53", "Fiscal 2012 includes $6.7 million for litigation settlements and assessments of payroll taxes"),
             ("MV65", "Fiscal 2013 includes $5.7 million for an expense related to an ongoing litigation matter and $4.9 million for expenses related to acquisitions in prior fiscal years")):
    need(s, x)
CLOUD = {s: (f"is Marvell's own market in the {NAME[s]}: '{need(s, 'We are focusing on cloud infrastructure and service provider infrastructure')}', with chips for "
             f"'{need(s, 'home, private and public cloud networks')}'; it names no loss of business to the cloud, so out of scope (the MU, AMD and NVDA reading)") for s in ("MV53", "MV65")}
ORDER = ["MV23", *FYS]
VINT = []
for i, (s, y) in enumerate(FYS.items()):
    doc, known, tag, x = NAME[s], ORDER[:i + 2], f"FY{y % 100:02d}", IS[y]
    src5 = {yy: next(o for o in reversed(known) if yy in SEL5[o]) for yy in range(2005, y + 1)}
    allv = {yy: SEL5[o][yy] for yy, o in src5.items()}
    for yy, v in allv.items():          # a later 10-K repeats the year as the one before printed it
        assert v[0] == next(SEL5[o][yy][0] for o in known if yy in SEL5[o]), (s, yy)
    excluded = {str(yy): W[yy](NAME[src5[yy]]) for yy, v in allv.items() if v[0] < 0}
    eps = {str(yy): v[0] for yy, v in allv.items() if v[0] > 0}
    if s in ("MV34", "MV42"):
        g = {n: k(s, n, 3) for n in ("Storage products", "Communications products")}
        basis, line = "group of similar products", "integrated circuits for storage and communications"
    else:
        a = r"net revenue by end market \(in thousands\)"
        g = {n.replace("products", "").strip(): k(s, n, 3, after=a) for n in ("Storage products", "Mobile and Wireless", "Networking", "Other")}
        basis, line = "end market", "integrated circuits for storage, mobile, wireless and networking"
    assert sum(v[0] for v in g.values()) == x["rev"] and sum(v[1] for v in g.values()) == x["revp"], (s, g)
    for z in (BIZ, COMP, CYC[s], HDD[s], CAL, "in only one reportable segment"):
        need(s, z)
    srcs = {str(yy): o for yy, o in src5.items()}
    pe_text = "; ".join(f"FY{yy % 100:02d} {t}" for yy, t in ITEMS.items() if yy <= y)
    if s == "MV34":
        assert not re.search(r"(?:share|stock) (?:repurchase|buyback) (?:program|plan)|repurchase program", load(s)), (s, "a repurchase program is named")
        cash_text = f"no dividend ('{need(s, DIV[s])}', {doc}); on share repurchases: the {doc} names no share repurchase program"
    elif s in DIV:
        cash_text = f"no dividend ('{need(s, DIV[s])}', {doc}); on share repurchases: '{need(s, BB[s])}' ({doc})"
    else:
        cash_text = f"a dividend of $0.06 a quarter ('{need(s, FIRST_DIV)}', {doc}); on share repurchases: '{need(s, BB[s])}' ({doc})"
    v = {"published": PUB[s], "sources": [s] + [o for o in dict.fromkeys(srcs.values()) if o != s], "fy_label": tag, "kind": "DURABLE",
         "why": f"Marvell is '{BIZ}'. '{COMP}'; '{CYC[s]}'; '{HDD[s]}' ({doc}): the cycle named is the industry's",
         "eps_normalized": eps, "eps_sources": srcs, "eps_excluded": excluded, "eps_first_excluded": OLD["eps_first_excluded"],
         "revenue_usd_b": {str(yy): round(v_[1] / 1e6, 6) for yy, v_ in allv.items()}, "revenue_sources": srcs,
         "diluted_shares_m": {str(yy): v_[2] for yy, v_ in allv.items()}, "shares_sources": srcs,
         "fiscal_year_ends": {"2004": "2004-01-31", str(y): END[f"Q4 {tag}"]},
         "normalization": "GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAME[srcs[yy]]})" for yy, e in eps.items())
                          + f"; {NOFIG}, and the listed items are small beside each year's income ({pe_text})",
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
         "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": tag,
         "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less purchases of property and equipment {mil(x['capex'])}",
         "dividend_annual": 0.24 if s == "MV65" else 0.0,
         "dividend_note": f"$0.06 a quarter: '{FIRST_DIV}' ({doc})" if s == "MV65" else f"none: '{DIV[s]}' ({doc})", "cash_return_text": cash_text, "business_line": line,
         "groups": [[n, round(v_[0] / 1e6, 6), r1(pct(v_[1], v_[0]))] for n, v_ in sorted(g.items(), key=lambda t: -t[1][0])],
         "groups_basis": f"{tag} revenue by {basis} ({doc}; one reportable segment)", "company": "Marvell Technology Group Ltd.", "exchange": "Nasdaq", "symbol": "MRVL",
         "pe_window_start": "2004-02-01"}
    if s in CLOUD:
        v["theme_reads"] = {"CLOUD": CLOUD[s]}
    if s == "MV65":
        v["action_text"] = (f"{qt(s, 'a jury has awarded past damages in the amount of $1.17 billion in our litigation with CMU')}, Carnegie Mellon University (FY2013 10-K); the accrual of $5.7 million in fiscal 2013 "
                            f"{qt(s, 'does not relate to the litigation with Carnegie Mellon University')}, so the figures to fiscal 2013 hold no charge for the verdict")
    VINT.append(v)
need("MV53", "We have never declared or paid a cash dividend on our common shares")

# ── the guides in filings: next-quarter revenue in dollars, one as a change on the quarter before, or in words ──
fy_of = lambda q: 2000 + int(q[-2:])
ago = lambda q: f"{q[:2]} FY{(fy_of(q) - 1) % 100:02d}"


def level(s, q, quote, lv, display, doc):
    need(s, quote)
    pq = Q[ago(q)]
    return {"fy": fy_of(q), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_k": lv, "prior_label": ago(q), "prior_sales_k": pq["sales"],
            "prior_source": pq["source"], "yoy_pct": [r1(pct(pq["sales"], x)) for x in lv], "quote": quote, "display": display}


words = lambda s, q, doc, quote: {"fy": fy_of(q) if q[0] == "Q" else int(q[2:]), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "words": need(s, quote)}


def seq(q, lv):
    """A dollar range as a change on the latest quarter, for display."""
    qn, y = int(q[1]), fy_of(q)
    b = f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"
    lo, hi = (round(pct(Q[b]["sales"], x)) for x in lv)
    return f"{lo:+d}% to {hi:+d}% on {b}'s {mil(Q[b]['sales'])}"


def outlook(s, q, lo, hi, gm, ox, eps, doc):
    """The outlook a release prints: the revenue range is the guide, the margin, cost and EPS lines are for one quarter, display only."""
    n = lambda x: need(s, x)
    d = (f"{seq(q, [lo * 1000, hi * 1000])}; for that quarter only, display only: '{n(gm)}', '{n(ox)}', '{n(eps)}'; the outlook leaves out '{n('pending litigation matters')}'")
    return level(s, q, f"Revenue is expected to be in the range of ${lo} to ${hi} Million", [lo * 1000, hi * 1000], d, doc)


L = lambda *x: [v * 1000 for v in x]
G12 = [0.0, 6.0]
base12 = Q["Q4 FY12"]["sales"]
lv12 = [round(base12 * (1 + x / 100)) for x in G12]
GUIDES = [
    words("MV34", "FY2011", "FY2010 10-K", "we currently expect that revenue in fiscal 2011 will increase moderately from the level in fiscal 2010"),
    words("MV36", "Q2 FY11", "Q1 FY11 10-Q", "We currently expect that revenue for the three months ended July 31, 2010 will increase moderately from the level of revenue that we reported for the three months ended May 1, 2010"),
    words("MV38", "Q3 FY11", "Q2 FY11 10-Q", "we currently expect that revenue for the three months ending October 30, 2010 will increase moderately from the level of revenue for the three months ended July 31, 2010"),
    words("MV40", "Q4 FY11", "Q3 FY11 10-Q", "We currently expect overall revenues in our fiscal fourth quarter to decline slightly"),
    level("MV42", "Q1 FY12", "we expect revenues to decline to between $800 million and $850 million", L(800, 850), seq("Q1 FY12", L(800, 850)), "FY2011 10-K"),
    words("MV42", "FY2012", "FY2011 10-K", "We currently expect that revenue in fiscal 2012 will increase moderately from the level in fiscal 2011"),
    words("MV44", "Q2 FY12", "Q1 FY12 10-Q", "We currently expect overall net revenues for the three months ending July 30, 2011 to increase moderately from the level for the three months ended April 30, 2011"),
    words("MV47", "Q3 FY12", "Q2 FY12 10-Q", "we expect revenue to continue to grow at high single digits sequentially"),
    words("MV49", "Q4 FY12", "Q3 FY12 10-Q", "We currently expect overall net revenue for the three months ending January 28, 2012 to decline significantly as compared to the three months ended October 29, 2011"),
    level("MV51", "Q4 FY12", "Marvell now expects net revenue for the fourth quarter of fiscal 2012 to be in the range of $735 million to $745 million", L(735, 745), seq("Q4 FY12", L(735, 745)), "8-K of January 27, 2012"),
    {"fy": 2013, "published": PUB["MV53"], "source": "MV53", "doc": "FY2012 10-K", "quarter": "Q1 FY13", "seq_stated": True, "seq_pct": G12, "prev_label": "Q4 FY12", "prev_sales_k": base12, "level_k": lv12,
     "prior_label": "Q1 FY12", "prior_sales_k": Q["Q1 FY12"]["sales"], "prior_source": Q["Q1 FY12"]["source"], "yoy_pct": [r1(pct(Q["Q1 FY12"]["sales"], x)) for x in lv12],
     "quote": need("MV53", "we expect net revenue in the first quarter of fiscal 2013 to be flat to up 6% from the fourth quarter of fiscal 2012"),
     "display": "the change on the quarter before is the filing's, the dollars are worked out from it"},
    level("MV56", "Q2 FY13", "We currently expect overall net revenue for the three months ending July 28, 2012 to be between $840 million and $890 million", L(840, 890), seq("Q2 FY13", L(840, 890)), "Q1 FY13 10-Q"),
    level("MV58", "Q3 FY13", "We currently expect overall net revenue for the three months ending October 27, 2012 to be between $800 million and $850 million", L(800, 850), seq("Q3 FY13", L(800, 850)), "Q2 FY13 10-Q"),
    level("MV59", "Q3 FY13", "Marvell now expects net revenue for the third quarter of fiscal 2013 will be in the range of $765 million to $785 million", L(765, 785), seq("Q3 FY13", L(765, 785)), "8-K of October 18, 2012"),
    level("MV61", "Q4 FY13", "We currently expect overall net revenue for the three months ending February 2, 2013 to be in the range of $700 million to $740 million", L(700, 740), seq("Q4 FY13", L(700, 740)), "Q3 FY13 10-Q"),
    outlook("MV64", "Q1 FY14", 700, 740, "GAAP Gross Margin is expected to be in the range of 52.7% +/-50 bps", "GAAP Operating Expenses are expected to be in the range of $360 Million +/-$10 Million",
            "GAAP EPS expected to be in the range of $0.04 +/-$0.02", "release of February 21, 2013"),
    outlook("MV66", "Q2 FY14", 770, 810, "GAAP Gross Margin is expected to be in the range of 52.2% +/- 100 bps", "GAAP Operating Expenses are expected to be in the range of $370 Million +/- $10 Million",
            "GAAP EPS expected to be in the range of $0.09 +/- $0.02", "release of May 23, 2013"),
    outlook("MV67", "Q3 FY14", 850, 890, "GAAP Gross Margin is expected to be in the range of 50.7% +/- 100 bps", "GAAP Operating Expenses are expected to be in the range of $370 Million +/- $10 Million",
            "GAAP EPS expected to be in the range of $0.15 +/- $0.02", "release of August 22, 2013"),
    outlook("MV69", "Q4 FY14", 880, 920, "GAAP Gross Margin is expected to be in the range of 49.7% +/- 100 bps", "GAAP Operating Expenses are expected to be in the range of $360 Million +/- $10 Million",
            "GAAP EPS (diluted) expected to be in the range of $0.16 +/- $0.02", "release of November 21, 2013")]
need("MV65", "we expect net revenue to be in the range of $700 million to $740 million")      # the FY2013 10-K repeats the release's range

# ── share repurchases, the dividend, the lawsuit ──
note = lambda s, topic, text: {"published": PUB[s], "source": s, "topic": topic, "text": text}
NOTES = [
    note("MV37", "buyback", f"on August 19, 2010 {qt('MV37', 'its Board of Directors has authorized a program to repurchase up to $500 million of its outstanding common shares')}"),
    note("MV41", "buyback", f"on March 3, 2011 {qt('MV41', 'its Board of Directors has authorized the Company to repurchase up to an additional $500 million, for a total of $1 billion, of its outstanding common shares')}"),
    note("MV45", "buyback", f"{qt('MV45', 'On June 28, 2011, the Board authorized the Company to repurchase up to an additional $500 million under its share repurchase program, for a total of $1.5 billion')}"),
    note("MV50", "buyback", f"on December 14, 2011 another $500 million: {qt('MV50', 'The cumulative total authorized for share repurchases by the Company now amounts to $2.0 billion')}"),
    note("MV55", "buyback", f"on May 17, 2012 another $500 million: {qt('MV55', 'The cumulative total authorized for share repurchases by Marvell now amounts to $2.5 billion')}"),
    note("MV62", "buyback", f"on December 14, 2012 another $500 million: {qt('MV62', 'The cumulative total authorized for share repurchases by Marvell will amount to $3.0 billion')}"),
    note("MV63", "action", f"in the lawsuit of Carnegie Mellon University a jury on December 26, 2012 {qt('MV63', 'found that the patents were literally and willfully infringed and valid, and awarded damages in the amount of $1.17 billion')}; "
                           f"{qt('MV63', 'As of October 27, 2012, Marvell had not accrued any liability in its financial statements for this lawsuit')} (8-K of December 27, 2012)"),
    note("MV68", "action", f"on September 23, 2013 the court in the Carnegie Mellon University lawsuit ruled, {qt('MV68', 'denying Marvell’s motion for judgment as a matter of law, new trial and/or remittitur with respect to damages')}; "
                           f"{qt('MV68', 'The Court reserved its further rulings on the issue of enhanced damages')} (8-K of September 26, 2013)"),
]
DIVIDENDS = [{"published": PUB["MV55"], "source": "MV55", "quarterly": 0.06,
              "note": f"$0.06 a quarter, {qt('MV55', 'the payment of its first quarterly dividend of $0.06 per share to be paid on July 11, 2012 to all shareholders of record as of June 21, 2012')} (8-K of May 17, 2012)"}]
for s in ("MV57", "MV60", "MV64", "MV66", "MV67", "MV69"):          # every later release declares the same rate
    need(s, "its quarterly dividend of $0.06 per share") if "its quarterly dividend of $0.06 per share" in load(s) else need(s, "quarterly dividend of $0.06 per share")

# ── prices: the 10-Ks' quarterly ranges against Yahoo's highs and lows ──
ENDS = ["2008-02-02", "2008-05-03", "2008-08-02", "2008-11-01", "2009-01-31", "2009-05-02", "2009-08-01", "2009-10-31"] + [END[f"Q{i} FY{y}"] for y in (10, 11, 12, 13) for i in (1, 2, 3, 4) if f"Q{i} FY{y}" in END]
for s, y in FYS.items():
    for col, yy in ((0, y), (2, y - 1)):
        d = []
        for j, qn in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = nums(s, f"{qn} Quarter", 4, after=r"High \| Low")[col:col + 2]
            i = 4 * (yy - 2009) + j
            ds = [x for x in DAYS if ENDS[i] < x <= ENDS[i + 1]]
            d += [max(PX[x][0] for x in ds) / hi - 1, min(PX[x][1] for x in ds) / lo - 1, max(PX[x][2] for x in ds) / hi - 1, min(PX[x][2] for x in ds) / lo - 1]
        print(f"price check {NAME[s]} FY{yy % 100:02d}: day's range " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 < 2) + " | closes " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 > 1))

for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES), ("dividends", DIVIDENDS)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new) and [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
sheet["fiscal_calendar_2010_2013"] = "FY2010, FY2011 and FY2012 had 52 weeks, FY2013 53 (its fourth quarter 14; FY2012 10-K)"
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"+{len(SRC)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes; {sum(map(len, CHECK.values()))} strings on the checklist")
for p in PR:
    print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["inventory_gap_pp"], p["op_margin_bp"], p["eps_q"])
for g in GUIDES:
    print(g["published"], g["quarter"], g.get("level_k"), g.get("yoy_pct"), g.get("display", "words")[:60])
