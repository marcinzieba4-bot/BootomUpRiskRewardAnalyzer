#!/usr/bin/env python3
"""
Extend retro/facts/TXN.json (Texas Instruments Incorporated, Nasdaq: TXN, CIK 97476) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "TXN 2018-2021"). The constants, readers and helpers are those of gen_txn.py, gen_txn_2010.py and gen_txn_2014.py, taken from their sources.

    python3 retro/tools/edgar.py index 97476 DIR
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2017-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/txn/gen_txn_2018.py DIR       # -> retro/facts/TXN.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_txn_2014.py writes. To rebuild from
nothing, run gen_txn.py, gen_txn_2010.py, gen_txn_2014.py, then this file. Asserted: revenue less every cost line equals operating profit in each
statement; each year-ago column against that quarter's own release (but for the costs of Q4 2016, which the Q4 2017 release restates under a rule on
pension costs); the quarters add to the year within $3M of rounding; each Q4 release against the 10-K after it; the segments add to revenue; no year's
listed one-off items, nor the tax charge of 2017, reach half of its net income; the 10-K for 2017's quarterly price ranges against Yahoo's closes, and
the average prices of the shares bought in each month of the 10-Ks' tables against that month's range. Only filings dated to 2021-12-31 are read.

Quarter figures. No release prints an operating profit or an EPS without one-off items, so both sides are as reported; the cents a release gives for items
outside its outlook are quoted in the print's note. The words quoted from a release are its chief executive's first comment, at most two sentences, picked
by position. The 8-K of July 17, 2018 gives the second quarter's revenue and EPS a week before the statements: a guide of its own (the NVDA 2019 and 2022
rule), not a print.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_one, _two, _three = (open(os.path.join(HERE, x), encoding="utf-8").read() for x in ("gen_txn.py", "gen_txn_2010.py", "gen_txn_2014.py"))
_part = lambda t, a, b: t[t.index(a):t.index(b, t.index(a))]
_run = lambda t, a, b, what: exec(compile(_part(t, a, b), what, "exec"), globals())
_run(_one, "import datetime as dt", "SOURCES = {}\n", "gen_txn.py (constants, sources, readers, prices)")
_run(_one, "pct = lambda a, b", "# ── rule T", "gen_txn.py (helpers)")
_run(_one, "REV_L, COR_L, GP_OI = ", "FIVE = {", "gen_txn.py (labels)")
_run(_one, "NEXT = {1:", "NOGAAP = ", "gen_txn.py (headings)")
_run(_two, "R8, MID, AN = ", "# ── the 2008-2009 sheet ──", "gen_txn_2010.py (sources)")
_run(_three, "NEW = {", "# ── the 2008-2013 sheet ──", "gen_txn_2014.py (sources)")
_run(_two, 'RS_L = r"', "END = {", "gen_txn_2010.py (labels)")
_run(_two, "def opt(", "def lines(", "gen_txn_2010.py (optional lines)")
_run(_two, "def items(", "def add_print(", "gen_txn_2010.py (one-off lines)")
_run(_two, "PT_L, TX_L = ", "SEL5, IS = ", "gen_txn_2010.py (tax labels)")
_run(_two, "def annual(", "for y, (s, _) in VSRC", "gen_txn_2010.py (annual statements)")
_run(_two, "nt = lambda s, topic", "PLAN = ", "gen_txn_2010.py (notes)")
_run(_two, "PLAN = ", "NOTES = [", "gen_txn_2010.py (planned dividends)")
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "b82ae5e2593589e205e7e85668a09065d637bda41321eb850e2bddeb863bc05a"
OLD_SRC = dict(SRC)
REX = ("eightk", "EX-99*")      # two releases carry the exhibit as EX-99. and EX-99.1
NEW = {
    "TI120": ("0001564590-18-000785", REX, f"Q4 and full-year 2017 {R8}", "the Q4 2017 print, the 2017 figures and the Q1 2018 outlook; the quarterly dividend of $0.62 declared"),
    "TI121": ("0001564590-18-002832", K10, "2017 Form 10-K", "the 2017 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI122": ("0001564590-18-008880", REX, f"Q1 2018 {R8}", "the Q1 2018 print and the Q2 2018 outlook"),
    "TI123": ("0001193125-18-219973", ("eightk", "8-K__*"), "Form 8-K of July 17, 2018", "revenue and EPS of the second quarter of 2018, a week before its statements"),
    "TI124": ("0001564590-18-017305", REX, f"Q2 2018 {R8}", "the Q2 2018 print and the Q3 2018 outlook"),
    "TI125": ("0001564590-18-023374", REX, "Form 8-K of September 20, 2018", "a further $12 billion of repurchases authorized; a dividend of $0.77 planned"),
    "TI126": ("0001564590-18-024767", REX, f"Q3 2018 {R8}", "the Q3 2018 print and the Q4 2018 outlook"),
    "TI127": ("0001564590-19-000975", REX, f"Q4 and full-year 2018 {R8}", "the Q4 2018 print, the 2018 figures and the Q1 2019 outlook; the quarterly dividend of $0.77 declared"),
    "TI128": ("0001564590-19-003839", K10, "2018 Form 10-K", "the 2018 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI129": ("0001564590-19-012514", REX, f"Q1 2019 {R8}", "the Q1 2019 print and the Q2 2019 outlook"),
    "TI130": ("0001564590-19-025627", REX, f"Q2 2019 {R8}", "the Q2 2019 print and the Q3 2019 outlook"),
    "TI131": ("0001628280-19-011844", REX, "Form 8-K of September 19, 2019", "a dividend of $0.90 planned"),
    "TI132": ("0000097476-19-000006", REX, f"Q3 2019 {R8}", "the Q3 2019 print and the Q4 2019 outlook"),
    "TI133": ("0000097476-20-000006", REX, f"Q4 and full-year 2019 {R8}", "the Q4 2019 print, the 2019 figures and the Q1 2020 outlook; the quarterly dividend of $0.90 declared"),
    "TI134": ("0000097476-20-000009", K10, "2019 Form 10-K", "the 2019 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI135": ("0000097476-20-000014", REX, f"Q1 2020 {R8}", "the Q1 2020 print and the Q2 2020 outlook"),
    "TI136": ("0000097476-20-000025", REX, f"Q2 2020 {R8}", "the Q2 2020 print and the Q3 2020 outlook"),
    "TI137": ("0000097476-20-000030", REX, "Form 8-K of September 17, 2020", "a dividend of $1.02 planned"),
    "TI138": ("0001628280-20-014606", REX, f"Q3 2020 {R8}", "the Q3 2020 print and the Q4 2020 outlook"),
    "TI139": ("0000097476-21-000003", REX, f"Q4 and full-year 2020 {R8}", "the Q4 2020 print, the 2020 figures and the Q1 2021 outlook; the quarterly dividend of $1.02 declared"),
    "TI140": ("0000097476-21-000006", K10, "2020 Form 10-K", "the 2020 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI141": ("0000097476-21-000011", REX, f"Q1 2021 {R8}", "the Q1 2021 print and the Q2 2021 outlook"),
    "TI142": ("0000097476-21-000019", REX, f"Q2 2021 {R8}", "the Q2 2021 print and the Q3 2021 outlook"),
    "TI143": ("0000097476-21-000020", ("tenq", "10-Q__*"), "Q2 2021 Form 10-Q", "the agreement to buy a semiconductor factory"),
    "TI144": ("0000097476-21-000025", REX, "Form 8-K of September 15, 2021", "a dividend of $1.15 planned"),
    "TI145": ("0000097476-21-000030", REX, f"Q3 2021 {R8}", "the Q3 2021 print and the Q4 2021 outlook"),
    "TI146": ("0000097476-21-000032", ("tenq", "10-Q__*"), "Q3 2021 Form 10-Q", "the purchase of the factory completed"),
}
SRC.update(NEW)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in ("history_vintages", "prints", "guides", "notes", "dividends", "events", "company_names", "exchanges"):
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2017 fact differs from gen_txn_2014.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
assert set(sheet["sources"]) == set(OLD_SRC)

for sid, (acc, doc, title, supports) in NEW.items():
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
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Texas Instruments Incorporated, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/97476/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in NEW] == sorted(PUB[s] for s in NEW)
CHECK.clear()

# ── the prints ──
MNAME = {3: r"(?:March|Mar\.) 31, ", 6: "June 30, ", 9: r"(?:September|Sept\.) 30, ", 12: r"(?:December|Dec\.) 31, "}
END = {f"Q{n} FY{y % 100:02d}": f"{y}-{md}" for y in range(2016, 2022) for n, md in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31"))}
Q, PR = {}, []


def lines(s, i, n, bs):
    """Column i of a release's statement of income (n columns) and, where it has it, of its balance sheet (bs columns)."""
    v = {x: k(s, lab, n, after=IS_)[i] for x, lab in (("sales", REV_L), ("cor", COR_L), ("gp", "Gross profit"), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI))}
    v["restr"], v["acq"] = opt(s, RS_L, n, IS_)[i], opt(s, AQ_L, n, IS_)[i]
    one = re.search(IS_ + r".{0,1600}?Diluted earnings per common share \|", load(s))
    v["eps"] = nums(s, "Diluted earnings per common share" if one else "Diluted", n, after=IS_)[i]
    avg = re.search(IS_ + r".{0,1700}?Average diluted shares outstanding \(millions\) \|", load(s))
    v["shares"] = k(s, r"Average diluted shares outstanding \(millions\)", n, after=IS_)[i] if avg else k(s, "Diluted", n, after=IS_, nth=0 if one else 1)[i]
    assert v["sales"] - v["cor"] == v["gp"] and v["gp"] - v["rd"] - v["sga"] - v["restr"] - v["acq"] == v["oi"], (s, i, v)
    if i < bs:
        v["inv"] = k(s, "Inventories", bs, after=BS)[i]
    return v


def segments(s, tot):
    """Revenue by segment, this quarter against the year-ago one, from the release's own table."""
    out, sm = [], [0, 0]
    t = load(s)
    a = re.search(r"\d ?Q\d\d \| \d ?Q\d\d \| Change|Q\d \d{4} \| Q\d \d{4} \| Change", t).end()
    for x in ("Analog", "Embedded Processing", "Other"):
        m = re.compile(rf"{x}: Revenue \| ([\d,]+) \| ([\d,]+) \| (?:-?\d+%|\(\d+(?: \| )?\)%)").search(t, a)
        assert m, (s, x)
        check(s, m[0])
        v = [int(z.replace(",", "")) for z in m.groups()]
        out.append(f"{x} {mil(v[0])} against {mil(v[1])}")
        sm = [sm[0] + v[0], sm[1] + v[1]]
    assert sm == tot, (s, sm, tot)
    return "revenue by product line: " + ", ".join(out)


def comment(s):
    """The chief executive's first comment in a release: its first two sentences."""
    m = re.search(r"made the following comments: •(?: \|)? ?[“\"](.*?)(?= ?•(?: \|)? ?[“\"])", load(s))
    return check(s, " ".join(re.split(r"(?<=\.) (?=[A-Z])", m[1])[:2]).rstrip("."))


# the quarters of 2016 and 2017 that the first year-ago columns repeat, from their own releases (sources of the 2008-2017 sheet)
for q, s, n in (("Q4 FY16", "TI114", 4), ("Q1 FY17", "TI116", 2), ("Q2 FY17", "TI117", 2), ("Q3 FY17", "TI119", 2)):
    Q[q] = dict(lines(s, 0, n, 2), source=s)
    p0 = next(p for p in sheet["prints"] if p["quarter"] == q)
    assert (p0["raw"]["sales_m"], p0["raw"]["op_income_m"], p0["raw"]["inventory_m"], p0["eps_gaap"]) == (Q[q]["sales"], Q[q]["oi"], Q[q]["inv"], Q[q]["eps"]), q
CHECK.clear()
ASU = "the first-quarter 2017 early adoption of ASU 2017-07 related to the reclassification of certain pension and other retiree benefit costs to OI&E"


def add_print(q, s, note=None, eps_more=""):
    n, y = int(q[1]), 2000 + int(q[-2:])
    cols, bs = 4 if n == 4 else 2, 2
    e = dt.date.fromisoformat(END[q])
    head = re.search(IS_ + r"(.{0,170}?) Revenue \|", load(s))[1]
    assert re.search(MNAME[e.month][:-2] + r"\b", head) and head.endswith(" | ".join([f"{y} | {y - 1}"] * (cols // 2))), (q, head)
    head = re.search(BS + r"(.{0,110}?) Assets ", load(s))[1]
    assert re.search(MNAME[e.month][:-2] + r"\b", head) and head.endswith(f"{y} | {y - 1}"), (q, "balance sheet", head)
    me, old = (lines(s, i, cols, bs) for i in range(2))
    lab, before = f"Q{n} FY{(y - 1) % 100:02d}", f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"
    diff = {x for x in old if Q[lab][x] != old[x]}
    restated = s == "TI120"
    if restated:            # a new accounting rule: the year-ago costs are restated, its revenue, EPS and inventories are not
        need(s, ASU)
        assert {"cor", "gp", "oi"} <= diff <= {"cor", "gp", "rd", "sga", "oi", "restr"}, (q, lab, diff)
    else:
        assert not diff, (q, lab, {x: (Q[lab][x], old[x]) for x in diff})
    prev_sales = Q[before]["sales"]
    t = load(s)
    gmq = re.search(r"[Gg]ross margin (?:of|was) ([\d.]+) percent", t)
    if gmq:
        assert abs(float(check(s, gmq[0]).split()[-2]) - me["gp"] / me["sales"] * 100) < 0.065, (q, gmq[0])
    me["source"] = s
    Q[q] = me
    raw = dict(sales_m=me["sales"], sales_prior_m=old["sales"], sales_prev_q_m=prev_sales, gross_profit_m=me["gp"], gross_profit_prior_m=old["gp"],
               op_income_m=me["oi"], op_income_prior_m=old["oi"], op_adj_m=me["oi"], op_adj_prior_m=old["oi"], rd_m=me["rd"], rd_prior_m=old["rd"],
               sga_m=me["sga"], sga_prior_m=old["sga"], inventory_m=me["inv"], inventory_prior_m=old["inv"])
    cash = [k(s, x, bs, after=BS)[0] for x in ("Cash and cash equivalents", "Short-term investments")]
    debt = sum(k(s, x, bs, after=BS)[0] for x in ("Current portion of long-term debt", "Long-term debt"))
    assert not re.search(r"Commercial paper borrowings \|", t), q
    assert not re.search(r"(?i)orders (?:were|of)|book-to-bill", t), q
    seg = segments(s, [me["sales"], old["sales"]])
    t_ = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t_.hour >= 16, (s, "not after the close")
    when = f"after the close on {t_:%b} {t_.day}: 8-K accepted {t_:%Y-%m-%d %H:%M} ET; public before the open of the next trading day"
    ox, ox0 = me["rd"] + me["sga"], old["rd"] + old["sga"]
    gm, gm0, om, om0 = me["gp"] / me["sales"] * 100, old["gp"] / old["sales"] * 100, me["oi"] / me["sales"] * 100, old["oi"] / old["sales"] * 100
    g = pct(old["sales"], me["sales"])
    it, it0 = items(me), items(old)
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t_:%b} {t_.day}", "release_time": when, "period_end": END[q],
               "raw": raw, "extra_sources": [],
               "sales_b": round(me["sales"] / 1e3, 4), "sales_pct": r1(g), "seq_pct": r1(pct(prev_sales, me["sales"])),
               "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
               "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - g), "inventory_b": round(me["inv"] / 1e3, 4), "inventory_pct": r1(pct(old["inv"], me["inv"])),
               "inventory_gap_pp": r1(pct(old["inv"], me["inv"]) - g), "inventory_note": f"inventories {mil(me['inv'])} against {mil(old['inv'])} a year earlier",
               "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": old["eps"],
               "eps_note": f"diluted EPS {usd(me['eps'])}, against {usd(old['eps'])} a year earlier" + eps_more,
               "margin_note": "margins as reported" + (f", {it} included" if it else "") + (f"; the year-ago operating profit includes {it0}" if it0 else "")
                              + ("; the year-ago costs are as the release restates them under a new accounting rule on pension costs" if restated else ""),
               "sales_note": f"{mil(me['sales'])} against {mil(old['sales'])} a year earlier and {mil(prev_sales)} the quarter before",
               "diluted_shares_m": float(me["shares"]), "shares_note": None, "cash_text": f"cash and short-term investments of {mil(sum(cash))}",
               "debt_note": f"debt of {mil(debt)}", "activity_note": f"orders: no figure in the release; {seg}",
               "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"'{need(s, note)}'" if note else None, "outlook": comment(s)})


for a in (
        ("Q4 FY17", "TI120", "Earnings per share include 75 cents in tax-related expenses not in the company’s original guidance primarily due to the recently passed tax reform act"),
        ("Q1 FY18", "TI122", "Earnings per share include 14 cents in tax-related benefits not in the company's original guidance"),
        ("Q2 FY18", "TI124", "Earnings per share include a 3 cent discrete tax benefit not in the company's original guidance"),
        ("Q3 FY18", "TI126"),
        ("Q4 FY18", "TI127", "Earnings per share include a 1 cent discrete tax benefit not in the company’s original guidance"),
        ("Q1 FY19", "TI129", "Earnings per share include a 4-cent discrete tax benefit not in the company’s original guidance"),
        ("Q2 FY19", "TI130", "Earnings per share include a 7-cent benefit for items that were not in the company’s original guidance"),
        ("Q3 FY19", "TI132", "Earnings per share include a 9-cent benefit for items that were not in the company’s original guidance"),
        ("Q4 FY19", "TI133", "Earnings per share include a 1-cent benefit for items that were not in the company’s original guidance"),
        ("Q1 FY20", "TI135", "Earnings per share include a 10-cent benefit for items that were not in the company's original guidance"),
        ("Q2 FY20", "TI136", "Earnings per share include a 33-cent benefit for items that were not in the company's original guidance"),
        ("Q3 FY20", "TI138"),
        ("Q4 FY20", "TI139", "Earnings per share included a 16-cent benefit for items that were not in the company's original guidance"),
        ("Q1 FY21", "TI141", "Earnings per share included a 2-cent net benefit for items that were not in the company's original guidance"),
        ("Q2 FY21", "TI142", "Earnings per share included a 6-cent benefit for items that were not in the company's original guidance"),
        ("Q3 FY21", "TI145")):
    add_print(*a)
    assert len(a) == 3 or not re.search(r"(?i)not in (?:the company.s|our) (?:original |prior )?(?:guidance|outlook)", load(a[1])), a

# ── full years: the vintages and the Q4 releases ──
VSRC = {2017: "TI121", 2018: "TI128", 2019: "TI134", 2020: "TI140"}
Q4S = {2017: "TI120", 2018: "TI127", 2019: "TI133", 2020: "TI139"}
STMT = r"Consolidated Statements of Income \| For Years Ended"
SEL2 = "Income statement data"
EPS5, SH5 = "Diluted EPS", r"Average diluted shares outstanding(?: \(millions\)|, in millions)"
TAB, IS = {}, {}
for y, s in VSRC.items():
    e, rv, sh = nums(s, EPS5, 5, after=SEL2), k(s, REV_L, 5, after=SEL2), k(s, SH5, 5, after=SEL2)
    TAB[y] = {y - i: (e[i], rv[i], float(sh[i])) for i in range(5)}
    v = annual(s, 3, STMT)
    ni = k(s, "Net income", 3, after=STMT)[0]
    ocf, cx = k(s, "Cash flows from operating activities", 3, after=STMT)[0], -k(s, "Capital expenditures", 3, after=STMT)[0]
    IS[y] = dict(rev=v["rev"][0], revp=v["rev"][1], gp=v["rev"][0] - v["cor"][0], oi=v["oi"][0], pt=v["pt"][0], tax=v["tax"][0], ni=ni, ocf=ocf, capex=cx, restr=v["restr"][0], acq=v["acq"][0])
    assert IS[y]["pt"] - IS[y]["tax"] == ni and rv[:3] == v["rev"] and cx > 0, y
    assert max(abs(IS[y]["restr"]), IS[y]["acq"], abs(IS[y]["restr"] + IS[y]["acq"])) < ni / 2, (y, "one-off items approach the year's net income: test the year")
    assert 0 <= ni / sh[0] - e[0] < 0.05, (y, "EPS")      # net income also goes to share awards
    for z in range(y - 4, y + 1):       # no 10-K of the range restates an earlier year's EPS or revenue
        for w in TAB:
            assert z not in TAB[w] or TAB[w][z] == TAB[y][z], (y, z)

TAXACT = "This resulted in additional tax expense in 2017 of $773 million"
assert need(VSRC[2017], TAXACT) and 773 < IS[2017]["ni"] / 2, "the Tax Act charge: test the year"
FYA = {}
# each year's listed one-off items: to 2016 as the last vintage of the 2008-2017 sheet words them
ONE = {2000 + int(z): x for z, x in re.findall(r"FY(\d\d): (.*?)(?=; FY\d\d: |; no figure)", sheet["history_vintages"][-1]["normalization"])}
assert sorted(ONE) == list(range(2008, 2017))
OUTSIDE = {2017: "; $0.75 a share of tax-related expenses in the fourth quarter, 'primarily due to the recently passed tax reform act'",
           2018: "; benefits outside the outlooks of $0.14, $0.03 and $0.01 a share in the first, second and fourth quarters",
           2019: "; benefits outside the outlooks of $0.04, $0.07, $0.09 and $0.01 a share in the four quarters",
           2020: "; benefits outside the outlooks of $0.10, $0.33 and $0.16 a share in the first, second and fourth quarters"}
for y, s in Q4S.items():
    n, i = 4, 2
    x = lines(s, i, n, 0)
    x.update(pt=k(s, PT_L, n, after=IS_)[i], tax=k(s, TX_L, n, after=IS_)[i], revp=k(s, REV_L, n, after=IS_)[i + 1])
    assert (x["sales"], x["revp"], x["gp"], x["oi"], x["pt"], x["tax"], x["restr"], x["acq"]) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "restr", "acq")), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (TAB[y][y][0], TAB[y][y][2]), (y, x)
    for z in ("sales", "cor", "oi", "gp", "rd", "sga", "restr", "acq"):
        assert sum(Q[f"Q{j} FY{y % 100:02d}"][z] for j in (1, 2, 3, 4)) - x[z] in range(-3, 4), (y, z)      # rounding: at most $3M
    FYA[y] = x
    ONE[y] = f"{items(x)} included{OUTSIDE[y]}"


def fya(y, s):
    x, f = FYA[y], f"FY{y % 100:02d}"
    src = f"Q4 {f} release"
    return {"fy": y, "fy_label": f, "eps_normalized": x["eps"], "revenue_usd_b": round(x["sales"] / 1e3, 6), "diluted_shares_m": float(x["shares"]),
            "normalization_note": f"{f} {usd(x['eps'])} ({src}), {ONE[y]}: no figure for the year's EPS without them is published",
            "op_margin": margin(x["oi"], x["sales"]), "op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['sales'])} ({src})",
            "pretax_margin": margin(x["pt"], x["sales"]), "pretax_margin_note": f"{f} income before income taxes {mil(x['pt'])} / revenue {mil(x['sales'])} ({src})",
            "gross_margin": margin(x["gp"], x["sales"]), "sales_growth": r1(pct(x["revp"], x["sales"])), "tax_rate": round(x["tax"] / x["pt"], 4),
            "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])}"}


for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"], p["source"])

CYC = {y: f"The cyclical nature of the semiconductor market {v} to significant and rapid increases and decreases in product demand" for y, v in
       {2017: "may lead", 2018: "may lead", 2019: "occasionally leads", 2020: "occasionally leads"}.items()}
# the rate a filing states as declared: the 10-K for 2017 in words; the later 10-Ks give yearly totals only, so the Q4 release's row before them stands
DROW = {2018: ("Cash dividends declared per common share | .77 | .62", 0.77), 2019: ("Cash dividends declared per common share | .90 | .77", 0.90), 2020: ("Cash dividends declared per common share | 1.02 | .90", 1.02)}
DIVQ = {2017: (VSRC[2017], "FY2017 10-K", "During 2017, the quarterly dividend increased to $0.62 from $0.50 per share, resulting in an annualized dividend payment of $2.48 per share", 0.62)}
DIVQ.update({y: (Q4S[y], f"Q4 FY{y % 100} release", q_, r_) for y, (q_, r_) in DROW.items()})
YRD = {2017: (2.12, 3 * 0.50 + 0.62), 2018: (2.63, 3 * 0.62 + 0.77), 2019: (3.21, 3 * 0.77 + 0.90), 2020: (3.72, 3 * 0.90 + 1.02)}
AUTH = {y: f"As of December 31, {y}, ${left} billion of stock repurchase authorizations remain, and no expiration date has been specified" for y, left in ((2017, "9.24"), (2018, "16.14"), (2019, "13.18"), (2020, "10.63"))}
CHIP = "TI sells chips to the makers of electronic equipment"
GRID = "Grid infrastructure"
CAR = {2017: "Hybrid/electric vehicle and powertrain", 2018: "Hybrid, electric & powertrain systems", 2019: "Hybrid, electric & powertrain systems", 2020: "Hybrid, electric & powertrain systems"}
SHOP = {2018: "website and e-commerce enhancements", 2019: "website and e-commerce enhancements", 2020: "website and e-commerce enhancements"}


def themes(y):
    """The registry's themes that go live while the vintage is current, or before, read on the 10-K's own words."""
    doc, s = f"FY{y} 10-K", VSRC[y]
    has = lambda w: len(re.findall(w, load(s), re.I))
    assert not has("streaming") and not has(r"\bcoal\b|crude oil|natural gas|oil and gas") and not has("bitcoin|crypto|blockchain|digital currenc"), y
    assert (has(r"e-?commerce|electronic commerce"), has(r"\bcloud\b")) == ((0, 0) if y == 2017 else (1, 1)), (y, has(r"e-?commerce|electronic commerce"), has(r"\bcloud\b"))
    cloud = f"does not apply: the {doc} does not contain the word 'cloud', and TI sells the chips inside such equipment, none of the products in that scope"
    shop = f"does not apply: the {doc} does not contain the word 'e-commerce'; {CHIP} and runs no shops"
    if y > 2017:
        need(s, "Incurred in a Cloud Computing Arrangement")
        cloud = f"does not apply: the {doc} uses the word 'cloud' only in the title of an accounting rule, and TI sells the chips inside such equipment, none of the products in that scope"
        shop = f"does not apply: the {doc} uses the word only of '{need(s, SHOP[y])}' for selling its own chips; {CHIP} and runs no shops"
    need(s, GRID), need(s, CAR[y])
    out = {"CLOUD": cloud, "ECOMMERCE": shop,
           "STREAMING": f"does not apply: the {doc} does not contain the word 'streaming'; {CHIP} and owns no networks",
           "ENERGY_TRANSITION": f"does not apply: the {doc} names no oil, gas or coal business, and it names '{GRID}' and '{CAR[y]}' among the uses of its chips"}
    if y > 2017:
        out["EV"] = f"does not apply: TI makes no vehicles, powertrains or fuel, and the {doc} names '{CAR[y]}' among the uses of its chips"
    if y > 2018:
        out["CRYPTO"] = f"does not apply: the {doc} contains no word on cryptocurrency or blockchain; {CHIP} and runs no payment network, bank or exchange"
    return out


VINT = []
last = sheet["history_vintages"][-1]
for y in IS:
    s = s2 = VSRC[y]
    doc, f = f"FY{y} 10-K", f"FY{y % 100:02d}"
    val = {int(z): (last["eps_normalized"][z], last["revenue_usd_b"][z], last["diluted_shares_m"][z], last["eps_sources"][z]) for z in last["eps_normalized"]}
    for w in TAB:                       # each year from the latest 10-K that reports it
        if w <= y:
            for z, (e, rv, sh) in TAB[w].items():
                assert z not in val or (val[z][:2] == (e, round(rv / 1e3, 6)) and round(val[z][2]) == sh), (y, z, val[z], e, rv, sh)
                val[z] = (e, round(rv / 1e3, 6), sh, VSRC[w])
    val = {z: val[z] for z in range(y - 9, y + 1)}
    eps, rev, sh, es = ({str(z): v[i] for z, v in val.items()} for i in range(4))
    x = IS[y]
    share = re.search(rf"Our Analog segment’s revenue in {y} was about \d+(?: percent|%) of this fragmented market, (?:which is )?the leading position", load(s2))
    if not share:           # the 10-K for 2020 gives no share of the market
        share = re.search(rf"Our Analog segment generated \$[\d.]+ billion of revenue in {y}", load(s2))
    comp = re.search(r"we face significant global competition from dozens of large and small companies(?: in each of those markets)?, including both broad-based suppliers and niche suppliers", load(s2))
    share, comp = check(s2, share[0]), check(s2, comp[0])
    cyc = [need(s2, CYC[y])]
    ds, ddoc, dq, rate = DIVQ[y]
    need(ds, dq), need(s, AUTH[y])
    assert nums(s, "Cash dividends declared per common share", 5, after=SEL2)[0] == YRD[y][0] == round(YRD[y][1], 2), (y, "the year's dividends are three quarters at the old rate and one at the new")
    check(s, re.search(r"Common Stock, par value \$1\.00 \|(?: TXN \|)? The (?:NASDAQ|Nasdaq) Global Select Market", load(s))[0])
    lab = {v_: f"FY{z} 10-K" for z, v_ in VSRC.items()} | {"TI83": "FY2012 10-K", "TI97": "FY2013 10-K", "TI104": "FY2014 10-K", "TI110": "FY2015 10-K", "TI115": "FY2016 10-K"}
    seg = [(n, *k(s, n, 5, after="Revenue by segment:")[:2]) for n in ("Analog", "Embedded Processing", "Other")]
    assert (sum(z[1] for z in seg), sum(z[2] for z in seg)) == (x["rev"], x["revp"]), (y, seg)
    VINT.append({
        "published": PUB[s], "sources": list(dict.fromkeys([s, ds] + list(es.values()))), "fy_label": f, "kind": "CYCLICAL",
        "why": f"'{share}'. CYCLICAL on its own words: " + "; ".join(f"'{z}'" for z in cyc) + f". '{comp}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31"},
        "normalization": ("diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items())
                          + "".join(f"; FY{z % 100:02d}: {ONE[z]}" for z in ONE if y - 10 < z <= y)
                          + "; no figure for a full year's EPS without such items is published"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{f} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"cash flows from operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter ({ddoc})",
        "cash_return_text": f"dividend of ${rate:.2f} a quarter: '{dq}' ({ddoc}); on share repurchases: '{AUTH[y]}' ({doc})",
        "business_line": "analog and embedded processing semiconductors",
        "groups": [[n, round(a / 1e3, 6), r1(pct(b, a))] for n, a, b in sorted(seg, key=lambda z: -z[1])], "groups_basis": f"{f} revenue by segment ({doc})",
        "company": "Texas Instruments Incorporated", "exchange": "Nasdaq", "symbol": "TXN", "pe_window_start": "2003-01-01", "theme_reads": themes(y)})
# the last vintage of 2017 is current until the FY2017 10-K, that one until the FY2018 10-K, the FY2018 one on the first dates of 2020 and the FY2019 one on 2020-10-21
assert PUB[VSRC[2018]] < "2020-01-01" < PUB[VSRC[2019]] < "2020-10-21" < PUB[VSRC[2020]]

# ── the outlooks: one range a quarter, in the release; one 8-K gives a quarter's revenue before its release ──
GUIDES = []
MORE = {
    "TI120": ("which includes an estimated $30 million discrete tax benefit", "the recently passed tax reform act will reduce our annual operating tax rate from 31 percent in 2017 to an ongoing rate of 18 percent starting in 2019", "In 2018, our annual operating tax rate will be 23 percent",),
    "TI122": ("which includes an estimated $10 million discrete tax benefit", "We now expect our ongoing annual operating tax rate to be about 16 percent starting in 2019 and 20 percent in 2018, lower than our previous expectations of 18 percent and 23 percent, respectively",),
    "TI124": ("which includes an estimated $10 million discrete tax benefit", "We continue to expect our ongoing annual operating tax rate to be about 20 percent in 2018 and 16 percent starting in 2019",),
    "TI126": ("We continue to expect our ongoing annual operating tax rate to be about 20 percent in 2018 and about 16 percent starting in 2019",),
    "TI127": ("which includes an estimated $20 million discrete tax benefit", "For 2019, TI’s annual operating tax rate is expected to be about 16 percent",),
    "TI129": ("which includes an estimated $10 million discrete tax benefit", "We continue to expect our annual operating tax rate to be about 16% in 2019",),
    "TI130": ("which includes an estimated $10 million discrete tax benefit", "We continue to expect our annual operating tax rate to be about 16% in 2019",),
    "TI132": ("which includes an estimated $5 million discrete tax benefit", "We continue to expect our annual operating tax rate to be about 16% in 2019",),
    "TI133": ("which includes an estimated $20 million discrete tax benefit", "We continue to expect our 2020 annual operating tax rate to be about 15%",),
    "TI135": ("which includes an estimated $10 million discrete tax benefit", "With a COVID-19 recession likely upon us, and with reduced visibility of customer demand, we are using the 2008 financial crisis to model our second quarter outlook. To reflect the increased uncertainty, we have expanded the range of our guidance", "We expect our annual operating tax rate to be about 14% in 2020",),
    "TI139": ("We continue to expect our 2021 annual operating tax rate to be about 14%",),
    "TI141": ("We continue to expect our 2021 annual operating tax rate to be about 14%",),
    "TI142": ("We continue to expect our 2021 annual operating tax rate to be about 14%",),
    "TI145": ("We continue to expect our 2021 annual operating tax rate to be about 14%",),
}
WORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
for p in PR:
    s = p["source"]
    n, y = p["q"] % 4 + 1, p["fy"] + (p["q"] == 4)
    m = re.search(r"TI[’'](?:s) (?:(?P<a>\w+)[- ]quarter )?outlook (?:for the (?P<b>\w+) quarter(?: of (?P<y>\d{4}))? )?is for (?P<rev>revenue in the range of \$(?P<lo>[\d.]+) billion to \$(?P<hi>[\d.]+) billion),? and "
                  r"(?P<eps>earnings per share between \$[\d.]+ and \$[\d.]*\d)", load(s))
    assert m and (m["a"] or m["b"]) == WORD[n] and (m["y"] or str(y)) == str(y), (s, m)
    lv = [round(float(m[z]) * 1000) for z in ("lo", "hi")]
    base = Q[f"Q{n} FY{(y - 1) % 100:02d}"]
    more = "".join(f"; '{need(s, z)}'" for z in MORE.get(s, ()))
    GUIDES.append({"fy": y, "published": PUB[s], "source": s, "doc": f"{p['quarter']} release", "quarter": f"Q{n} FY{y % 100:02d}", "level_stated": True, "level_m": lv,
                   "prior_label": f"Q{n} FY{(y - 1) % 100:02d}", "prior_sales_m": base["sales"], "prior_source": base["source"],
                   "yoy_pct": [r1(pct(base["sales"], z)) for z in lv], "quote": check(s, m["rev"]), "display": f"'{check(s, m['eps'])}'{more}"})
# the 8-K of July 17, 2018 (a change of chief executive): the quarter's revenue as one figure, against the outlook of April
E = "TI123"
q_, b_ = need(E, "second-quarter revenue of $4.02 billion"), Q["Q2 FY17"]
assert need(E, "On July 17, 2018, Texas Instruments Incorporated reported " + q_ + ", up 9 percent from the same quarter a year ago") and round(pct(b_["sales"], 4020)) == 9
assert (round(Q["Q2 FY18"]["sales"], -1), Q["Q2 FY18"]["eps"]) == (4020, 1.40)
GUIDES.append({"fy": 2018, "published": PUB[E], "source": E, "doc": "8-K of July 17, 2018, the quarter's result a week before its statements", "quarter": "Q2 FY18", "level_stated": True,
               "level_m": [4020, 4020], "prior_label": "Q2 FY17", "prior_sales_m": b_["sales"], "prior_source": b_["source"], "yoy_pct": [r1(pct(b_["sales"], 4020))] * 2, "quote": q_,
               "display": f"'{need(E, 'earnings per share (EPS) of $1.40')}'; '{need(E, 'EPS includes 3 cents in tax-related benefits not in the Company’s original guidance')}'"})
GUIDES.sort(key=lambda g: g["published"])

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB[s], "source": s, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{need(s, q_)}'"} for s, rate, q_ in (
    ("TI120", 0.62, "Cash dividends declared per common share | .62 | .50"), *((Q4S[y], r_, q_) for y, (q_, r_) in DROW.items()))]
NOTES = [
    nt("TI125", "buyback", "on September 20, 2018 the board ", "authorized the company to repurchase an additional $12 billion of its common stock over time"),
    nt("TI125", "dividend", PLAN, "today said it will raise its quarterly cash dividend by 24 percent, from $0.62 per share to $0.77, or $3.08 annualized"),
    nt("TI131", "dividend", PLAN, "today said it will raise its quarterly cash dividend by 17%, from $0.77 per share to $0.90, or $3.60 annualized"),
    nt("TI137", "dividend", PLAN, "today said it will raise its quarterly cash dividend 13%, from $0.90 per share to $1.02, or $4.08 annualized"),
    nt("TI143", "action", "", "On June 30, 2021, we announced that we signed an agreement to acquire Micron Technology’s 300-millimeter semiconductor factory in Lehi, Utah, for cash consideration of $900 million"),
    nt("TI144", "dividend", PLAN, "today said it will raise its quarterly cash dividend 13%, from $1.02 per share to $1.15, or $4.60 annualized"),
    nt("TI146", "action", "", "In October 2021, we completed our acquisition of Micron Technology’s 300-millimeter semiconductor factory in Lehi, Utah, for cash consideration of about $900 million")]
for s in ('TI125', 'TI131', 'TI137', 'TI144'):
    assert re.search("(?i)contingent upon formal declaration by the board of directors", load(s)), s

# ── prices: the 10-K for 2017's quarterly ranges of closing prices against Yahoo's closes, then the average price paid in each month of the 10-Ks' fourth-quarter tables ──
PC = []
s, CP = VSRC[2017], r"(?i:common stock prices and dividends) TI common stock is listed"
for yy in (2017, 2016):
    hi, lo = nums(s, rf"{yy} \| High", 4, after=CP), nums(s, "Low", 4, after=CP + rf".*?{yy} \| High")
    for i in range(4):
        c = [PX[z][2] for z in DAYS if z[:4] == str(yy) and (int(z[5:7]) - 1) // 3 == i]
        PC += [(s, yy, i + 1, max(c) / hi[i] - 1), (s, yy, i + 1, min(c) / lo[i] - 1)]
print(f"price checks: {len(PC)} quarterly highs and lows; largest difference {max(abs(x[3]) for x in PC) * 100:.2f}%", [x for x in PC if abs(x[3]) > 0.005])
AV = 0
for y, s in VSRC.items():
    for mo, name in ((10, "October"), (11, "November"), (12, "December")):
        m = re.search(rf"{name} 1, {y} through {name} \d\d, {y} \| [\d,]+ \| ([\d.]+) \|", load(s))
        c = [PX[z] for z in DAYS if z[:7] == f"{y}-{mo}"]
        assert min(x[1] for x in c) <= float(m[1]) <= max(x[0] for x in c), (y, name, m[1])
        AV += 1
print(f"price checks: {AV} average prices paid in a month, each inside that month's range")

for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES), ("dividends", DIVIDENDS)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new), key
    assert [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(NEW)} new sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes, {len(DIVIDENDS)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
