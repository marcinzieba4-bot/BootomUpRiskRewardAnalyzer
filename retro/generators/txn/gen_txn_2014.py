#!/usr/bin/env python3
"""
Extend retro/facts/TXN.json (Texas Instruments Incorporated, Nasdaq: TXN, CIK 97476) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "TXN 2014-2017"). The constants, readers and helpers are those of gen_txn.py and gen_txn_2010.py, taken from their sources.

    python3 retro/tools/edgar.py index 97476 DIR
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2013-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/txn/gen_txn_2014.py DIR       # -> retro/facts/TXN.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_txn_2010.py writes. To rebuild from
nothing, run gen_txn.py, gen_txn_2010.py, then this file. Asserted: revenue less every cost line equals operating profit in each statement; the printed
gross margins; each year-ago column against that quarter's own release (but for the costs, tax and shares of 2016 that the 2017 releases restate under two
new accounting rules); the quarters add to the year within $3M of rounding; each Q4 release against the 10-K after it; the segments add to revenue; no
year's listed one-off items reach half of its net income; the growth that a release states for the middle of its outlook; the 10-Ks' quarterly price
ranges against Yahoo's. Only filings dated to 2017-12-31 are read.

Quarter figures. The releases print two columns from Q1 2014, so the quarter before comes from its own release. No release prints an operating profit
without one-off items, so margins are as reported on both sides. One prints an EPS without two items (Q4 2014, $0.69), to compare it with its own
outlook: it is a note. The words quoted from a release are its chief executive's first comment, at most two sentences, picked by position and not by content.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_one, _two = (open(os.path.join(HERE, x), encoding="utf-8").read() for x in ("gen_txn.py", "gen_txn_2010.py"))
_part = lambda t, a, b: t[t.index(a):t.index(b, t.index(a))]
_run = lambda t, a, b, what: exec(compile(_part(t, a, b), what, "exec"), globals())
_run(_one, "import datetime as dt", "SOURCES = {}\n", "gen_txn.py (constants, sources, readers, prices)")
_run(_one, "pct = lambda a, b", "# ── rule T", "gen_txn.py (helpers)")
_run(_one, "REV_L, COR_L, GP_OI = ", "FIVE = {", "gen_txn.py (labels)")
_run(_one, "NEXT = {1:", "NOGAAP = ", "gen_txn.py (headings)")
_run(_two, "R8, MID, AN = ", "# ── the 2008-2009 sheet ──", "gen_txn_2010.py (sources)")
_run(_two, 'RS_L = r"', "END = {", "gen_txn_2010.py (labels)")
_run(_two, "def opt(", "def lines(", "gen_txn_2010.py (optional lines)")
_run(_two, "def items(", "def add_print(", "gen_txn_2010.py (one-off lines)")
_run(_two, "PT_L, TX_L = ", "SEL5, IS = ", "gen_txn_2010.py (tax labels)")
_run(_two, "def annual(", "for y, (s, _) in VSRC", "gen_txn_2010.py (annual statements)")
_run(_two, "ONE = {2009", "assert [(x[", "gen_txn_2010.py (one-off items by year)")
_run(_two, "nt = lambda s, topic", "PLAN = ", "gen_txn_2010.py (notes)")
_run(_two, "PLAN = ", "NOTES = [", "gen_txn_2010.py (planned dividends)")
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "c1f205bd6dfc3fec02f54316ee59f3387fc2f77267bea5397ac1141aff0d020a"
OLD_SRC = dict(SRC)
NEW = {
    "TI96": ("0000097476-14-000004", REL, f"Q4 and full-year 2013 {R8}", "the Q4 2013 print, the 2013 figures and the Q1 2014 outlook; the quarterly dividend of $0.30 declared"),
    "TI97": ("0000097476-14-000007", AR, f"2013 {AN}", "the 2013 history vintage"),
    "TI98": ("0000097476-14-000007", K10, "2013 Form 10-K", "the business and industry sentences; the repurchase authorization; the exchange"),
    "TI99": ("0000097476-14-000013", REL, f"Q1 2014 {R8}", "the Q1 2014 print and the Q2 2014 outlook"),
    "TI100": ("0001193125-14-274292", REL, f"Q2 2014 {R8}", "the Q2 2014 print and the Q3 2014 outlook"),
    "TI101": ("0000097476-14-000031", REL, "Form 8-K of September 23, 2014", "a dividend of $0.34 planned"),
    "TI102": ("0001193125-14-376373", REL, f"Q3 2014 {R8}", "the Q3 2014 print and the Q4 2014 outlook"),
    "TI103": ("0001193125-15-020432", REL, f"Q4 and full-year 2014 {R8}", "the Q4 2014 print, the 2014 figures and the Q1 2015 outlook; the quarterly dividend of $0.34 declared"),
    "TI104": ("0000097476-15-000003", K10, "2014 Form 10-K", "the 2014 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI105": ("0001564590-15-002770", REL, f"Q1 2015 {R8}", "the Q1 2015 print and the Q2 2015 outlook"),
    "TI106": ("0001564590-15-005579", REL, f"Q2 2015 {R8}", "the Q2 2015 print and the Q3 2015 outlook"),
    "TI107": ("0001564590-15-008038", REL, "Form 8-K of September 18, 2015", "a further $7.5 billion of repurchases authorized; a dividend of $0.38 planned"),
    "TI108": ("0001564590-15-008524", REL, f"Q3 2015 {R8}", "the Q3 2015 print and the Q4 2015 outlook"),
    "TI109": ("0001564590-16-012036", REL, f"Q4 and full-year 2015 {R8}", "the Q4 2015 print, the 2015 figures and the Q1 2016 outlook; the quarterly dividend of $0.38 declared"),
    "TI110": ("0001564590-16-013126", K10, "2015 Form 10-K", "the 2015 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI111": ("0001564590-16-016781", REL, f"Q1 2016 {R8}", "the Q1 2016 print and the Q2 2016 outlook"),
    "TI112": ("0001564590-16-021402", REL, f"Q2 2016 {R8}", "the Q2 2016 print and the Q3 2016 outlook"),
    "TI113": ("0001564590-16-026227", REL, f"Q3 2016 {R8}", "the Q3 2016 print and the Q4 2016 outlook; the quarterly dividend of $0.50 declared"),
    "TI114": ("0001564590-17-000557", REL, f"Q4 and full-year 2016 {R8}", "the Q4 2016 print, the 2016 figures and the Q1 2017 outlook"),
    "TI115": ("0001564590-17-002142", K10, "2016 Form 10-K", "the 2016 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI116": ("0001564590-17-007157", REL, f"Q1 2017 {R8}", "the Q1 2017 print and the Q2 2017 outlook"),
    "TI117": ("0001564590-17-013942", REL, f"Q2 2017 {R8}", "the Q2 2017 print and the Q3 2017 outlook"),
    "TI118": ("0001564590-17-018928", REL, "Form 8-K of September 21, 2017", "a further $6.0 billion of repurchases authorized; a dividend of $0.62 planned"),
    "TI119": ("0001564590-17-019876", REL, f"Q3 2017 {R8}", "the Q3 2017 print and the Q4 2017 outlook"),
}
SRC.update(NEW)

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in ("history_vintages", "prints", "guides", "notes", "dividends", "events", "company_names", "exchanges"):
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2013 fact differs from gen_txn_2010.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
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
END = {f"Q{n} FY{y % 100:02d}": f"{y}-{md}" for y in range(2012, 2018) for n, md in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31"))}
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
    a = re.search(r"\d ?Q\d\d \| \d ?Q\d\d \| Change", t).end()
    for x in ("Analog", "Embedded Processing", "Other"):
        m = re.compile(rf"{x}: Revenue \| ([\d,]+) \| ([\d,]+) \| [–-]?\d+%").search(t, a)
        assert m, (s, x)
        check(s, m[0])
        v = [int(z.replace(",", "")) for z in m.groups()]
        out.append(f"{x} {mil(v[0])} against {mil(v[1])}")
        sm = [sm[0] + v[0], sm[1] + v[1]]
    assert sm == tot, (s, sm, tot)
    return "revenue by product line: " + ", ".join(out)


def comment(s):
    """The chief executive's first comment in a release: its first two sentences."""
    m = re.search(r"made the following comments: \S+ \| “(.*?)(?=”| \S \| “)", load(s))
    return check(s, " ".join(re.split(r"(?<=\.) (?=[A-Z])", m[1])[:2]).rstrip("."))


# the quarters of 2012 and 2013 that the first year-ago columns repeat, from their own releases (sources of the 2008-2013 sheet)
for q, s, n in (("Q4 FY12", "TI82", 5), ("Q1 FY13", "TI87", 3), ("Q2 FY13", "TI91", 3), ("Q3 FY13", "TI94", 3)):
    Q[q] = dict(lines(s, 0, n, 3), source=s)
    p0 = next(p for p in sheet["prints"] if p["quarter"] == q)
    assert (p0["raw"]["sales_m"], p0["raw"]["op_income_m"], p0["raw"]["inventory_m"], p0["eps_gaap"]) == (Q[q]["sales"], Q[q]["oi"], Q[q]["inv"], Q[q]["eps"]), q
CHECK.clear()
ASU = "the fourth-quarter 2016 early adoption of ASU 2016-09 related to stock-based compensation, and (2) the first-quarter 2017 early adoption of ASU 2017-07 related to the reclassification of certain pension and other retiree benefit costs to OI&E"


def add_print(q, s, note=None, eps_more=""):
    n, y = int(q[1]), 2000 + int(q[-2:])
    first = s == "TI96"                                     # the last release with a column for the quarter before
    cols, bs = (5, 3) if first else (4 if n == 4 else 2, 2)
    e = dt.date.fromisoformat(END[q])
    if first:
        need(s, "Dec. 31, 2013 | Dec. 31, 2012 | Sept. 30, 2013 | Dec. 31, 2013 | Dec. 31, 2012 Revenue | 3,028")
    else:
        assert re.search(IS_ + r".{0,140}?" + MNAME[e.month] + (r"\| " + MNAME[12] if n == 4 else "") + " ?" + " \\| ".join([f"{y} \\| {y - 1}"] * (cols // 2)) + " Revenue", load(s)), q
        assert re.search(BS + r".{0,80}?" + MNAME[e.month] + rf"{y} \| (?:{MNAME[e.month]})?{y - 1} ", load(s)), (q, "balance sheet")
    me, old = (lines(s, i, cols, bs) for i in range(2))
    lab, before = f"Q{n} FY{(y - 1) % 100:02d}", f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"
    diff = {x for x in old if Q[lab][x] != old[x]}
    if y == 2017:           # two new accounting rules: the year-ago costs, tax and shares are restated, its revenue and inventories are not
        need(s, ASU)
        assert {"cor", "gp", "oi", "eps"} <= diff <= {"cor", "gp", "rd", "sga", "oi", "eps", "shares"}, (q, lab, diff)
    else:
        assert not diff, (q, lab, {x: (Q[lab][x], old[x]) for x in diff})
    if first:
        prev = lines(s, 2, cols, bs)
        assert all(Q[before][x] == prev[x] for x in prev), (q, before)
    prev_sales = Q[before]["sales"]
    t = load(s)
    gmq = re.search(r"[Gg]ross margin (?:of|was) ([\d.]+) percent", t)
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
               "eps_note": f"diluted EPS {usd(me['eps'])}, against {usd(old['eps'])} a year earlier" + (", restated" if y == 2017 else "") + eps_more,
               "margin_note": "margins as reported" + (f", {it} included" if it else "") + (f"; the year-ago operating profit includes {it0}" if it0 else "")
                              + ("; the year-ago costs are as the release restates them under two new accounting rules, on share awards and pension costs" if y == 2017 else ""),
               "sales_note": f"{mil(me['sales'])} against {mil(old['sales'])} a year earlier and {mil(prev_sales)} the quarter before",
               "diluted_shares_m": float(me["shares"]), "shares_note": None, "cash_text": f"cash and short-term investments of {mil(sum(cash))}",
               "debt_note": f"debt of {mil(debt)}", "activity_note": f"orders: no figure in the release; {seg}",
               "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"'{need(s, note)}'" if note else None, "outlook": comment(s)})


need("TI103", "Earnings per common share, excluding two items (non-GAAP) | 0.69")
for a in (
        ("Q4 FY13", "TI96", "Results include charges of $49 million, which reduced earnings by 3 cents per share, for a restructuring action that was not included in the company’s prior guidance"),
        ("Q1 FY14", "TI99", "Results include a gain of $37 million, which was not included in the company’s prior outlook and increased earnings by 2 cents per share, for sales of a site and other assets associated with previously announced restructuring actions"),
        ("Q2 FY14", "TI100"), ("Q3 FY14", "TI102"),
        ("Q4 FY14", "TI103", "Earnings per share for the fourth quarter of 2014 included two items that were not in our guidance for the quarter: a 5-cent benefit for the reinstatement in December 2014 of the federal research tax credit and a 2-cent benefit from gains on sales of assets",
         "; the release's $0.69 'excluding two items' compares the quarter with its own outlook and is not used"),
        ("Q1 FY15", "TI105"), ("Q2 FY15", "TI106"), ("Q3 FY15", "TI108"),
        ("Q4 FY15", "TI109", "Earnings per share included 9 cents for two items that were not in the company’s prior guidance for the quarter"),
        ("Q1 FY16", "TI111"), ("Q2 FY16", "TI112"), ("Q3 FY16", "TI113"),
        ("Q4 FY16", "TI114", "earnings per share for fourth-quarter 2016 include a 14-cent benefit for items not in the company’s prior outlook: a 14-cent benefit for several intellectual property agreements, a 1-cent tax benefit related to the adoption of an accounting standard for stock compensation and a 1-cent restructuring charge"),
        ("Q1 FY17", "TI116", "Earnings per share include an 8-cent discrete tax benefit not in the company’s original guidance"),
        ("Q2 FY17", "TI117"), ("Q3 FY17", "TI119", "Earnings per share include a 2-cent discrete tax benefit not in the company's original guidance")):
    add_print(*a)

# ── full years: the vintages and the Q4 releases ──
VSRC = {2013: ("TI97", "TI98"), 2014: ("TI104",) * 2, 2015: ("TI110",) * 2, 2016: ("TI115",) * 2}
Q4S = {2013: "TI96", 2014: "TI103", 2015: "TI109", 2016: "TI114"}
STMT = r"Consolidated Statements of Income \| (?:2013 \| 2012|2014 \| 2013|For Years Ended)"
SEL2 = {2013: r"Summary of Selected Financial Data \| 2013", 2014: "Income statement data", 2015: "Income statement data", 2016: "Income statement data"}
EPS5, SH5 = r"Diluted (?:earnings per common share|EPS)(?: \(c\))?", r"Average (?:dilutive potential common|diluted) shares outstanding(?: during year)?, in millions(?: \(c\))?"
TAB, IS = {}, {}
for y, (s, _) in VSRC.items():
    e, rv, sh = nums(s, EPS5, 5, after=SEL2[y]), k(s, REV_L, 5, after=SEL2[y]), k(s, SH5, 5, after=SEL2[y])
    TAB[y] = {y - i: (e[i], rv[i], float(sh[i])) for i in range(5)}
    v = annual(s, 3, STMT)
    ni = k(s, "Net income", 3, after=STMT)[0]
    ocf, cx = k(s, "Cash flows from operating activities", 3, after=STMT)[0], -k(s, "Capital expenditures", 3, after=STMT)[0]
    IS[y] = dict(rev=v["rev"][0], revp=v["rev"][1], gp=v["rev"][0] - v["cor"][0], oi=v["oi"][0], pt=v["pt"][0], tax=v["tax"][0], ni=ni, ocf=ocf, capex=cx, restr=v["restr"][0], acq=v["acq"][0])
    assert IS[y]["pt"] - IS[y]["tax"] == ni and rv[:3] == v["rev"] and cx > 0, y
    assert max(abs(IS[y]["restr"]), IS[y]["acq"], abs(IS[y]["restr"] + IS[y]["acq"])) < ni / 2, (y, "one-off items approach the year's net income: test the year")
    assert 0 <= ni / sh[0] - e[0] < 0.045, (y, "EPS")
    for z in range(y - 4, y + 1):       # no 10-K of the range restates an earlier year's EPS or revenue
        for w in TAB:
            assert z not in TAB[w] or TAB[w][z] == TAB[y][z], (y, z)

FYA = {}
for y, s in Q4S.items():
    n, i = (5, 3) if y == 2013 else (4, 2)
    x = lines(s, i, n, 0)
    x.update(pt=k(s, PT_L, n, after=IS_)[i], tax=k(s, TX_L, n, after=IS_)[i], revp=k(s, REV_L, n, after=IS_)[i + 1])
    assert (x["sales"], x["revp"], x["gp"], x["oi"], x["pt"], x["tax"], x["restr"], x["acq"]) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "restr", "acq")), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (TAB[y][y][0], TAB[y][y][2]), (y, x)
    for z in ("sales", "cor", "oi", "gp", "rd", "sga", "restr", "acq"):
        assert sum(Q[f"Q{j} FY{y % 100:02d}"][z] for j in (1, 2, 3, 4)) - x[z] in range(-3, 4), (y, z)      # rounding: at most $3M
    FYA[y] = x
    ONE[y] = f"{items(x)} included"
ONE[2016] += ", and other income of $211M, with several intellectual property agreements worth $0.14 a share in the fourth quarter"
assert k("TI114", r"Other income \(expense\), net \(OI&E\)", 4, after=IS_)[2] == 211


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

CYC = {2013: ("Cyclicality in the Semiconductor Market May Affect Our Performance", "The semiconductor market historically has been cyclical and subject to significant and often rapid increases and decreases in product demand"),
       2014: ("Cyclicality in the semiconductor market may affect our performance", "The semiconductor market historically has been cyclical and subject to significant and often rapid increases and decreases in product demand"),
       2015: ("Cyclicality in the semiconductor market may affect our performance", "The cyclical nature of the semiconductor market may lead to significant and often rapid increases and decreases in product demand"),
       2016: ("The cyclical nature of the semiconductor market may lead to significant and often rapid increases and decreases in product demand",)}
DIVQ = {2013: ("During 2013, the quarterly dividend increased from $0.21 to $0.30 per share, resulting in an annualized dividend payment of $1.20 per share", 0.30),
        2014: ("During 2014, the quarterly dividend increased from $0.30 to $0.34 per share, resulting in an annualized dividend payment of $1.36 per share", 0.34),
        2015: ("During 2015, the quarterly dividend increased from $0.34 to $0.38 per share, resulting in an annualized dividend payment of $1.52 per share", 0.38),
        2016: ("During 2016, the quarterly dividend increased to $0.50 from $0.38 per share, resulting in an annualized dividend payment of $2.00 per share", 0.50)}
AUTH = {y: f"As of December 31, {y}, ${left} billion of stock repurchase authorizations remain, and no expiration date has been specified" for y, left in ((2013, "6.0"), (2014, "3.17"), (2015, "7.93"), (2016, "5.80"))}
CHIP = "TI sells chips to the makers of electronic equipment"
USES = {2014: ("Smart grid and energy", "Hybrid/electric vehicle and powertrain"), 2015: ("Grid infrastructure", "Hybrid/electric vehicle and powertrain"), 2016: ("Grid infrastructure", "Hybrid/electric vehicle and powertrain")}


def themes(y):
    """The registry's themes that go live while the vintage is current, or before, read on the 10-K's own words."""
    doc, has = f"FY{y} 10-K", lambda w: sum(len(re.findall(w, load(s), re.I)) for s in set(VSRC[y]))
    assert not has(r"e-?commerce|electronic commerce") and not has("streaming") and not has(r"\bcoal\b|crude oil|natural gas|oil and gas"), y
    assert has(r"\bcloud\b") == (2 if y == 2015 else 0), (y, has(r"\bcloud\b"))
    cloud = f"does not apply: the {doc} does not contain the word 'cloud', and TI sells the chips inside such equipment, none of the products in that scope"
    if y == 2015:
        need(VSRC[y][0], "Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement")
        cloud = f"does not apply: the {doc} uses the word 'cloud' only in the title and text of an accounting rule, and TI sells the chips inside such equipment, none of the products in that scope"
    out = {"CLOUD": cloud, "ECOMMERCE": f"does not apply: the {doc} does not contain the word 'e-commerce'; {CHIP} and runs no shops"}
    if y > 2013:
        for u in USES[y]:
            need(VSRC[y][0], u)
        out["STREAMING"] = f"does not apply: the {doc} does not contain the word 'streaming'; {CHIP} and owns no networks"
        out["ENERGY_TRANSITION"] = f"does not apply: the {doc} names no oil, gas or coal business, and it names '{USES[y][0]}' and '{USES[y][1]}' among the uses of its chips"
    return out


VINT = []
last = sheet["history_vintages"][-1]
for y in IS:
    s, s2 = VSRC[y]
    doc, f = f"FY{y} 10-K", f"FY{y % 100:02d}"
    val = {int(z): (last["eps_normalized"][z], last["revenue_usd_b"][z], last["diluted_shares_m"][z], last["eps_sources"][z]) for z in last["eps_normalized"]}
    for w in TAB:                       # each year from the latest 10-K that reports it
        if w <= y:
            for z, (e, rv, sh) in TAB[w].items():
                assert z not in val or (val[z][:2] == (e, round(rv / 1e3, 6)) and round(val[z][2]) == sh), (y, z, val[z], e, rv, sh)
                val[z] = (e, round(rv / 1e3, 6), sh, VSRC[w][0])
    val = {z: val[z] for z in range(y - 9, y + 1)}
    eps, rev, sh, es = ({str(z): v[i] for z, v in val.items()} for i in range(4))
    x = IS[y]
    share = re.search(rf"Our Analog segment’s revenue in {y} was (?:\$[\d.]+ billion, or )?(?:about )?\d+ percent of this fragmented market, the leading position", load(s2))
    comp = re.search(r"we face significant global competition from dozens of large and small companies(?: in each of those markets)?, including both broad-based suppliers and niche suppliers", load(s2))
    share, comp = check(s2, share[0]), check(s2, comp[0])
    cyc = [need(s2, z) for z in CYC[y]]
    dq, rate = DIVQ[y]
    need(s, dq), need(s, AUTH[y])
    need(s2, "Common Stock, par value $1.00 | The NASDAQ Global Select Market")
    lab = {VSRC[z][0]: f"FY{z} 10-K" for z in VSRC} | {"TI32": "FY2008 10-K", "TI44": "FY2009 10-K", "TI56": "FY2010 10-K", "TI71": "FY2011 10-K", "TI83": "FY2012 10-K"}
    if y == 2013:
        rows = [[int(z.replace(",", "")) for z in need(s, r).split(" | ")[1:]] for r in ("2013 | 7,194 | 2,450 | 2,561 | 12,205", "2012 | 6,998 | 2,257 | 3,570 | 12,825")]
        seg = [(n, a, b) for n, a, b in zip(("Analog", "Embedded Processing", "Other"), *rows)]
    else:
        seg = [(n, *k(s, n, 5, after="Revenue by segment:")[:2]) for n in ("Analog", "Embedded Processing", "Other")]
    assert (sum(z[1] for z in seg), sum(z[2] for z in seg)) == (x["rev"], x["revp"]), (y, seg)
    VINT.append({
        "published": PUB[s], "sources": list(dict.fromkeys([s, s2] + list(es.values()))), "fy_label": f, "kind": "CYCLICAL",
        "why": f"'{share}'. CYCLICAL on its own words: " + "; ".join(f"'{z}'" for z in cyc) + f". '{comp}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31"},
        "normalization": ("diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items())
                          + "; FY08: restructuring charges of $254M included" + "".join(f"; FY{z % 100:02d}: {ONE[z]}" for z in ONE if z <= y)
                          + "; no figure for a full year's EPS without such items is published"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{f} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": f"cash flows from operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter ({doc})",
        "cash_return_text": f"dividend of ${rate:.2f} a quarter: '{dq}' ({doc}); on share repurchases: '{AUTH[y]}' ({doc})",
        "business_line": "analog and embedded processing semiconductors",
        "groups": [[n, round(a / 1e3, 6), r1(pct(b, a))] for n, a, b in sorted(seg, key=lambda z: -z[1])], "groups_basis": f"{f} revenue by segment ({doc})",
        "company": "Texas Instruments Incorporated", "exchange": "Nasdaq", "symbol": "TXN", "pe_window_start": "2003-01-01", "theme_reads": themes(y)})
# the last vintage of 2013 is current until the FY2013 10-K, before any theme but CLOUD is live
assert PUB["TI97"] < "2015-01-01" and set(last["theme_reads"]) == {"CLOUD"}

# ── the outlooks: one range a quarter, in the release; no 8-K of the range narrows one ──
GUIDES = []
MORE = {"TI96": "The charges are expected to be about $80 million, of which $49 million was included in the fourth quarter of 2013 and about $30 million will be included in the first quarter of 2014", "TI99": "The midpoint of the revenue range would represent 7 percent year-over-year growth, or 13 percent excluding legacy wireless revenue",
        "TI103": "The annual effective tax rate for 2015 is expected to be about 30 percent, which does not assume the reinstatement of the R&D tax credit",
        "TI105": "Our estimates assume continuing weakness in our communications equipment and personal electronics markets, particularly for wireless infrastructure equipment and PCs, respectively",
        "TI106": "our market in total is expected to be weaker year over year in the third quarter than it was in the second",
        "TI109": "This outlook includes about a $150 million decline in revenue from a year ago within a sector of the personal electronics market",
        "TI114": "which includes a 4-cent estimated tax benefit related to the new accounting standard for stock compensation",
        "TI116": "which includes an estimated $30 million discrete tax benefit", "TI117": "which includes an estimated $20 million discrete tax benefit", "TI119": "which includes an estimated $20 million discrete tax benefit"}
WORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
for p in PR:
    s = p["source"]
    n, y = p["q"] % 4 + 1, p["fy"] + (p["q"] == 4)
    m = re.search(r"TI’s (?:(?P<a>\w+)-quarter )?outlook (?:for the (?P<b>\w+) quarter(?: of (?P<y>\d{4}))? )?is for (?P<rev>revenue in the range of \$(?P<lo>[\d.]+) billion to \$(?P<hi>[\d.]+) billion),? and "
                  r"(?P<eps>earnings per share between \$?[\d.]+ and \$?[\d.]*\d(?: cents)?)", load(s))
    assert m and (m["a"] or m["b"] or WORD[n]) == WORD[n] and (m["y"] or str(y)) == str(y), (s, m)
    if not (m["a"] or m["b"]):
        need(s, "in the third quarter than it was in the second. Consistent with this view, TI’s outlook is for")
    lv = [round(float(m[z]) * 1000) for z in ("lo", "hi")]
    base = Q[f"Q{n} FY{(y - 1) % 100:02d}"]
    mid = re.search(r"(?:The midpoint of the revenue range would represent|At the midpoint of our range, revenue would increase) (\d+) percent", load(s))
    if mid:
        assert round(pct(base["sales"], sum(lv) / 2)) == int(mid[1]), (s, mid[0])
    more = MORE.get(s)
    GUIDES.append({"fy": y, "published": PUB[s], "source": s, "doc": f"{p['quarter']} release", "quarter": f"Q{n} FY{y % 100:02d}", "level_stated": True, "level_m": lv,
                   "prior_label": f"Q{n} FY{(y - 1) % 100:02d}", "prior_sales_m": base["sales"], "prior_source": base["source"],
                   "yoy_pct": [r1(pct(base["sales"], z)) for z in lv], "quote": check(s, m["rev"]), "display": f"'{check(s, m['eps'])}'" + (f"; '{need(s, more)}'" if more else "")})

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB[s], "source": s, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{need(s, q_)}'"} for s, rate, q_ in (
    ("TI96", 0.30, "Cash dividends declared per share of common stock | .30 | .21 | .28"),
    ("TI103", 0.34, "Cash dividends declared per common share | .34 | .30"),
    ("TI109", 0.38, "Cash dividends declared per common share | .38 | .34"),
    ("TI113", 0.50, "The quarterly dividend was declared and will be payable November 21, 2016, to shareholders of record on November 7, 2016"))]
need("TI113", "TI also increased its quarterly dividend by 32 percent to 50 cents per share, or $2.00 annualized")
NOTES = [
    nt("TI101", "dividend", PLAN, "today said it will raise its quarterly cash dividend by 13 percent, from $0.30 per share to $0.34, or $1.36 annualized"),
    nt("TI107", "buyback", "on September 17, 2015 the board ", "authorized the company to repurchase an additional $7.5 billion of its common stock over time"),
    nt("TI107", "dividend", PLAN, "today said it will raise its quarterly cash dividend by 12 percent, from $0.34 per share to $0.38, or $1.52 annualized"),
    nt("TI118", "buyback", "on September 21, 2017 the board ", "authorized the company to repurchase an additional $6.0 billion of its common stock over time"),
    nt("TI118", "dividend", PLAN, "today said it will raise its quarterly cash dividend by 24 percent, from $0.50 per share to $0.62, or $2.48 annualized")]
for s in ("TI101", "TI107", "TI118"):
    assert re.search("(?i)contingent upon formal declaration by the board of directors", load(s)), s

# ── prices: the annual reports' quarterly ranges of closing prices against Yahoo's closes ──
PC = []
CP = r"(?i:common stock prices and dividends) TI common stock is listed"
for y, (s, _) in VSRC.items():
    for yy in (y, y - 1):
        hi = nums(s, rf"{yy} \| High", 4, after=CP)
        lo = nums(s, "Low", 4, after=CP + rf".*?{yy} \| High")
        for i in range(4):
            c = [PX[z] for z in DAYS if z[:4] == str(yy) and (int(z[5:7]) - 1) // 3 == i]
            j, m = (0, 1) if yy == 2012 else (2, 2)         # called closing prices; those of 2012 are the day's extremes, as in the 10-K before
            PC += [(s, yy, i + 1, max(x[j] for x in c) / hi[i] - 1), (s, yy, i + 1, min(x[m] for x in c) / lo[i] - 1)]
print(f"price checks: {len(PC)} quarterly highs and lows; largest difference {max(abs(x[3]) for x in PC) * 100:.2f}%", [x for x in PC if abs(x[3]) > 0.005])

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
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(NEW)} new sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes, {len(DIVIDENDS)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
