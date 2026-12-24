#!/usr/bin/env python3
"""
Extend retro/facts/MRVL.json (Marvell Technology Group Ltd., Nasdaq: MRVL, CIK 1058057) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "MRVL 2014-2017"). The constants, readers, fill() and prices() are gen_mrvl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1058057 DIR
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A "NT 10-K" "NT 10-Q"
    python3 -I retro/generators/mrvl/gen_mrvl_2014.py DIR     # -> retro/facts/MRVL.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_mrvl_2010.py writes. To rebuild from
nothing, run gen_mrvl.py, gen_mrvl_2010.py, then this file. Every figure is read by its row label from its own filing, every quotation is asserted
word for word. Asserted: each column's gross profit and operating income from its lines; the prior-quarter and year-ago columns against those quarters'
own filings, except where a release restates them (RESTATED: net income, discontinued operations included, must agree there, or the filing says why it
does not); quarters adding to each year; each Q4 release against the 10-K after it (fiscal 2014 apart, whose 10-K books $9.5 million more); the 10-Ks
repeating earlier years; end markets adding to revenue; the one-off test of each year; 10-Qs against their releases; the 10-Ks' quarterly price
ranges against Yahoo's. Only filings dated to 2017-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_mrvl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_mrvl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "5417eb285365d62651c0d1737837649070d87402b1fa235e051058373f63369d"
TK, TQ, REL, K8, KA = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "8-K_A__*")
R8 = "results (8-K)"
SRC = {
    "MV70": ("0001193125-14-060754", REL, f"Q4 and full-year FY14 {R8}", "the Q4 FY14 print, the FY2014 figures and the outlook for the first quarter of fiscal 2015"),
    "MV71": ("0001193125-14-063183", KA, "Form 8-K/A of February 21, 2014", "the dividend and the Carnegie Mellon University lawsuit"),
    "MV72": ("0001193125-14-118715", TK, "FY2014 Form 10-K", "the FY2014 history vintage, with $9.5 million more for litigation than the release; the business, industry, cloud, dividend and litigation sentences"),
    "MV73": ("0001193125-14-126173", K8, "Form 8-K of April 1, 2014", "the court's decisions of March 31, 2014 in the Carnegie Mellon University lawsuit"),
    "MV74": ("0001193125-14-209767", REL, f"Q1 FY15 {R8}", "the Q1 FY15 print and the outlook for the second quarter"),
    "MV75": ("0001193125-14-317101", REL, f"Q2 FY15 {R8}", "the Q2 FY15 print and the outlook for the third quarter"),
    "MV76": ("0001193125-14-419926", REL, f"Q3 FY15 {R8}", "the Q3 FY15 print and the outlook for the fourth quarter"),
    "MV77": ("0001193125-14-440780", K8, "Form 8-K of December 12, 2014", "the repurchase program raised to $3.25 billion"),
    "MV78": ("0001193125-15-054218", REL, f"Q4 and full-year FY15 {R8}", "the Q4 FY15 print, the FY2015 figures and the outlook for the first quarter of fiscal 2016"),
    "MV79": ("0001193125-15-107187", TK, "FY2015 Form 10-K", "the FY2015 history vintage; the business, industry, cloud, dividend and litigation sentences"),
    "MV80": ("0001193125-15-146823", REL, "Form 8-K of April 24, 2015", "the revenue now expected for the quarter ending May 2, 2015"),
    "MV81": ("0001193125-15-196941", REL, f"Q1 FY16 {R8}", "the Q1 FY16 print and the outlook for the second quarter"),
    "MV82": ("0001193125-15-317843", REL, f"preliminary Q2 FY16 {R8}", "the preliminary Q2 FY16 print, its litigation accrual and the Audit Committee's investigation"),
    "MV83": ("0001193125-15-317843", K8, "Form 8-K of September 11, 2015", "the appeals court's opinion of August 4, 2015 in the Carnegie Mellon University lawsuit"),
    "MV84": ("0001193125-15-327440", REL, "Form 8-K of September 24, 2015", "the restructuring of the mobile platform business"),
    "MV85": ("0001193125-15-353300", K8, "Form 8-K of October 26, 2015", "the resignation of the independent accountants"),
    "MV86": ("0001193125-15-395976", REL, f"preliminary Q3 FY16 {R8}", "the preliminary Q3 FY16 print"),
    "MV87": ("0001193125-16-467093", K8, "Form 8-K of February 17, 2016", "the settlement of the Carnegie Mellon University lawsuit"),
    "MV88": ("0001193125-16-486940", REL, "Form 8-K of March 1, 2016", "the end of the Audit Committee's investigation"),
    "MV89": ("0001193125-16-530109", REL, "Form 8-K of April 5, 2016", "the departure of the chief executive officer and the president"),
    "MV90": ("0001193125-16-626575", K8, "Form 8-K of June 20, 2016", "the appointment of a chief executive officer"),
    "MV91": ("0001193125-16-651187", REL, f"Q4 and full-year FY16 {R8}", "the Q4 FY16 print, the FY2016 figures and the updated second and third quarters"),
    "MV92": ("0001193125-16-653754", TQ, "Q2 FY16 Form 10-Q", "inventories at August 1, 2015"),
    "MV93": ("0001193125-16-653778", TK, "FY2016 Form 10-K", "the FY2016 history vintage; the business, industry, cloud, dividend, settlement and restructuring sentences"),
    "MV94": ("0001193125-16-659982", REL, f"Q1 FY17 {R8}", "the Q1 FY17 print and the outlook for the second quarter"),
    "MV95": ("0001193125-16-701345", REL, f"Q2 FY17 {R8}", "the Q2 FY17 print and the outlook for the third quarter"),
    "MV96": ("0001193125-16-757140", K8, "Form 8-K of November 2, 2016", "the restructuring and the plan to divest businesses"),
    "MV97": ("0001193125-16-770966", REL, f"Q3 FY17 {R8}", "the Q3 FY17 print and the outlook for the fourth quarter"),
    "MV98": ("0001193125-16-770966", K8, "Form 8-K of November 17, 2016", "the new $1 billion share repurchase program"),
    "MV99": ("0001193125-17-067657", REL, f"Q4 and full-year FY17 {R8}", "the Q4 FY17 print, the FY2017 figures with discontinued operations apart and the outlook for the first quarter of fiscal 2018"),
    "MV100": ("0001628280-17-002968", TK, "FY2017 Form 10-K", "the FY2017 history vintage, fiscal 2013 to 2016 recast for discontinued operations; the quarters of fiscal 2017; the business, industry, cloud, dividend and restructuring sentences"),
    "MV101": ("0001628280-17-005910", REL, f"Q1 FY18 {R8}", "the Q1 FY18 print and the outlook for the second quarter"),
    "MV102": ("0001058057-17-000006", REL, f"Q2 FY18 {R8}", "the Q2 FY18 print and the outlook for the third quarter"),
    "MV103": ("0001193125-17-347459", REL, "Form 8-K of November 20, 2017", "the agreement to acquire Cavium, Inc. and the revenue expected for the quarter ended October 28, 2017"),
    "MV104": ("0001058057-17-000013", REL, f"Q3 FY18 {R8}", "the Q3 FY18 print and the outlook for the fourth quarter"),
    "MV105": ("0001058057-17-000023", K8, "Form 8-K of December 22, 2017", "the settlement of the shareholders' class action"),
}
# read for the check against the release only (the FY2016 quarters' 10-Qs came with the 10-K, after the updated figures)
TENQ = {"MV74": "0001193125-14-227243", "MV75": "0001193125-14-332176", "MV76": "0001193125-14-433564", "MV81": "0001193125-15-213442", "MV94": "0001193125-16-678135",
        "MV95": "0001193125-16-705222", "MV97": "0001193125-16-786373", "MV101": "0001628280-17-006219", "MV102": "0001058057-17-000009", "MV104": "0001058057-17-000018"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_mrvl.py (readers, prices)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_mrvl.py (helpers)", "exec"))
exec(compile(_part("NEXT = {1:", 'for q, s in (("Q2 FY07"').split("GP_L, INV_L")[0], "gen_mrvl.py (next prints)", "exec"))
exec(compile(_part("def fill(p, me, old):", "def add_print("), "gen_mrvl.py (fill)", "exec"))
REV_L, COGS_L, GP_L, RD_L, SM_L, GA_L = "Net revenue", "Cost of goods sold", r"Gross profit(?: \(loss\))?", "Research and development", "Selling and marketing", "General and administrative"
SGA_L, RS_L = "Selling, general and administrative", "Restructuring related charges"
AM_L, CMU_L = r"Amortization(?: and write-off)? of acquired intangible assets", "Carnegie Mellon University litigation settlement"
OI_L = r"Operating income(?: \(loss\))?(?: from continuing operations)?"
TB_L = r"Income(?: \(loss\))?(?: from continuing operations)? before income taxes"
TX_L = r"(?:Provision(?: \(benefit\))?|Benefit) for income taxes"
NI_L, CI_L = r"Net income(?: \(loss\))?", r"Income(?: \(loss\))? from continuing operations(?:, net of tax)?"
EPS_L, SH_L = r"Diluted net income(?: \(loss\))? per share", r"Shares used in computing diluted earnings(?: \(loss\))? per share"
SO, BSH = r"(?i:Condensed Consolidated Statements of Operations)(?: \(Unaudited\))? \(?(?:Unaudited|In thousands)", r"(?i:Condensed Consolidated Balance Sheets)"
KEYS = ("sales", "gp", "rd", "sga", "oi", "eps")

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
sheet.pop("fiscal_calendar_2014_2017", None)
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_mrvl_2010.py's sheet"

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
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Marvell Technology Group Ltd., {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1058057/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)

# ── the quarters already in the sheet ──
Q = {}
for p in sheet["prints"]:
    x = {**p, **{a: v for y in sheet["print_revisions"] if y["quarter"] == p["quarter"] for a, v in y.items()}}
    r = x["raw"]
    Q[p["quarter"]] = dict(sales=r["sales_k"], gp=r["gross_profit_k"], rd=r["rd_k"], sga=r["sga_k"], oi=r["op_income_k"], eps=x["eps_q"], inv=r["inventory_k"], source=p["source"], ni=None)
END = {"Q4 FY14": "2014-02-01", "Q1 FY15": "2014-05-03", "Q2 FY15": "2014-08-02", "Q3 FY15": "2014-11-01", "Q4 FY15": "2015-01-31", "Q1 FY16": "2015-05-02", "Q2 FY16": "2015-08-01",
       "Q3 FY16": "2015-10-31", "Q4 FY16": "2016-01-30", "Q1 FY17": "2016-04-30", "Q2 FY17": "2016-07-30", "Q3 FY17": "2016-10-29", "Q4 FY17": "2017-01-28", "Q1 FY18": "2017-04-29",
       "Q2 FY18": "2017-07-29", "Q3 FY18": "2017-10-28"}
CONT = "from continuing operations"


def column(s, n, j):
    """The j-th of n columns of a release's statement of operations, checked against its own subtotals."""
    t = load(s)
    c = lambda lab, f=k: f(s, lab, n, after=SO)[j]
    x = dict(sales=c(REV_L), cogs=c(COGS_L), gp=c(GP_L), rd=c(RD_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), source=s, amort=None, restr=None, cmu=0)
    body = t[re.search(SO, t).end():]
    body = body[:next((m.start() for m in [re.search(BSH, body)] if m), len(body))]         # the statement alone
    if re.search(SGA_L + r" \| [\d(]", body):         # from the Q1 FY18 release: selling, general and administrative in one line, restructuring on its own
        x.update(sga=c(SGA_L), restr=c(RS_L))
        lines = x["restr"]
    else:
        x.update(sga=c(SM_L) + c(GA_L), amort=c(AM_L))
        x["cmu"] = c(CMU_L) if re.search(CMU_L + r" \| [\d(—]", body) else 0
        lines = x["amort"] + x["cmu"]
    if re.search(CI_L + r" \| [\d(]", body):           # discontinued operations apart: EPS from continuing operations
        x.update(ci=c(CI_L), eps=nums(s, "Continuing operations", n, after=r"per share — Diluted:")[j], cont=True)
    else:
        x.update(ci=x["ni"], eps=c(EPS_L, nums), cont=False)
    x["sh"] = c(SH_L) if re.search(SH_L + r" \| \d", body) else k(s, "Diluted", n, after="Weighted average shares:")[j]
    assert x["sales"] - x["cogs"] == x["gp"] and x["gp"] - x["rd"] - x["sga"] - lines == x["oi"] and x["pt"] - x["tax"] == x["ci"], (s, j, x)
    assert abs(x["ci"] / x["sh"] - x["eps"]) < 0.006, (s, j, x)          # one release rounds a cent down so that its two lines add
    return x


PR = []
# quarters whose column in a later release is not their own release's: (release, 'prev' or 'ago') -> why
RECAST = "recast for the businesses in discontinued operations"
RESTATED = {("Q3 FY16", "prev"): "updated for events after the preliminary release", ("Q4 FY16", "prev"): "updated for events after the preliminary release",
            ("Q2 FY17", "ago"): "the settlement inside general and administrative expenses", ("Q4 FY17", "prev"): RECAST, ("Q4 FY17", "ago"): RECAST, ("Q1 FY18", "prev"): "restructuring on a line of its own",
            ("Q1 FY18", "ago"): RECAST, ("Q2 FY18", "prev"): RECAST, ("Q2 FY18", "ago"): RECAST, ("Q3 FY18", "ago"): RECAST}


def compare(q, which, was, own):
    """A column for an earlier quarter against that quarter's own figures."""
    same = all(was[z] == own[z] for z in KEYS)
    assert same != ((q, which) in RESTATED), (q, which, {z: (was[z], own[z]) for z in KEYS})
    if not same and "updated" not in RESTATED[(q, which)] and own["ni"] is not None:
        assert was["ni"] == own["ni"], (q, which, "net income")
    return same


def add_print(q, s, quote, n=3, ago_j=2, ago_inv=None, note=None):
    """One release: this quarter, the quarter before and the year-ago quarter, each as this release prints it."""
    qn, y = int(q[1]), 2000 + int(q[-2:])
    me, before, was = column(s, n, 0), column(s, n, 1), column(s, n, ago_j)
    ago_q, prev_q = f"Q{qn} FY{(y - 1) % 100:02d}", f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"
    prev, old = Q[prev_q], Q[ago_q]
    compare(q, "prev", before, prev)
    t, body = WHEN[s], load(s)
    new = "Short-term investments | " in body
    has_bs = bool(re.search(BSH, body))
    if has_bs:
        inv2 = k(s, "Inventories", 2, after=BSH)
        cash = k(s, "Cash and cash equivalents", 2, after=BSH)[0] + k(s, "Short-term investments", 2, after=BSH)[0] if new else k(s, "Cash, cash equivalents and short-term investments", 2, after=BSH)[0]
        cash_text = f"cash, cash equivalents and short-term investments {mil(cash)}"
        assert not re.search(r"(?:Capital lease obligations|Term loan|Long-term debt|Notes payable)[^|]{0,40}\| [\d(]", body), (s, "a debt line")
        debt = "no term loan or capital lease obligations beyond a year on the balance sheet"
        if re.search(r"Carnegie Mellon University accrued litigation settlement \| \d", body[re.search(BSH, body).end():]):
            acc = k(s, "Carnegie Mellon University accrued litigation settlement", 1, after=BSH)[0]
            debt += f", {mil(acc)} accrued for the Carnegie Mellon University settlement"
        me["inv"] = inv2[0]
    else:
        me["inv"], inv2 = None, None
        assert "Inventories" not in body and "Cash, cash" not in body
        cash_text, debt = f"no balance sheet in the release (at the end of {prev_q}: {PR[-1]['cash_text']})", "its debt not stated"
    # the year-ago inventories: the release's own column where it prints that balance sheet, else that quarter's own filing
    if ago_inv:
        inv0, inv_src = k(ago_inv, "Inventories", 2, after=BSH)[0], ago_inv
    elif qn == 4 and has_bs:
        inv0, inv_src = inv2[1], s
        assert (inv0 == old["inv"]) == (q != "Q4 FY17"), (q, inv0, old["inv"])
    else:
        inv0, inv_src = old["inv"], old["source"]
    notes = [note] if note else []
    if not compare(q, "ago", was, old):
        why = RESTATED[(q, "ago")]
        notes.append(f"the year-ago quarter is read as this release prints it, {why}" + (f" (net revenue {mil(was['sales'])} there, {mil(old['sales'])} in that quarter's own filing)" if was["sales"] != old["sales"] else ""))
    if (q, "ago") in RESTATED and qn != 4 and why == RECAST:
        notes.append(f"the inventories of {ago_q} are those of its own release, which no filing recasts")
    raw = dict(sales_k=me["sales"], sales_prior_k=was["sales"], sales_prev_q_k=before["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=was["gp"], op_income_k=me["oi"],
               op_income_prior_k=was["oi"], rd_k=me["rd"], rd_prior_k=was["rd"], sga_k=me["sga"], sga_prior_k=was["sga"], inventory_k=me["inv"], inventory_prior_k=inv0)
    # figures of earlier quarters that this release updates stand for what comes after
    if "updated" in RESTATED.get((q, "prev"), ""):
        Q[prev_q].update({z: before[z] for z in (*KEYS, "ni")})
    Q[q] = me
    when = (f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day" if t.hour >= 16 else
            f"before the open on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET")
    assert t.hour >= 16 or (t.hour, t.minute) < (9, 30), (s, "a release in market hours")
    p = {"quarter": q, "fy": y, "q": qn, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}", "release_time": when, "period_end": END[q], "raw": raw,
         "extra_sources": list(dict.fromkeys(x for x in (old["source"], inv_src, prev["source"]) if x != s))}
    if me["inv"] is None:
        tmp = {**p, "raw": {**raw, "inventory_k": 1}}
        fill(tmp, me, was)
        tmp.update(raw=raw, inventory_b=None, inventory_pct=None, inventory_gap_pp=None, inventory_note=f"inventories not published in the release ({mil(inv0)} a year earlier)")
        p = tmp
    else:
        fill(p, me, was)
    if me["cont"]:
        p["eps_note"] = p["eps_note"].replace("under U.S. GAAP", f"{CONT} under U.S. GAAP")
    act = (f"restructuring related charges {mil(me['restr'])} on a line of their own" if me["amort"] is None else
           f"amortization{' and write-off' if re.search('Amortization and write-off of acquired', body) else ''} of acquired intangible assets {mil(me['amort'])} in operating expenses")
    p.update(diluted_shares_m=round(me["sh"] / 1000, 3), cash_text=cash_text, debt_note=debt, activity_note=act, next_print=NEXT[qn].format(f"{(y + (qn == 4)) % 100:02d}"),
             note="; ".join(notes) or None, outlook=need(s, quote))
    PR.append(p)
    return p


qt = lambda s, x: f"'{need(s, x)}'"
REVISIONS = []
p14 = add_print("Q4 FY14", "MV70", "Fiscal year 2014 was the start of a turnaround for Marvell as we delivered year over year growth in revenue and profits", n=5)
# the FY2014 10-K books $9.5 million more in cost of goods sold: the quarter's figures stand from the 10-K's own day
quarters = lambda s, lab, nth=0, n=4: k(s, lab, n, after=r"First ?Quarter[^|]*\| Second ?Quarter", nth=nth)
gq, nq4 = quarters("MV72", "Gross profit"), quarters("MV72", "Net income")
old14 = dict(Q["Q4 FY14"])
CHG = old14["gp"] - gq[3]
assert CHG == 9500 == old14["ni"] - nq4[3] and quarters("MV72", REV_L)[3] == old14["sales"] and gq[:3] == [Q[f"Q{i} FY14"]["gp"] for i in (1, 2, 3)]
Q["Q4 FY14"].update(gp=gq[3], oi=old14["oi"] - CHG, ni=nq4[3], eps=nums("MV72", "Diluted", 4, after=r"First ?Quarter[^|]*\| Second ?Quarter")[3])
rv = {"raw": {**p14["raw"], "gross_profit_k": gq[3], "op_income_k": old14["oi"] - CHG}}
fill(rv, Q["Q4 FY14"], Q["Q4 FY13"])
REVISIONS.append({"published": PUB["MV72"], "quarter": "Q4 FY14", "source": "MV72", **{z: v for z, v in rv.items() if v != p14.get(z)},
                  "note": f"the FY2014 10-K, after the release: {qt('MV72', 'we recorded a charge of $9.5 million to cost of goods sold')} for litigation matters other than the lawsuit of Carnegie Mellon University"})
add_print("Q1 FY15", "MV74", "We delivered solid first quarter results, driven by better than expected demand for our LTE solutions")
add_print("Q2 FY15", "MV75", "Revenue for the second quarter of fiscal 2015 was $962 million", n=5)
add_print("Q3 FY15", "MV76", "Revenue for the third quarter of fiscal 2015 was $930 million, down approximately 3% from $962 million in the second quarter of fiscal 2015", n=5)
add_print("Q4 FY15", "MV78", "Revenue for the fourth quarter of fiscal 2015 was $857 million", n=5)
add_print("Q1 FY16", "MV81", "Revenue for the first quarter of fiscal 2016 was $724 million")
add_print("Q2 FY16", "MV82", "the Company saw weaker than expected demand for HDD products as the overall total available market declined", n=5,
          note=f"preliminary and unaudited: {qt('MV82', 'Cost of goods sold includes a litigation accrual of approximately $394 million recognized by the Company under ASC Topic 450')}")
add_print("Q3 FY16", "MV86", "storage revenue declined 16% sequentially reflecting lower demand from HDD customers but was offset slightly by better-than-expected SSD controller sales", n=5,
          note=f"preliminary: {qt('MV86', 'has not been reviewed by an independent registered public accounting firm')}; {qt('MV86', 'Restructuring and other related charges of $46 Million')}")
late = column("MV91", 8, 2)
add_print("Q4 FY16", "MV91", "Mobile and wireless revenue decreased 34 percent sequentially, mainly driven by the previously anticipated declines in revenue resulting from Marvell’s exit of the mobile handset business", n=8, ago_j=3)
Q["Q2 FY16"].update({z: late[z] for z in (*KEYS, "ni")}, sga=late["sga"])
assert late["cmu"] == 654667
# the release of July 19, 2016 also updates the third quarter
x3 = column("MV91", 8, 1)
p3 = next(p for p in PR if p["quarter"] == "Q3 FY16")
rv = {"raw": {**p3["raw"], "sales_k": x3["sales"], "gross_profit_k": x3["gp"], "op_income_k": x3["oi"], "rd_k": x3["rd"], "sga_k": x3["sga"]}}
fill(rv, x3, Q["Q3 FY15"])
REVISIONS.append({"published": PUB["MV91"], "quarter": "Q3 FY16", "source": "MV91", **{z: v for z, v in rv.items() if v != p3.get(z)},
                  "note": f"the release of July 19, 2016 {qt('MV91', 'reported updated financial results for the second and third quarters of fiscal 2016')}"})
assert k("MV93", REV_L, 4, after=r"First ?Quarter[^|]*\| Second ?Quarter") == [Q[f"Q{i} FY16"]["sales"] for i in (1, 2, 3, 4)]
add_print("Q1 FY17", "MV94", "Mobile and wireless revenue decreased 29 percent sequentially, mainly driven by the previously anticipated declines in revenue resulting from Marvell’s exit of the mobile handset business")
add_print("Q2 FY17", "MV95", "We experienced a seasonally strong second quarter, driven by solid demand from customers across storage, networking, and wireless end markets", n=5, ago_inv="MV92",
          note="the year-ago quarter holds the charge for the Carnegie Mellon University settlement, $654.7M of it in operating expenses")
add_print("Q3 FY17", "MV97", "Our core businesses performed very well, with data storage and network infrastructure growing double digits year-over-year", n=5)
add_print("Q4 FY17", "MV99", "Our performance also demonstrates the strength of our portfolio in the data storage, network infrastructure and wireless connectivity markets, which are core to our business", n=5,
          note=f"restructuring and other related charges of {mil(k('MV99', r'Restructuring and other related charges [(]a[)]', 5, nth=2)[0])} in the quarter")
FQ = {i + 1: v for i, v in enumerate(k("MV100", REV_L, 4, after=r"First ?Quarter[^|]*\| Second ?Quarter"))}
assert FQ[4] == Q["Q4 FY17"]["sales"] and FQ[3] == PR[-1]["raw"]["sales_prev_q_k"]
add_print("Q1 FY18", "MV101", "driven by the long-term secular growth trends in the amount of data being created, stored and transmitted both wired and wirelessly")
assert PR[-1]["raw"]["sales_prior_k"] == FQ[1]
add_print("Q2 FY18", "MV102", "in a competitive environment, we are delivering innovative solutions that our customers clearly value", n=5)
add_print("Q3 FY18", "MV104", "Our strong performance in the third quarter is a direct result of growth in our core businesses and improved execution across the company", n=5)
assert [len([p for p in PR if p["fy"] == y]) for y in (2014, 2015, 2016, 2017, 2018)] == [1, 4, 4, 4, 3]

# each 10-Q repeats its release
for s, acc in TENQ.items():
    q = next(p["quarter"] for p in PR if p["source"] == s)
    f = glob.glob(os.path.join(DIR, "tenq", acc, "10-Q__*.rows.txt"))
    assert len(f) == 1, (acc, f)
    t = open(f[0], encoding="utf-8", errors="replace").read()
    first = lambda lab: num(re.search(rf"^{lab} \| \$?\s*(\(?[\d,.]+\)?)", t, re.M)[1])
    got = (first(REV_L), first(OI_L), first(r"Inventories(?:, net)?"), first(NI_L))
    assert got == tuple(Q[q][z] for z in ("sales", "oi", "inv", "ni")), (q, got, "the 10-Q differs from the release")
    # the FY2017 10-Qs put restructuring on a line of its own; with it the cost lines add to the release's
    sg = first(SGA_L) if re.search(rf"^{SGA_L} \| ", t, re.M) else first(SM_L) + first(GA_L)
    rs = first(r"Restructuring[^|]*") if re.search(r"^Restructuring(?: and other)? related charges \| [\d(]", t, re.M) else 0
    gap = first(RD_L) + sg + (rs if Q[q]["restr"] is None else 0) - Q[q]["rd"] - Q[q]["sga"]
    if gap:
        print("cost lines", q, "10-Q less release", gap)

# ── full years: the vintages and the Q4 releases ──
FYS = {"MV72": 2014, "MV79": 2015, "MV93": 2016, "MV100": 2017}
NAME = {s: f"FY{y} 10-K" for s, y in {"MV8": 2007, "MV15": 2008, "MV23": 2009, "MV34": 2010, "MV42": 2011, "MV53": 2012, "MV65": 2013, **FYS}.items()}
OLD = sheet["history_vintages"][-1]
W07 = {2007: -0.02, 2008: -0.19}
KNOWN = {}          # each year from the latest 10-K so far that reports it
for y, s in OLD["eps_sources"].items():
    KNOWN[int(y)] = (OLD["eps_normalized"].get(y, W07.get(int(y))), round(OLD["revenue_usd_b"][y] * 1e6), OLD["diluted_shares_m"][y], s)
CSO = r"CONSOLIDATED STATEMENTS OF OPERATIONS"
SEL5, IS = {}, {}
for s, y in FYS.items():
    a5 = r"(?:Income \(loss\) from continuing operations per share:|Net income(?: \(loss\))? per share:)"
    e, rv5, sh = nums(s, "Diluted", 5, after=a5), k(s, REV_L, 5), k(s, "Diluted", 5, after="Weighted average shares:")
    SEL5[s] = {y - i: (e[i], rv5[i], sh[i] / 1000, s) for i in range(5)}
    c = lambda lab, i=0: k(s, lab, 3, after=CSO)[i]
    has_cont = y == 2017
    IS[y] = dict(rev=c(REV_L), revp=c(REV_L, 1), gp=c(REV_L) - c(COGS_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(CI_L if has_cont else NI_L),
                 ocf=k(s, r"Net cash provided by(?: \(used in\))? operating activities", 3)[0], capex=-k(s, "Purchases of property and equipment", 3)[0])
    x = IS[y]
    assert x["rev"] == SEL5[s][y][1] and round(x["ni"] / 1000 / SEL5[s][y][2] + 0.0, 2) == SEL5[s][y][0] and x["pt"] - x["tax"] == x["ni"], (y, x, SEL5[s][y])
for y in (2014, 2015, 2016):
    for z in ("sales", "oi", "gp"):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) == IS[y][{"sales": "rev"}.get(z, z)], (y, z)
assert sum(FQ.values()) == IS[2017]["rev"]
FYA = {}
for s, nx, n, i in (("MV70", "MV72", 5, 3), ("MV78", "MV79", 5, 3), ("MV91", "MV93", 8, 6), ("MV99", "MV100", 5, 3)):
    y, c, b = FYS[nx], column(s, n, i), column(s, n, i + 1)
    x = dict(rev=c["sales"], revp=b["sales"], gp=c["gp"], oi=c["oi"], pt=c["pt"], tax=c["tax"], ni=c["ci"], eps=c["eps"], sh=c["sh"] / 1000)
    more = CHG if y == 2014 else 0         # the FY2014 10-K's later charge
    assert all(x[z] - (more if z in ("gp", "oi", "pt", "ni") else 0) == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")), (y, x, IS[y])
    assert (x["eps"] == SEL5[nx][y][0]) == (y != 2014) and x["sh"] == SEL5[nx][y][2], (y, x)
    FYA[y] = x
exec(compile(_part("margin = lambda a, b", 'need("MV12", "Non-GAAP net income")'), "gen_mrvl.py (words)", "exec"))
exec(compile(_part("W = {2007:", "def fya(y):"), "gen_mrvl.py (loss years)", "exec"))
exec(compile(_part("def fya(y):", "for p in PR:\n    if p[\"q\"] == 4:"), "gen_mrvl.py (full-year actuals)", "exec"))
for s in ("MV70", "MV78", "MV91", "MV99"):
    need(s, "Non-GAAP diluted net income per share")

# the one-off test (the AAPL FY2002 test and its AVGO mirror), $ thousands: each 10-K's listed items against the year's income
RS17 = k("MV99", r"Restructuring and other related charges \(a\)", 5, nth=2)[3]
assert RS17 == 105186 and RS17 > 2 * IS[2017]["ni"]
UP = {2014: 14700 + 8100 + 4700, 2015: 13800 + 7300, 2017: 105200 + 68000}
DOWN = {2014: 7000, 2015: 8800, 2017: 0}
for y in (2014, 2015):
    assert max(UP[y], DOWN[y]) < IS[y]["ni"] / 3, (y, "one-off items are not small")
assert UP[2017] > IS[2017]["ni"] and IS[2017]["ni"] < (IS[2017]["ni"] + UP[2017]) / 2
for s, x in (("MV72", "Fiscal 2014 includes $14.7 million for litigation settlements, a $7.0 million gain from the sale of a business, an $8.1 million charge for the impairment of an intangible asset and $4.7 million of restructuring and other exit-related costs"),
             ("MV79", "Fiscal 2015 includes $13.8 million of restructuring and other exit-related costs"), ("MV79", "an $8.8 million gain from the sale of an investment, and a $7.3 million of costs associated with the surety bond"),
             ("MV93", "Fiscal 2016 includes $751.4 million of charges for litigation matters recognized by the Company"), ("MV93", "$63.5 million of restructuring and other related charges"),
             ("MV100", "Fiscal 2017 includes $105.2 million of restructuring and other related charges"), ("MV100", "Fiscal 2017 also included $68.0 million of tax expense related to restructuring actions taken")):
    need(s, x)
ITEMS = {**{2005: "licence payments charged to expense $23.5M and facilities consolidation $2.4M", 2006: "acquired in-process research $4.3M",
            2009: "impaired intangible assets $15.6M, the SEC settlement $10.0M and restructuring $9.7M",
            2010: "the class action settlement $72.0M, restructuring $21.7M and impaired intangible assets $1.0M, against tax benefits of $27.3M and $5.3M",
            2011: "litigation settlements $8.5M", 2012: "litigation settlements and payroll taxes $6.7M", 2013: "a litigation matter $5.7M and costs of earlier acquisitions $4.9M"},
         2014: "litigation settlements $14.7M, an impaired intangible asset $8.1M and restructuring $4.7M, against a gain of $7.0M",
         2015: "restructuring $13.8M and costs of a surety bond $7.3M, against a gain of $8.8M"}
W[2016] = lambda doc: (f"a loss: $(1.51) a diluted share {CONT} as recast ({doc}), after $751.4M of charges for litigation; {NOFIG}, so no P/E; excluded, a gap" if doc in ("FY2017 10-K",) else
                       f"a loss: $(1.59) a diluted share as reported ({doc}), after a charge of $654.7M in operating expenses for the Carnegie Mellon University settlement; {NOFIG}, so no P/E (the XOM FY2020 rule); excluded as the latest year, "
                       "it leaves only itself")
W[2017] = lambda doc: (f"distorted by one-off charges: $0.09 a diluted share {CONT} as reported ({doc}), $44.0M, after $105.2M of restructuring and other related charges" +
                       (" and $68.0M of tax expense on them" if doc == "FY2017 10-K" else "") +
                       f": the listed items exceed the year's income (the AAPL FY2002 test), and {NOFIG}, so the year is excluded; as the latest year it leaves only itself (the NKE FY2018 rule)")
for p in PR:
    if p["q"] == 4:
        a = fya(p["fy"])
        if p["fy"] == 2017:
            a.update(eps_normalized=None, excluded_note=W[2017]("Q4 FY17 release"), normalization_note="FY17 excluded: distorted by one-off charges (Q4 FY17 release)")
        p["fy_actual"] = a

FABLESS = "is a fabless semiconductor provider of high-performance application-specific standard products"
BIZ = {"MV72": "a leading global semiconductor provider of high-performance application-specific standard products", "MV93": FABLESS[3:], "MV100": FABLESS[3:]}
BIZ["MV79"] = BIZ["MV72"]
COMP = {s: "The markets for our products, particularly in the mobile and wireless end market, are intensely competitive, characterized by rapid technological change" for s in ("MV72", "MV79", "MV93")}
COMP["MV100"] = "The markets for our products, particularly in networking and connectivity, are intensely competitive, and are characterized by rapid technological change"
CYC = {s: "We operate in the semiconductor industry, which is cyclical and subject to rapid change and evolving industry standards" for s in ("MV72", "MV79", "MV93")}
HDD = "A significant portion of our business is dependent on the HDD industry, which is highly cyclical, experiences rapid technological change, is subject to industry consolidation and is facing increased competition from alternative technologies"
assert "semiconductor industry, which is cyclical" not in load("MV100")
DIVS = {"MV72": "dividends of $0.06 per share payable to holders of our common shares in each quarter of fiscal 2014", "MV79": "dividends of $0.06 per share payable to holders of our common shares in each quarter of fiscal 2015",
        "MV93": "dividends of $0.06 per share payable to holders of our common shares in each quarter of fiscal 2016", "MV100": "dividends of $0.06 per share payable to holders of our common shares in each quarter of fiscal 2017"}
BB = {"MV72": "Our board of directors authorized an additional $1.5 billion in fiscal 2012 and $1.0 billion in fiscal 2013 to be used to repurchase our common shares",
      "MV79": "for a total available under the program of $3.25 billion", "MV93": "for a total available under the program of $3.25 billion",
      "MV100": "On November 17, 2016, the Company announced that its Board of Directors authorized a $1 billion share repurchase plan"}
CAL = "fiscal year is the 52- or 53-week period ending on the Saturday closest to January 31"
CLOUD = {"MV72": ("We are focusing on cloud infrastructure and service provider infrastructure", "virtualization, cloud computing"), "MV79": ("mobile cloud platforms", "targeting the home cloud"),
         "MV93": ("For networking and cloud infrastructure, our products and solutions are designed for reliability and resiliency", "cloud computing businesses"),
         "MV100": ("Our networking products address end markets in cloud, enterprise, small and medium business and service provider networks", "cloud computing businesses")}


def reads(s):
    """Each live theme on the 10-K's own words: Marvell's market, or no word of it."""
    doc, t = NAME[s], load(s)
    out = {"CLOUD": f"is Marvell's own market in the {doc}: '{need(s, CLOUD[s][0])}' and '{need(s, CLOUD[s][1])}' describe its chips; it names no loss of business to the cloud, so out of scope (the MU, AMD and NVDA reading)"}
    assert not re.search(r"(?i)e-commerce|online retail", t), (s, "e-commerce")
    out["ECOMMERCE"] = f"has no word in the {doc}, which names no online retailing: out of scope"
    if s != "MV72":
        assert not re.search(r"(?i)decarboni|renewable energy|fossil|climate policy|solar (?:power|energy)", t), (s, "energy")
        out["ENERGY_TRANSITION"] = f"has no word in the {doc}, which names neither fuels nor a shift between them: out of scope"
        m = re.findall(r"(?i)[^.|]*\bstreaming\b[^.|]*", t)
        assert bool(m) == (s == "MV93"), (s, m)
        out["STREAMING"] = (f"is Marvell's own market in the {doc}: '{need(s, 'gaming consoles, and set top box/streaming devices with our new generation of WiFi solutions')}': out of scope" if m else
                            f"has no word in the {doc}: out of scope")
    return out


LAW = "calculated the damages including enhancement to total approximately $1.54 billion, and held that, under its decision, CMU is entitled to post judgment interest and an ongoing royalty"
ACTION = {
    "MV72": f"in the lawsuit of Carnegie Mellon University (CMU) a jury awarded $1.17 billion in December 2012; the FY2014 10-K books nothing for it: its settlements {qt('MV72', 'do not relate to our litigation with Carnegie Mellon University')}",
    "MV79": f"in the lawsuit of Carnegie Mellon University (CMU) the court {qt('MV79', LAW)} (FY2015 10-K); the 10-K's litigation settlements {qt('MV79', 'do not relate to our litigation with CMU')}",
    "MV93": f"the lawsuit of Carnegie Mellon University (CMU) is settled for $750 million: {qt('MV93', 'including a charge of $736.0 million related to the $750 million settlement reached with CMU')}; "
            f"{qt('MV93', 'In September 2015, we announced a significant restructuring of our mobile platform business')} (FY2016 10-K)",
    "MV100": f"{qt('MV100', 'In November 2016, we announced a restructuring plan intended to refocus our research and development, increase operational efficiency and improve profitability')}; "
             f"{qt('MV100', 'As of January 28, 2017, two of these businesses')} are in discontinued operations (FY2017 10-K)"}
LINE = {"MV72": "integrated circuits for storage, mobile, wireless and networking", "MV93": "integrated circuits for storage, networking, wireless connectivity and multimedia", "MV100": "integrated circuits for storage, networking and connectivity"}
LINE["MV79"] = LINE["MV72"]
VINT = []
for s, y in FYS.items():
    doc, tag, x = NAME[s], f"FY{y % 100:02d}", IS[y]
    for yy, v in SEL5[s].items():       # a later 10-K repeats the year as the one before printed it, until discontinued operations leave it
        if yy in KNOWN and y != 2017:
            assert v[:3] == KNOWN[yy][:3], (s, yy, v, KNOWN[yy])
        KNOWN[yy] = v
    allv = {yy: KNOWN[yy] for yy in range(y - 9, y + 1)}
    out_ = [yy for yy, v in allv.items() if v[0] < 0 or yy == 2017]
    excluded = {str(yy): W[yy](NAME[allv[yy][3]]) for yy in out_}
    eps = {str(yy): v[0] for yy, v in allv.items() if yy not in out_}
    srcs = {str(yy): v[3] for yy, v in allv.items()}
    if s == "MV100":            # in $ millions, the first of the 10-K's two tables of end markets
        g = {}
        for n in ("Storage", "Networking", "Connectivity", "Other"):
            m = re.search(rf"(?<![\w-]){n} \| ([\d,]+) \| \d+% \| ([\d,]+) \| \d+% \| [\d,]+ \| \d+%", load(s))
            check(s, m[0])
            g[n] = [int(m[1].replace(",", "")) * 1000, int(m[2].replace(",", "")) * 1000]
        assert abs(sum(v[0] for v in g.values()) - x["rev"]) < 1500 and abs(sum(v[1] for v in g.values()) - x["revp"]) < 1500, (s, g)
    else:
        g = {n: next(v for v in (k(s, n, 3, nth=i) for i in range(9)) if min(v) > 100000) for n in ("Storage", "Mobile and Wireless", "Networking", "Other")}
        assert sum(v[0] for v in g.values()) == x["rev"] and sum(v[1] for v in g.values()) == x["revp"], (s, g)
    for z in (BIZ[s], COMP[s], HDD, CAL, "in one reportable"):
        need(s, z)
    cyc = f"'{need(s, CYC[s])}'; " if s in CYC else ""
    pe_text = "; ".join(f"FY{yy % 100:02d} {ITEMS[yy]}" for yy in allv if yy in ITEMS and str(yy) in eps)
    cont_text = f"GAAP diluted EPS, {CONT} where the 10-K reports that line (the LOW and UNP rule)" if s == "MV100" else "GAAP diluted EPS"
    v = {"published": PUB[s], "sources": [s] + [o for o in dict.fromkeys(srcs.values()) if o != s], "fy_label": tag, "kind": "DURABLE",
         "why": f"Marvell is '{BIZ[s]}'. '{COMP[s]}'; {cyc}'{HDD}' ({doc}): the cycle named is the industry's",
         "eps_normalized": eps, "eps_sources": srcs, "eps_excluded": excluded, "eps_first_excluded": OLD["eps_first_excluded"] if y == 2014 else {},
         "revenue_usd_b": {str(yy): round(v_[1] / 1e6, 6) for yy, v_ in allv.items()}, "revenue_sources": srcs, "diluted_shares_m": {str(yy): v_[2] for yy, v_ in allv.items()}, "shares_sources": srcs,
         "fiscal_year_ends": {str(y): END[f"Q4 {tag}"]},
         "normalization": f"{cont_text}, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAME[srcs[yy]]})" for yy, e in eps.items())
                          + f"; {NOFIG}, and the listed items are small beside each year's income ({pe_text})",
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
         "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})" + (" (a charge on a loss)" if x["pt"] < 0 else ""),
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": tag,
         "fcf_note": f"net cash {'provided by' if x['ocf'] > 0 else 'used in'} operating activities {mil(x['ocf'])} less purchases of property and equipment {mil(x['capex'])}" + (", after the payment of the Carnegie Mellon University settlement" if y == 2017 else ""),
         "dividend_annual": 0.24, "dividend_note": f"$0.06 a quarter: '{need(s, DIVS[s])}' ({doc})",
         "cash_return_text": f"a dividend of $0.06 a quarter ('{DIVS[s]}', {doc}); on share repurchases: '{need(s, BB[s])}' ({doc})", "business_line": LINE[s],
         "groups": [[n, round(v_[0] / 1e6, 6), r1(pct(v_[1], v_[0]))] for n, v_ in sorted(g.items(), key=lambda t: -t[1][0])],
         "groups_basis": f"{tag} revenue by end market ({doc}; one reportable segment)", "company": "Marvell Technology Group Ltd.", "exchange": "Nasdaq", "symbol": "MRVL",
         "pe_window_start": "2004-02-01", "theme_reads": reads(s), "action_text": ACTION[s]}
    VINT.append(v)

# ── the guides in filings: next-quarter revenue as a dollar range or as a change on the quarter before ──
fy_of = lambda q: 2000 + int(q[-2:])
ago = lambda q: f"{q[:2]} FY{(fy_of(q) - 1) % 100:02d}"


def level(s, q, quote, lv, display, doc, prior=None, published=None):
    """A dollar range against the year-ago quarter as the filings public that day last print it ('prior': (revenue, source, words))."""
    need(s, quote)
    pk, ps, label = prior or (Q[ago(q)]["sales"], Q[ago(q)]["source"], ago(q))
    return {"fy": fy_of(q), "published": published or PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_k": lv, "prior_label": label, "prior_sales_k": pk,
            "prior_source": ps, "yoy_pct": [r1(pct(pk, x)) for x in lv], "quote": quote, "display": display}


def seq(q, lv, base=None):
    qn, y = int(q[1]), fy_of(q)
    b = f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"
    lo, hi = (round(pct(Q[b]["sales"], x)) for x in lv)
    return f"{lo:+d}% to {hi:+d}% on {b}'s {mil(Q[b]['sales'])}"


def outlook(s, q, quote, lo, hi, extra, doc, tail="", **kw):
    """The outlook a release prints: the revenue range is the guide; margin, cost and EPS lines are for one quarter, display only."""
    d = f"{seq(q, [lo, hi])}; for that quarter only, display only: " + ", ".join(f"'{need(s, x)}'" for x in extra) + tail
    return level(s, q, quote, [lo, hi], d, doc, **kw)


LIT = lambda s: f"; the outlook leaves out '{need(s, 'pending litigation matters')}'"
O1 = lambda gm, ox, eps, w="GAAP Diluted EPS expected to be in the range of ": (f"GAAP Gross Margin is expected to be in the range of {gm} +/- 100 bps", f"GAAP Operating Expenses are expected to be in the range of ${ox} Million +/- $10 Million", w + eps)
pm = lambda mid, p: [round(mid * (1 - p / 100)), round(mid * (1 + p / 100))]
base17 = Q["Q2 FY17"]["sales"]
S17 = [-4.0, 0.0]
lv17 = [round(base17 * (1 + x / 100)) for x in S17]
E18 = ("GAAP and Non-GAAP Gross Margins are expected to be approximately 59%", "GAAP Operating Expenses are expected to be $250 million to $265 million", "GAAP Diluted EPS from continuing operations are expected to be in the range of $0.12 to $0.18")
q117 = "Revenue is expected to be $570 million plus or minus 2%"
GUIDES = [
    outlook("MV70", "Q1 FY15", "Revenue is expected to be in the range of $870 to $910 Million", 870000, 910000, O1("49.7%", 370, "$0.14 +/- $0.02"), "release of February 20, 2014", LIT("MV70")),
    outlook("MV74", "Q2 FY15", "Revenue is expected to be in the range of $940 to $980 Million", 940000, 980000, O1("49.7%", 365, "$0.21 +/- $0.02"), "release of May 22, 2014", LIT("MV74")),
    outlook("MV75", "Q3 FY15", "Revenue is expected to be in the range of $960 Million to $1 Billion", 960000, 1000000, O1("49.7%", 370, "$0.21 +/- $0.02"), "release of August 21, 2014", LIT("MV75")),
    outlook("MV76", "Q4 FY15", "Revenue is expected to be in the range of $880 Million to $900 Million", 880000, 900000, O1("50.1%", 365, "$0.16 +/- $0.02"), "release of November 20, 2014", LIT("MV76")),
    outlook("MV78", "Q1 FY16", "Revenue is expected to be in the range of $810 Million to $830 Million", 810000, 830000, O1("50.1%", 360, "$0.09 +/- $0.01"), "release of February 19, 2015", LIT("MV78")),
    level("MV80", "Q1 FY16", "The company now expects first quarter of fiscal 2016 revenue to be in the range of $710 million to $740 million, compared to the previous expectation of $810 million to $830 million", [710000, 740000],
          f"{seq('Q1 FY16', [710000, 740000])}; '{need('MV80', 'All other financial outlook expectations have been withdrawn')}'", "8-K of April 24, 2015"),
    outlook("MV81", "Q2 FY16", "Revenue is expected to be in the range of $710 Million to $740 Million", 710000, 740000, O1("49.5%", 350, "$0.02 +/- $0.01"), "release of May 21, 2015", LIT("MV81")),
    outlook("MV94", "Q2 FY17", "Revenue is expected to be in the range of $625 Million to $635 Million", 625000, 635000,
            ("GAAP and Non-GAAP Gross Margins are expected to be in the range of 52 percent to 54 percent", "GAAP Operating Expenses are expected to be in the range of $307 Million to $317 Million"), "release of July 27, 2016"),
    {"fy": 2017, "published": PUB["MV95"], "source": "MV95", "doc": "release of September 6, 2016", "quarter": "Q3 FY17", "seq_stated": True, "seq_pct": S17, "prev_label": "Q2 FY17", "prev_sales_k": base17, "level_k": lv17,
     "prior_label": "Q3 FY16", "prior_sales_k": Q["Q3 FY16"]["sales"], "prior_source": "MV91", "yoy_pct": [r1(pct(Q["Q3 FY16"]["sales"], x)) for x in lv17],
     "quote": need("MV95", "Revenue is expected to be flat to down 4 percent from the second quarter"),
     "display": f"the change on the quarter before is the filing's, the dollars are worked out from it; for that quarter only, display only: '{need('MV95', 'GAAP and Non-GAAP Gross Margins are expected to be in the range of 52 percent to 54 percent')}'"},
    outlook("MV97", "Q4 FY17", "Revenue is expected to be $565 million plus or minus 2%, excluding discontinued operations and reflecting normal seasonality", *pm(565000, 2), ("GAAP and Non-GAAP Gross Margins are expected to be in the range of 57% to 58%",),
            "release of November 17, 2016", f"; the year-ago quarter still holds {qt('MV97', 'certain non-strategic businesses that have a first half of fiscal 2017 annualized run rate of approximately $100 million in revenue')}, which no filing to date takes out of it"),
    outlook("MV99", "Q1 FY18", q117, *pm(570000, 2), E18, "release of March 2, 2017", f"; the range leaves out businesses in discontinued operations, which the year-ago quarter's own release still holds"),
    outlook("MV99", "Q1 FY18", q117, *pm(570000, 2), E18, "release of March 2, 2017", prior=(FQ[1], "MV100", "Q1 FY17 (recast, FY2017 10-K)"), published=PUB["MV100"]),
    outlook("MV101", "Q2 FY18", "Revenue is expected to be $585 to $615 million", 585000, 615000, ("GAAP and non-GAAP gross margins are expected to be approximately 61%", "GAAP operating expenses are expected to be $237 million to $247 million",
            "GAAP diluted EPS from continuing operations is expected to be in the range of $0.21 to $0.27"), "release of May 25, 2017", f"; '{need('MV101', 'This range excludes approximately $5 million in revenue associated with sale of LTE thin-modem business')}'",
            prior=(FQ[2], "MV100", "Q2 FY17 (recast, FY2017 10-K)")),
    outlook("MV102", "Q3 FY18", "Revenue is expected to be $595 million to $625 million", 595000, 625000, ("GAAP and non-GAAP gross margins are expected to be approximately 61% to 62%", "GAAP operating expenses are expected to be $230 million to $240 million",
            "GAAP diluted EPS from continuing operations is expected to be in the range of $0.25 to $0.31 per share"), "release of August 24, 2017", prior=(FQ[3], "MV100", "Q3 FY17 (recast, FY2017 10-K)")),
    level("MV103", "Q3 FY18", "Marvell expects revenue of $610 to $620 million", [610000, 620000], f"{seq('Q3 FY18', [610000, 620000])}; given after the quarter ended, '{need('MV103', 'Based on preliminary financial information')}'",
          "8-K of November 20, 2017", prior=(FQ[3], "MV100", "Q3 FY17 (recast, FY2017 10-K)")),
    outlook("MV104", "Q4 FY18", "Revenue is expected to be $595 million to $625 million", 595000, 625000, ("GAAP and non-GAAP gross margins are expected to be approximately 62%", "GAAP operating expenses are expected to be $240 million to $246 million",
            "GAAP diluted EPS from continuing operations is expected to be in the range of $0.23 to $0.29 per share"), "release of November 28, 2017", prior=(FQ[4], "MV99", "Q4 FY17")),
]
need("MV72", "we expect net revenue to be in the range of $870 million to $910 million")      # the FY2014 10-K repeats the release's range

# ── share repurchases, the lawsuit, the investigation, the restructurings, the agreement with Cavium ──
note = lambda s, topic, text: {"published": PUB[s], "source": s, "topic": topic, "text": text}
D_ = lambda s: f"(8-K{'/A' if SRC[s][1] == KA else ''} of {SRC[s][2].split(' of ', 1)[1]})"
NOTES = [
    note("MV71", "action", f"{qt('MV71', 'Developments in the CMU litigation could affect Marvell’s ability to pay the dividend on March 27, 2014 under Bermuda law')} {D_('MV71')}"),
    note("MV73", "action", f"on March 31, 2014 the court in the Carnegie Mellon University lawsuit rejected an injunction and pre-judgment interest and {qt('MV73', 'calculated the damages, including enhancement, to total approximately $1.54 billion')}; "
                           f"{qt('MV73', 'Once final judgment is entered, Marvell intends to immediately appeal to the Federal Circuit Court of Appeals')} {D_('MV73')}"),
    note("MV77", "buyback", f"on December 11, 2014 another $250 million: {qt('MV77', 'The cumulative total authorized for share repurchases by Marvell now amounts to $3.25 billion')}"),
    note("MV82", "action", f"{qt('MV82', 'the Audit Committee of the Company’s Board of Directors is conducting an independent investigation of certain accounting and internal control matters in the second quarter of fiscal 2016')} (release of September 11, 2015)"),
    note("MV83", "action", f"on August 4, 2015 the appeals court in the Carnegie Mellon University lawsuit ruled, {qt('MV83', 'thereby limiting the current judgment to $278,406,045.50')} on imported chips {D_('MV83')}"),
    note("MV84", "action", f"{qt('MV84', 'a significant restructuring of its mobile platform business')}, for which {qt('MV84', 'the Company expects to incur total charges of approximately $100 million to $130 million')} {D_('MV84')}"),
    note("MV85", "action", f"on October 20, 2015 PricewaterhouseCoopers told the Audit Committee {qt('MV85', 'of PwC’s resignation as the Company’s independent registered public accounting firm, effective on that date')} {D_('MV85')}"),
    note("MV87", "action", f"the Carnegie Mellon University lawsuit is settled: {qt('MV87', 'Marvell has agreed to pay an aggregate of $750 million, without any ongoing royalty payments')}; {qt('MV87', 'Marvell previously recorded a loss contingency reserve of $388.5 million')} {D_('MV87')}"),
    note("MV88", "action", f"the Audit Committee ended its investigation and {qt('MV88', 'identified no fraudulent activity')}; {qt('MV88', 'revenue from certain pull-in and distributor transactions was recognized prematurely')} {D_('MV88')}"),
    note("MV89", "action", f"{qt('MV89', 'the departure of Chief Executive Officer Sehat Sutardja and President Weili Dai from their management positions, effective immediately')} {D_('MV89')}"),
    note("MV90", "action", f"the board {qt('MV90', 'appointed Matthew J. Murphy as the Company’s President and Chief Executive Officer (“CEO”), effective July 11, 2016')} {D_('MV90')}"),
    note("MV96", "action", f"a restructuring that {qt('MV96', 'will eliminate approximately 900 positions worldwide')}, at {qt('MV96', 'charges of approximately $90 million to $110 million over the next four fiscal quarters')}; "
                           f"{qt('MV96', 'The Company also plans to divest certain non-strategic businesses')} {D_('MV96')}"),
    note("MV98", "buyback", f"on November 17, 2016 {qt('MV98', 'the Company’s Board of Directors has authorized a $1 billion share repurchase plan')}, which {qt('MV98', 'replaces in its entirety the prior $3.25 billion stock repurchase program')}"),
    note("MV103", "action", f"an agreement to acquire Cavium, Inc. {qt('MV103', 'in exchange for consideration of $40.00 per share in cash and 2.1757 Marvell common shares for each Cavium share')}; "
                            f"{qt('MV103', 'The transaction is expected to close in mid-calendar 2018, subject to regulatory approval')} {D_('MV103')}"),
    note("MV105", "action", f"the shareholders' class action over fiscal 2016 is to be settled {qt('MV105', 'in exchange for a payment by the Company of $72.5 million')}, subject to the court's approval {D_('MV105')}"),
]
need("MV70", "quarterly dividend of $0.06 per share")
for s in ("MV74", "MV75", "MV76", "MV78", "MV81", "MV86", "MV91", "MV94", "MV98"):          # every filing on the dividend states the same rate
    need(s, "quarterly dividend of $0.06 per share")

# ── prices: the 10-Ks' quarterly ranges against Yahoo's highs and lows ──
ENDS = ["2013-02-02", "2013-05-04", "2013-08-03", "2013-11-02"] + list(END.values())
for s, y in FYS.items():
    for col, yy in ((0, y), (2, y - 1)):
        if yy < 2014:
            continue
        d = []
        for j, qn in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = nums(s, f"{qn} Quarter", 4, after=r"High \| Low")[col:col + 2]
            i = 4 * (yy - 2014) + j
            ds = [x for x in DAYS if ENDS[i] < x <= ENDS[i + 1]]
            d += [max(PX[x][0] for x in ds) / hi - 1, min(PX[x][1] for x in ds) / lo - 1, max(PX[x][2] for x in ds) / hi - 1, min(PX[x][2] for x in ds) / lo - 1]
        print(f"price check {NAME[s]} FY{yy % 100:02d}: day's range " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 < 2) + " | closes " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 > 1))

GUIDES.sort(key=lambda g: g["published"])
for key, new in (("history_vintages", VINT), ("prints", PR), ("print_revisions", REVISIONS), ("guides", GUIDES), ("notes", NOTES)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new) and [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
sheet["fiscal_calendar_2014_2017"] = f"FY2014 to FY2017 had 52 weeks each; '{need('MV100', 'The next 53-week year will be fiscal 2018')}' (FY2017 10-K)"
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"+{len(SRC)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(REVISIONS)} revisions, {len(GUIDES)} guides, {len(NOTES)} notes; {sum(map(len, CHECK.values()))} strings on the checklist")
for p in PR:
    print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["inventory_gap_pp"], p["op_margin_bp"], p["eps_q"], p["cash_text"][-12:])
for v in VINT:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["fcf_b"])
for g in GUIDES:
    print(g["published"], g["quarter"], g["level_k"], g["yoy_pct"], g["display"][:50])
