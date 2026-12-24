#!/usr/bin/env python3
"""
Extend retro/facts/MRVL.json (Nasdaq: MRVL) with 2018-2021, asserting every 2008-2017 fact unchanged (retro/README.md, "MRVL 2018-2021"). The filer is
Marvell Technology Group Ltd. (CIK 1058057) to April 20, 2021 and Marvell Technology, Inc. (CIK 1835632) after it. The constants, readers, fill(),
prices() and the guide helpers are those of gen_mrvl.py and gen_mrvl_2014.py, taken from their source.

    python3 retro/tools/edgar.py index 1058057 DIR
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2018-01-01 --to 2021-04-19 --forms 8-K 8-K/A 8-K12B 10-Q 10-Q/A 10-K 10-K/A
    python3 retro/tools/edgar.py index 1835632 DIR/new
    python3 retro/tools/edgar.py fetch 1835632 DIR/new --from 2021-04-01 --to 2021-12-31 --forms 8-K 8-K/A 8-K12B 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/mrvl/gen_mrvl_2018.py DIR     # -> retro/facts/MRVL.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_mrvl_2014.py writes. Every figure is
read by its row label from its own filing, every quotation is asserted word for word. Asserted: each column's gross profit, operating income and net
income from its lines; the prior-quarter and year-ago columns against those quarters' own releases (RESTATED: the one exception); quarters adding to
each year; each Q4 release against the 10-K after it; the 10-Ks repeating earlier years, but for the FY2018 10-K's recast; end markets adding to
revenue; the one-off test of each year; 10-Qs against their releases; the FY2018 10-K's quarterly price ranges and the closing prices on the covers of
the later 10-Ks against Yahoo's. Only filings dated to 2021-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_mrvl.py"), encoding="utf-8").read()
_src14 = open(os.path.join(HERE, "gen_mrvl_2014.py"), encoding="utf-8").read()
_part = lambda a, b, src=_src: src[src.index(a):src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_mrvl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "1500a07a0c3c1e224119a50df69ad73d00d568c6fe10a105a88d3c839cd95bf8"
NEW_CIK_FROM = "2021-04-20"          # filings from this day sit under the new registrant
ACC.update({r[3]: r for r in json.load(open(os.path.join(DIR, "new", "allrows.json"))) if r[0] >= NEW_CIK_FROM})
TK, TQ, REL, K8, K12 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "8-K12B__*")
R8 = "results (8-K)"
SRC = {
    "MV106": ("0001058057-18-000003", REL, f"Q4 and full-year FY18 {R8}", "the Q4 FY18 print, the FY2018 figures and the outlook for the first quarter of fiscal 2019"),
    "MV107": ("0001058057-18-000009", TK, "FY2018 Form 10-K", "the FY2018 history vintage, fiscal 2014 to 2017 recast for more discontinued operations; the business, industry, cloud, dividend, settlement and merger sentences"),
    "MV108": ("0001058057-18-000012", REL, f"Q1 FY19 {R8}", "the Q1 FY19 print and the outlook for the second quarter"),
    "MV109": ("0001193125-18-213486", K8, "Form 8-K of July 6, 2018", "the completed acquisition of Cavium, Inc."),
    "MV110": ("0001058057-18-000018", REL, f"Q2 FY19 {R8}", "the Q2 FY19 print, with Cavium from July 6, 2018, and the outlook for the third quarter"),
    "MV111": ("0001193125-18-299765", K8, "Form 8-K of October 16, 2018", "the $700 million addition to the repurchase program"),
    "MV112": ("0001058057-18-000024", REL, f"Q3 FY19 {R8}", "the Q3 FY19 print and the outlook for the fourth quarter"),
    "MV113": ("0001058057-19-000004", REL, "Form 8-K of February 6, 2019", "the revenue expected for the quarter ended February 2, 2019"),
    "MV114": ("0001058057-19-000007", REL, f"Q4 and full-year FY19 {R8}", "the Q4 FY19 print, the FY2019 figures and the outlook for the first quarter of fiscal 2020"),
    "MV115": ("0001058057-19-000010", TK, "FY2019 Form 10-K", "the FY2019 history vintage; the business, industry, cloud, dividend and restructuring sentences"),
    "MV116": ("0001193125-19-137573", REL, "Form 8-K of May 6, 2019", "the agreement to acquire Aquantia Corp."),
    "MV117": ("0001193125-19-151755", K8, "Form 8-K of May 20, 2019", "the agreement to purchase Avera Semiconductor"),
    "MV118": ("0001193125-19-158945", K8, "Form 8-K of May 29, 2019", "the agreement to sell the wireless connectivity business to NXP"),
    "MV119": ("0001058057-19-000013", REL, f"Q1 FY20 {R8}", "the Q1 FY20 print and the outlook for the second quarter"),
    "MV120": ("0001058057-19-000021", REL, f"Q2 FY20 {R8}", "the Q2 FY20 print and the outlook for the third quarter"),
    "MV121": ("0001193125-19-249033", K8, "Form 8-K of September 19, 2019", "the completed acquisition of Aquantia Corp."),
    "MV122": ("0001193125-19-284220", REL, "Form 8-K of November 5, 2019", "the completed acquisition of Avera Semiconductor"),
    "MV123": ("0001058057-19-000027", REL, f"Q3 FY20 {R8}", "the Q3 FY20 print and the outlook for the fourth quarter"),
    "MV124": ("0001193125-19-308318", REL, "Form 8-K of December 6, 2019 (release)", "the outlook for the fourth quarter without the business sold to NXP"),
    "MV125": ("0001193125-19-308318", K8, "Form 8-K of December 6, 2019", "the completed sale of the wireless connectivity business to NXP"),
    "MV126": ("0001058057-20-000007", REL, f"Q4 and full-year FY20 {R8}", "the Q4 FY20 print, the FY2020 figures and the outlook for the first quarter of fiscal 2021"),
    "MV127": ("0001058057-20-000014", TK, "FY2020 Form 10-K", "the FY2020 history vintage; the business, industry, cloud, dividend, sale and tax sentences"),
    "MV128": ("0001058057-20-000022", REL, f"Q1 FY21 {R8}", "the Q1 FY21 print and the outlook for the second quarter"),
    "MV129": ("0001058057-20-000030", TQ, "Q1 FY21 Form 10-Q", "the suspended repurchases"),
    "MV130": ("0001058057-20-000038", REL, f"Q2 FY21 {R8}", "the Q2 FY21 print and the outlook for the third quarter"),
    "MV131": ("0001193125-20-280437", REL, "Form 8-K of October 29, 2020", "the agreement to acquire Inphi Corporation and the revenue expected for the quarter ending October 31, 2020"),
    "MV132": ("0001058057-20-000057", REL, f"Q3 FY21 {R8}", "the Q3 FY21 print and the outlook for the fourth quarter"),
    "MV133": ("0001058057-21-000003", REL, f"Q4 and full-year FY21 {R8}", "the Q4 FY21 print, the FY2021 figures and the outlook for the first quarter of fiscal 2022"),
    "MV134": ("0001058057-21-000009", TK, "FY2021 Form 10-K", "the FY2021 history vintage (three years of statements, no five-year table); the business, industry, cloud, dividend, repurchase and merger sentences"),
    "MV135": ("0001193125-21-122938", K12, "Form 8-K12B of April 20, 2021", "the completed acquisition of Inphi Corporation and the new parent, Marvell Technology, Inc."),
    "MV136": ("0001835632-21-000005", REL, f"Q1 FY22 {R8}", "the Q1 FY22 print, with Inphi from April 20, 2021, and the outlook for the second quarter"),
    "MV137": ("0001193125-21-234006", REL, "Form 8-K of August 3, 2021", "the agreement to acquire Innovium, Inc. and the revenue expected for the quarter ended July 31, 2021"),
    "MV138": ("0001835632-21-000018", REL, f"Q2 FY22 {R8}", "the Q2 FY22 print and the outlook for the third quarter"),
    "MV139": ("0001193125-21-291634", REL, "Form 8-K of October 5, 2021", "the completed acquisition of Innovium, Inc."),
    "MV140": ("0001835632-21-000026", REL, f"Q3 FY22 {R8}", "the Q3 FY22 print and the outlook for the fourth quarter"),
}
# read for the check against the release only
TENQ = {"MV108": "0001058057-18-000015", "MV110": "0001058057-18-000020", "MV112": "0001058057-18-000028", "MV119": "0001058057-19-000018", "MV120": "0001058057-19-000024", "MV123": "0001058057-19-000032",
        "MV128": "0001058057-20-000030", "MV130": "0001058057-20-000046", "MV132": "0001058057-20-000061", "MV136": "0001835632-21-000010", "MV138": "0001835632-21-000022", "MV140": "0001835632-21-000032"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_mrvl.py (readers, prices)", "exec"))
folder = lambda acc: os.path.join(DIR, "new") if ACC[acc][0] >= NEW_CIK_FROM else DIR


def load(sid):
    """gen_mrvl.py's reader over the folders of both registrants."""
    if sid not in TXT:
        acc, (sub, pat) = SRC[sid][:2]
        fs = glob.glob(os.path.join(folder(acc), sub, acc, pat + ".rows.txt"))
        assert len(fs) == 1, (sid, fs)
        FILE[sid], TXT[sid] = fs[0], norm(open(fs[0], encoding="utf-8", errors="replace").read())
    return TXT[sid]


exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_mrvl.py (helpers)", "exec"))
exec(compile(_part("NEXT = {1:", 'for q, s in (("Q2 FY07"').split("GP_L, INV_L")[0], "gen_mrvl.py (next prints)", "exec"))
exec(compile(_part("def fill(p, me, old):", "def add_print("), "gen_mrvl.py (fill)", "exec"))
qt = lambda s, x: f"'{need(s, x)}'"
REV_L, COGS_L, GP_L, RD_L, SGA_L = "Net revenue", "Cost of goods sold", "Gross [Pp]rofit", "Research and development", "Selling, general and administrative"
LS_L, RS_L = r"(?:Litigation|Legal) settlement(?: \(a\))?", r"Restructuring related charges(?: \(gain\))?"
WORD = r"(?:[Ii]ncome(?: \(loss\))?|[Ll]oss)"
OI_L, TB_L = rf"Operating {WORD}(?: from continuing operations)?", rf"{WORD}(?: from continuing operations)? before income taxes"
TX_L, CI_L, NI_L = r"(?:Provision(?: \(benefit\))?|Benefit) for income taxes", r"(?:Income(?: \(loss\))?|Loss) from continuing operations(?:, net of tax)?", rf"Net {WORD}"
EPS_L = rf"Net {WORD} per share [—-] [Dd]iluted:?"
SO, BSH = r"Condensed Consolidated Statements of Operations \(Unaudited\)", r"Condensed Consolidated Balance Sheets \(Unaudited\)"
KEYS = ("sales", "gp", "rd", "sga", "oi", "eps")
CONT = "from continuing operations"

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
sheet.pop("fiscal_calendar_2018_2021", None)
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_mrvl_2014.py's sheet"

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
    new = r[0] >= NEW_CIK_FROM
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Marvell Technology{', Inc.' if new else ' Group Ltd.'}, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/{1835632 if new else 1058057}/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)

# ── the quarters already in the sheet ──
Q = {}
for p in sheet["prints"]:
    x = {**p, **{a: v for y in sheet["print_revisions"] if y["quarter"] == p["quarter"] for a, v in y.items()}}
    r = x["raw"]
    Q[p["quarter"]] = dict(sales=r["sales_k"], gp=r["gross_profit_k"], rd=r["rd_k"], sga=r["sga_k"], oi=r["op_income_k"], eps=x["eps_q"], inv=r["inventory_k"], source=p["source"], ni=None)
END = {"Q4 FY18": "2018-02-03", "Q1 FY19": "2018-05-05", "Q2 FY19": "2018-08-04", "Q3 FY19": "2018-11-03", "Q4 FY19": "2019-02-02", "Q1 FY20": "2019-05-04", "Q2 FY20": "2019-08-03", "Q3 FY20": "2019-11-02",
       "Q4 FY20": "2020-02-01", "Q1 FY21": "2020-05-02", "Q2 FY21": "2020-08-01", "Q3 FY21": "2020-10-31", "Q4 FY21": "2021-01-30", "Q1 FY22": "2021-05-01", "Q2 FY22": "2021-07-31", "Q3 FY22": "2021-10-30"}


def column(s, n, j):
    """The j-th of n columns of a release's statement of operations, checked against its own subtotals."""
    t = load(s)
    body = t[re.search(SO, t).end():re.search(BSH, t).start()]         # the statement alone
    has = lambda lab: bool(re.search(lab + r" \| [\d(—]", body))
    c = lambda lab, f=k: f(s, lab, n, after=SO)[j]
    x = dict(sales=c(REV_L), cogs=c(COGS_L), gp=c(GP_L), rd=c(RD_L), sga=c(SGA_L), restr=c(RS_L), legal=c(LS_L) if has(LS_L) else 0, oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), source=s)
    if has(CI_L):              # discontinued operations apart: EPS from continuing operations
        x.update(ci=c(CI_L), eps=nums(s, "Continuing operations", n, after=r"per share — Diluted:")[j], cont=True)
    else:
        x.update(ci=x["ni"], eps=c(EPS_L, nums), cont=False)
    x["sh"] = k(s, "Diluted", n, after=r"Weighted[ -]average shares:")[j]
    assert x["sales"] - x["cogs"] == x["gp"] and x["gp"] - x["rd"] - x["sga"] - x["restr"] - x["legal"] == x["oi"] and x["pt"] - x["tax"] == x["ci"], (s, j, x)
    assert abs(x["ci"] / x["sh"] - x["eps"]) < 0.008, (s, j, x)          # Q1 FY18 is printed at $0.20 for 0.192 so that its two lines add
    return x


PR = []
RECAST = "recast for the businesses in discontinued operations"
RESTATED = {("Q4 FY18", "ago"): RECAST + " and with restructuring on a line of its own", ("Q1 FY19", "ago"): RECAST}
exec(compile(_part("def compare(q, which, was, own):", "def add_print(q, s, quote", _src14), "gen_mrvl_2014.py (compare)", "exec"))


def debt_words(s):
    """The debt lines of the release's own balance sheet, latest column."""
    body = load(s)[re.search(BSH, load(s)).end():]
    body = body[:re.search("Total liabilities and (?:share|stock)holders", body, re.I).start()]
    out = []
    for lab, words in (("Short-term debt", "short-term debt"), ("Short-term convertible debt", "short-term convertible debt"), ("Long-term debt", "long-term debt"), ("Long-term convertible debt", "long-term convertible debt")):
        if re.search(lab + r" \| [\d(—]", body):
            v = k(s, lab, 2, after=BSH)[0]
            out += [f"{words} {mil(v)}"] if v else []
    assert len(re.findall(r"(?:debt|[Nn]otes payable|[Tt]erm loan|borrowings)[^|]{0,20}\| \d", body)) == len(out), (s, "a debt line without words")
    return ", ".join(out[:-1]) + " and " * (len(out) > 1) + out[-1] if out else "no debt on the balance sheet"


def add_print(q, s, quote, n=3, note=None):
    """One release: this quarter, the quarter before and the year-ago quarter, each as this release prints it."""
    qn, y = int(q[1]), 2000 + int(q[-2:])
    me, before, was = column(s, n, 0), column(s, n, 1), column(s, n, 2)
    ago_q, prev_q = f"Q{qn} FY{(y - 1) % 100:02d}", f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"
    prev, old = Q[prev_q], Q[ago_q]
    assert compare(q, "prev", before, prev)
    t, body = WHEN[s], load(s)
    inv2 = k(s, "Inventories", 2, after=BSH)
    me["inv"] = inv2[0]
    sti = k(s, "Short-term investments", 2, after=BSH)[0] if re.search(r"Short-term investments \| [\d—]", body[re.search(BSH, body).end():]) else 0
    cash = k(s, "Cash and cash equivalents", 2, after=BSH)[0] + sti
    if qn == 4:                 # the year-ago balance sheet is in the release
        assert (inv2[1] == old["inv"]) == (q != "Q4 FY18"), (q, inv2, old["inv"])
    notes = [note] if note else []
    if not compare(q, "ago", was, old):
        notes.append(f"the year-ago quarter is read as this release prints it, {RESTATED[(q, 'ago')]} (net revenue {mil(was['sales'])} there, {mil(old['sales'])} in that quarter's own filing)")
        if qn != 4:
            notes.append(f"the inventories of {ago_q} are those of its own release, which no filing recasts")
    raw = dict(sales_k=me["sales"], sales_prior_k=was["sales"], sales_prev_q_k=before["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=was["gp"], op_income_k=me["oi"],
               op_income_prior_k=was["oi"], rd_k=me["rd"], rd_prior_k=was["rd"], sga_k=me["sga"], sga_prior_k=was["sga"], inventory_k=me["inv"], inventory_prior_k=inv2[1] if qn == 4 else old["inv"])
    Q[q] = me
    assert t.hour >= 16, (s, "not after the close")
    p = {"quarter": q, "fy": y, "q": qn, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
         "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": END[q], "raw": raw,
         "extra_sources": list(dict.fromkeys(x for x in (old["source"], prev["source"]) if x != s))}
    fill(p, me, was)
    if me["cont"]:
        p["eps_note"] = p["eps_note"].replace("under U.S. GAAP", f"{CONT} under U.S. GAAP")
    act = f"restructuring related charges {mil(me['restr'])} on a line of their own" if me["restr"] > 0 else f"a restructuring related gain of {mil(-me['restr'])} on a line of its own"
    if me["legal"]:
        act = f"a legal settlement {mil(me['legal'])} and " + act.replace("on a line of their own", "on lines of their own").replace("on a line of its own", "on lines of their own")
    p.update(diluted_shares_m=round(me["sh"] / 1000, 3), cash_text=f"cash{', cash equivalents and short-term investments' if sti else ' and cash equivalents'} {mil(cash)}", debt_note=debt_words(s),
             activity_note=act, next_print=NEXT[qn].format(f"{(y + (qn == 4)) % 100:02d}"), note="; ".join(notes) or None, outlook=need(s, quote))
    PR.append(p)
    return p


assert "The next 53-week year will be fiscal 2018" in sheet["fiscal_calendar_2014_2017"]
add_print("Q4 FY18", "MV106", "Our strong fourth quarter and fiscal year results continue to demonstrate that Marvell’s strategy is working", n=5,
          note="a 14-week quarter, fiscal 2018 being a 53-week year (FY2017 10-K)")
add_print("Q1 FY19", "MV108", "Fiscal 2019 is off to a strong start, driven by the performance of our storage, networking and connectivity businesses which grew 7% year over year in Q1")
add_print("Q2 FY19", "MV110", "Marvell standalone delivered strong second-quarter financial results", n=5,
          note=qt("MV110", "Marvell's results for the second quarter of fiscal 2019 include the results of Cavium from the acquisition date, while the prior periods presented do not"))
add_print("Q3 FY19", "MV112", "In the first full quarter operating as a combined Marvell and Cavium team, we completed key integration milestones ahead of schedule, delivered revenue above the midpoint of our guidance", n=5,
          note="the year-ago quarter holds no revenue of Cavium, acquired on July 6, 2018")
add_print("Q4 FY19", "MV114", "While macroeconomic conditions are currently impacting our first quarter outlook, we expect growth to resume in the second quarter", n=5,
          note=f"the year-ago quarter has 14 weeks and holds no revenue of Cavium; provision for income taxes {mil(column('MV114', 5, 0)['tax'])} on a loss before taxes")
add_print("Q1 FY20", "MV119", "Marvell continues to take bold steps despite a challenging near-term environment to improve our portfolio through strategic capital deployment")
add_print("Q2 FY20", "MV120", "In our third quarter, we face a worsening macro environment along with the ongoing impact from the current restrictions on shipments to Huawei", n=5)
add_print("Q3 FY20", "MV123", "Marvell delivered solid results for the third quarter and I am pleased that our storage business grew sequentially led by a strong performance from our enterprise and datacenter products", n=5)
add_print("Q4 FY20", "MV126", "Marvell delivered fourth quarter revenue above the mid-point of guidance with solid results from both our networking and storage businesses", n=5,
          note="the quarter's income holds the gain on the business sold to NXP and an income tax benefit of " + mil(-column("MV126", 5, 0)["tax"]))
add_print("Q1 FY21", "MV128", "While we did experience some COVID-19 supply chain impacts on our storage business in the first quarter")
add_print("Q2 FY21", "MV130", "We are expecting revenue growth to continue in the third quarter, driven primarily from 5G wireless infrastructure and cloud datacenter end markets", n=5)
add_print("Q3 FY21", "MV132", "Strong 5G and Cloud product ramps are fueling our ongoing success in these strategic growth markets", n=5)
add_print("Q4 FY21", "MV133", "Marvell ended fiscal year 2021 on a strong note with fourth quarter revenue exceeding the mid-point of guidance", n=5)
add_print("Q1 FY22", "MV136", "We began fiscal 2022 on a strong note, with stand-alone Marvell revenue growing 17% year-over-year for the first quarter",
          note=qt("MV136", "Marvell's results for the first quarter of fiscal 2022 include the results of Inphi from the acquisition date, while prior periods presented do not"))
add_print("Q2 FY22", "MV138", "Growth was driven by the data center, which now represents Marvell’s largest end market at 40 percent of total revenue", n=5,
          note="the year-ago quarter holds no revenue of Inphi, acquired on April 20, 2021")
add_print("Q3 FY22", "MV140", "Revenue grew substantially in each of our five end markets, led by data center, our largest contributor at 41 percent of total revenue", n=5,
          note=qt("MV140", "Marvell’s results for the third quarter of fiscal 2022 include the results of Innovium from the acquisition date, while prior periods presented do not"))
assert [len([p for p in PR if p["fy"] == y]) for y in range(2018, 2023)] == [1, 4, 4, 4, 3]

# each 10-Q repeats its release
for s, acc in TENQ.items():
    q = next(p["quarter"] for p in PR if p["source"] == s)
    f = glob.glob(os.path.join(folder(acc), "tenq", acc, "10-Q__*.rows.txt"))
    assert len(f) == 1, (acc, f)
    t = open(f[0], encoding="utf-8", errors="replace").read()
    first = lambda lab: num(re.search(rf"^{lab} \| \$?\s*(\(?[\d,.]+\)?)", t, re.M)[1])
    got = {z: first(lab) for z, lab in (("sales", REV_L), ("gp", GP_L), ("rd", RD_L), ("sga", SGA_L), ("oi", OI_L), ("inv", r"Inventories(?:, net)?"), ("ni", NI_L))}
    assert got == {z: Q[q][z] for z in got}, (q, got, "the 10-Q differs from the release")

# ── full years: the vintages and the Q4 releases ──
FYS = {"MV107": 2018, "MV115": 2019, "MV127": 2020, "MV134": 2021}
NAME = {s: f"FY{y} 10-K" for s, y in {"MV8": 2007, "MV15": 2008, "MV23": 2009, "MV34": 2010, "MV42": 2011, "MV53": 2012, "MV65": 2013, "MV72": 2014, "MV79": 2015, "MV93": 2016, "MV100": 2017, **FYS}.items()}
OLD = sheet["history_vintages"][-1]
GONE = {2008: -0.19, 2016: -1.51, 2017: 0.09}
KNOWN = {int(y): (OLD["eps_normalized"].get(y, GONE.get(int(y))), round(OLD["revenue_usd_b"][y] * 1e6), OLD["diluted_shares_m"][y], s) for y, s in OLD["eps_sources"].items()}
CSO = r"CONSOLIDATED STATEMENTS OF OPERATIONS"
SEL5, IS = {}, {}
for s, y in FYS.items():
    c = lambda lab, i=0: k(s, lab, 3, after=CSO)[i]
    if y < 2021:
        e, rv5, sh = nums(s, "Diluted", 5, after=r"Income \(loss\) from continuing operations per share:"), k(s, REV_L, 5), k(s, "Diluted", 5, after="Weighted[ -]average shares:")
    else:                       # no five-year table: the three years of its statements (the ACN FY21 rule)
        assert "Selected Financial Data" not in load(s) or "Consolidated Statements of Operations Data:" not in load(s)
        e, rv5, sh = nums(s, EPS_L, 3, after=CSO), k(s, REV_L, 3, after=CSO), k(s, "Diluted", 3, after="Weighted[ -]average shares:")
    SEL5[s] = {y - i: (e[i], rv5[i], sh[i] / 1000, s) for i in range(len(e))}
    ls = c(LS_L)
    x = IS[y] = dict(rev=c(REV_L), revp=c(REV_L, 1), gp=c(GP_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(CI_L if y < 2021 else NI_L), legal=ls, restr=c(RS_L), other=k(s, r"Other income(?: \(loss\))?, net", 3, after=CSO)[0] if y > 2018 else None,
                     ocf=k(s, r"Net cash provided by(?: \(used in\))? operating activities", 3)[0], capex=-k(s, "Purchases of property and equipment", 3)[0])
    assert x["rev"] == SEL5[s][y][1] and round(x["ni"] / 1000 / SEL5[s][y][2] + 0.0, 2) == SEL5[s][y][0] and x["pt"] - x["tax"] == x["ni"] and x["rev"] - c(COGS_L) == x["gp"], (y, x, SEL5[s][y])
    assert x["gp"] - c(RD_L) - c(SGA_L) - ls - x["restr"] == x["oi"], (y, x)
for y in (2019, 2020, 2021):
    for z in ("sales", "oi", "gp", "ni"):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) == IS[y][{"sales": "rev"}.get(z, z)], (y, z)
# fiscal 2018's quarters as the releases of fiscal 2019 print them add to the year too
Y18 = [p["raw"] for p in PR if p["fy"] == 2019]
assert sum(r["sales_prior_k"] for r in Y18) == IS[2018]["rev"] and sum(r["op_income_prior_k"] for r in Y18) == IS[2018]["oi"]
FYA = {}
for s, nx in (("MV106", "MV107"), ("MV114", "MV115"), ("MV126", "MV127"), ("MV133", "MV134")):
    y, c, b = FYS[nx], column(s, 5, 3), column(s, 5, 4)
    x = FYA[y] = dict(rev=c["sales"], revp=b["sales"], gp=c["gp"], oi=c["oi"], pt=c["pt"], tax=c["tax"], ni=c["ci"], eps=c["eps"], sh=c["sh"] / 1000)
    assert all(x[z] == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")) and x["eps"] == SEL5[nx][y][0] and x["sh"] == SEL5[nx][y][2], (y, x, IS[y])
    need(s, "Non-GAAP diluted net income per share")
NOFIG = "no company figure leaves out only one-off items (its non-GAAP figures also leave out stock-based compensation and the amortization of acquired intangible assets)"
margin = lambda a, b: round(a / b * 100 + 0.0, 2)

# the one-off test (the AAPL FY2002 test and its AVGO mirror), $ thousands: the listed items against the year's income
WIFI = k("MV126", r"Restructuring related items \(d\)", 5, after="GAAP interest and other income")[3]          # the gain on the business sold, with small items
assert IS[2018]["legal"] == 74385 and IS[2018]["restr"] == 5250 and IS[2018]["legal"] + IS[2018]["restr"] < IS[2018]["ni"] / 3, IS[2018]
need("MV107", "Fiscal 2018 includes a $74.4 million charge related to the Luna litigation settlement and related costs")
need("MV107", "The net effect of these out-of-period adjustments resulted in a $7.9 million increase in income from continuing operations for the year ended February 3, 2018")
TAX20 = need("MV127", "The income tax benefit of $763.0 million in fiscal 2020 is primarily due to the recognition of a deferred tax asset of $659.0 million from the Singapore tax basis in the intellectual property")
assert WIFI == -1124197 and IS[2020]["ni"] + WIFI - 763000 < 0 < IS[2020]["ni"], "fiscal 2020 without the two benefits is a loss"
assert IS[2019]["ni"] < 0 and IS[2021]["ni"] + IS[2021]["restr"] + IS[2021]["legal"] < 0 > IS[2021]["ni"]
W = {2016: lambda doc: f"a loss: $(1.45) a diluted share {CONT} as recast ({doc}), after $751.4M of charges for litigation; {NOFIG}, so no P/E; excluded, a gap",
     2017: lambda doc: f"distorted by one-off charges: $0.14 a diluted share {CONT} as recast ({doc}), $74.8M, after $96.8M of restructuring and other related charges and $68.0M of tax expense on them: the listed items exceed the year's income "
                       f"(the AAPL FY2002 test), and {NOFIG}, so the year is excluded, a gap",
     2019: lambda doc: f"a loss: $(0.30) a diluted share as reported ({doc}), after $76.8M of restructuring related charges and a tax provision of $174.4M; {NOFIG}, so no P/E (the XOM FY2020 rule); excluded as the latest year, it leaves only itself",
     2020: lambda doc: f"distorted by one-off benefits: $2.34 a diluted share as reported ({doc}), $1,584.4M, with other income of $1,122.6M, most of it the gain on the business sold to NXP, and an income tax benefit of $786.0M: without them the year is a loss "
                       f"(the AVGO FY2018 mirror of the AAPL FY2002 test), and {NOFIG}, so the year is excluded; as the latest year it leaves only itself (the NKE FY2018 rule)",
     2021: lambda doc: f"a loss: $(0.41) a diluted share as reported ({doc}), after $170.8M of restructuring related charges and a legal settlement of $36.0M; {NOFIG}, so no P/E (the XOM FY2020 rule); excluded as the latest year, it leaves only itself"}
assert (IS[2020]["other"], IS[2020]["tax"], IS[2019]["tax"], IS[2019]["restr"], IS[2021]["restr"], IS[2021]["legal"]) == (1122555, -786009, 174447, 76753, 170759, 36000)
assert column("MV126", 5, 3)["pt"] - IS[2020]["oi"] == 1041740 and "Other income (loss), net | 1," in load("MV126") or "Other income, net | 1," in load("MV126"), "the release prints the other income too"
exec(compile(_part("def fya(y):", "for p in PR:\n    if p[\"q\"] == 4:"), "gen_mrvl.py (full-year actuals)", "exec"))
for p in PR:
    if p["q"] == 4:
        a = fya(p["fy"])
        if p["fy"] == 2018:
            a["normalization_note"] = f"FY18 GAAP $0.85 {CONT} (Q4 FY18 release)"
        if p["fy"] == 2020:
            a.update(eps_normalized=None, excluded_note=W[2020]("Q4 FY20 release"), normalization_note="FY20 excluded: distorted by one-off benefits (Q4 FY20 release)", tax_note=a["tax_note"] + " (a benefit)")
        if p["fy"] == 2021:
            a["tax_note"] = a["tax_note"].replace(" (a charge on a loss)", " (a benefit on a loss)")
        p["fy_actual"] = a

FABLESS = "is a fabless semiconductor provider of high-performance application-specific standard products"
LATE = "The markets for our products are intensely competitive, and are characterized by rapid technological change"
COMP = {"MV107": "The markets for our products, particularly in networking and connectivity, are intensely competitive, and are characterized by rapid technological change", "MV115": LATE, "MV127": LATE, "MV134": LATE}
STO = "A significant portion of our revenue comes from the storage industry, which experiences rapid technological change, is subject to industry consolidation, is facing increased competition from alternative technologies and is highly cyclical"
CYC = {"MV107": "A significant portion of our business is dependent on the HDD industry, which is highly cyclical, experiences rapid technological change, is subject to industry consolidation and is facing increased competition from alternative technologies",
       "MV115": "A significant portion of our revenue comes from the storage industry, which is highly cyclical, experiences rapid technological change, is subject to industry consolidation and is facing increased competition from alternative technologies",
       "MV127": STO, "MV134": STO}
DIVS = {s: f"quarterly cash dividends of $0.06 per share payable to holders of our common shares in each quarter of fiscal {y}" for s, y in FYS.items()}
BB = {"MV107": "$358.0 million was available for future share repurchases", "MV115": "$954.0 million was available for future share repurchases", "MV127": "$589.7 million remains available for future share repurchases",
      "MV134": "Our share repurchase program was temporarily suspended in late March 2020 to preserve cash during the COVID-19 pandemic and remains temporarily suspended to preserve cash in anticipation of the funding of our acquisition of Inphi"}
CAL = "fiscal year is the 52- or 53-week period ending on the Saturday closest to January 31"
CLOUD = {"MV107": ("Our networking products address end markets in cloud, enterprise, small and medium business and service provider networks", "cloud computing businesses"),
         "MV115": ("These products address multiple end markets in cloud, consumer, enterprise, and service provider networks", "cloud computing businesses"),
         "MV127": ("highly integrated, scalable family of multi-core SoC processors optimized for cloud and datacenter servers", "enabling communications across 5G, cloud, automotive, industrial and artificial intelligence applications"),
         "MV134": ("programmable adapter platform that enables cloud data centers and enterprises to offload their server processors", "enabling communications across 5G, cloud, automotive, industrial and artificial intelligence applications")}


def reads(s):
    """Each theme live while the vintage stands, on the 10-K's own words: Marvell's market, or no word of it."""
    doc, t = NAME[s], load(s)
    out = {"CLOUD": f"is Marvell's own market in the {doc}: '{need(s, CLOUD[s][0])}' and '{need(s, CLOUD[s][1])}' describe its chips; it names no loss of business to the cloud, so out of scope (the MU, AMD and NVDA reading)"}
    for th, rx, what in (("ECOMMERCE", r"(?i)e-commerce|online retail", "names no online retailing"), ("ENERGY_TRANSITION", r"(?i)decarboni|renewable energy|fossil|climate (?:policy|change)|solar (?:power|energy)", "names neither fuels nor a shift between them"),
                         ("STREAMING", r"(?i)\bstreaming\b", None), ("EV", r"(?i)electric(?:al)? vehicle|electrification|\bEVs?\b", "names no electric vehicles"), ("CRYPTO", r"(?i)crypto(?:currenc|\b)|bitcoin|blockchain|digital currenc", "names no digital currencies")):
        assert not re.search(rx, t), (s, th, re.search(rx, t)[0])
        if th == "EV" and FYS[s] < 2019 or th == "CRYPTO" and FYS[s] < 2020:
            continue
        out[th] = f"has no word in the {doc}" + (f", which {what}" if what else "") + ": out of scope"
    return out


ACTION = {
    "MV107": f"{qt('MV107', 'On November 19, 2017, we entered into an agreement and plan of merger')} with Cavium, Inc.: {qt('MV107', 'we will issue 2.1757 common shares and pay $40.00 per share in cash, without interest, for each share of Cavium common stock')}; "
             f"{qt('MV107', 'Fiscal 2018 includes a $74.4 million charge related to the Luna litigation settlement and related costs')} (FY2018 10-K)",
    "MV115": f"{qt('MV115', 'On July 6, 2018, we completed our acquisition of Cavium')}; {qt('MV115', 'In July 2018, as part of the integration of the acquired Cavium business, we initiated a restructuring plan')} (FY2019 10-K)",
    "MV127": f"{qt('MV127', 'On September 19, 2019, we completed the acquisition of Aquantia Corp.')}; {qt('MV127', 'On November 5, 2019, we completed the acquisition of Avera Semiconductor')}; "
             f"{qt('MV127', 'On December 6, 2019, we completed the sale of our Wi-Fi Connectivity business to NXP')}; {qt('MV127', 'On December 31, 2019, we completed an intra-entity transfer of the majority of our intellectual property to a subsidiary in Singapore')} (FY2020 10-K)",
    "MV134": f"{qt('MV134', chr(39).join(('we will pay Inphi', 's stockholders $66 per share in cash and 2.323 common shares for each Inphi share, which represented purchase consideration of approximately $10 billion as of that date')))}; "
             f"{qt('MV134', 'As a result of the transaction, we, as the parent company, will be domiciled in the United States upon closing of the transaction')} (FY2021 10-K)"}
LINE = {"MV107": "integrated circuits for storage, networking and connectivity", **{s: "integrated circuits for networking and storage" for s in ("MV115", "MV127", "MV134")}}
VINT = []
for s, y in FYS.items():
    doc, tag, x = NAME[s], f"FY{y % 100:02d}", IS[y]
    for yy, v in SEL5[s].items():       # a later 10-K repeats the year as the one before printed it, but for the FY2018 10-K's recast
        if yy in KNOWN:
            assert (v[:3] == KNOWN[yy][:3]) == (y != 2018), (s, yy, v, KNOWN[yy])
        KNOWN[yy] = v
    allv = {yy: KNOWN[yy] for yy in range(y - 9, y + 1)}
    out_ = [yy for yy, v in allv.items() if v[0] < 0 or yy in (2017, 2020)]
    excluded = {str(yy): W[yy](NAME[allv[yy][3]]).replace("; excluded as the latest year, it leaves only itself", "; excluded, a gap") if yy < y else W[yy](NAME[allv[yy][3]]) for yy in out_}
    excluded = {yy: t.replace("; as the latest year it leaves only itself (the NKE FY2018 rule)", ", a gap") if int(yy) < y else t for yy, t in excluded.items()}
    eps = {str(yy): v[0] for yy, v in allv.items() if yy not in out_}
    srcs = {str(yy): v[3] for yy, v in allv.items()}
    names = ("Storage", "Networking", "Connectivity", "Other") if y == 2018 else ("Networking", "Storage", "Other")
    g = {}
    for n in names:            # in $ millions
        m = re.search(rf"(?<![\w-]){n} \| ([\d,]+) \| \d+% \| ([\d,]+) \| \d+% \| [\d,]+ \| \d+%", load(s))
        check(s, m[0])
        g[n] = [int(m[1].replace(",", "")) * 1000, int(m[2].replace(",", "")) * 1000]
    assert abs(sum(v[0] for v in g.values()) - x["rev"]) < 1500 and abs(sum(v[1] for v in g.values()) - x["revp"]) < 1500, (s, g)
    for z in (FABLESS, COMP[s], CYC[s], CAL, "in one reportable"):
        need(s, z)
    ITEMS = {**{2009: "impaired intangible assets $15.6M, the SEC settlement $10.0M and restructuring $9.7M", 2010: "the class action settlement $72.0M, restructuring $21.7M and impaired intangible assets $1.0M, against tax benefits of $27.3M and $5.3M",
                2011: "litigation settlements $8.5M", 2012: "litigation settlements and payroll taxes $6.7M", 2013: "a litigation matter $5.7M and costs of earlier acquisitions $4.9M",
                2014: "litigation settlements $14.7M, an impaired intangible asset $8.1M and restructuring $4.7M, against a gain of $7.0M", 2015: "restructuring $13.8M and costs of a surety bond $7.3M, against a gain of $8.8M"},
             2018: "a litigation settlement $74.4M and restructuring $5.3M"}
    pe_text = "; ".join(f"FY{yy % 100:02d} {ITEMS[yy]}" for yy in allv if str(yy) in eps)
    ended = "a loss" if x["ni"] < 0 else "an income"
    v = {"published": PUB[s], "sources": [s] + [o for o in dict.fromkeys(srcs.values()) if o != s], "fy_label": tag, "kind": "DURABLE",
         "why": f"Marvell is '{FABLESS[3:]}'. '{COMP[s]}'; '{CYC[s]}' ({doc}): the cycle named is the industry's",
         "eps_normalized": eps, "eps_sources": srcs, "eps_excluded": excluded, "eps_first_excluded": {},
         "revenue_usd_b": {str(yy): round(v_[1] / 1e6, 6) for yy, v_ in allv.items()}, "revenue_sources": srcs, "diluted_shares_m": {str(yy): v_[2] for yy, v_ in allv.items()}, "shares_sources": srcs,
         "fiscal_year_ends": {str(y): END[f"Q4 {tag}"]},
         "normalization": f"GAAP diluted EPS, {CONT} where the 10-K reports that line (the LOW and UNP rule), each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAME[srcs[yy]]})" for yy, e in eps.items())
                          + f"; {NOFIG}, and the listed items are small beside each year's income ({pe_text})",
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
         "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
         "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})" + (f" (a {'benefit' if x['tax'] < 0 else 'charge'} on a loss)" if x["pt"] < 0 else " (a benefit)" if x["tax"] < 0 else ""),
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": tag,
         "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less purchases of property and equipment {mil(x['capex'])}",
         "dividend_annual": 0.24, "dividend_note": f"$0.06 a quarter: '{need(s, DIVS[s])}' ({doc})",
         "cash_return_text": f"a dividend of $0.06 a quarter ('{DIVS[s]}', {doc}); on share repurchases: '{need(s, BB[s])}' ({doc})", "business_line": LINE[s],
         "groups": [[n, round(v_[0] / 1e6, 6), r1(pct(v_[1], v_[0]))] for n, v_ in sorted(g.items(), key=lambda t: -t[1][0])],
         "groups_basis": f"{tag} revenue by {'end market' if y == 2018 else 'product group'} ({doc}; one reportable segment)", "company": "Marvell Technology Group Ltd.", "exchange": "Nasdaq", "symbol": "MRVL",
         "pe_window_start": "2004-02-01", "theme_reads": reads(s), "action_text": ACTION[s]}
    assert x["ocf"] > 0
    VINT.append(v)

# ── the guides in filings: next-quarter revenue as a dollar range against the year-ago quarter ──
exec(compile(_part("fy_of = lambda q", 'LIT = lambda s:', _src14), "gen_mrvl_2014.py (guides)", "exec"))
pm = lambda mid, p: [round(mid * (1 - p / 100)), round(mid * (1 + p / 100))]


def lines(s):
    """The GAAP margin, cost and EPS lines of a release's outlook, as printed (display only)."""
    t = load(s)
    a = t.index("evenue is expected to be")
    out = [m[0].rstrip(".") for m in re.finditer(r"(?<!Non-)GAAP (?:and non-GAAP )?(?:gross margins?|operating expenses|diluted [^•|]{0,60}?per share(?: from continuing operations)?|diluted EPS[^•|]{0,40}?) (?:is|are) expected to be [^•|]+?(?=\.? (?:•|Conference|On |GAAP diluted))", t[a:a + 1500])]
    assert len(out) == 3, (s, out, t[a:a + 900])
    return out


day = lambda s: f"release of {WHEN[s]:%B} {WHEN[s].day}, {WHEN[s].year}"
EXP = {s: f"; the outlook '{need(s, x)}'" for s, x in {
    "MV108": "excludes approximately $7 million in revenue from a Chinese OEM due to the trade restrictions imposed by the U.S. government",
    "MV119": "takes into account the estimated impact from the U.S. Government's recently announced export restriction to one of our customers",
    "MV120": "takes into account the U.S. Government's export restriction on Huawei",
    "MV123": "includes expected results from the Aquantia and Avera acquisitions for the full quarter",
    "MV126": "reflects the reduction of approximately 5 percent of revenue to account for coronavirus impacts we are aware of so far"}.items()}
FULL = {s: f"; {qt(s, x)}" for s, x in {"MV110": "The financial outlook for the third quarter of fiscal year 2019 includes expected results of Cavium for the full quarter",
        "MV136": "The financial outlook for the second quarter of fiscal 2022 includes expected results of Inphi for the full quarter", "MV138": "The financial outlook for the third quarter of fiscal 2022 includes expected results of Inphi for the full quarter",
        "MV140": "The financial outlook for the fourth quarter of fiscal 2022 includes expected results of Innovium for the full quarter"}.items()}
G = lambda s, q, quote, lv, **kw: outlook(s, q, quote, *lv, lines(s), day(s), EXP.get(s, "") + FULL.get(s, ""), **kw)
R18 = next(p for p in sheet["prints"] if p["quarter"] == "Q2 FY18")          # the release of August 24, 2017 prints Q1 FY18 without discontinued operations
assert R18["raw"]["sales_prev_q_k"] == 572709 == Y18[0]["sales_prior_k"]
Rv = lambda x: f"Revenue is expected to be {x}"
GUIDES = [
    G("MV106", "Q1 FY19", Rv("$585 million to $615 million"), (585000, 615000), prior=(R18["raw"]["sales_prev_q_k"], R18["source"], "Q1 FY18 (recast, Q2 FY18 release)")),
    G("MV108", "Q2 FY19", Rv("$600 million to $630 million"), (600000, 630000)),
    G("MV110", "Q3 FY19", Rv("$825 million to $865 million"), (825000, 865000)),
    G("MV112", "Q4 FY19", Rv("$790 million to $830 million"), (790000, 830000)),
    level("MV113", "Q4 FY19", "Marvell now expects its fourth-quarter fiscal 2019 preliminary unaudited revenue to be in the range of $735 million to $745 million, below its previously announced guidance range of $790 million to $830 million", [735000, 745000],
          f"{seq('Q4 FY19', [735000, 745000])}; given after the quarter ended, {qt('MV113', 'The majority of Marvell’s fourth-quarter revenue shortfall was due to a weaker than expected storage controller business')}", "8-K of February 6, 2019"),
    G("MV114", "Q1 FY20", Rv("$650 million +/- 3%"), pm(650000, 3)),
    G("MV119", "Q2 FY20", Rv("$650 million +/- 3%"), pm(650000, 3)),
    G("MV120", "Q3 FY20", Rv("$660 million +/- 3%"), pm(660000, 3)),
    G("MV123", "Q4 FY20", Rv("$750 million +/- 3%"), pm(750000, 3)),
    level("MV124", "Q4 FY20", "The Company now anticipates fourth quarter FY20 revenue of $710 million +/- 3% vs. original guidance for $750 million +/- 3% as provided at the time of the third quarter earnings announcement on December 3, 2019", pm(710000, 3),
          f"{seq('Q4 FY20', pm(710000, 3))}; {qt('MV124', 'Marvell is updating its current quarter revenue guidance to reflect the Wi-Fi Connectivity business sale to NXP')}, whose revenue the year-ago quarter holds", "8-K of December 6, 2019"),
    G("MV126", "Q1 FY21", Rv("$680 million +/- 5%"), pm(680000, 5)),
    G("MV128", "Q2 FY21", Rv("$720 million +/- 5%"), pm(720000, 5)),
    G("MV130", "Q3 FY21", Rv("$750 million +/- 5%"), pm(750000, 5)),
    level("MV131", "Q3 FY21", "Based on preliminary financial information, Marvell expects its third quarter revenue to be in the range of $750 million +/- 2%", pm(750000, 2),
          f"{seq('Q3 FY21', pm(750000, 2))}; given two days before the quarter ended, {qt('MV131', 'The preliminary revenue results are unaudited')}", "8-K of October 29, 2020"),
    G("MV132", "Q4 FY21", Rv("$785 million +/- 5%"), pm(785000, 5)),
    G("MV133", "Q1 FY22", "Net revenue is expected to be $800 million +/- 5%", pm(800000, 5)),
    G("MV136", "Q2 FY22", "Net revenue is expected to be $1.065 billion +/- 3%", pm(1065000, 3)),
    level("MV137", "Q2 FY22", "Based on preliminary financial information, Marvell expects its second quarter revenue to be in the range of $1,065 million +/- 1.5%", pm(1065000, 1.5),
          f"{seq('Q2 FY22', pm(1065000, 1.5))}; given after the quarter ended, {qt('MV137', 'The preliminary revenue results are unaudited')}", "8-K of August 3, 2021"),
    G("MV138", "Q3 FY22", "Net revenue is expected to be $1.145 billion +/- 3%", pm(1145000, 3)),
    G("MV140", "Q4 FY22", "Net revenue is expected to be $1.320 billion +/- 3%", pm(1320000, 3)),
]
need("MV116", "the same range as guided on March 7, 2019")       # the 8-K of May 6, 2019 repeats the range: nothing to add

# ── the acquisitions, the sale, share repurchases, the new parent ──
note = lambda s, topic, text: {"published": PUB[s], "source": s, "topic": topic, "text": text}
D_ = lambda s: f"(8-K of {WHEN[s]:%B} {WHEN[s].day}, {WHEN[s].year})"
NOTES = [
    note("MV109", "action", f"on July 6, 2018 the company {qt('MV109', 'completed its previously announced acquisition of Cavium, Inc.')} {D_('MV109')}"),
    note("MV111", "buyback", f"on October 16, 2018 the board {qt('MV111', 'had authorized a $700 million addition to the balance of its existing share repurchase program')}"),
    note("MV116", "action", f"an agreement to {qt('MV116', 'acquire all outstanding shares of Aquantia common stock in exchange for consideration of $13.25 per share in cash')} {D_('MV116')}"),
    note("MV117", "action", f"an agreement {qt('MV117', 'to purchase Avera Semiconductor, the Application Specific Integrated Circuit (ASIC) business of GLOBALFOUNDRIES for $650 million in cash at closing')} {D_('MV117')}"),
    note("MV118", "action", f"an agreement to sell to NXP {qt('MV118', 'certain assets related to its wireless business for $1.76 billion in cash at closing')} {D_('MV118')}"),
    note("MV121", "action", f"the company {qt('MV121', 'completed the acquisition of Aquantia')} {D_('MV121')}"),
    note("MV122", "action", f"the company {qt('MV122', 'completed its acquisition of Avera Semiconductor')} {D_('MV122')}"),
    note("MV125", "action", f"the sale to NXP is complete: {qt('MV125', 'On December 6, 2019, the Company completed the Transaction')} {D_('MV125')}"),
    note("MV129", "buyback", f"{qt('MV129', 'the Company temporarily suspended the share repurchase program')} in the quarter ended May 2, 2020 (Q1 FY21 10-Q)"),
    note("MV131", "action", f"an agreement to acquire Inphi Corporation: {qt('MV131', 'the transaction consideration will consist of $66 in cash and 2.323 shares of stock of the combined company for each Inphi share')} {D_('MV131')}"),
    note("MV135", "action", f"on April 20, 2021 the company {qt('MV135', 'completed the previously announced acquisition of Inphi Corporation')}, and Marvell Technology, Inc. became its parent: {qt('MV135', 'As of the open of trading on April 21, 2021, MTI Shares will trade on Nasdaq under the ticker symbol “MRVL.”')} "
                            f"(8-K12B of April 20, 2021)"),
    note("MV137", "action", f"an agreement to acquire Innovium, Inc. {qt('MV137', 'in an all-stock transaction')} {D_('MV137')}"),
    note("MV139", "action", f"the company {qt('MV139', 'has completed its acquisition of Innovium, Inc.')} {D_('MV139')}"),
]
NAMES = [{"name": "Marvell Technology, Inc.", "published": PUB["MV135"], "source": "MV135"}]

# ── prices: the FY2018 10-K's quarterly ranges, then the closing prices on the covers of the later 10-Ks, against Yahoo's ──
ENDS = ["2017-01-28", "2017-04-29", "2017-07-29", "2017-10-28", "2018-02-03"]
d = []
for j, qn in enumerate(("First", "Second", "Third", "Fourth")):
    hi, lo = nums("MV107", f"{qn} Quarter", 4, after=r"High \| Low")[:2]
    ds = [x for x in DAYS if ENDS[j] < x <= ENDS[j + 1]]
    d += [max(PX[x][0] for x in ds) / hi - 1, min(PX[x][1] for x in ds) / lo - 1, max(PX[x][2] for x in ds) / hi - 1, min(PX[x][2] for x in ds) / lo - 1]
print("price check FY2018 10-K: day's range " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 < 2) + " | closes " + " ".join(f"{x * 100:+.1f}" for i, x in enumerate(d) if i % 4 > 1))
for s, x, on in (("MV107", "15.59", "2017-07-28"), ("MV115", "21.37", "2018-08-03"), ("MV127", "25.03", "2019-08-02"), ("MV134", "36.47", "2020-07-31")):
    need(s, f"closing price of ${x} per share on the")
    assert abs(PX[on][2] - float(x)) < 0.0051, (s, on, PX[on])

GUIDES.sort(key=lambda g: g["published"])
for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES), ("company_names", NAMES)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new) and [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
sheet["fiscal_calendar_2018_2021"] = f"FY2018 had 53 weeks ('{need('MV107', 'Fiscal 2018 is a 53-week year')}', FY2018 10-K), FY2019 to FY2021 52 each ('{need('MV134', 'Fiscal 2021, fiscal 2020 and fiscal 2019 each had a 52-week period')}', FY2021 10-K)"
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"+{len(SRC)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes; {sum(map(len, CHECK.values()))} strings on the checklist")
for p in PR:
    print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["inventory_gap_pp"], p["op_margin_bp"], p["eps_q"], p["cash_text"][-12:], p["debt_note"])
for v in VINT:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["fcf_b"])
for g in GUIDES:
    print(g["published"], g["quarter"], g["level_k"], g["yoy_pct"], g["display"][:300])
