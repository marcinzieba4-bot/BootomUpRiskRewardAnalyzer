#!/usr/bin/env python3
"""
Extend retro/facts/ASML.json (ASML Holding N.V., Euronext Amsterdam: ASML; SEC CIK 937966) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "ASML 2018-2021"). The constants, load(), check(), need(), num() and row() are gen_asml.py's own, prices(), the source loop and five()
gen_asml_2014.py's, each taken from its source.

    python3 retro/tools/edgar.py index 937966 DIR             # and the downloads of the earlier generators, if the sheet is to be rebuilt from nothing
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2018-01-01 --to 2021-12-31 --forms 6-K 6-K/A 20-F 20-F/A
    python3 -I retro/generators/asml/gen_asml_2018.py DIR     # -> retro/facts/ASML.json, DIR/checklist_asml_2018.json (--check compares; --urls lists documents)
    python3 -I retro/tools/verbatim.py DIR/checklist_asml_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_asml_2014.py writes. To rebuild from nothing,
run gen_asml.py, gen_asml_2010.py, gen_asml_2014.py, then this file. Asserted: sales less cost of sales give the gross profit; the operating result adds up; the
printed margins; the column order by the sales of the quarter before; each quarter shown again against that quarter's own release (none moved in this range); the
quarters add to the year; each full year agrees between the release and the 20-F after it; a later 20-F repeats the earlier ones but for FY2016 and FY2017, which the
revenue and lease standards adopted on 2018-01-01 restate (the presentation of 2019-01-23 first, then the 20-F of 2019-02-06); regions add to sales; the one-off
test; the words of every later theme, counted in each 20-F; and the closes agree with the highs and lows of the FY2017 20-F, the last with a price table, and
after it with the year-end closes and the monthly average prices of the shares bought back. Only filings dated to 2021-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src14 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("gen_asml.py", "gen_asml_2014.py"))
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_asml.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "d4746b0d5fd13dc317d5c0c6e9e4310d0c1c00722f750021d69cb9ea3a677d8b"
# accession, dateline as printed (None: a 20-F, dated by its acceptance), its day, title, what it supports
SRC = {
    "AM75": ("0000937966-18-000003", "January 17, 2018", "2018-01-17", "Q4 and full-year 2017 results", "the Q4 2017 print, the FY2017 figures, the dividend proposed for 2017, the share buyback program and the outlook for Q1 2018"),
    "AM76": ("0000937966-18-000007", None, None, "FY2017 Form 20-F", "the FY2017 history vintage; the business, industry and dividend sentences"),
    "AM77": ("0000937966-18-000011", "April 18, 2018", "2018-04-18", "Q1 2018 results", "the Q1 2018 print and the outlook for Q2 2018"),
    "AM78": ("0000937966-18-000014", "July 18, 2018", "2018-07-18", "Q2 2018 results", "the Q2 2018 print and the outlook for Q3 2018"),
    "AM79": ("0000937966-18-000019", "October 17, 2018", "2018-10-17", "Q3 2018 results", "the Q3 2018 print and the outlook for Q4 2018"),
    "AM80": ("0001193125-18-321882", "November 8, 2018", "2018-11-08", "Investor Day 2018", "the net sales named for 2020 and 2025"),
    "AM81": ("0001193125-18-340472", "3 December 2018", "2018-12-03", "Fire at a supplier", "the delays expected at the start of 2019"),
    "AM82": ("0000937966-19-000003", "January 23, 2019", "2019-01-23", "Q4 and full-year 2018 results", "the Q4 2018 print, the FY2018 figures, FY2016 and FY2017 as restated for the new revenue and lease standards, the provision for the settlement with Nikon, the dividend proposed for 2018 and the outlook for Q1 2019"),
    "AM83": ("0000937966-19-000007", None, None, "FY2018 Form 20-F", "the FY2018 history vintage, with FY2016 and FY2017 as restated; the business, industry and dividend sentences"),
    "AM84": ("0000937966-19-000012", "April 17, 2019", "2019-04-17", "Q1 2019 results", "the Q1 2019 print and the outlook for Q2 2019"),
    "AM85": ("0000937966-19-000016", "July 17, 2019", "2019-07-17", "Q2 2019 results", "the Q2 2019 print and the outlook for Q3 2019"),
    "AM86": ("0000937966-19-000019", "October 16, 2019", "2019-10-16", "Q3 2019 results", "the Q3 2019 print, the first interim dividend and the outlook for Q4 2019"),
    "AM87": ("0000937966-20-000003", "January 22, 2020", "2020-01-22", "Q4 and full-year 2019 results", "the Q4 2019 print, the FY2019 figures, the dividend proposed for 2019, the share buyback program and the outlook for Q1 2020"),
    "AM88": ("0000937966-20-000011", None, None, "FY2019 Form 20-F", "the FY2019 history vintage; the business, industry and dividend sentences"),
    "AM89": ("0001193125-20-089921", "March 30, 2020", "2020-03-30", "Update on expected Q1 2020 results", "the lower outlook for Q1 2020 and the pause in share buybacks"),
    "AM90": ("0000937966-20-000014", "April 15, 2020", "2020-04-15", "Q1 2020 results", "the Q1 2020 print and the withheld outlook for Q2 2020"),
    "AM91": ("0000937966-20-000017", "July 15, 2020", "2020-07-15", "Q2 2020 results", "the Q2 2020 print, the agreement to acquire Berliner Glas and the outlook for Q3 2020"),
    "AM92": ("0000937966-20-000020", "October 14, 2020", "2020-10-14", "Q3 2020 results", "the Q3 2020 print, the interim dividend and the outlook for Q4 2020"),
    "AM93": ("0000937966-21-000003", "January 20, 2021", "2021-01-20", "Q4 and full-year 2020 results", "the Q4 2020 print, the FY2020 figures, the dividend proposed for 2020 and the outlook for Q1 2021"),
    "AM94": ("0000937966-21-000007", None, None, "FY2020 Form 20-F", "the FY2020 history vintage; the business, industry and dividend sentences"),
    "AM95": ("0000937966-21-000012", "April 21, 2021", "2021-04-21", "Q1 2021 results", "the Q1 2021 print and the outlook for Q2 2021"),
    "AM96": ("0001193125-21-156134", "April 30, 2021", "2021-05-03", "Technical glass division of Berliner Glas sold", "the sale of a part of Berliner Glas"),
    "AM97": ("0000937966-21-000016", "July 21, 2021", "2021-07-21", "Q2 2021 results", "the Q2 2021 print, the share buyback program and the outlook for Q3 2021"),
    "AM98": ("0001193125-21-285965", "September 29, 2021", "2021-09-29", "Investor Day 2021", "the revenue named for 2025"),
    "AM99": ("0000937966-21-000019", "October 20, 2021", "2021-10-20", "Q3 2021 results", "the Q3 2021 print, the interim dividend, the agreement to sell the medical business of Berliner Glas and the outlook for Q4 2021"),
}
RESULTS = {"Q4 FY17": "AM75", "Q1 FY18": "AM77", "Q2 FY18": "AM78", "Q3 FY18": "AM79", "Q4 FY18": "AM82", "Q1 FY19": "AM84", "Q2 FY19": "AM85", "Q3 FY19": "AM86", "Q4 FY19": "AM87",
           "Q1 FY20": "AM90", "Q2 FY20": "AM91", "Q3 FY20": "AM92", "Q4 FY20": "AM93", "Q1 FY21": "AM95", "Q2 FY21": "AM97", "Q3 FY21": "AM99"}
TWENTYF = {2017: "AM76", 2018: "AM83", 2019: "AM88", 2020: "AM94"}
DOC = {s: {"t": "20-F"} if v[1] is None else {"t": "EX-99.1", "f": "EX-99.3"} if s in RESULTS.values() else {"t": "EX-99.2" if s == "AM96" else "EX-99.1"} for s, v in SRC.items()}
DOC["AM82"]["p"] = "EX-99.2"                                   # its presentation prints the five years with FY2016 and FY2017 restated
NEW_FIRST = set()                                              # every table is oldest first in this range
exec(compile(_part("FILE, TXT, LINES, CHECK", "# ── prices as traded ──"), "gen_asml.py (readers)", "exec"))
KIND["pc"] = r"\(?\d[\d,]*\.\d%?"

# ── the 2008-2017 sheet, unchanged ──
sheet = json.load(open(OUT, encoding="utf-8"))
exec(compile(_part('sheet["sources"] = {k: v', "base = hashlib", _src14), "gen_asml_2014.py (the cut)", "exec"))
base = hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest()
assert base == BASE_SHA, ("the 2008-2017 facts are not the ones gen_asml_2014.py writes", base)

exec(compile(_part("def prices():", "# ── price proof", _src14), "gen_asml_2014.py (prices, sources)", "exec"))
sheet["sources"]["AM96"]["filed"] = "dated by the release's own dateline, 2021-04-30, hour unknown: counted from the next trading day"

# ── price proof: the highs and lows of the FY2017 20-F, then year-end closes and the average prices of shares bought back ──
# The FY2017 20-F, like the one before it, prints the days before the dividend of May 2016 less that dividend.
_d16 = [v for v in retro_tool.chart("ASML.AS")["events"]["dividends"].values() if dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m") in ("2016-04", "2016-05")]
assert len(_d16) == 1
EX16 = dt.datetime.fromtimestamp(_d16[0]["date"] + 7200, dt.timezone.utc).date().isoformat()
ADJ16 = 1 - 1.05 / PX[max(d for d in DAYS if d < EX16)]
as_printed = lambda d: PX[d] * (ADJ16 if "2016-01-01" <= d < EX16 else 1)
HL, n_proof = sheet["price_basis"]["high_low"], 0
for y in range(2013, 2018):
    v = row("AM76", str(y), 4, "eps", "t", after="Annual Information")
    z = [round(as_printed(d), 2) for d in DAYS if d[:4] == str(y)]
    assert abs(max(z) - v[2]) < 0.0111 and abs(min(z) - v[3]) < 0.0111, (y, v, max(z), min(z))
    n_proof += 2
    HL.setdefault(str(y), {"source": "AM76", "high": v[2], "low": v[3]})
for y in (2016, 2017):
    for q, o in enumerate(("1st", "2nd", "3rd", "4th"), 1):
        v = row("AM76", f"{o} quarter {y}", 4, "eps", "t")
        z = [round(as_printed(d), 2) for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
        assert abs(max(z) - v[2]) < 0.0111 and abs(min(z) - v[3]) < 0.0111, (y, q, v, max(z), min(z))
        n_proof += 2
        HL.setdefault(f"Q{q} {y}", {"source": "AM76", "high": v[2], "low": v[3]})
n_end = 0
for sid, y0 in (("AM88", 2015), ("AM94", 2016)):                # year-end closes, to a tenth of a euro
    load(sid)
    x = next(x for x in LINES[(sid, "t")] if x.startswith("ASML share price (closing price on Euronext Amsterdam in €) |"))
    check(sid, x)
    for i, c in enumerate(x.split(" | ")[1:]):
        d = max(d for d in DAYS if d[:4] == str(y0 + i))
        if y0 + i == 2015:                                      # the vendor's series has no row for 2015-12-31, the day of this close
            assert d == "2015-12-30" and c == "82.6"
            continue
        assert abs(PX[d] - float(c)) < 0.0501, (sid, d, c, PX[d])
        n_end += 1
        sheet["price_basis"]["single_closes"].setdefault(d, {"source": sid, "printed": float(c), "close": round(PX[d], 2)})
MON = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), 1)}
_raw = {d: v for d, v in __import__("build_acn").load_series("ASML.AS").items()}
n_buy = 0
for y, sid in TWENTYF.items():                                  # each month's average price paid lies between its lowest and highest price
    load(sid)
    for x in LINES[(sid, "t")]:
        m = re.match(rf"([A-Z][a-z]+) (\d+) - (\d+), {y} \| [\d,]+ \| (\d+\.\d\d) \|", x)
        if m:
            days = [d for d in DAYS if d[:7] == f"{y}-{MON[m.group(1)]:02d}" and int(m.group(2)) <= int(d[8:]) <= int(m.group(3))]
            assert min(_raw[d][1] for d in days) <= float(m.group(4)) <= max(_raw[d][0] for d in days), (sid, x)
            check(sid, x)
            n_buy += 1
print(f"price proof: {n_proof} highs and lows of AM76 equal the closes, the days before {EX16} at {ADJ16:.5f}; {n_end} year-end closes; {n_buy} monthly average prices of shares bought lie within the month's range")

# ── the prints ──
NEXT = {1: "Q2 {} print (the quarter ends around the end of June)", 2: "Q3 {} print (the quarter ends around the end of September)",
        3: "Q4 {} print (the quarter ends in December)", 4: "Q1 {} print (the quarter ends around the end of March)"}
PR = []
exec(compile(_part("OWN = {p[", "def add_print(", _src14), "gen_asml_2014.py (five quarters)", "exec"))
ASC = {"Q1 FY18": "The comparative figures for the quarter and year ended have not been adjusted to reflect these changes in accounting policy.",
       "Q2 FY18": "The comparative figures for the three and six month ended have not been adjusted to reflect these changes in accounting policies."}
AS606 = "As of January 1, 2018, ASML has adopted the new Revenue Recognition Standard (ASC 606) and Lease Standard (ASC 842)."
HNA = {2018: r"Our systems net bookings include all system sales orders for which written authorizations have been accepted \(for EUV starting with the NXE:3350B and excluding the High.NA systems\)",
       2019: r"Our systems net bookings include all system sales orders for which written authorizations have been accepted \(for EUV excluding the (?:High.NA|EUV 0.55 NA \(High.NA\)) systems\)"}


def add_print(q, quote, cash_return=None, note=None):
    sid, n, y = RESULTS[q], int(q[1]), 2000 + int(q[-2:])
    F = {k: five(sid, lab, optional=k == "other") or [0.0] * 5 for k, lab in LINE.items()}
    for k in ("cogs", "rd", "sga"):                      # costs are printed in parentheses
        assert max(F[k]) < 0
        F[k] = [-x for x in F[k]]
    oth = F["other"]
    gpp, oip = (five(sid, lab, "pc", RAT) for lab in ("Gross profit as a percentage of net sales", "Income from operations as a percentage of net sales"))
    eps, basic, sh = five(sid, "Diluted net income per ordinary share", "eps"), five(sid, "Basic net income per ordinary share", "eps"), five(sid, "Diluted")
    B = lambda lab: five(sid, lab, after=BAL)
    inv, cash, debt, sti = B("Inventories, net"), B("Cash and cash equivalents"), B("Long-term debt"), B("Short-term investments")
    assert OWN[qkey(q, 1)]["sales"] == F["sales"][3], (q, "the order of the columns")
    for i in range(5):
        assert abs(F["sales"][i] - F["cogs"][i] - F["gp"][i]) < 0.11 and abs(F["gp"][i] + oth[i] - F["rd"][i] - F["sga"][i] - F["oi"][i]) < 0.21, (q, i, "the statement does not add up")
        assert abs(F["gp"][i] / F["sales"][i] * 100 - gpp[i]) < 0.09 and abs(F["oi"][i] / F["sales"][i] * 100 - oip[i]) < 0.09, (q, i, "margins")
        assert abs(F["ni"][i] / sh[i] - eps[i]) < 0.0101, (q, i, "diluted EPS")
        k0 = qkey(q, 4 - i)
        o = OWN[k0] if i < 4 else {}                     # the quarter shown again against its own release
        for k, x in () if i == 4 else (("sales", F["sales"][i]), ("gp", F["gp"][i]), ("rd", F["rd"][i]), ("sga", F["sga"][i]), ("oi", F["oi"][i]), ("eps", eps[i]), ("inv", inv[i])):
            if abs(x - o[k]) >= 0.111 or (k == "eps" and x != o[k]):
                RESTATED.setdefault((k0, k), []).append((q, o[k], x))
    bv, bu = five(sid, r"Value of booked systems \(EUR millions?\)", "int", RAT), five(sid, r"Net bookings lithography systems \(in units\)", "int", RAT)
    sold = five(sid, r"Sales of lithography systems \(in units\)", "int", RAT)
    bl = [x for x in LINES[(sid, "f")] if re.match(r"(?:Value of systems|Lithography systems) backlog", x)]
    assert bool(bl) == (q == "Q4 FY17")                  # the tables give the backlog for the last time in the release of 2018-01-17
    if bl:
        lv, lu = five(sid, r"Value of systems backlog \(EUR millions?\)", "int", RAT), five(sid, r"Lithography systems backlog \(in units\)", "int", RAT)
        scope = f"; backlog €{lv[4]:,.0f}M for {lu[4]:.0f} lithography systems (€{lv[0]:,.0f}M for {lu[0]:.0f} a year before); the values include metrology and inspection systems, and EUV from the NXE:3350B on"
    else:
        m = re.search(HNA[min(y, 2019)], load(sid, "f"))
        check(sid, m.group(0), "f")
        scope = "; the value includes metrology and inspection systems and EUV, but no High-NA EUV system; the tables give no backlog"
    k1 = lambda k, i: round(F[k][i] * 1000)
    raw = dict(sales_k=k1("sales", 4), sales_prior_k=k1("sales", 0), sales_m=F["sales"][4], sales_prev_q_m=F["sales"][3], gross_profit_k=k1("gp", 4), gross_profit_prior_k=k1("gp", 0),
               op_income_k=k1("oi", 4), op_income_prior_k=k1("oi", 0), rd_k=k1("rd", 4), rd_prior_k=k1("rd", 0), sga_k=k1("sga", 4), sga_prior_k=k1("sga", 0), inventory_m=inv[4], inventory_prior_m=inv[0])
    s1, s0 = raw["sales_k"], raw["sales_prior_k"]
    gm, gm0, om, om0 = raw["gross_profit_k"] / s1 * 100, raw["gross_profit_prior_k"] / s0 * 100, raw["op_income_k"] / s1 * 100, raw["op_income_prior_k"] / s0 * 100
    margin = f"reported gross margin {gm:.1f}% against {gm0:.1f}% a year before, operating margin {om:.1f}% against {om0:.1f}%"
    if oth[4]:
        margin += f"; other income of €{oth[4]:.1f}M, the customers' contributions to research, is in the operating result and not netted from research costs"
    elif oth[0]:
        margin += f"; the year-ago operating result holds €{oth[0]:.1f}M of the customers' contributions to research, this one none"
    basis = ""
    if y == 2018:                                        # the year-ago quarter as this release prints it
        need(sid, AS606, "f")
        if q in ASC:
            need(sid, ASC[q], "f")
        basis = " (the year-ago quarter not adjusted for the revenue and lease standards adopted on 2018-01-01)"
    ox, g = pct(raw["rd_prior_k"] + raw["sga_prior_k"], raw["rd_k"] + raw["sga_k"]), pct(s0, s1)
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[sid], "source": sid, "release": f"released {PUB[sid]}", "raw": raw,
               "sales_b": round(s1 / 1e6, 6), "sales_pct": r1(g), "seq_pct": r1(pct(F["sales"][3], F["sales"][4])), "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100),
               "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(ox), "opex_gap_pp": r1(ox - g),
               "inventory_b": round(inv[4] / 1000, 4), "inventory_pct": r1(pct(inv[0], inv[4])), "inventory_gap_pp": r1(pct(inv[0], inv[4]) - g), "eps_q": eps[4], "eps_q_prior": eps[0],
               "sales_note": f"net sales €{s1 / 1000:,.1f}M against €{s0 / 1000:,.1f}M{basis}", "margin_note": margin, "inventory_note": f"inventories €{inv[4]:,.1f}M against €{inv[0]:,.1f}M a year before",
               "eps_note": f"net income €{F['ni'][4]:,.1f}M, basic EPS {eur(basic[4])}",
               "activity_note": f"net bookings €{bv[4]:,.0f}M for {bu[4]:.0f} lithography systems ({bu[0]:.0f} a year before){scope}; {sold[4]:.0f} lithography systems sold ({sold[0]:.0f} a year before)",
               "diluted_shares_m": round(sh[4], 3), "cash_text": f"cash and cash equivalents of €{cash[4]:,.1f}M and short-term investments of €{sti[4]:,.1f}M",
               "debt_note": f"long-term debt €{debt[4]:,.1f}M", "next_print": NEXT[n].format(f"FY{(y + (n == 4)) % 100:02d}"),
               "cash_return_text": need(sid, cash_return) if cash_return else None, "note": need(sid, note) if note else None, "outlook": need(sid, quote)})
    OWN[q] = {k: F[k][4] for k in ("sales", "gp", "rd", "sga", "oi", "ni")} | {"inv": inv[4], "eps": eps[4], "five": F["sales"]}


P, RESTATED = add_print, {}
P("Q4 FY17", "For 2018 we expect continued solid growth of sales and profitability.", cash_return="As part of this program, ASML intends to purchase shares up to EUR 2.5 billion.",
  note="Earlier-than-expected revenue recognition of two Extreme Ultraviolet (EUV) systems contributed to the strong performance in the fourth quarter as well.")
P("Q1 FY18", "All in all, we saw a good start of the year and we reiterate our expectation for continued solid growth in 2018, both in sales and profitability.",
  cash_return="Through April 1, 2018, ASML has acquired 1.0 million shares under this program for a total consideration of EUR 170 million.",
  note="regarding the next-generation EUV platform, High-NA, we received the first four orders from three customers and we also sold options to buy eight more systems.")
P("Q2 FY18", "After an excellent first half of 2018, we expect the second half to be stronger, with improved profitability and continued growth from Q3 to Q4",
  cash_return="Through July 1, 2018, ASML has acquired 2.6 million shares under this program for a total consideration of EUR 439 million.",
  note="In Q2 we shipped four EUV systems, one more than we forecasted, as Logic customers prepare for the ramp of next node devices starting later this year. We recognized revenue for seven EUV systems.")
P("Q3 FY18", "We currently see strong demand for our products in Logic and Memory continuing in 2019, which supports our Logic customers' advanced nodes production schedule.",
  cash_return="Through September 30, 2018, ASML has acquired 4.7 million shares under this program for a total consideration of EUR 801 million.",
  note="We expect to ship a total of 18 EUV systems this year. Our 2019 shipment plan is 30 systems as the first customers are about to start high volume production using EUV.")
P("Q4 FY18", "Taken together, we reiterate that we see market demand that supports yet another sales growth year for ASML in 2019, with a significantly stronger second half versus the first half.",
  cash_return="Through December 31, 2018, ASML has acquired 7 million shares under this program for a total consideration of EUR 1.1 billion.",
  note="ASML has signed a Memorandum of Understanding with Nikon to settle its legal dispute over alleged patent infringements that were initiated by Nikon. Therefore, ASML has recorded a provision in its 2018 accounts. "
       "This has a negative impact of EUR 131 million on gross margin in 2018.")
P("Q1 FY19", "The outlook for the remainder of the year remains unchanged, as we see accelerating growth through 2019 on the back of significant technology transitions, primarily in Logic.",
  cash_return="Through March 31, 2019, ASML has acquired 7.4 million shares under this program for a total consideration of EUR 1.2 billion.",
  note="In the short term, some volume demand uncertainties remain due to macro-economic developments")
P("Q2 FY19", "Our 2019 total sales view remains unchanged and we continue to see 2019 as a growth year",
  cash_return="Through June 30, 2019, ASML has acquired 7.5 million shares under this program for a total consideration of EUR 1.2 billion.",
  note="For the remainder of the year we see further weakness in Memory, while Logic looks stronger. We expect that the increased demand in Logic will compensate for the decreased demand in Memory.")
P("Q3 FY19", "Our overall view for 2019 is essentially unchanged as we continue to see 2019 as a growth year", cash_return="The interim dividend over 2019 will be EUR 1.05 per ordinary share.",
  note="We received 23 EUV orders in the third quarter which contributes to our highest ever value of bookings in one quarter.")
P("Q4 FY19", "We expect that 2020 will be another growth year, both in sales and in profitability, driven by EUV demand and our Installed Base business.",
  cash_return="As part of this program, ASML intends to purchase shares up to €6 billion, which includes a total of up to 0.4 million shares to cover employee share plans.",
  note="We recorded an order intake for EUV of €6.2 billion during the year and saw the adoption of EUV in high-volume manufacturing.")
P("Q1 FY20", "The demand outlook is currently unchanged and we have not encountered any push-outs or cancellations this year.",
  cash_return="On March 30, 2020 ASML announced that, due to the uncertainties arising from COVID-19, ASML decided not to execute any share buybacks in Q2 2020.",
  note="We shipped four EUV systems in the quarter but we were only able to recognize revenue for two systems, for reasons mentioned in our press release of March 30, 2020.")
P("Q2 FY20", "Our 2020 growth expectations are largely unchanged relative to our view at the start of the year", cash_return="To date, €507 million worth of shares has been repurchased under the current program.",
  note="The deferred revenue of four EUV systems that shipped in the first half of the year will be recognized after site acceptance, expected in the second half of the year.")
P("Q3 FY20", "Our outlook for the full year 2020 is therefore confirmed.", cash_return="The interim dividend for 2020 will be €1.20 per ordinary share.",
  note="We shipped 10 EUV systems and were able to recognize revenue for 14 systems in the third quarter.")
P("Q4 FY20", "For 2021, we expect another year of growth driven by strong Logic demand and continued recovery in Memory.",
  cash_return="To date, €1.2 billion worth of shares has been repurchased under the current program.",
  note="Our fourth-quarter sales came in at €4.3 billion, which is above our guidance. This was mainly due to additional DUV shipments and upgrade opportunities.")
P("Q1 FY21", "Compared to three months ago, we are seeing a significant increase in demand across all market segments and our product portfolio.", cash_return="ASML purchased shares in Q1 for over €1.6 billion.",
  note="The primary driver for higher revenue and gross margin was the increased Installed Base business.")
P("Q2 FY21", "The demand continues to be high across all market segments and our product portfolio.",
  cash_return="As part of this program, ASML intends to repurchase shares up to an amount of €9 billion, of which we expect a total of up to 0.45 million shares will be used to cover employee share plans.",
  note="Our second-quarter net bookings came in at €8.3 billion, including €4.9 billion from EUV systems, bringing the total backlog at €17.5 billion.")
P("Q3 FY21", "The ongoing digital transformation and current chip shortage fuel the need to increase our capacity to meet the current and expected future demand for Memory and for all Logic nodes.",
  cash_return="The interim dividend for 2021 will be €1.80 per ordinary share.", note="Our third-quarter net bookings came in at €6.2 billion, including €2.9 billion from EUV systems.")
assert not RESTATED, RESTATED                               # every quarter shown again repeats its own release
PQ = {p["quarter"]: p for p in PR}
sheet["prints"] += PR

# ── the full years: the Q4 release, then the 20-F ──
N12 = "FY12 with its tax benefit of €92.5 million from released tax liabilities: no figure for the year without it is given"
N08 = "FY08 with its restructuring and impairment charges of €138 million: no figure for the year without them is given; FY09, a loss, left out"
N13, N16 = "FY13 with the costs and the accounting of the purchase of Cymer: no EPS without them is given", "FY16 with the effects of the purchase of HMI: no figure for the year without them is given"
N17 = "FY17 with the effects of the US tax law of December 2017, for which no figure is given"
N1617 = "FY16 and FY17 as restated for the revenue and lease standards adopted on 2018-01-01, the years before them not"
N18 = "FY18 with the charge of €131 million for the settlement with Nikon: no EPS without it is given"
N19 = "FY19 with the tax benefits named for its low tax rate: no figure for the year without them is given"
NORM = {2017: [N08, N12, N13, N16, N17], 2018: ["FY09, a loss, left out", N12, N13, N1617, N16, N17, N18], 2019: [N12, N13, N1617, N16, N17, N18, N19], 2020: [N12, N13, N1617, N16, N17, N18, N19]}
NOTE = {2017: "FY2017 as released on 2018-01-17", 2018: "FY2018 as released on 2019-01-23, with the charge of €131 million for the settlement with Nikon: no EPS without it is given",
        2019: "FY2019 as released on 2020-01-22", 2020: "FY2020 as released on 2021-01-20"}
LAB = {"revenue": "Net sales", "gp": "Gross profit", "oi": "Income from operations", "pt": "Income before income taxes", "tx": "Provision for income taxes|Income tax expense",
       "eq": r"Profit \(loss\) related to equity method investments", "ni": "Net income", "sh": "Diluted", "cfo": "Net cash provided by operating activities", "cx": "Purchase of property, plant and equipment"}
YEARS = {}


def g5(sid, y, lab, kind="m"):
    """Five years from the 20-F's selected data, in EUR millions; a dash is nil and a footnote number in a cell of its own drops out."""
    load(sid)
    L = LINES[(sid, "t")]
    head = rf"^Year ended December 31\b.*\| {y - 4}1? \| {y - 3}1? \| {y - 2}1? \| {y - 1}1? \| {y}$"
    a = next(i for i, x in enumerate(L) if re.search(head, x) and any(z.startswith("Net sales |") for z in L[i:i + 5]))
    x = next(x for x in L[a:] if re.match(rf"(?:{lab})(?: \d)? \|", x))
    c = [c.strip() for c in x.split(" | ")[1:]]
    v = [num(z) for z in c if re.fullmatch(KIND[kind] + r"\)?|—", z)]
    assert len(v) == 5, (sid, lab, x)
    check(sid, x)
    return v


for y, sid in TWENTYF.items():
    YEARS[y] = v = {k: g5(sid, y, lab) for k, lab in LAB.items()} | {"eps": g5(sid, y, "Diluted net income per ordinary share", "eps")}
    assert all(abs(a + b + c - d) < 0.21 for a, b, c, d in zip(v["pt"], v["tx"], v["eq"], v["ni"])), y
    r, fy = RESULTS[f"Q4 FY{y % 100:02d}"], f"FY{y % 100:02d}"
    k4 = lambda lab, kind="m": row(r, lab, 4, kind)[2:4]
    A = {k: k4(LINE[k]) for k in ("sales", "gp", "oi")}
    A.update(pt=k4("Income before income taxes"), tx=k4(r"Benefit from \(provision for\) income taxes|Provision for income taxes|Income tax expense"), sh=k4("Diluted"))
    e = k4("Diluted net income per ordinary share", "eps")
    own = YEARS[y - 1] if y == 2018 else v                  # the statements of 2019-01-23 print FY2017 as first reported
    for k, kk in (("sales", "revenue"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tx", "tx"), ("sh", "sh")):
        assert abs(A[k][1] - v[kk][4]) < 0.11 and abs(A[k][0] - own[kk][4 if y == 2018 else 3]) < 0.11, (y, k, A[k], v[kk][3:])
    assert e == [own["eps"][4 if y == 2018 else 3], v["eps"][4]], (y, e)
    assert abs(sum(OWN[f"Q{q} {fy}"]["sales"] for q in range(1, 5)) - v["revenue"][4]) < 0.21, y
    PQ[f"Q4 {fy}"]["fy_actual"] = {
        "fy": y, "fy_label": fy, "eps_normalized": e[1], "revenue_eur_b": round(A["sales"][1] / 1e3, 6), "diluted_shares_m": round(A["sh"][1], 3), "normalization_note": NOTE[y],
        "op_margin": round(A["oi"][1] / A["sales"][1] * 100, 2), "op_margin_note": f"{fy}, {r}", "pretax_margin": round(A["pt"][1] / A["sales"][1] * 100, 2), "pretax_margin_note": f"{fy}, {r}",
        "gross_margin": round(A["gp"][1] / A["sales"][1] * 100, 2), "sales_growth": r1(pct(*A["sales"])), "tax_rate": round(-A["tx"][1] / A["pt"][1], 4), "tax_note": f"{fy} income taxes over pre-tax income"}
assert [PQ[f"Q4 FY{y}"]["fy_actual"]["eps_normalized"] for y in (17, 18, 19, 20)] == [4.91, 6.08, 6.15, 8.48]

# FY2016 and FY2017 restated for ASC 606 and ASC 842: first printed, with diluted EPS, in the presentation of the release of 2019-01-23, then in the FY2018 20-F
slide = need("AM82", "2014 2015 20161 20171 2018 Net sales 5,856 6,287 6,875 8,963 10,944", "p")
need("AM82", "Earnings per share (diluted) € 2.72 3.21 3.64 4.79 6.08", "p")
need("AM82", "Net sales | 2,776 | 3,143 | 8,963 | 10,944")
need("AM82", "(3) As of January 1, 2018, ASML has adopted the new Revenue Recognition Standard (ASC 606) and Lease Standard (ASC 842). The comparative numbers have been adjusted to reflect these changes in accounting policies.")
assert YEARS[2018]["eps"] == [2.72, 3.21, 3.64, 4.79, 6.08] and [round(x) for x in YEARS[2018]["revenue"]] == [5856, 6287, 6875, 8963, 10944]
assert YEARS[2018]["sh"][2:4] == [427.7, 431.6] == YEARS[2017]["sh"][3:]      # the share counts do not move
PQ["Q4 FY18"]["fy_actual"].update(sales_growth=r1(pct(8963, 10944)), restates={"2016": {"eps": 3.64, "revenue_eur_b": 6.875}, "2017": {"eps": 4.79, "revenue_eur_b": 8.963}}, restates_note=N1617)

prevv = sheet["history_vintages"][-1]
chain = list(prevv["sources"])
assert chain[0] == "AM70" and prevv["fy_label"] == "FY16"
LEAD = {2017: "one of the world’s leading manufacturers of chip-making equipment", 2018: "one of the world’s leading manufacturers of chip-making equipment",
        2019: "one of the world’s leading manufacturers of chipmaking equipment", 2020: "one of the world’s leading manufacturers of chip-making equipment"}
CYC1 = {2017: "The semiconductor industry is cyclical and we may be adversely affected by any downturn", **{y: "The semiconductor industry can be cyclical and we may be adversely affected by any downturn" for y in (2018, 2019, 2020)}}
CASH = "In addition to dividend payments, we intend to return cash to our shareholders on a regular basis through share buybacks or capital repayment, subject to our actual and anticipated level of liquidity requirements and other relevant factors."
DIVQ = {2017: (1.40, "For 2017, a proposal to declare a dividend of EUR 1.40 per ordinary share of EUR 0.09 nominal value will be submitted to the 2018 AGM."),
        2018: (2.10, "For 2018, a proposal to declare a dividend of EUR 2.10 per ordinary share of EUR 0.09 nominal value will be submitted to the 2019 AGM."),
        2019: (2.40, "we will submit a proposal at the 2020 Annual General Meeting to declare a total dividend for 2019 of €2.40 per ordinary share."),
        2020: (2.75, "ASML intends to declare a total dividend in respect of 2020 of €2.75 per ordinary share.")}
# the words of each later theme are counted in the whole 20-F; the models show a reading only once its theme is live
THEMES = {"CLOUD": ("cloud",), "ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail", "online shopping"), "STREAMING": ("streaming", "cord-cutting", "video on demand"),
          "ENERGY_TRANSITION": ("energy transition", "decarboni", "fossil", "renewable"),
          "EV": ("electric vehicle", "electric car", "electric driv", "electrification", "electric mobility", "battery-electric", "hybrid car", "hybrid vehicle"),
          "CRYPTO": ("crypto", "bitcoin", "blockchain", "digital currenc")}
COUNT = {2017: {"renewable": 5}, 2018: {"cloud": 1, "energy transition": 1, "renewable": 6}, 2019: {"cloud": 2, "fossil": 6, "renewable": 14}, 2020: {"cloud": 3, "fossil": 8, "renewable": 20}}
NOT = "is not named in the FY{} 20-F"
SAY = {y: {k: NOT for k in THEMES} for y in TWENTYF}
SAY[2017]["ENERGY_TRANSITION"] = "is in the FY{} 20-F only as the renewable electricity ASML buys for itself"
SAY[2018].update(CLOUD="is in the FY{} 20-F only as a place where new kinds of chips are used", ENERGY_TRANSITION="is in the FY{} 20-F only as a challenge its technology helps with and the renewable electricity ASML buys for itself")
SAY[2019].update(CLOUD="is in the FY{} 20-F only as a place where data is processed and a subject of a briefing", ENERGY_TRANSITION="is in the FY{} 20-F only as the energy ASML uses itself")
SAY[2020].update(CLOUD="is in the FY{} 20-F only as a use that drives demand for chips", ENERGY_TRANSITION="is in the FY{} 20-F only as the energy ASML uses itself")
need("AM83", "in the cloud, with devices such as Google’s Tensor Processing Unit (TPU)")
need("AM83", "address challenges related to aging populations, healthcare and the energy transition, among others")
need("AM94", "The convergence of wireless communication, telecom, media and cloud via connected devices continues to drive demand for advanced semiconductors across the globe.")
for y, sid in TWENTYF.items():
    v, fy = YEARS[y], f"FY{y % 100:02d}"
    H = {k: dict(prevv[k]) for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")}
    for i, z in enumerate(str(z) for z in range(y - 4, y + 1)):       # each year from the latest 20-F that prints it; one that repeats it to its last decimal leaves the finer figure
        for k, x, tol in (("eps_normalized", v["eps"][i], 1e-9), ("revenue_eur_b", round(v["revenue"][i] / 1e3, 6), 5.1e-5), ("diluted_shares_m", v["sh"][i], 0.0501)):
            if z in H[k] and abs(H[k][z] - x) < tol:
                continue
            assert z not in H[k] or (y == 2018 and z in ("2016", "2017") and k != "diluted_shares_m"), (sid, z, k, H[k][z], x)
            H[k][z] = x
    H = {k: {z: h[z] for z in sorted(h) if int(z) > y - 10} for k, h in H.items()}       # the ten fiscal years to the latest
    chain.insert(0, sid)
    L = LINES[(sid, "t")]
    regions = []
    for z in (y, y - 1):                                               # the region tables, one a year, each under its year
        i = next(j for j, x in enumerate(L) if x.startswith("Japan |") and re.fullmatch(rf"{z}(?: 1)?", L[j - 1]))
        out = {}
        for x in L[i:]:
            c = x.split(" | ")
            out["EMEA" if c[0] == "Netherlands" else c[0]] = out.get("EMEA" if c[0] == "Netherlands" else c[0], 0) + num(c[1])
            check(sid, x)
            if c[0] == "Total":
                break
        regions.append(out)
    r1_, r0 = regions
    names = [z for z in r1_ if z != "Total"]
    assert set(r0) == set(r1_) and len(names) == 8 and r1_["Total"] == v["revenue"][4] and r0["Total"] == v["revenue"][3]
    assert abs(sum(r1_[z] for z in names) - r1_["Total"]) < 0.31 and abs(sum(r0[z] for z in names) - r0["Total"]) < 0.31, (sid, r0, r1_)
    lead, cyc, few = need(sid, LEAD[y]), need(sid, CYC1[y]), need(sid, "A high percentage of net sales is derived from a few customers")
    cyc2 = need(sid, "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, of which the timing, duration and volatility are difficult to predict.")
    div, dq = DIVQ[y]
    need(sid, dq)
    low = load(sid).lower()
    assert {w: low.count(w) for ws in THEMES.values() for w in ws if w in low} == COUNT[y], (sid, {w: low.count(w) for ws in THEMES.values() for w in ws if w in low})
    names_live = [k for k in THEMES if k not in ("EV", "CRYPTO") or (k == "EV" and y >= 2018) or y >= 2019]      # the themes that go live while the vintage stands
    vint = {
        "published": PUB[sid], "sources": list(chain), "fy_label": fy, "company": "ASML Holding N.V.", "exchange": "Euronext Amsterdam", "symbol": "ASML",
        "business_line": "lithography systems for makers of integrated circuits", "kind": "CYCLICAL",
        "why": f"The FY{y} 20-F calls ASML '{lead}' and names as a risk: '{cyc}'; '{cyc2}' It adds: '{few}'",
        **{k: H[k] for k in H}, "eps_excluded": {k: t for k, t in prevv["eps_excluded"].items() if int(k) > y - 10}, "eps_first_excluded": {"2003": prevv["eps_first_excluded"]["2003"]}, "pe_window_start": "2004-01-01",
        "normalization": "; ".join(["U.S. GAAP diluted EPS", *NORM[y]]),
        "prev_fy_op_margin": round(v["oi"][4] / v["revenue"][4] * 100, 2), "prev_fy_op_margin_note": f"{fy}, {sid}", "prev_fy_pretax_margin": round(v["pt"][4] / v["revenue"][4] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy}, {sid}", "prev_fy_gross_margin": round(v["gp"][4] / v["revenue"][4] * 100, 2), "prev_fy_sales_growth": r1(pct(v["revenue"][3], v["revenue"][4])),
        "tax_rate": round(-v["tx"][4] / v["pt"][4], 4), "tax_note": f"{fy} income taxes over pre-tax income, {sid}",
        "margin_signal_name": "Operating margin change", "groups": [[z, round(r1_[z] / 1e3, 6), r1(pct(r0[z], r1_[z]))] for z in sorted(names, key=lambda z: -r1_[z])],
        "groups_basis": f"{fy} net sales by customer location", "fcf_label": fy, "fcf_b": round((v["cfo"][4] + v["cx"][4]) / 1e3, 4),
        "fcf_note": f"operating cash flow €{v['cfo'][4]:,.1f}M less property, plant and equipment €{-v['cx'][4]:,.1f}M",
        "dividend_annual": div, "dividend_note": f"proposed for {y} ({sid})", "cash_return_text": need(sid, CASH), "theme_reads": {k: SAY[y][k].format(y) for k in names_live}}
    sheet["history_vintages"].append(vint)
    prevv = vint
assert prevv["eps_normalized"] == {"2011": 3.42, "2012": 2.68, "2013": 2.34, "2014": 2.72, "2015": 3.21, "2016": 3.64, "2017": 4.79, "2018": 6.08, "2019": 6.15, "2020": 8.48}


# ── outlooks: next-quarter net sales as a level against the year-ago quarter; withheld on 2020-04-15 ──
def guide(q, quote, level=None, display=None, sid=None, doc="release"):
    """The outlook for the quarter after q, from q's release or a later update (sid); the year-ago quarter is the second of q's five quarters."""
    src, sid, nq = RESULTS[q], sid or RESULTS[q], qkey(q, -1)
    p = OWN[q]["five"][1]
    assert abs(OWN[qkey(nq, 4)]["sales"] - p) < 0.111
    g = {"published": PUB[sid], "source": sid, "doc": f"{doc} of {PUB[sid]}", "quarter": nq, "fy": 2000 + int(nq[-2:]), "quote": need(sid, quote), "display": need(sid, display) if display else None}
    g.update({"level_m": level, "prior_sales_m": p, "prior_source": src, "prior_label": f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}", "yoy_pct": [r1(pct(p, x)) for x in level]} if level else {"withheld": True})
    sheet["guides"].append(g)


guide("Q4 FY17", "For the first-quarter of 2018, ASML expects net sales around EUR 2.2 billion, a gross margin between 47 and 48 percent, R&D costs of about EUR 350 million", [2200, 2200])
guide("Q1 FY18", "For the second-quarter of 2018, ASML expects net sales between EUR 2.5 billion and EUR 2.6 billion, a gross margin around 43 percent, reflecting a significant increase in EUV sales", [2500, 2600])
guide("Q2 FY18", "For the third-quarter of 2018, ASML expects net sales between EUR 2.7 billion and EUR 2.8 billion, a gross margin between 47 percent and 48 percent.", [2700, 2800])
guide("Q3 FY18", "For the fourth-quarter of 2018, ASML expects net sales of about EUR 3.0 billion, and a gross margin around 48 percent.", [3000, 3000])
guide("Q4 FY18", "For the first quarter of 2019, ASML expects net sales of around EUR 2.1 billion, and a gross margin around 40 percent.", [2100, 2100],
      "we expect ASML's first-quarter sales to be negatively impacted by approximately EUR 300 million, which we expect to largely recover in Q2")
guide("Q1 FY19", "For the second quarter of 2019, ASML expects net sales between EUR 2.5 billion and EUR 2.6 billion, and a gross margin between 41 percent and 42 percent.", [2500, 2600])
guide("Q2 FY19", "For the third quarter of 2019, ASML expects net sales around EUR 3.0 billion, and a gross margin of between 43 percent and 44 percent.", [3000, 3000])
guide("Q3 FY19", "For the fourth quarter of 2019, ASML expects net sales of around EUR 3.9 billion, and a gross margin between 48% and 49%.", [3900, 3900])
guide("Q4 FY19", "For the first quarter of 2020, ASML expects net sales of between €3.1 billion and €3.3 billion, and a gross margin between 46% and 47%.", [3100, 3300])
guide("Q4 FY19", "We currently expect revenue in the first quarter to be between €2.4 billion and €2.5 billion, with a gross margin between 45% and 46%.", [2400, 2500],
      "Impacted revenue will shift to subsequent quarters in 2020", sid="AM89", doc="update")
guide("Q1 FY20", "in light of the current risks and uncertainties related to COVID-19, we decided to refrain from giving guidance for Q2 and for the full year 2020.")
guide("Q2 FY20", "We expect Q3 revenue between €3.6 billion and €3.8 billion with a gross margin between 47% and 48%, R&D costs of around €545 million", [3600, 3800])
guide("Q3 FY20", "We expect fourth-quarter revenue of between €3.6 billion and €3.8 billion with a gross margin of around 50%, R&D costs of €550 million", [3600, 3800], "For 2021, we expect low double-digit growth.")
guide("Q4 FY20", "ASML expects first-quarter revenue between €3.9 billion and €4.1 billion with a gross margin between 50% and 51%, R&D costs of €620 million", [3900, 4100])
guide("Q1 FY21", "ASML expects second-quarter revenue between €4.0 billion and €4.1 billion with a gross margin around 49%, R&D costs of €650 million", [4000, 4100],
      "We now expect revenue growth towards 30% in 2021 compared to last year")
guide("Q2 FY21", "ASML expects third-quarter net sales between €5.2 billion and €5.4 billion with a gross margin between 51% and 52%, R&D costs of around €645 million", [5200, 5400],
      "we currently expect net sales growth of around 35% in 2021 compared to last year")
guide("Q3 FY21", "ASML expects fourth-quarter net sales between €4.9 billion and €5.2 billion with a gross margin between 51% and 52%.", [4900, 5200], "For the full year, we are on track to achieving growth approaching 35%")

# the year's dividend; an interim dividend states no rate for the year, so the last year's stands beside it (the interims are in the prints' cash_return_text)
for sid, x, words in (("AM75", 1.40, "ASML will submit a proposal to the 2018 Annual General Meeting of Shareholders to declare a dividend in respect of 2017 of EUR 1.40 per ordinary share"),
                      ("AM82", 2.10, "ASML will submit a proposal to the 2019 Annual General Meeting of Shareholders to declare a dividend in respect of 2018 of EUR 2.10 per ordinary share"),
                      ("AM87", 2.40, "ASML will submit a proposal at the 2020 Annual General Meeting of Shareholders (AGM) to declare a total dividend for 2019 of €2.40 per ordinary share."),
                      ("AM93", 2.75, "ASML intends to declare a total dividend in respect of 2020 of €2.75 per ordinary share.")):
    sheet["dividends"].append({"published": PUB[sid], "source": sid, "annual": x, "note": f"the release of {PUB[sid]}: '{need(sid, words)}'"})
exec(compile(_part("def note(sid, *quotes", 'note("AM54", "ASML Holding', _src14), "gen_asml_2014.py (notes)", "exec"))
note("AM80", "We currently expect our net sales to grow to around EUR 13 billion by 2020, which is supported by a scenario of moderate market growth.",
     "we have an opportunity to grow our annual revenue for 2025 to between EUR 15 billion (low market) and EUR 24 billion (high market)", tail=AIM)
note("AM81", "expects some delay in deliveries during the start of 2019, due to a fire at one of its suppliers of electronics components and modules.", "ASML expects no change in its 2018 planned shipments.")
note("AM86", "ASML announces that it has revised its capital return policy to provide for dividend payments on a semi-annual basis.")
note("AM89", "Due to the uncertainties regarding COVID-19, ASML has decided not to execute any share buybacks in Q2 2020.")
note("AM91", "ASML has agreed to acquire all shares of Berliner Glas, a privately held manufacturer of ceramic and optical modules", "Financial details of the transaction will not be disclosed.")
note("AM96", "today announces the divestment of its subsidiary Berliner Glas Group’s technical glass division to Swiss family-owned company Glas Trösch Group.")
note("AM98", "we have an opportunity to reach annual revenue in 2025 between approximately €24 billion and €30 billion, with a gross margin in 2025 between approximately 54% and 56%", tail=AIM)
note("AM99", "we reached an agreement with Jenoptik AG whereby they will acquire the Medical Applications and Swiss Optic business of Berliner Glas.")
sheet["notes"].sort(key=lambda n: n["published"])

# the one-off test, EUR millions: reported net income against that without the listed items
need("AM76", "The total anticipated net impact of the US tax reform legislation has been included in other credits and non tax deductible items.")
ONE = {"2017": {"items": {}, "source": "AM76"},
       "2018": {"items": {"charge for the settlement with Nikon, before tax": -131.0}, "source": "AM83",
                "quote": need("AM83", "In 2018, EUR 131.0 million losses were recorded as a charge to our Consolidated Statements of Operations")},
       "2019": {"items": {}, "source": "AM88", "quote": need("AM88", "The effective tax rate decreased to 6.9% of income before income taxes in 2019 compared to 12.0% in 2018, mainly due to an increase in tax benefits following the regulations of US Tax Reform.")},
       "2020": {"items": {"costs of the purchase of Berliner Glas": -5.4}, "source": "AM94", "quote": need("AM94", "to exclude €5.4 million of non-recurring acquisition-related costs incurred")}}
for y, o in ONE.items():
    o = ONE[y] = {"net_income": r1(YEARS[int(y)]["ni"][4]), **o}
    clean = o["net_income"] - sum(o["items"].values())
    o["net_income_without"] = r1(clean)
    assert 0.5 * clean < o["net_income"] < 2 * clean
    o["verdict"] = "kept"
sheet["one_off_tests"].update(ONE)

out = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_asml_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} outlooks, {sum(map(len, CHECK.values()))} strings on the new checklist")
