#!/usr/bin/env python3
"""
Extend retro/facts/TXN.json (Texas Instruments Incorporated, NYSE and from January 2012 Nasdaq: TXN, CIK 97476) with 2010-2013, asserting every
2008-2009 fact unchanged (retro/README.md, "TXN 2010-2013"). The constants, readers and helpers are gen_txn.py's own, taken from its source.

    python3 retro/tools/edgar.py index 97476 DIR              # and gen_txn.py's downloads: older years are read from the older 10-Ks again
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K
    python3 -I retro/generators/txn/gen_txn_2010.py DIR       # -> retro/facts/TXN.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_txn.py writes. To rebuild from
nothing, run gen_txn.py, then this file. Asserted: revenue less every cost line equals operating profit in each statement; the printed percentages; each
year-ago and prior-quarter column against that quarter's own release; the quarters add to the year within $3M of rounding; each Q4 release against the 10-K after it; the
product lines and segments add to revenue; the recast 8-K's statements equal the 10-K's; no year's listed one-off items reach half of its net income;
each outlook's range; each narrowed outlook repeats the range before it; the 10-Ks' quarterly price ranges against Yahoo's. Only filings dated to
2013-12-31 are read.

Quarter figures. No release of the range prints an operating profit without one-off items, so margins are as reported on both sides. One prints an EPS
without them (Q4 2012, $0.36), but it also leaves out acquisition charges, 'primarily amortization of intangibles', which recur: it is a note.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_txn.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "SOURCES = {}\n"), "gen_txn.py (constants, sources, readers, prices)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_txn.py (helpers)", "exec"))
exec(compile(_part("REV_L, COR_L, GP_OI = ", "FIVE = {"), "gen_txn.py (labels)", "exec"))
exec(compile(_part("NEXT = {1:", "NOGAAP = ") + _part("MON = {3:", "Q, PR = {}, []"), "gen_txn.py (headings)", "exec"))
exec(compile(_part("EPS5, SH5 = ", "SEL5, IS = "), "gen_txn.py (five-year labels)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "1317db3f6695d71bf6ffe1f54f70eb9885d2e775f8141c197487021c56bc00a8"
OLD_SRC = dict(SRC)
R8, MID, AN = "results (8-K)", "mid-quarter update (8-K)", "Form 10-K, annual report exhibit"
NEW = {
    "TI43": ("0000097476-10-000006", REL, f"Q4 and full-year 2009 {R8}", "the Q4 2009 print, the 2009 figures and the Q1 2010 outlook"),
    "TI44": ("0001140361-10-007923", AR, f"2009 {AN}", "the 2009 history vintage"),
    "TI45": ("0001140361-10-007923", K10, "2009 Form 10-K", "the business and industry sentences; the repurchase authorization"),
    "TI46": ("0000097476-10-000011", REL, f"Q1 2010 {MID}", "the revised Q1 2010 outlook"),
    "TI47": ("0000097476-10-000018", REL, f"Q1 2010 {R8}", "the Q1 2010 print and the Q2 2010 outlook"),
    "TI48": ("0000097476-10-000025", REL, f"Q2 2010 {MID}", "the revised Q2 2010 outlook"),
    "TI49": ("0000097476-10-000028", REL, f"Q2 2010 {R8}", "the Q2 2010 print and the Q3 2010 outlook"),
    "TI50": ("0000097476-10-000035", REL, f"Q3 2010 {MID}", "the narrowed Q3 2010 outlook"),
    "TI51": ("0000097476-10-000038", REL, "Form 8-K of September 21, 2010", "a further $7.5 billion of repurchases authorized; a dividend of $0.13 planned"),
    "TI52": ("0000097476-10-000041", REL, f"Q3 2010 {R8}", "the Q3 2010 print and the Q4 2010 outlook"),
    "TI53": ("0001140361-10-043558", TQ, "Q3 2010 Form 10-Q", "the quarterly dividend of $0.13 declared"),
    "TI54": ("0000097476-10-000043", REL, f"Q4 2010 {MID}", "the narrowed Q4 2010 outlook"),
    "TI55": ("0000097476-11-000003", REL, f"Q4 and full-year 2010 {R8}", "the Q4 2010 print, the 2010 figures and the Q1 2011 outlook"),
    "TI56": ("0001140361-11-012312", AR, f"2010 {AN}", "the 2010 history vintage"),
    "TI57": ("0001140361-11-012312", K10, "2010 Form 10-K", "the business and industry sentences; the repurchase authorizations"),
    "TI58": ("0000097476-11-000007", REL, f"Q1 2011 {MID}", "the narrowed Q1 2011 outlook"),
    "TI59": ("0000097476-11-000009", REL, "Form 8-K of March 14, 2011", "the damage of the earthquake to the factories in Japan"),
    "TI60": ("0001193125-11-088304", ("eightk", "EX-99.1__*"), "Form 8-K of April 4, 2011", "the agreement to acquire National Semiconductor"),
    "TI61": ("0000097476-11-000016", REL, f"Q1 2011 {R8}", "the Q1 2011 print and the Q2 2011 outlook"),
    "TI62": ("0000097476-11-000023", REL, f"Q2 2011 {MID}", "the lowered Q2 2011 outlook"),
    "TI63": ("0000097476-11-000025", REL, f"Q2 2011 {R8}", "the Q2 2011 print and the Q3 2011 outlook"),
    "TI64": ("0000097476-11-000032", REL, f"Q3 2011 {MID}", "the lowered Q3 2011 outlook"),
    "TI65": ("0000097476-11-000037", REL, "Form 8-K of September 15, 2011", "a dividend of $0.17 planned"),
    "TI66": ("0000097476-11-000041", ("eightk", "8-K__*"), "Form 8-K of September 23, 2011", "the completed acquisition of National Semiconductor"),
    "TI67": ("0000097476-11-000052", REL, f"Q3 2011 {R8}", "the Q3 2011 print and the Q4 2011 outlook"),
    "TI68": ("0000097476-11-000059", REL, f"Q4 2011 {MID}", "the lowered Q4 2011 outlook"),
    "TI69": ("0000097476-11-000064", REL, "Form 8-K of December 15, 2011", "the move of the listing to Nasdaq from January 3, 2012"),
    "TI70": ("0000097476-12-000004", REL, f"Q4 and full-year 2011 {R8}", "the Q4 2011 print, the 2011 figures and the Q1 2012 outlook; the quarterly dividend of $0.17 declared"),
    "TI71": ("0000097476-12-000010", AR, f"2011 {AN}", "the 2011 history vintage"),
    "TI72": ("0000097476-12-000010", K10, "2011 Form 10-K", "the business and industry sentences; the repurchase authorization; the exchange"),
    "TI73": ("0000097476-12-000013", REL, f"Q1 2012 {MID}", "the lowered Q1 2012 outlook"),
    "TI74": ("0000097476-12-000022", REL, f"Q1 2012 {R8}", "the Q1 2012 print and the Q2 2012 outlook"),
    "TI75": ("0000097476-12-000035", REL, f"Q2 2012 {MID}", "the narrowed Q2 2012 outlook"),
    "TI76": ("0000097476-12-000039", REL, f"Q2 2012 {R8}", "the Q2 2012 print and the Q3 2012 outlook"),
    "TI77": ("0000097476-12-000045", REL, f"Q3 2012 {MID}", "the narrowed Q3 2012 outlook"),
    "TI78": ("0000097476-12-000048", REL, "Form 8-K of September 24, 2012", "a dividend of $0.21 planned"),
    "TI79": ("0000097476-12-000051", REL, f"Q3 2012 {R8}", "the Q3 2012 print and the Q4 2012 outlook"),
    "TI80": ("0000097476-12-000058", ("eightk", "8-K__*"), "Form 8-K of November 19, 2012", "the restructuring of the Wireless business"),
    "TI81": ("0000097476-12-000061", REL, f"Q4 2012 {MID}", "the narrowed Q4 2012 outlook"),
    "TI82": ("0000097476-13-000005", REL, f"Q4 and full-year 2012 {R8}", "the Q4 2012 print, the 2012 figures and the Q1 2013 outlook; the quarterly dividend of $0.21 declared"),
    "TI83": ("0000097476-13-000009", AR, f"2012 {AN}", "the 2012 history vintage"),
    "TI84": ("0000097476-13-000009", K10, "2012 Form 10-K", "the business and industry sentences; the repurchase authorization; the exchange"),
    "TI85": ("0000097476-13-000011", REL, "Form 8-K of February 22, 2013", "a further $5 billion of repurchases authorized; a dividend of $0.28 planned"),
    "TI86": ("0000097476-13-000014", REL, f"Q1 2013 {MID}", "the narrowed Q1 2013 outlook"),
    "TI87": ("0000097476-13-000022", REL, f"Q1 2013 {R8}", "the Q1 2013 print and the Q2 2013 outlook"),
    "TI88": ("0000097476-13-000031", ("eightk", "EX-99.2__*"), "Form 8-K of May 3, 2013, recast 2012 financial statements", "segment revenue for 2012 without the Wireless segment"),
    "TI89": ("0000097476-13-000031", ("eightk", "8-K__*"), "Form 8-K of May 3, 2013", "the end of the Wireless segment"),
    "TI90": ("0000097476-13-000035", REL, f"Q2 2013 {MID}", "the narrowed Q2 2013 outlook"),
    "TI91": ("0000097476-13-000040", REL, f"Q2 2013 {R8}", "the Q2 2013 print and the Q3 2013 outlook; the quarterly dividend of $0.28 declared"),
    "TI92": ("0000097476-13-000047", REL, f"Q3 2013 {MID}", "the narrowed Q3 2013 outlook"),
    "TI93": ("0000097476-13-000050", REL, "Form 8-K of September 19, 2013", "a dividend of $0.30 planned"),
    "TI94": ("0000097476-13-000053", REL, f"Q3 2013 {R8}", "the Q3 2013 print and the Q4 2013 outlook"),
    "TI95": ("0000097476-13-000061", REL, f"Q4 2013 {MID}", "the narrowed Q4 2013 outlook"),
}
SRC.update(NEW)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
LISTS = ("history_vintages", "prints", "guides", "notes", "dividends", "events", "company_names")
sheet.pop("exchanges", None)
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in LISTS:
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_txn.py's sheet"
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
# the first filing of the Q4 2009 results attached the release of the quarter before by mistake; the filing of the day after carries the right one
WRONG = open(glob.glob(os.path.join(DIR, "eightk", "0000097476-10-000003", "EX-99__*.rows.txt"))[0], encoding="utf-8").read()
assert "TI reports financial results for 3Q09" in WRONG and "4Q09" not in WRONG
sheet["sources"]["TI43"]["filed"] += "; the 8-K accepted 2010-01-25 17:01 ET attached the third quarter's release instead"
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in NEW] == sorted(PUB[s] for s in NEW)
CHECK.clear()

# ── the prints ──
MON[6], MON[3] = r"(?:June|Jun\.) 30, ", r"(?:March|Mar\.) 31, "
RS_L = r"Restructuring (?:expense|charges/other|charges)"
AQ_L = r"(?:Acquisition cost / divestiture \(gain\)|Acquisition charges/divestiture \(gain\)|Acquisition cost|Acquisition charges|Gain on divestiture)"
END = {f"Q{n} FY{y % 100:02d}": f"{y}-{md}" for y in range(2009, 2014) for n, md in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31"))}
Q, PR = {}, []


def opt(s, label, n, after):
    """A line that not every statement has: its values, or zeros."""
    t = load(s)
    a = re.search(after, t).end() if after else 0
    stop = re.search(r"Operating profit(?: \(loss\))? \|", t[a:])
    if not re.search(label + r" \| ", t[a:a + stop.start()]):
        return [0] * n
    return k(s, label, n, after=after)


def lines(s, i, n):
    """Column i of a release's statement and balance sheet (n columns; the balance sheet has three)."""
    v = {x: k(s, lab, n, after=IS_)[i] for x, lab in (("sales", REV_L), ("cor", COR_L), ("gp", "Gross profit"), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI))}
    v["restr"], v["acq"] = opt(s, RS_L, n, IS_)[i], opt(s, AQ_L, n, IS_)[i]
    v["eps"], v["shares"] = nums(s, "Diluted", n, after=IS_)[i], k(s, "Diluted", n, after=IS_, nth=1)[i]
    assert v["sales"] - v["cor"] == v["gp"] and v["gp"] - v["rd"] - v["sga"] - v["restr"] - v["acq"] == v["oi"], (s, i, v)
    if i < 3:
        v["inv"] = k(s, "Inventories", 3, after=BS)[i]
    return v


def product_lines(s, names, tot):
    """Revenue by segment, this quarter against the year-ago one, as the release's own table has it (restated years included)."""
    out, sm = [], [0, 0]
    t = load(s)
    a = re.search(r"segment results", t).end()
    for x in names:
        m = re.compile(rf"{x}\*?:\*? Revenue \| ([\d,]+) \| ([\d,]+) \| -?\d+%").search(t, a)
        assert m, (s, x)
        check(s, m[0])
        v = [int(z.replace(",", "")) for z in m.groups()]
        out.append(f"{x} {mil(v[0])} against {mil(v[1])}")
        sm = [sm[0] + v[0], sm[1] + v[1]]
    assert sm == tot, (s, sm, tot)
    return "revenue by product line: " + ", ".join(out)


def items(v):
    """The one-off lines of a quarter's statement, in words."""
    out = []
    if v["restr"]:
        out.append(f"restructuring charges of {mil(v['restr'])}" if v["restr"] > 0 else f"a net benefit of {mil(-v['restr'])} in restructuring charges and other")
    if v["acq"]:
        out.append(f"acquisition charges of {mil(v['acq'])}" if v["acq"] > 0 else f"a gain of {mil(-v['acq'])} on the sale of a product line")
    return " and ".join(out)


def add_print(q, s, orders, quote, note, eps_more=""):
    n, y = int(q[1]), 2000 + int(q[-2:])
    cols = 5 if n == 4 else 3
    e = dt.date.fromisoformat(END[q])
    pm = (e.month - 4) % 12 + 1
    dates = [MON[mo] + str(yr) for mo, yr in ((e.month, y), (e.month, y - 1), (pm, y - (pm == 12)))]
    assert re.search(IS_ + r".{0,140}?" + r" \| ".join(dates), load(s)), (q, dates)
    me, old, prev = (lines(s, i, cols) for i in range(3))
    for lab, col in ((f"Q{n} FY{(y - 1) % 100:02d}", old), (f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", prev)):
        if lab in Q:            # the year-ago and prior-quarter columns equal those quarters' own releases
            diff = {x: (Q[lab][x], col[x]) for x in col if Q[lab][x] != col[x]}
            assert not diff, (q, lab, diff)
    pr = lambda lab: nums(s, lab, 1, after="Percentage of revenue:")[0]
    assert abs(pr("Gross profit") - me["gp"] / me["sales"] * 100) < 0.065 and abs(pr("Operating profit") - me["oi"] / me["sales"] * 100) < 0.065, q
    me["source"] = s
    Q[q] = me
    raw = dict(sales_m=me["sales"], sales_prior_m=old["sales"], sales_prev_q_m=prev["sales"], gross_profit_m=me["gp"], gross_profit_prior_m=old["gp"],
               op_income_m=me["oi"], op_income_prior_m=old["oi"], op_adj_m=me["oi"], op_adj_prior_m=old["oi"], rd_m=me["rd"], rd_prior_m=old["rd"],
               sga_m=me["sga"], sga_prior_m=old["sga"], inventory_m=me["inv"], inventory_prior_m=old["inv"])
    cash = [k(s, x, 3, after=BS)[0] for x in ("Cash and cash equivalents", "Short-term investments")]
    b0 = re.search(BS, load(s)).end()
    b = load(s)[b0:b0 + 4500]
    debt = 0
    for lab in ("Commercial paper borrowings", "Current portion of long-term debt", "Long-term debt"):
        m = re.search(rf"{lab} \| ({NUM})", b)
        if m:
            check(s, m[0])
            debt += int(num(m[1]))
    assert bool(debt) == bool(re.search(r"Long-term debt \|", b)) and (debt > 0) == (y >= 2012 or (y == 2011 and n > 1)), (q, debt)
    seg = product_lines(s, ("Analog", "Embedded Processing", "Wireless", "Other") if y < 2013 else ("Analog", "Embedded Processing", "Other"), [me["sales"], old["sales"]])
    od = need(s, orders) if orders else None
    if od and "Orders" in od:
        amount = float(re.search(r"\$([\d.]+) billion", od)[1])
        orders_text = f"orders: '{od}', {amount / (me['sales'] / 1e3):.2f} times the quarter's revenue"
    else:
        assert not re.search(r"Orders were", load(s)), q
        orders_text = f"orders: '{od}'" if od else "orders: no figure in the release"
    t_ = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    if q == "Q4 FY09":
        assert (t_.hour, PUB[s]) == (13, "2010-01-26")
        when = "8-K accepted 2010-01-26 13:58 ET, before the close (the 8-K of the evening before attached the third quarter's release)"
    else:
        assert t_.hour >= 16, (s, "not after the close")
        when = f"after the close on {t_:%b} {t_.day}: 8-K accepted {t_:%Y-%m-%d %H:%M} ET; public before the open of the next trading day"
    ox, ox0 = me["rd"] + me["sga"], old["rd"] + old["sga"]
    gm, gm0, om, om0 = me["gp"] / me["sales"] * 100, old["gp"] / old["sales"] * 100, me["oi"] / me["sales"] * 100, old["oi"] / old["sales"] * 100
    g = pct(old["sales"], me["sales"])
    it, it0 = items(me), items(old)
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t_:%b} {t_.day}", "release_time": when, "period_end": END[q],
               "raw": raw, "extra_sources": [],
               "sales_b": round(me["sales"] / 1e3, 4), "sales_pct": r1(g), "seq_pct": r1(pct(prev["sales"], me["sales"])),
               "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
               "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - g), "inventory_b": round(me["inv"] / 1e3, 4), "inventory_pct": r1(pct(old["inv"], me["inv"])),
               "inventory_gap_pp": r1(pct(old["inv"], me["inv"]) - g), "inventory_note": f"inventories {mil(me['inv'])} against {mil(old['inv'])} a year earlier",
               "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": old["eps"],
               "eps_note": f"diluted EPS {usd(me['eps'])}, against {usd(old['eps'])} a year earlier" + eps_more,
               "margin_note": "margins as reported" + (f", {it} included" if it else "") + (f"; the year-ago operating profit includes {it0}" if it0 else ""),
               "sales_note": f"{mil(me['sales'])} against {mil(old['sales'])} a year earlier and {mil(prev['sales'])} the quarter before",
               "diluted_shares_m": float(me["shares"]), "shares_note": None, "cash_text": f"cash and short-term investments of {mil(sum(cash))}",
               "debt_note": f"debt of {mil(debt)}" if debt else "no loans or long-term debt",
               "activity_note": f"{orders_text}; {seg}",
               "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"'{need(s, note)}'" if note else None, "outlook": need(s, quote)})


# the quarters of 2009, from their own releases (sources of the 2008-2009 sheet)
for q, s in (("Q1 FY09", "TI35"), ("Q2 FY09", "TI37"), ("Q3 FY09", "TI40")):
    Q[q] = dict(lines(s, 0, 3), source=s)
    p0 = next(p for p in sheet["prints"] if p["quarter"] == q)
    assert (p0["raw"]["sales_m"], p0["raw"]["op_income_m"], p0["raw"]["inventory_m"], p0["eps_gaap"]) == (Q[q]["sales"], Q[q]["oi"], Q[q]["inv"], Q[q]["eps"]), q
CHECK.clear()
for a in (
        ("Q4 FY09", "TI43", "Orders were $3.26 billion", "With demand continuing to be solid and inventories well below historical levels, our outlook for the first quarter reflects the likelihood of sequential growth instead of the typical seasonal decline",
         "Net income included $16 million in discrete tax benefits"),
        ("Q1 FY10", "TI47", "Orders were $3.64 billion", "Momentum continues into the second quarter as demand for our products remains strong, and we add more manufacturing capacity to support our customers",
         "All periods have been restated to reflect the transfer of a low-power wireless product line from the Analog segment to the Wireless segment"),
        ("Q2 FY10", "TI49", "Orders were $3.73 billion", "Orders were strong in the quarter, backlog increased and we expect to grow revenue again in the third quarter", None),
        ("Q3 FY10", "TI52", "Orders were $3.43 billion", "we expect sequentially lower revenue reflecting a combination of seasonal patterns, continued soft demand in computing and consumer markets, and slowing growth in the industrial market", None),
        ("Q4 FY10", "TI55", "Orders were $3.13 billion", "Our strong financial results for the fourth quarter reinforce our view that the inventory-driven downturn that started in the second half of 2010 is now mostly complete",
         "Earnings per share included 14 cents from the combination of the gain on the sale of a product line and a tax benefit that was primarily associated with the reinstatement of the federal R&D tax credit"),
        ("Q1 FY11", "TI61", "Orders were $3.58 billion", "We expect growth in the second quarter, though it will be pressured by the situation in Japan",
         "TI’s operating profit was negatively impacted by about $30 million for costs resulting from the earthquake"),
        ("Q2 FY11", "TI63", "Orders were $3.60 billion", "We expect growth in the third quarter, but because of mixed macroeconomic and market signals we are prepared for a broader-than-normal range of growth possibilities",
         "TI’s operating profit was negatively impacted by about $50 million due to costs associated with the March earthquake in Japan"),
        ("Q3 FY11", "TI67", "Orders were $3.07 billion", "We expect the same in the fourth quarter as economic uncertainty continues to weigh on demand in almost every major market segment in which we operate",
         "EPS includes 9 cents in charges associated with the company’s acquisition of National Semiconductor"),
        ("Q4 FY11", "TI70", "Orders were $2.86 billion", "Revenue in the fourth quarter was higher than expected across all our major product lines, reinforcing our belief that we’re at the bottom of this downturn",
         "EPS includes 16 cents in charges associated with the company’s acquisition of National Semiconductor and 7 cents in charges associated with the closure of two older manufacturing facilities"),
        ("Q1 FY12", "TI74", "Orders were $3.24 billion", "As we expected, our business cycle bottomed in the first quarter, and early signs of growth began to emerge",
         "EPS includes 10 cents of charges associated with the company’s acquisition of National Semiconductor and restructuring"),
        ("Q2 FY12", "TI76", "Orders were $3.41 billion", "the global economic environment is causing both to become increasingly cautious in placing new orders",
         "EPS includes 6 cents of charges associated with the company’s September 2011 acquisition of National Semiconductor and restructuring"),
        ("Q3 FY12", "TI79", "Orders were $3.24 billion", "TI revenue grew sequentially and operations were well executed even though the economy and semiconductor market remained weak and likely will get weaker in the fourth quarter",
         "EPS also includes a benefit of 22 cents for changes in taxes and a Japanese pension program that were not included in the company's outlook"),
        ("Q4 FY12", "TI82", "Orders were $2.72 billion", "Our visibility into future demand remains limited as our lead times are short and our customers are reluctant to commit to extended backlog",
         "EPS also includes 23 cents of charges associated with the recently announced restructuring of the company’s Wireless business"),
        ("Q1 FY13", "TI87", None, "Customers continued to operate in a real-time mode, maintaining minimal component inventory and ordering parts as they were needed",
         "Net income included a discrete tax benefit of $65 million associated with the retroactive reinstatement of the federal R&D tax credit"),
        ("Q2 FY13", "TI91", "backlog increased, and with it, visibility into the second half improved", "Our legacy wireless products declined to less than 5 percent of revenue and should be below 2 percent in the third quarter",
         "The net impact of these items was a benefit of 16 cents to EPS"),
        ("Q3 FY13", "TI94", "Our book-to-bill ratio was 0.97, consistent with an expected seasonal revenue decline in the fourth quarter",
         "Our third-quarter performance reflects the positive structural changes we’ve made at TI over the past few years as we’ve focused on Analog and Embedded Processing", None)):
    more = ""
    if a[0] == "Q4 FY12":
        need("TI82", "ASC 260 Net income allocated to unvested RSUs | (4) | (1) | (5) | 3 | (7)")
        need("TI82", "Earnings per common share | .23 | .06 | .23 | (.15) | .36")
        need("TI82", "Acquisition charges associated with TI’s acquisition of National Semiconductor in 2011 were $88 million in the fourth quarter, primarily amortization of intangibles")
        more = "; the release's adjusted $0.36 is not used: it also leaves out the acquisition charges, 'primarily amortization of intangibles', which recur"
    add_print(*a, more)
need("TI43", "Orders were $3.26 billion, up 75 percent from a year ago and up 5 percent from the prior quarter")

# ── full years: the vintages and the Q4 releases ──
VSRC = {2006: ("TI10", "TI11"), 2007: ("TI20", "TI21"), 2008: ("TI32", "TI33"), 2009: ("TI44", "TI45"), 2010: ("TI56", "TI57"), 2011: ("TI71", "TI72"), 2012: ("TI83", "TI84")}
Q4S = {2009: "TI43", 2010: "TI55", 2011: "TI70", 2012: "TI82"}
EPS5 = r"Diluted (?:income|earnings)(?: \(loss\))?(?: from continuing operations)? per common share"
SH5 = r"Average (?:common and )?dilutive potential common shares outstanding(?: during year)?, in thousands(?: \(a\))?"
PT_L, TX_L = r"Income (?:from continuing operations )?before income taxes", r"Provision(?: \(benefit\))? for income taxes"
SEL5, IS = {}, {}


def annual(s, n=3, after=IS_):
    """An annual statement of income: revenue less every cost line asserted equal to operating profit."""
    v = {x: k(s, lab, n, after=after) for x, lab in (("rev", REV_L), ("cor", COR_L), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI), ("pt", PT_L), ("tax", TX_L))}
    v["restr"], v["acq"] = opt(s, RS_L, n, after), opt(s, AQ_L, n, after)
    for i in range(n):
        assert v["rev"][i] - v["cor"][i] - v["rd"][i] - v["sga"][i] - v["restr"][i] - v["acq"][i] == v["oi"][i], (s, i, v)
    return v


for y, (s, _) in VSRC.items():
    e, rv, sh = nums(s, EPS5, 5, after=SEL), k(s, REV_L, 5, after=SEL), k(s, SH5, 5, after=SEL)
    SEL5[s] = {y - i: (e[i], rv[i], sh[i] / 1000) for i in range(5)}
    if y < 2009:
        continue
    v = annual(s)
    ni = k(s, "Income from continuing operations" if y == 2009 else "Net income", 3, after=IS_)[0]
    ocf = k(s, r"(?:Net cash provided by|Cash flows from) operating activities", 3)[0]
    cx = -k(s, "Additions to property, plant and equipment", 3)[0]
    IS[y] = dict(rev=v["rev"][0], revp=v["rev"][1], gp=v["rev"][0] - v["cor"][0], oi=v["oi"][0], pt=v["pt"][0], tax=v["tax"][0], ni=ni, ocf=ocf, capex=cx, restr=v["restr"][0], acq=v["acq"][0])
    assert IS[y]["pt"] - IS[y]["tax"] == ni and rv[0] == v["rev"][0] and v["rev"][1] == rv[1], y
    assert abs(IS[y]["restr"] + IS[y]["acq"]) < ni / 2, (y, "the one-off items approach the year's net income: test the year")      # AAPL FY2002, AVGO FY2018
    assert 0 <= ni / SEL5[s][y][2] - e[0] < 0.045, (y, "EPS")              # under the two-class method some income goes to the share awards
# the 2009 report restates 2007 and 2008 under the rule on share awards
assert [SEL5["TI32"][z][0] for z in (2008, 2007, 2006, 2005)] == [1.45, 1.83, 1.69, 1.30] and [SEL5["TI44"][z][0] for z in (2008, 2007, 2006, 2005)] == [1.44, 1.82, 1.69, 1.30]
need("TI44", "We have adopted the two-class method retroactively and, as a result, all prior period earnings per share data presented herein have been adjusted to conform to these provisions")
need("TI44", "The impact of restructuring costs reduced EPS by $0.12 per share in 2008 and by $0.02 per share in 2007")

FYA = {}
for y, s in Q4S.items():
    x = lines(s, 3, 5)
    x.update(pt=k(s, PT_L, 5, after=IS_)[3], tax=k(s, TX_L, 5, after=IS_)[3], revp=k(s, REV_L, 5, after=IS_)[4])
    assert (x["sales"], x["revp"], x["gp"], x["oi"], x["pt"], x["tax"]) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax")), (y, x, IS[y])
    assert x["eps"] == SEL5[VSRC[y][0]][y][0] and round(SEL5[VSRC[y][0]][y][2]) == x["shares"], (y, x)
    assert (x["restr"], x["acq"]) == (IS[y]["restr"], IS[y]["acq"]) and nums(s, "Diluted", 5, after=IS_)[4] == SEL5[VSRC[y][0]][y - 1][0], y
    for z in ("sales", "cor", "oi", "gp", "rd", "sga", "restr", "acq"):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z] in range(-3, 4), (y, z)      # rounding: at most $3M
    FYA[y] = x
need("TI82", "Results include total acquisition-related charges of $471 million in 2012, including $21 million in cost of revenue, and $426 million in 2011, including $111 million in cost of revenue")
ONE = {2009: "restructuring charges of $212M included", 2010: "a gain of $144M on the sale of a product line and restructuring charges of $33M included",
       2011: "acquisition charges of $426M and restructuring charges of $112M included", 2012: "acquisition charges of $471M and restructuring charges and other of $264M included"}
assert [(x["restr"], x["acq"]) for x in FYA.values()] == [(212, 0), (33, -144), (112, 315), (264, 450)]
need("TI70", "Results include total acquisition-related charges of $426 million in 2011 and a gain on the sale of a product line of $144 million in 2010")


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

CYCQ = "The semiconductor market historically has been cyclical and subject to significant and often rapid increases and decreases in product demand"
HEAD = "Cyclicality in the Semiconductor Market May Affect Our Performance"
BIZ = {y: f"We were the world{'’' if y < 2012 else chr(39)}s fourth largest semiconductor company in {y} as measured by revenue" for y in IS}
COMP = "In each segment, we face significant global competition from numerous large and small companies, including both broad-based suppliers and niche suppliers"
DIVQ = {2009: ("Dividends paid: 2009 | 0.11 | 0.11 | 0.11 | 0.12", 0.12), 2010: ("Dividends paid: 2010 | 0.12 | 0.12 | 0.12 | 0.13", 0.13),
        2011: ("The quarterly dividend increased from $0.13 to $0.17 per share, resulting in annual dividend payments of $0.68 per share", 0.17),
        2012: ("The quarterly dividend increased from $0.17 to $0.21 per share, resulting in an annualized dividend payment of $0.84 per share", 0.21)}
AUTH = {2009: ("Cumulatively, our board of directors has authorized $20.0 billion in stock repurchases since September 2004", "At year-end 2009, $2.6 billion of these authorizations remain", "$2.6 billion"),
        2010: ("Cumulatively, our board of directors has authorized $27.50 billion in stock repurchases since the beginning of September 2004", "At year-end 2010, $7.64 billion of these authorizations remained", "$7.64 billion"),
        2011: ("As of December 31, 2011, $5.7 billion of stock repurchase authorizations remain, and no expiration date has been specified", None, "$5.7 billion"),
        2012: ("As of December 31, 2012, $3.9 billion of stock repurchase authorizations remain, and no expiration date has been specified", None, "$3.9 billion")}
SEG4, SEG3 = ("Analog", "Embedded Processing", "Wireless", "Other"), ("Analog", "Embedded Processing", "Other")
SEGS = {2009: ("2009 | 4,270 | 1,471 | 2,558 | 2,128 | 10,427", "2008 | 4,857 | 1,631 | 3,383 | 2,630 | 12,501"),
        2010: ("2010 | 5,979 | 2,073 | 2,978 | 2,936 | 13,966", "2009 | 4,202 | 1,471 | 2,626 | 2,128 | 10,427"),
        2011: ("2011 | 6,375 | 2,110 | 2,518 | 2,732 | 13,735", "2010 | 5,979 | 2,073 | 2,978 | 2,936 | 13,966"),
        2012: ("2012 | 6,998 | 1,971 | 1,357 | 2,499 | 12,825", "2011 | 6,375 | 2,110 | 2,518 | 2,732 | 13,735")}
RECAST = ("2012 | 6,998 | 2,257 | 3,570 | 12,825", "2011 | 6,375 | 2,381 | 4,979 | 13,735")


def groups(s, rows, names, x):
    a, b = ([int(z.replace(",", "")) for z in need(s, r).split(" | ")[1:]] for r in rows)
    assert sum(a[:-1]) == a[-1] == x["rev"] and sum(b[:-1]) == b[-1] == x["revp"], (s, a, b)
    return [[n, round(v / 1e3, 6), r1(pct(w, v))] for n, v, w in sorted(zip(names, a, b), key=lambda t: -t[1])]


FIRST = sheet["history_vintages"][-1]["eps_first_excluded"]
MIC = sheet["history_vintages"][-1]["normalization"].split("; FY03 keeps ")[1].split(", under half of the year")[0]
VINT = []
for y in IS:
    s, s2 = VSRC[y]
    doc, f = f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [VSRC[z][0] for z in VSRC if z <= y]
    eps, rev, sh, es = {}, {}, {}, {}
    for yy in range(2003, y + 1):
        o = next(z for z in reversed(known) if yy in SEL5[z])
        eps[str(yy)], rev[str(yy)], sh[str(yy)], es[str(yy)] = SEL5[o][yy][0], round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
    assert len(eps) <= 10 and es["2003"] == "TI20" and es["2004"] == "TI32"
    x = IS[y]
    for q_ in (BIZ[y], HEAD, CYCQ, COMP):
        need(s2, q_)
    dq, rate = DIVQ[y]
    need(s, dq)
    a1, a2, left = AUTH[y]
    need(s, a1)
    if a2:
        need(s, a2)
    need(s2, "Common Stock, par value $1.00 | " + ("New York Stock Exchange" if y < 2011 else "The NASDAQ Global Select Market"))
    pay = f"dividend of ${rate:.2f} a quarter" + (f" (the fourth quarter's: '{dq}')" if y < 2011 else f": '{dq}'") + f" ({doc})"
    lab = {VSRC[z][0]: f"FY{z} 10-K" for z in VSRC}
    v = {
        "published": PUB[s], "sources": list(dict.fromkeys([s, s2] + list(es.values()) + ["TI10", "TI9", "TI7"])), "fy_label": f, "kind": "CYCLICAL",
        "why": f"'{BIZ[y]}'. CYCLICAL on its own words: '{HEAD}'; '{CYCQ}'. '{COMP}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": FIRST,
        "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es),
        "fiscal_year_ends": {str(y): f"{y}-12-31", "2002": "2002-12-31"},
        "normalization": ("diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items())
                          + f"; FY03 keeps {MIC}, under half of the year; FY08: restructuring charges of $254M included" + "".join(f"; FY{z % 100:02d}: {ONE[z]}" for z in IS if z <= y)
                          + "; no figure for a full year's EPS without such items is published"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{f} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less additions to property, plant and equipment {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter ({doc})",
        "cash_return_text": f"{pay}; on share repurchases: '{a1}'" + (f"; '{a2}'" if a2 else "") + f" ({doc})",
        "business_line": "analog, embedded processing and wireless semiconductors",
        "groups": groups(s, SEGS[y], SEG4, x), "groups_basis": f"{f} revenue by segment ({doc})", "company": "Texas Instruments Incorporated",
        "exchange": "NYSE" if y < 2011 else "Nasdaq", "symbol": "TXN", "pe_window_start": "2003-01-01"}
    if y >= 2011:                                   # a theme live from 2012-10-30, read on the 10-K current then
        for z in (s, s2):
            assert not re.search(r"\bcloud\b", load(z), re.I), z
        v["theme_reads"] = {"CLOUD": f"does not apply: the {doc} does not contain the word 'cloud', and TI sells the chips inside such equipment, none of the products in that scope"}
    VINT.append(v)

# the 8-K of May 3, 2013: the 10-K's statements unchanged, its segments recast without Wireless
for lab in (REV_L, COR_L, RD_L, SG_L, GP_OI, PT_L, TX_L):
    assert k("TI88", lab, 3, after=IS_) == k("TI83", lab, 3, after=IS_), lab
assert nums("TI88", "Diluted", 3, after=IS_) == nums("TI83", "Diluted", 3, after=IS_)
W0 = need("TI89", "effective January 1, 2013, the Wireless segment was eliminated and our embedded wireless products are now included in our Embedded Processing segment")
need("TI89", "The information presented in Exhibits 99.1 and 99.2 does not reflect events occurring after the filing of the 2012 Form 10-K")
v = json.loads(json.dumps(VINT[-1]))
v.update(published=PUB["TI88"], notes_since=PUB["TI83"], sources=["TI88", "TI89"] + v["sources"], groups=groups("TI88", RECAST, SEG3, IS[2012]),
         groups_basis="FY12 revenue by segment, recast without the Wireless segment (8-K of May 3, 2013)", business_line="analog and embedded processing semiconductors",
         why=v["why"] + f"; '{W0}' (8-K of May 3, 2013)")
VINT.append(v)

# ── the outlooks ──
GUIDES = []
MORE = {"TI59": None, "TI61": "This estimate includes a negative impact of about 5 cents for costs resulting from the earthquake and its aftermath in Japan",
        "TI67": "EPS will be negatively impacted by about 15 cents from acquisition-related costs in the fourth quarter",
        "TI70": "EPS will be negatively impacted by about 9 cents from $170 million of total acquisition-related charges",
        "TI74": "Combined, these items will impact EPS by about 6 cents", "TI76": "The third quarter’s EPS will be negatively affected by about 7 cents from acquisition and restructuring charges",
        "TI79": "The fourth quarter's EPS will be negatively affected by about 6 cents from acquisition and restructuring charges",
        "TI81": "EPS now includes $0.21 of charges associated with previously announced restructuring in the company’s Wireless segment",
        "TI82": "The first quarter’s EPS will be negatively affected by about 6 cents from acquisition and restructuring charges",
        "TI86": "EPS includes about $0.06 of acquisition and restructuring charges",
        "TI87": "Revenue from legacy wireless products is expected to decline by about $60 million sequentially at the middle of this range",
        "TI91": "Revenue from legacy wireless products is expected to decline about $90 million sequentially at the middle of this range"}
DASH = r"\s?[–-]\s?"
seq = [("Q1 FY10", "TI43", "TI46"), ("Q2 FY10", "TI47", "TI48"), ("Q3 FY10", "TI49", "TI50"), ("Q4 FY10", "TI52", "TI54"), ("Q1 FY11", "TI55", "TI58"), ("Q2 FY11", "TI61", "TI62"),
       ("Q3 FY11", "TI63", "TI64"), ("Q4 FY11", "TI67", "TI68"), ("Q1 FY12", "TI70", "TI73"), ("Q2 FY12", "TI74", "TI75"), ("Q3 FY12", "TI76", "TI77"), ("Q4 FY12", "TI79", "TI81"),
       ("Q1 FY13", "TI82", "TI86"), ("Q2 FY13", "TI87", "TI90"), ("Q3 FY13", "TI91", "TI92"), ("Q4 FY13", "TI94", "TI95")]
WORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
for q, rel, mid in seq:
    n, y = int(q[1]), 2000 + int(q[-2:])
    first = None
    for s in (rel, mid):
        t = load(s)
        if s == rel:
            a = re.search(rf"For the {WORD[n]} quarter of {y}, TI expects:", t)
        else:
            a = re.search(r"The company currently expects its financial results to (?:fall|be) within the following ranges:", t)
            assert f"business outlook for the {WORD[n]} quarter of {y}" in t, (s, q)
        assert a, (s, q)
        mr = re.compile(rf"Revenue: \$([\d.]+){DASH}\$?([\d.]+) billion").search(t, a.end())
        me_ = re.compile(rf"(?:EPS|Earnings per share): \$([\d.]+){DASH}\$?([\d.]+)(?=[ .,;])").search(t, a.end())
        lv, ep = [round(float(z) * 1000) for z in mr.groups()], [z.rstrip(".") for z in me_.groups()]
        eps = check(s, me_[0].rstrip("."))
        if s == mid:                                # the update repeats the range it replaces
            old = re.compile(rf"compared with the prior range of \$([\d.]+){DASH}\$?([\d.]+) billion").search(t, mr.end())
            assert [round(float(z) * 1000) for z in old.groups()] == first, (s, old[0], first)
        first = lv
        more = MORE.get(s)
        if more:
            need(s, more)
        d8 = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
        base = Q[f"Q{n} FY{(y - 1) % 100:02d}"]
        GUIDES.append({"fy": y, "published": PUB[s], "source": s, "doc": f"{PR[[p['source'] for p in PR].index(s)]['quarter']} release" if s == rel else f"8-K of {d8:%B} {d8.day}, {d8.year}",
                       "quarter": q, "level_stated": True, "level_m": lv, "prior_label": f"Q{n} FY{(y - 1) % 100:02d}", "prior_sales_m": base["sales"], "prior_source": base["source"],
                       "yoy_pct": [r1(pct(base["sales"], z)) for z in lv], "quote": check(s, mr[0]), "display": f"'{eps}'" + (f"; '{more}'" if more else "")})
GUIDES.sort(key=lambda g: g["published"])

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB[s], "source": s, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{need(s, q_)}'"} for s, rate, q_ in (
    ("TI53", 0.13, "Our Board of Directors declared a dividend at the new quarterly rate on October 21, 2010"),
    ("TI70", 0.17, "Cash dividends declared per share of common stock | .17 | .13 | .13"),
    ("TI82", 0.21, "Cash dividends declared per share of common stock | .21 | .17 | .17"),
    ("TI91", 0.28, "Cash dividends declared per share of common stock | .28 | .17 | .21"))]
nt = lambda s, topic, lead, q_, **kw: {"published": PUB[s], "source": s, "topic": topic, "text": f"{lead}'{need(s, q_)}'", **kw}
PLAN = "an increase is planned, not declared: "
NOTES = [
    nt("TI51", "buyback", "on September 16, 2010 the board '", "authorized the company to repurchase an additional $7.5 billion of its common stock"),
    nt("TI51", "dividend", PLAN, "TI’s new quarterly dividend will be $0.13 per share of common stock, resulting in annual dividend payments of $0.52 per common share"),
    nt("TI59", "action", "after the earthquake of March 11, 2011 in Japan: ", "The Miho fab produced about 10 percent of TI’s output as measured by revenue in 2010"),
    nt("TI60", "action", "an agreement of April 4, 2011 to acquire National Semiconductor: ", "National stockholders will receive $25 in cash for each share of National common stock they hold at the time of closing"),
    nt("TI65", "dividend", PLAN, "The new quarterly dividend will be $0.17 per share of common stock, resulting in annual dividend payments of $0.68 per common share"),
    nt("TI66", "action", "", "On September 23, 2011, Texas Instruments Incorporated (“TI”) completed its previously announced acquisition of National Semiconductor Corporation"),
    nt("TI78", "dividend", PLAN, "The new quarterly dividend will be $0.21 per share of common stock, resulting in annual dividend payments of $0.84 per common share"),
    nt("TI80", "action", "on November 14, 2012 TI announced '", "it will reduce costs and focus investments in its Wireless business on embedded markets with greater potential for sustainable growth"),
    # filed three hours after the FY2012 10-K of the same day
    nt("TI85", "buyback", "on February 21, 2013 TI '", "authorized the repurchase of an additional $5 billion of its common stock bringing the total outstanding authorization to $8.4 billion", later_that_day=True),
    nt("TI85", "dividend", PLAN, "today said it will increase its quarterly dividend by 33 percent, from $0.21 per share to $0.28", later_that_day=True),
    nt("TI93", "dividend", PLAN, "today said it will increase its quarterly cash dividend by 7 percent, from $0.28 per share to $0.30, or $1.20 annualized")]
for n_ in NOTES:
    n_["text"] = n_["text"].replace("''", "'")
for s in ("TI51", "TI65", "TI78", "TI85", "TI93"):
    assert re.search("contingent upon formal declaration by the Board of Directors", load(s)), s
assert ACC[SRC["TI84"][0]][1] < ACC[SRC["TI85"][0]][1] and PUB["TI84"] == PUB["TI85"]
need("TI69", "TI shares will begin trading as a NASDAQ-listed security on January 3, 2012, and will continue to trade under the symbol TXN")
EXCH = [{"published": PUB["TI69"], "effective": "2012-01-03", "source": "TI69", "exchange": "Nasdaq"}]

# ── prices: the annual reports' quarterly ranges against Yahoo's ──
PC = []
for s, y in (("TI44", 2009), ("TI56", 2010), ("TI71", 2011), ("TI83", 2012)):
    for yy in (y, y - 1):
        hi = nums(s, rf"{yy}(?: \|)? (?i:high)", 4, after=r"(?i:common stock prices and dividends)")
        lo = nums(s, "Low|LOW", 4, after=r"(?i:common stock prices and dividends).*?" + rf"{yy}(?: \|)? (?i:high)")
        for i in range(4):
            c = [PX[z] for z in DAYS if z[:4] == str(yy) and (int(z[5:7]) - 1) // 3 == i]
            # the reports call them closing prices; those of 2008, 2009, 2011 and 2012 are the day's extremes, those of 2010 closes
            j, m = (2, 2) if yy == 2010 else (0, 1)
            PC += [(s, yy, i + 1, max(x[j] for x in c) / hi[i] - 1), (s, yy, i + 1, min(x[m] for x in c) / lo[i] - 1)]
print(f"price checks: {len(PC)} quarterly highs and lows; largest difference {max(abs(x[3]) for x in PC) * 100:.2f}%", [x for x in PC if abs(x[3]) > 0.005])

for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES), ("dividends", DIVIDENDS)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new), key
    assert [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
sheet["exchanges"] = EXCH
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(NEW)} new sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes, {len(DIVIDENDS)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
