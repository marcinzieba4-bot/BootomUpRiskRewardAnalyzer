#!/usr/bin/env python3
"""
Extend retro/facts/ASML.json (ASML Holding N.V., Euronext Amsterdam: ASML; SEC CIK 937966) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "ASML 2010-2013"). The constants, load(), check(), need(), num() and row() are gen_asml.py's own, taken from its source.

    python3 retro/tools/edgar.py index 937966 DIR             # and gen_asml.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2010-01-01 --to 2013-12-31 --forms 6-K 6-K/A 20-F 20-F/A
    python3 -I retro/generators/asml/gen_asml_2010.py DIR     # -> retro/facts/ASML.json, DIR/checklist_asml_2010.json (--check compares; --urls lists documents)
    python3 -I retro/tools/verbatim.py DIR/checklist_asml_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_asml.py writes. To rebuild from nothing,
run gen_asml.py, then this file. A release gives its figures in EUR millions (the Q4 2009 release also in thousands): each is read by its row label from
the table of five quarters, oldest first to January 2011 and newest first after it. Asserted: sales less cost of sales give the gross profit; the
operating result adds up; the printed margins; each quarter shown again against that quarter's own release (the comparative SG&A of 2009 and the results
from it moved with the consolidation of the entity that owns the headquarters, ADJ); the quarters add to the year; each full year agrees between the
release and the 20-F after it; a later 20-F repeats EPS, sales and shares of the earlier ones; regions add to sales; the one-off test; and the closes
agree with every year's and quarter's high and low the 20-Fs print. Only filings dated to 2013-12-31 are read.

Prices: on 2012-11-26 each 100 shares became 77 with a repayment of EUR 9.18 a share. The 20-F for 2012 restates no earlier EPS or price, so
'later_price_series_fixes' undoes the vendor's factor, as 'price_series_fix' does for 2007.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_asml.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_asml.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "f46be37ec712ecd28b1e958f4d815a7fc1512884d6c84ff7abc1ad7aa2ce7d9a"
# accession, dateline as printed (None: a 20-F, dated by its acceptance), its day, title, what it supports
SRC = {
    "AM22": ("0000950123-10-003621", "January 20, 2010", "2010-01-20", "Q4 and full-year 2009 results", "the Q4 2009 print, the FY2009 figures, the dividend proposed for 2009 and the outlook for Q1 2010"),
    "AM23": ("0000950123-10-006383", None, None, "FY2009 Form 20-F", "the FY2009 history vintage; the business, industry and dividend sentences"),
    "AM24": ("0000950123-10-034727", "April 14, 2010", "2010-04-14", "Q1 2010 results", "the Q1 2010 print and the outlook for Q2 2010"),
    "AM25": ("0000950123-10-065403", "July 14, 2010", "2010-07-14", "Q2 2010 results", "the Q2 2010 print and the outlook for Q3 2010"),
    "AM26": ("0000950123-10-092971", "Oct 13, 2010", "2010-10-13", "Q3 2010 results", "the Q3 2010 print and the outlook for Q4 2010"),
    "AM27": ("0000950123-11-003671", "Jan 19, 2011", "2011-01-19", "Q4 and full-year 2010 results", "the Q4 2010 print, the FY2010 figures, the dividend proposed for 2010, the share buyback program and the outlook for Q1 2011"),
    "AM28": ("0000950123-11-013996", None, None, "FY2010 Form 20-F", "the FY2010 history vintage; the business, industry and dividend sentences"),
    "AM29": ("0000950123-11-035195", "April 13, 2011", "2011-04-13", "Q1 2011 results", "the Q1 2011 print and the outlook for Q2 2011"),
    "AM30": ("0001193125-11-187381", "July 13, 2011", "2011-07-13", "Q2 2011 results", "the Q2 2011 print and the outlook for Q3 2011"),
    "AM31": ("0001193125-11-269240", "Oct 12, 2011", "2011-10-12", "Q3 2011 results", "the Q3 2011 print, FY2011 net sales and the outlook for Q4 2011"),
    "AM32": ("0001193125-12-014830", "January 18, 2012", "2012-01-18", "Q4 and full-year 2011 results", "the Q4 2011 print, the FY2011 figures, the dividend proposed for 2011 and the outlook for Q1 2012"),
    "AM33": ("0001193125-12-058548", None, None, "FY2011 Form 20-F", "the FY2011 history vintage; the business, industry and dividend sentences"),
    "AM34": ("0001193125-12-167425", "April 18, 2012", "2012-04-18", "Q1 2012 results", "the Q1 2012 print and the outlook for Q2 2012"),
    "AM35": ("0001193125-12-298069", "July 9, 2012", "2012-07-09", "Announces customer co-investment program", "the shares for customers and the synthetic buyback announced"),
    "AM36": ("0001193125-12-305711", "July 18, 2012", "2012-07-18", "Q2 2012 results", "the Q2 2012 print and the outlook for Q3 2012"),
    "AM37": ("0001193125-12-337156", "August 5, 2012", "2012-08-05", "TSMC joins the customer co-investment program", "TSMC's commitment"),
    "AM38": ("0001193125-12-370598", "August 27, 2012", "2012-08-27", "Samsung joins the customer co-investment program", "Samsung's commitment"),
    "AM39": ("0001193125-12-390057", "13 September 2012", "2012-09-13", "Issues shares in the customer co-investment program", "the shares issued to Intel and Samsung"),
    "AM40": ("0001193125-12-425693", "October 17, 2012", "2012-10-17", "Q3 2012 results", "the Q3 2012 print and the outlook for Q4 2012"),
    "AM41": ("0001193125-12-425701", "17 October 2012", "2012-10-17", "ASML to acquire Cymer", "the merger agreement with Cymer"),
    "AM42": ("0001193125-12-470856", "14 November 2012", "2012-11-14", "Confirms the capital repayment", "the repayment of EUR 9.18 a share and the exchange of shares"),
    "AM43": ("0001193125-13-015441", "January 17, 2013", "2013-01-17", "Q4 and full-year 2012 results", "the Q4 2012 print, the FY2012 figures, the dividend proposed for 2012 and the outlook for Q1 2013"),
    "AM44": ("0001193125-13-053249", None, None, "FY2012 Form 20-F", "the FY2012 history vintage; the business, industry and dividend sentences"),
    "AM45": ("0001193125-13-158520", "17 April 2013", "2013-04-17", "Q1 2013 results", "the Q1 2013 print, the share buyback program and the outlook for Q2 2013"),
    "AM46": ("0001193125-13-242409", "30 May 2013", "2013-05-30", "Completes the merger with Cymer", "the completed merger and the shares issued for it"),
    "AM47": ("0001193125-13-292463", "17 July 2013", "2013-07-17", "Q2 2013 results", "the Q2 2013 print and the outlook for Q3 2013"),
    "AM48": ("0001193125-13-400734", "16 October 2013", "2013-10-16", "Q3 2013 results", "the Q3 2013 print and the outlook for Q4 2013"),
}
RESULTS = {"Q4 FY09": "AM22", "Q1 FY10": "AM24", "Q2 FY10": "AM25", "Q3 FY10": "AM26", "Q4 FY10": "AM27", "Q1 FY11": "AM29", "Q2 FY11": "AM30", "Q3 FY11": "AM31", "Q4 FY11": "AM32",
           "Q1 FY12": "AM34", "Q2 FY12": "AM36", "Q3 FY12": "AM40", "Q4 FY12": "AM43", "Q1 FY13": "AM45", "Q2 FY13": "AM47", "Q3 FY13": "AM48"}
TWENTYF = {2009: "AM23", 2010: "AM28", 2011: "AM33", 2012: "AM44"}
DOC = {s: {"t": "20-F"} if v[1] is None else {"t": "EX-99.1", "f": "EX-99.3"} if s in RESULTS.values() else {"t": "EX-99.1"} for s, v in SRC.items()}
exec(compile(_part("FILE, TXT, LINES, CHECK", "# ── prices as traded ──"), "gen_asml.py (readers)", "exec"))

# ── the 2008-2009 sheet, unchanged ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if v["published"] < RANGE_START}
sheet["sixk_accepted"] = {k: v for k, v in sheet["sixk_accepted"].items() if k in sheet["sources"]}
for k in ("history_vintages", "prints", "guides", "notes", "dividends", "share_exchanges"):
    sheet[k] = [x for x in sheet[k] if x["published"] < RANGE_START]
sheet.pop("later_price_series_fixes", None)
sheet["one_off_tests"] = {y: v for y, v in sheet["one_off_tests"].items() if v["source"] in sheet["sources"]}
for k in ("high_low", "single_closes"):
    sheet["price_basis"][k] = {y: v for y, v in sheet["price_basis"][k].items() if v["source"] in sheet["sources"]}
base = hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest()
assert base == BASE_SHA, ("the 2008-2009 facts are not the ones gen_asml.py writes", base)

# ── prices as traded: the vendor's factors of 2007 and 2012 undone ──
FIX2 = {"before": "2012-11-26", "factor": [77, 100], "source": "AM42",
        "why": "each 100 shares became 77 with a repayment of EUR 9.18 a share; the company restated no earlier EPS or price, so earlier closes stay as traded"}


def prices():
    c = retro_tool.chart("ASML.AS")
    f = retro_tool.split_factor(c, RANGE_END)
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if q["close"][i] is not None and d <= "2014-01-10":
            x = q["close"][i] * f
            for fx in (sheet["price_series_fix"], FIX2):
                x *= fx["factor"][0] / fx["factor"][1] if d < fx["before"] else 1
            out[d] = x
    return out


PX = prices()
DAYS = sorted(PX)
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
for sid, (acc, line, day, title, supports) in SRC.items():
    t = dt.datetime.fromisoformat(ACC[acc][1].replace("Z", "+00:00")).astimezone(AMS)
    if line:
        assert re.search(rf"(?i:VELDHOVEN).{{0,75}}{line}", load(sid)), (sid, line)
        need(sid, line)
        assert day <= t.date().isoformat(), sid
        how, form = "dated by the release's own dateline; hour unknown", "Form 6-K"
        if day not in PX:
            day = min(d for d in DAYS if d > day)
            how = "dated by the release's own dateline, not a trading day: counted from the next one"
        sheet["sixk_accepted"][sid] = f"{t:%Y-%m-%d %H:%M} Amsterdam"
    else:
        day, form = t.date().isoformat(), None
        assert day in PX and (t.hour, t.minute) < (17, 30), sid
        how = f"accepted {t:%Y-%m-%d %H:%M} Amsterdam time"
    name = os.path.basename(FILE[(sid, "t")] if line else glob.glob(os.path.join(DIR, "other", acc, "20-F__*.rows.txt"))[0]).split("__", 1)[1].replace(".rows.txt", "")
    assert RANGE_START <= day <= RANGE_END
    PUB[sid] = day
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"ASML Holding N.V., {title} ({form + ', ' if form else ''}accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/937966/{acc.replace('-', '')}/{name}.htm", "supports": supports}
if "--urls" in sys.argv:
    for sid in SRC:
        x = [os.path.basename(glob.glob(os.path.join(DIR, "other", SRC[sid][0], "EX-99.3__*.rows.txt"))[0]).split("__", 1)[1].replace(".rows.txt", ".htm")] if "f" in DOC[sid] else []
        print(f"{sid}  {sheet['sources'][sid]['url']}" + (f"  (+ {x[0]})" if x else ""))
    sys.exit()

# ── price proof: every year's and quarter's high and low close in the 20-Fs of 2010-2013 ──
HL, n_proof = sheet["price_basis"]["high_low"], 0
for y0, sid in TWENTYF.items():
    for y in range(y0 - 4, y0 + 1):
        v = row(sid, str(y), 4, "eps", "t", after="Annual Information")
        z = [round(PX[d], 2) for d in DAYS if d[:4] == str(y)]
        assert abs(max(z) - v[2]) < 0.0061 and abs(min(z) - v[3]) < 0.0061, (sid, y, v, max(z), min(z))
        n_proof += 2
        HL.setdefault(str(y), {"source": sid, "high": v[2], "low": v[3]})
    for y in (y0 - 1, y0):
        for q, o in enumerate(("1st", "2nd", "3rd", "4th"), 1):
            v = row(sid, f"{o} quarter {y}", 4, "eps", "t")
            z = [round(PX[d], 2) for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
            assert abs(max(z) - v[2]) < 0.011 and abs(min(z) - v[3]) < 0.011, (sid, y, q, v, max(z), min(z))
            n_proof += 2
            HL.setdefault(f"Q{q} {y}", {"source": sid, "high": v[2], "low": v[3]})
print(f"price proof: {n_proof} highs and lows of the 20-Fs equal the closes")

# ── the prints ──
NEXT = {1: "Q2 {} print (the quarter ends around the end of June)", 2: "Q3 {} print (the quarter ends around the end of September)",
        3: "Q4 {} print (the quarter ends in December)", 4: "Q1 {} print (the quarter ends around the end of March)"}
OLD_FIRST = {"AM22", "AM24", "AM25", "AM26", "AM27"}
ADJ = need("AM24", "As of January 1, 2010 ASML adopted ASC 810 “Amendments to FIN 46(R)” which resulted in the consolidation of the Variable Interest Entity which owns ASML’s headquarters located in The Netherlands. "
           "The comparative figures have been adjusted to reflect this change in accounting policy.", "f")
ORDERS = need("AM27", "Starting with the fourth quarter of 2010, in order to more adequately reflect the business circumstances, ASML values net bookings and systems backlog at full order value (i.e., including options and services). "
              "The comparative figures have been adjusted to reflect this change.", "f")
PR = []
OWN = {p["quarter"]: {"sales": p["raw"]["sales_k"] / 1000, "gp": p["raw"]["gross_profit_k"] / 1000, "oi": p["raw"]["op_income_k"] / 1000, "rd": p["raw"]["rd_k"] / 1000,
                      "sga": p["raw"]["sga_k"] / 1000, "inv": p["raw"]["inventory_m"], "eps": p["eps_q"]} for p in sheet["prints"]}
qkey = lambda q, back: (lambda i: f"Q{i % 4 + 1} FY{i // 4:02d}")(int(q[-2:]) * 4 + int(q[1]) - 1 - back)
LINE = {"sales": "Total net sales", "cogs": "(?:Total c|C)ost of sales", "gp": "Gross profit(?: on sales)?", "other": "Other income", "rd": "Research and development costs",
        "sga": "Selling, general and administrative costs", "oi": r"Income(?: \(loss\))? from operations", "ni": r"Net income(?: \(loss\))?"}


BAL = "Summary U.S. GAAP Consolidated Balance Sheets"


def five(sid, label, kind="m", after="Quarterly Summary U.S. GAAP Consolidated Statements of", optional=False):
    """Five quarters, oldest first. A footnote number in a cell of its own drops out of a row of whole numbers."""
    load(sid, "f")
    L = LINES[(sid, "f")]
    a = max(i for i, x in enumerate(L) if after in x) if after == BAL else next(i for i, x in enumerate(L) if after in x)      # the quarterly balance sheets come second
    hits = [x for x in L[a:] if re.match(rf"(?:{label})(?: ?\d(?:, ?\d)*)? \|", x)]
    if not hits and optional:
        return None
    cells = [c.strip() for c in hits[0].split(" | ")[1:]]
    v = [(num(c) if c not in ("—", "-") else 0.0, c) for c in cells if re.fullmatch(KIND[kind] + r"\)?|—|-", c)]
    while len(v) > 5:
        v.remove(next(x for x in v if re.fullmatch(r"[1-9]", x[1])))
    assert len(v) == 5, (sid, label, hits[0])
    check(sid, hits[0], "f")
    v = [x[0] for x in v]
    return v if sid in OLD_FIRST else v[::-1]


def add_print(q, quote, cash_return=None, note=None):
    sid, n, y = RESULTS[q], int(q[1]), 2000 + int(q[-2:])
    F = {k: five(sid, lab, optional=k == "other") for k, lab in LINE.items()}
    if min(F["cogs"]) < 0:                               # costs in parentheses from 2013
        for k in ("cogs", "rd", "sga"):
            F[k] = [-x for x in F[k]]
    oth = F["other"] or [0.0] * 5
    gpp, oip = (five(sid, lab, after="Quarterly Summary Ratios") for lab in (r"Gross profit(?: on sales)? as a (?:%|percentage) of net sales", r"Income(?: \(loss\))? from operations as a (?:%|percentage) of net sales"))
    for i in range(5):
        assert abs(F["sales"][i] - F["cogs"][i] - F["gp"][i]) < 0.11 and abs(F["gp"][i] + oth[i] - F["rd"][i] - F["sga"][i] - F["oi"][i]) < 0.21, (q, i, "the statement does not add up")
        assert abs(F["gp"][i] / F["sales"][i] * 100 - gpp[i]) < 0.09 and abs(F["oi"][i] / F["sales"][i] * 100 - oip[i]) < 0.09, (q, i, "margins")
        o = OWN.get(qkey(q, 4 - i))
        if o:
            for k in ("sales", "gp", "rd", "sga", "oi"):
                same = abs(F[k][i] - o[k]) < 0.111
                assert same or (k in ("sga", "oi") and y == 2010 and int(qkey(q, 4 - i)[-2:]) == 9 and abs(F[k][i] - o[k]) < 0.75), (q, qkey(q, 4 - i), k, F[k][i], o[k])
    eps, basic = (five(sid, lab, "eps") for lab in (r"Diluted net income(?: \(loss\))? per ordinary share", r"Basic net income(?: \(loss\))? per ordinary share"))
    sh = five(sid, "Diluted") if sid != "AM22" else [x / 1000 for x in five(sid, "Diluted", "int")]
    L, B = LINES[(sid, "f")], lambda lab, optional=False: five(sid, lab, after=BAL, optional=optional)
    inv, cash, debt, sti = B("Inventories, net"), B("Cash and cash equivalents"), B("Long-term debt"), B("Short-term investments", True) if y > 2011 else None
    for i in range(5):
        o = OWN.get(qkey(q, 4 - i))
        assert not o or abs(inv[i] - o["inv"]) < 0.111, (q, qkey(q, 4 - i), inv[i], o["inv"])
    rat = "Quarterly Summary Ratios"
    E = "(?: excluding EUV)?"
    bv, bu, lv, lu = (five(sid, lab, "int", rat) for lab in (rf"Value of booked systems{E} \(EUR millions?\)", rf"Net bookings{E} \(in units\)", rf"Value of systems backlog{E} \(EUR millions?\)", rf"Systems backlog{E} \(in units\)"))
    sold, asp = five(sid, r"Sales of systems \(in units\)", "int", rat), five(sid, r"(?:ASP|Average selling price) of systems? sales \(EUR millions?\)", "m", rat)
    ex = " excluding EUV" if any(x.startswith("Net bookings excluding EUV") for x in L) else ""
    if sid == "AM22":            # the only release of the range with figures in EUR thousands
        T = {k: row(sid, lab, 2) for k, lab in LINE.items() if k in ("sales", "gp", "rd", "sga", "oi", "ni")}
        k1 = lambda k, i: T[k][1 if i == 4 else 0]
        assert all(abs(k1(k, i) / 1000 - F[k][i]) < 0.06 for k in T for i in (0, 4))
    else:
        k1 = lambda k, i: round(F[k][i] * 1000)
    raw = dict(sales_k=k1("sales", 4), sales_prior_k=k1("sales", 0), sales_m=F["sales"][4], sales_prev_q_m=F["sales"][3], gross_profit_k=k1("gp", 4), gross_profit_prior_k=k1("gp", 0),
               op_income_k=k1("oi", 4), op_income_prior_k=k1("oi", 0), rd_k=k1("rd", 4), rd_prior_k=k1("rd", 0), sga_k=k1("sga", 4), sga_prior_k=k1("sga", 0), inventory_m=inv[4], inventory_prior_m=inv[0])
    s1, s0 = raw["sales_k"], raw["sales_prior_k"]
    gm, gm0, om, om0 = raw["gross_profit_k"] / s1 * 100, raw["gross_profit_prior_k"] / s0 * 100, raw["op_income_k"] / s1 * 100, raw["op_income_prior_k"] / s0 * 100
    margin = f"reported gross margin {gm:.1f}% against {gm0:.1f}% a year before, operating margin {om:.1f}% against {om0:.1f}%"
    if q == "Q4 FY09":           # the year-ago quarter on the basis of its own print, without the charges (AM16)
        p0 = next(p for p in sheet["prints"] if p["quarter"] == "Q4 FY08")["raw"]
        gm0, om0 = raw["gross_margin_prior_ex"], raw["op_margin_prior_ex"] = p0["gross_margin_ex"], p0["op_margin_ex"]
        margin += f"; the changes above are against {gm0}% and {om0}%, the year-ago quarter without its restructuring and impairment charges of €138 million, as its own release gave them"
    if y == 2010:
        margin += " (the comparative operating result as adjusted for the consolidation of the entity that owns the headquarters)"
    if oth[4]:
        margin += f"; other income of €{oth[4]:.1f}M, the customers' contributions to research, is in the operating result and not netted from research costs"
    ox = pct(raw["rd_prior_k"] + raw["sga_prior_k"], raw["rd_k"] + raw["sga_k"])
    g = pct(s0, s1)
    ctext = f"cash and cash equivalents of €{cash[4]:,.1f}M" + (f" and short-term investments of €{sti[4]:,.1f}M" if sti and sti[4] else "")
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[sid], "source": sid, "release": f"released {PUB[sid]}", "raw": raw,
               "sales_b": round(s1 / 1e6, 6), "sales_pct": r1(g), "seq_pct": r1(pct(F["sales"][3], F["sales"][4])), "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100),
               "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(ox), "opex_gap_pp": r1(ox - g),
               "inventory_b": round(inv[4] / 1000, 4), "inventory_pct": r1(pct(inv[0], inv[4])), "inventory_gap_pp": r1(pct(inv[0], inv[4]) - g), "eps_q": eps[4], "eps_q_prior": eps[0],
               "sales_note": f"net sales €{s1 / 1000:,.1f}M against €{s0 / 1000:,.1f}M", "margin_note": margin, "inventory_note": f"inventories €{inv[4]:,.1f}M against €{inv[0]:,.1f}M a year before",
               "eps_note": f"net {'income' if F['ni'][4] >= 0 else 'loss'} €{abs(F['ni'][4]):,.1f}M, basic EPS {eur(basic[4])}",
               "activity_note": f"net bookings{ex} €{bv[4]:,.0f}M for {bu[4]:.0f} systems ({bu[0]:.0f} a year before); backlog{ex} €{lv[4]:,.0f}M for {lu[4]:.0f} systems (€{lv[0]:,.0f}M for {lu[0]:.0f} a year before); "
                                f"{sold[4]:.0f} systems sold ({sold[0]:.0f} a year before) at an average selling price of €{asp[4]:.1f}M",
               "diluted_shares_m": round(sh[4], 3), "cash_text": ctext, "debt_note": f"long-term debt €{debt[4]:,.1f}M", "next_print": NEXT[n].format(f"FY{(y + (n == 4)) % 100:02d}"),
               "cash_return_text": need(sid, cash_return) if cash_return else None, "note": need(sid, note) if note else None, "outlook": need(sid, quote)})
    OWN[q] = {k: F[k][4] for k in ("sales", "gp", "rd", "sga", "oi", "ni")} | {"inv": inv[4], "eps": eps[4], "five": F["sales"]}


P = add_print


P("Q4 FY09", "We closed the year as planned with improved sales and strong bookings, as the semiconductor business recovers, driven by technology buys from the memory market segments and technology and capacity buys from major Foundry customers",
  cash_return="ASML will submit a proposal to the 2010 General Meeting of Shareholders to declare an unchanged dividend paid in respect of 2009 of EUR 0.20 per ordinary share (approximately EUR 87 million)")
P("Q1 FY10", "We booked EUR 1,004 million worth of systems in the first quarter of 2010 and expect a similar level of bookings in the second quarter, confirming the semiconductor industry executing on its upturn cycle",
  note="This puts ASML on a track to 2010 full year sales above our 2007 peak of EUR 3.8 billion")
P("Q2 FY10", "This level of sales is expected to continue into 2011, barring a major macro-economic downturn, as it is supported by a number of fundamental growth drivers",
  note="we anticipate bookings levels of around EUR 1.3 billion in the third quarter; we now expect full year 2010 sales to grow 10 to 15 percent above our historical peak sales of EUR 3.8 billion")
P("Q3 FY10", "We booked EUR 1,297 million worth of systems in the third quarter of 2010 and expect bookings in the fourth quarter to exceed the Q3 level, confirming our potential for 2011 sales growth")
P("Q4 FY10", "This record-breaking backlog and the additional expected Q1 bookings 2011 confirm a potential for more than EUR 5 billion of net sales in 2011",
  cash_return="ASML also announces its intention to purchase up to EUR 1 billion of its own shares within two years.",
  note="ASML will report from the fourth quarter of 2010 full order values which include all contract-committed items associated with a system sale.")
P("Q1 FY11", "the structural needs for lithography capacity continue to be sufficiently large for 2011 so that such schedule changes do not impact significantly our revenues expectation for the year, to hit a record level clearly above EUR 5 billion",
  cash_return="this program ASML has purchased 4,6 million shares for a total consideration of EUR 142 million up to March 27, 2011.")
P("Q2 FY11", "Our customers are currently taking some time to assess the semiconductor end-demand trends for 2012 before determining their overall capacity plans levels and timings. We therefore anticipate third quarter orders likely not to exceed EUR 500 million.",
  cash_return="As part of this program ASML has purchased 13.2 million shares for a total consideration of EUR 374 million up to June 26, 2011.",
  note="We reiterate our sales expectation for all of 2011, to hit a record level clearly above EUR 5 billion, not including EUV.")
P("Q3 FY11", "It is too early to understand how overall demand for semiconductors will contribute to our business in 2012, but we believe that a sustained need for leading edge systems capable of new nodes will likely result in increased Q4 2011 bookings, compared with Q3",
  cash_return="As part of this program ASML has purchased 20.7 million shares for a total consideration of EUR 559 million up to September 25, 2011.",
  note="Q3 2011 sales included two second generation EUV systems which represent total sales of around EUR 80 million with zero profit margin")
P("Q4 FY11", "We expect a healthy start for 2012, as we plan Q1 2012 bookings at a level above that of Q4 2011 and a first half sales level of about EUR 2.4 billion.",
  cash_return="ASML announces at this time to increase the size of the current share buy back program to an amount of EUR 1,130 million for 2012.")
P("Q1 FY12", "We see sales stability at current Q1 levels for the next two quarters with clear indications that the Logic segment will continue its strong demand trend for the remainder of the year",
  cash_return="Since the start of this program in 2011 up to April 1, 2012 ASML has purchased 29.8 million shares for a total consideration of EUR 839.2 million.")
P("Q2 FY12", "The exact level of sales achieved in the second half will depend on the strength of NAND pick up, itself fueled by new ultrabook PCs and new smartphone ramps.",
  cash_return="ASML has suspended its share buy-back program from July 10, 2012 until further notice.", note="ASML on track for 2012 second half sales between EUR 2.2 and 2.4 billion")
P("Q3 FY12", "Spending by memory customers is expected to remain subdued in the next two quarters.",
  cash_return="This cash will be returned to shareholders (excluding participating customers) via a Synthetic Buyback later this year.",
  note="ASML received EUR 3.02 billion for issuing shares to two of the three participating customers, Intel and Samsung, and expects to receive EUR 838 million from TSMC on 31 October.")
P("Q4 FY12", "We plan net sales for 2013 at a similar level to that of 2012, with a slow Q1 start, recovering in Q2 and a relatively large second half.",
  cash_return="For regulatory reasons, ASML will not announce any new share buy back program before Cymer’s Extraordinary General Meeting of Shareholders, which will be held on 5 February 2013.",
  note="In the fourth quarter ASML released EUR 119.5 million of its liability for unrecognized tax benefits after successful conclusion of tax audits in different jurisdictions, which resulted in a net tax benefit of EUR 115.8 million for the quarter.")
P("Q1 FY13", "lithography investments in memory are still muted, memory chip price recovery and discussions on scanner shipment capability are signs of potential upside for second half deliveries",
  cash_return="ASML announces share buy-back program of up to EUR 1 billion until end-2014", note="ASML reiterates expectation for full-year 2013 sales at a level similar to that of 2012")
P("Q2 FY13", "ASML expects full-year 2013 sales at a level of up to EUR 5 billion (excluding an expected contribution of about EUR 180 million from Cymer)",
  cash_return="Up to 1 July 2013, ASML acquired 1.4 million shares for a total consideration of EUR 84.7 million.",
  note="The accounting impact of the preliminary purchase price allocation and the Cymer consolidation negatively impacted the Q2 gross margin by 1.2 percentage points and the net income margin by 2.1 percentage points.")
P("Q3 FY13", "we see demand in the first half of 2014 at a level consistent with our H2 2013 net sales, excluding additional Extreme Ultraviolet (EUV) system sales which are incremental until insertion into volume production",
  cash_return="Through 30 September 2013, ASML has acquired 2.2 million shares under this program for total consideration of EUR 136.3 million.")
PQ = {p["quarter"]: p for p in PR}
sheet["prints"] += PR

# ── the full years: the Q4 release, then the 20-F ──
LOSS09 = "a loss: €(0.35) a diluted share"
YEARS = {}
for y, sid in TWENTYF.items():
    order = (lambda v: v) if y < 2011 else (lambda v: v[::-1])
    g5 = lambda lab, kind="k": order(row(sid, lab, 5, kind, "t"))
    YEARS[y] = v = {"revenue": g5("Net sales"), "gp": g5("Gross profit on sales"), "oi": g5(r"Income(?: \(loss\))? from operations"), "pt": g5(r"Income(?: \(loss\))?(?: from operations)? before income taxes"),
                    "tx": g5(r"\(Provision for\) benefit from income taxes"), "ni": g5(r"Net income \(loss\)"), "eps": g5(r"Diluted net income \(loss\) per ordinary share", "eps"), "sh": g5("Diluted"),
                    "cfo": g5("Net cash provided by (?:total )?operating activities"), "cx": g5("Purchases? of property, plant and equipment")}
    assert [a + b for a, b in zip(v["pt"], v["tx"])] == v["ni"], (y, v["pt"], v["tx"], v["ni"])
    r = RESULTS[f"Q4 FY{y % 100:02d}"]
    k4 = lambda lab, kind="m", u=1000: [x * u for x in (lambda z: z[2:4] if r in OLD_FIRST else z[2:4][::-1])(row(r, lab, 4, "k" if sid == "AM23" and kind == "m" else kind))]
    u = 1 if sid == "AM23" else 1000
    A = {k: k4(LINE[k], u=u) for k in ("sales", "gp", "oi")}
    A.update(pt=k4(r"Income(?: \(loss\))?(?: from operations)? before income taxes", u=u), tx=k4(r"(?:\(?Provision for\)?(?: benefit from)?|Benefit from \(provision for\)) income taxes", u=u), sh=k4("Diluted", u=u))
    if y == 2012:                                # the release prints the released tax liabilities on a row of their own
        rel = need(r, "Benefit from release of liability for unrecognized tax benefits | 119.5 | 4 | — | 92.5 | 4 | —", "f")
        A["tx"][1] += 92500
    e = k4(r"Diluted net income(?: \(loss\))? per ordinary share", "eps", 1)
    for k, kk in (("sales", "revenue"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tx", "tx"), ("sh", "sh")):
        tol = 110
        assert abs(A[k][1] - v[kk][4]) <= tol + (40 if k == "sh" else 0), (y, k, A[k], v[kk][4])
    assert e[1] == v["eps"][4], (y, e)
    assert abs(sum(OWN[f"Q{q} FY{y % 100:02d}"]["sales"] for q in range(1, 5)) - v["revenue"][4] / 1000) < 0.21, y
    note = {2009: "FY09, a loss, left out", 2010: "FY2010 as released on 2011-01-19", 2011: "FY2011 as released on 2012-01-18",
            2012: "FY2012 as released on 2013-01-17, with its tax benefit of €92.5 million from released tax liabilities: no figure for the year without it is given (the release's adjusted EPS of €2.80 is on basic shares, without those issued to customers)"}[y]
    fy = f"FY{y % 100:02d}"
    PQ[f"Q4 {fy}"]["fy_actual"] = {
        "fy": y, "fy_label": fy, "eps_normalized": e[1] if e[1] > 0 else None, "revenue_eur_b": round(A["sales"][1] / 1e6, 6), "diluted_shares_m": round(A["sh"][1] / 1000, 3), "normalization_note": note,
        "op_margin": round(A["oi"][1] / A["sales"][1] * 100, 2), "op_margin_note": f"{fy}, {r}", "pretax_margin": round(A["pt"][1] / A["sales"][1] * 100, 2), "pretax_margin_note": f"{fy}, {r}",
        "gross_margin": round(A["gp"][1] / A["sales"][1] * 100, 2), "sales_growth": r1(pct(*A["sales"])), "tax_rate": round(-A["tx"][1] / A["pt"][1], 4), "tax_note": f"{fy} income taxes over pre-tax income"
        + (" (a benefit on a loss)" if A["pt"][1] < 0 else ""), **({"excluded_note": LOSS09} if e[1] <= 0 else {})}
need("AM43", "Adjusted EPS is calculated using the weighted average number of shares outstanding excluding the shares issued (in October and November 2012) to the participants in the Customer Co-Investment Program.")
need("AM43", "EPS (in euro) | 0.66 | 0.65 | 2.70 | 3.45")
need("AM43", "Adjusted EPS* (in euro) | 0.73 | 0.67 | 2.80 | 3.45")
assert PQ["Q4 FY09"]["fy_actual"]["eps_normalized"] is None and [PQ[f"Q4 FY{y}"]["fy_actual"]["eps_normalized"] for y in (10, 11, 12)] == [2.33, 3.42, 2.68]

prevv = sheet["history_vintages"][-1]
assert prevv["sources"] == ["AM17"]
chain = ["AM17"]
LEAD = {2009: "one of the world’s leading providers of advanced technology systems for the semiconductor industry", 2010: "one of the world’s leading providers of advanced technology systems for the semiconductor industry",
        2011: "one of the world’s leading providers (measured in revenues) of advanced technology systems for the semiconductor industry",
        2012: "one of the world’s leading providers (measured in revenue) of lithography systems for the semiconductor industry"}
CYC2 = "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, the timing, duration and volatility of which are difficult to predict."
CASH = {2009: "To the extent that our cash and cash equivalents exceeds this target and there are no investment opportunities that we wish to pursue, we will return excess cash to our shareholders.",
        2010: "In addition to dividend payments, to the extent the level of cash and cash equivalents exceeds this target level and there are no investment opportunities that we wish to pursue, we intend to return cash to our shareholders through share buybacks or repayment of capital.",
        2011: "We intend to return cash to our shareholders on a regular basis in the form of dividend payments and, subject to our actual and anticipated liquidity requirements and other relevant factors, share buy backs or repayment of capital.",
        2012: "We intend to return cash to our shareholders on a regular basis in the form of dividend payments and, subject to our actual and anticipated liquidity requirements and other relevant factors, share buybacks or capital repayment."}
DIVQ = {2009: (0.20, "A proposal will be submitted to the Annual General Meeting of Shareholders on March 24, 2010 to declare a dividend for 2009 of EUR 0.20 per ordinary share of EUR 0.09."),
        2010: (0.40, "A proposal will be submitted to the Annual General Meeting of Shareholders on April 20, 2011, to declare a dividend for 2010 of EUR 0.40 per outstanding ordinary share of EUR 0.09."),
        2011: (0.46, "For 2011, a proposal to declare a dividend of EUR 0.46 per ordinary share of EUR 0.09 nominal value will be submitted to the Annual General Meeting of Shareholders to be held on April 25, 2012."),
        2012: (0.53, "For 2012, a proposal to declare a dividend of EUR 0.53 per ordinary share of EUR 0.09 nominal value will be submitted to the AGM to be held on April 24, 2013.")}
NORM = ("U.S. GAAP diluted EPS; FY06 and FY07 as restated for award credits (FY07 also for a tax correction); FY08 with its restructuring and impairment charges of €138 million: no figure for the year without them "
        "is given; FY09, a loss, left out")
NAMES = ("Japan", "Korea", "Singapore", "Taiwan", "Rest of Asia", "Europe", "United States")
for y, sid in TWENTYF.items():
    v, fy = YEARS[y], f"FY{y % 100:02d}"
    yrs = [str(z) for z in range(y - 4, y + 1)]
    H = {k: dict(prevv[k]) for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")}
    for i, z in enumerate(yrs):                 # each year from the latest 20-F that prints it; the ones that repeat it must agree
        if int(z) < 2004:
            continue
        new = {"eps_normalized": v["eps"][i], "revenue_eur_b": round(v["revenue"][i] / 1e6, 6), "diluted_shares_m": round(v["sh"][i] / 1000, 3)}
        for k, x in new.items():
            assert z not in H[k] or H[k][z] == x, (sid, z, k, H[k][z], x)
            if k != "eps_normalized" or x > 0:
                H[k][z] = x
            else:
                assert z == "2009" and x == -0.35
    H = {k: {z: h[z] for z in sorted(h)} for k, h in H.items()}
    chain.insert(0, sid)
    L = LINES[(sid, "t")]
    st = next(i for i, x in enumerate(L) if "attributed to the geographic location in which the customers" in x)

    def region(z):
        i = next(j for j in range(st, len(L)) if L[j] == str(z))
        out = {}
        for x in L[i + 1:i + 9]:
            c = x.split(" | ")
            out[c[0]] = int(c[1].replace(",", ""))
            check(sid, x)
        return out
    r0, r1_ = region(y - 1), region(y)
    assert sum(r1_[z] for z in NAMES) == r1_["Total"] == v["revenue"][4] and sum(r0[z] for z in NAMES) == r0["Total"] == v["revenue"][3], (sid, r0, r1_)
    lead = need(sid, LEAD[y])
    cyc = need(sid, "The Semiconductor Industry is Highly Cyclical and We May Be Adversely Affected by Any Downturn")
    cyc2 = need(sid, CYC2 if y < 2012 else CYC2.replace("the timing, duration and volatility of which are", "of which the timing, duration and volatility are"))
    few = need(sid, "A High Percentage of Net Sales Is Derived from a Few Customers")
    div, dq = DIVQ[y]
    need(sid, dq)
    vint = {
        "published": PUB[sid], "sources": list(chain), "fy_label": fy, "company": "ASML Holding N.V.", "exchange": "Euronext Amsterdam", "symbol": "ASML",
        "business_line": "lithography systems for makers of integrated circuits", "kind": "CYCLICAL",
        "why": f"The FY{y} 20-F calls ASML '{lead}' and names as a risk: '{cyc}'; '{cyc2}' It adds: '{few}'",
        **{k: H[k] for k in H}, "eps_excluded": {"2009": LOSS09}, "eps_first_excluded": {"2003": prevv["eps_first_excluded"]["2003"]}, "pe_window_start": "2004-01-01",
        "normalization": NORM + ("; FY12 with its tax benefit of €92.5 million from released tax liabilities: no figure for the year without it is given" if y == 2012 else ""),
        "prev_fy_op_margin": round(v["oi"][4] / v["revenue"][4] * 100, 2), "prev_fy_op_margin_note": f"{fy}, {sid}", "prev_fy_pretax_margin": round(v["pt"][4] / v["revenue"][4] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy}, {sid}", "prev_fy_gross_margin": round(v["gp"][4] / v["revenue"][4] * 100, 2), "prev_fy_sales_growth": r1(pct(v["revenue"][3], v["revenue"][4])),
        "tax_rate": round(-v["tx"][4] / v["pt"][4], 4), "tax_note": f"{fy} income taxes over pre-tax income" + (" (a benefit on a loss)" if v["pt"][4] < 0 else "") + f", {sid}",
        "margin_signal_name": "Operating margin change", "groups": [[z, round(r1_[z] / 1e6, 6), r1(pct(r0[z], r1_[z]))] for z in sorted(NAMES, key=lambda z: -r1_[z])],
        "groups_basis": f"{fy} net sales by customer location", "fcf_label": fy, "fcf_b": round((v["cfo"][4] + v["cx"][4]) / 1e6, 4),
        "fcf_note": f"operating cash flow €{v['cfo'][4] / 1000:,.1f}M less property, plant and equipment €{-v['cx'][4] / 1000:,.1f}M",
        "dividend_annual": div, "dividend_note": f"proposed for {y} ({sid})", "cash_return_text": need(sid, CASH[y])}
    if y >= 2011:
        assert "cloud" not in load(sid).lower(), sid
        vint["theme_reads"] = {"CLOUD": f"is not named in the FY{y} 20-F"}
    sheet["history_vintages"].append(vint)
    prevv = vint
assert prevv["eps_normalized"] == {"2004": 0.49, "2005": 0.64, "2006": 1.26, "2007": 1.41, "2008": 0.74, "2010": 2.33, "2011": 3.42, "2012": 2.68}

# ── outlooks: next-quarter net sales as a level against the year-ago quarter; one-sided for Q4 2011, with the year's net sales as a level beside it ──


def guide(q, quote, level=None, display=None, bound=False):
    """The outlook for the quarter after q, from q's release; the year-ago quarter is the second of its five quarters."""
    sid, nq = RESULTS[q], qkey(q, -1)
    g = {"published": PUB[sid], "source": sid, "doc": f"release of {PUB[sid]}", "quarter": nq, "fy": 2000 + int(nq[-2:]), "quote": need(sid, quote), "display": need(sid, display) if display else None}
    if level:
        p = OWN[q]["five"][1]
        o = OWN.get(qkey(nq, 4))
        assert o and abs(o["sales"] - p) < 0.111
        g.update(level_m=level, prior_sales_m=p, prior_source=sid, prior_label=f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}", yoy_pct=[r1(pct(p, x)) for x in level])
    if bound:
        g["bound"] = True
    sheet["guides"].append(g)


guide("Q4 FY09", "ASML expects net sales of around EUR 700 million in Q1 2010 and of around EUR 950 million in Q2 2010.", [700, 700], "We expect gross margin in Q1 2010 of about 40 percent.")
guide("Q1 FY10", "ASML expects Q2 2010 net sales of around EUR 1 billion, EUR 50 million higher than guided at the publication of our Q4 2009 results, and gross margin in Q2 2010 of about 42 percent.", [1000, 1000])
guide("Q2 FY10", "ASML expects Q3 2010 net sales of around EUR 1.1 billion, and gross margin in Q3 2010 of about 43 percent.", [1100, 1100])
guide("Q3 FY10", "ASML expects Q4 2010 net sales of around EUR 1.3 billion, confirming our full year 2010 forecast for sales to grow 10 to 15 percent above our historical peak sales of EUR 3.8 billion.", [1300, 1300],
      "ASML expects a gross margin in Q4 2010 of around 44 percent.")
guide("Q4 FY10", "ASML expects Q1 2011 net sales of around EUR 1.4 billion.", [1400, 1400], "ASML expects a gross margin in Q1 2011 of between 44 and 45 percent.")
guide("Q1 FY11", "ASML expects Q2 2011 net sales of around EUR 1.5 billion and gross margin in Q2 2011 of about 45 percent.", [1500, 1500], "expect order intake of between EUR 900 million and EUR 1 billion in Q2 2011")
guide("Q2 FY11", "For the third quarter 2011, ASML expects net sales of around EUR 1.4 billion, including two second generation EUV systems which represent total sales of around EUR 80 million with zero profit margin.", [1400, 1400],
      "All other sales (excluding EUV) are expected to have a gross margin in Q3 2011 of about 44 percent (about 42 percent for sales including EUV).")
_fy10 = YEARS[2010]["revenue"][4] / 1000
sheet["guides"].append({"published": PUB["AM31"], "source": "AM31", "doc": f"release of {PUB['AM31']}", "quarter": "Q4 FY11", "fy": 2011, "quote": need("AM31", "ASML expects full year 2011 sales to hit a record level of about EUR 5.5 billion."),
                        "display": need("AM31", "For the fourth quarter 2011, ASML expects net sales of above EUR 1.1 billion"), "fy_level_m": [5500, 5500], "fy_prior_sales_m": r1(_fy10), "fy_growth_pct": [r1(pct(_fy10, 5500))] * 2})
guide("Q3 FY11", "For the fourth quarter 2011, ASML expects net sales of above EUR 1.1 billion, including one second generation EUV system representing around EUR 40 million of sales with zero profit margin.",
      display="All other sales (excluding EUV) are expected to have a gross margin in Q4 2011 of about 42 percent (about 41 percent for sales including EUV).", bound=True)
guide("Q4 FY11", "For the first quarter 2012, ASML expects net sales of about EUR 1.2 billion.", [1200, 1200], "Sales are expected to have a gross margin in Q1 2012 of about 43 percent.")
guide("Q1 FY12", "For the second quarter 2012, ASML expects net sales of about EUR 1.2 billion, gross margin of about 43 percent, R&D costs at EUR 145 million and SG&A costs at EUR 55 million.", [1200, 1200])
guide("Q2 FY12", "For the third quarter 2012, ASML expects net sales of about EUR 1.2 billion, gross margin of about 43 percent, R&D costs at EUR 145 million and SG&A costs at EUR 60 million.", [1200, 1200])
guide("Q3 FY12", "For the fourth quarter of 2012, ASML expects net sales of about EUR 1 billion, gross margin of about 41 percent, R&D costs at EUR 155 million and SG&A costs at EUR 64 million.", [1000, 1000])
guide("Q4 FY12", "For the first quarter of 2013, ASML expects net sales of about EUR 850 million, gross margin of about 38 percent, R&D costs of EUR 185 million, other income of EUR 16 million which consists of contributions from "
      "participants of the Customer Co-Investment Program and SG&A costs of EUR 63 million including EUR 6 million in expenses related to the pending Cymer acquisition.", [850, 850])
guide("Q1 FY13", "For the second quarter of 2013, ASML expects net sales of about EUR 1.1 billion, a gross margin of between 41 and 42 percent, R&D costs of EUR 187 million", [1100, 1100])
guide("Q2 FY13", "For the third quarter of 2013, ASML (including Cymer) expects net sales of about EUR 1.3 billion, a gross margin of about 40 percent, R&D costs of about EUR 245 million", [1300, 1300])
guide("Q3 FY13", "For the fourth quarter of 2013, ASML expects net sales of around EUR 1.8 billion, a gross margin of 43-44 percent, R&D costs of about EUR 255 million", [1800, 1800])

for sid, x, words in (("AM22", 0.20, "ASML will submit a proposal to the 2010 General Meeting of Shareholders to declare an unchanged dividend paid in respect of 2009 of EUR 0.20 per ordinary share"),
                      ("AM27", 0.40, "ASML will submit a proposal to the 2011 General Meeting of Shareholders to declare a dividend in respect of 2010 of EUR 0.40 per ordinary share"),
                      ("AM32", 0.46, "we will submit a proposal to the 2012 Annual General Meeting of Shareholders (AGM) to declare a dividend in respect of 2011 of EUR 0.46 per ordinary share"),
                      ("AM43", 0.53, "we will submit a proposal to the 2013 Annual General Meeting of Shareholders (AGM) to declare a dividend in respect of 2012 of EUR 0.53 per ordinary share")):
    sheet["dividends"].append({"published": PUB[sid], "source": sid, "annual": x, "note": f"the release of {PUB[sid]}: '{need(sid, words)}'"})


def note(sid, *quotes):
    sheet["notes"].append({"published": PUB[sid], "source": sid, "topic": "action", "text": "; ".join(f"'{need(sid, s)}'" for s in quotes)})


note("AM35", "ASML may issue up to an aggregate 25 percent minority equity stake to customers. The entire cash proceeds from the share issuance will be returned to ASML shareholders (not including participating customers).",
     "Intel is the first participant in the customer co-investment program, and has committed to acquire up to a 15% equity ownership interest at a subscription price of EUR 39.91 per share")
note("AM37", "TSMC has joined its Customer Co-Investment Program for innovation, committing to invest EUR 276 million in research and development of next generation lithography technologies", "EUR 838 million in a 5 percent ASML equity stake")
note("AM38", "Samsung Electronics has joined its Customer Co-Investment Program for Innovation and has committed to contribute EUR 276 million")
note("AM39", "it has issued the shares for two of the three participating customers in its Customer Co-Investment Program, issuing a total of 75,573,452 shares to two Dutch Foundations")
note("AM41", "they have entered into a definitive agreement under which ASML will acquire all outstanding shares of Cymer in a cash-and-stock transaction currently valued at EUR 1.95 billion")
xq = need("AM42", "ASML will proceed with the cash capital repayment of EUR 9.18 per ordinary share and the consolidation of outstanding ordinary shares (the reverse stock split) in a ratio of 77 shares for every 100 shares "
          "and confirms that the ex-entitlement date will be 26 November 2012")
note("AM42", xq)
note("AM46", "they have completed the previously announced merger pursuant to which ASML has acquired Cymer", "ASML’s share capital will increase by approximately 36.5 million shares as a result of the merger.")
sheet["share_exchanges"].append({"published": PUB["AM42"], "source": "AM42", "effective": "2012-11-26", "ratio": [77, 100], "quote": xq, "eps_restated": False})
sheet["later_price_series_fixes"] = [FIX2]

# the one-off test, EUR millions: reported net income against that without the listed items
ONE = {"2010": {"net_income": 1021.8, "items": {}, "source": "AM28"}, "2011": {"net_income": 1467.0, "items": {}, "source": "AM33"},
       "2012": {"net_income": 1146.3, "items": {"tax benefit from released tax liabilities, the year": 92.5, "costs of the offer for Cymer, before tax": -14}, "source": "AM43",
                "quote": need("AM43", "SG&A of EUR 79.5 million reflected exceptional additional costs of EUR 14 million, related to the acquisition offer for Cymer.")}}
for y, o in ONE.items():
    assert abs(o["net_income"] - YEARS[int(y)]["ni"][4] / 1000) < 0.051
    clean = o["net_income"] - sum(o["items"].values())
    o["net_income_without"] = r1(clean)
    assert 0.5 * clean < o["net_income"] < 2 * clean
    o["verdict"] = "kept"
sheet["one_off_tests"].update(ONE)
sheet["one_off_tests"]["2009"] = {"net_income": YEARS[2009]["ni"][4] / 1000, "items": {}, "source": "AM23", "verdict": "a loss, and no company figure without one-off items: excluded"}

out = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_asml_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} outlooks, {sum(map(len, CHECK.values()))} strings on the new checklist")
