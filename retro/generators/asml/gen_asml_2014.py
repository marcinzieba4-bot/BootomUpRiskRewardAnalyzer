#!/usr/bin/env python3
"""
Extend retro/facts/ASML.json (ASML Holding N.V., Euronext Amsterdam: ASML; SEC CIK 937966) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "ASML 2014-2017"). The constants, load(), check(), need(), num() and row() are gen_asml.py's own, taken from its source.

    python3 retro/tools/edgar.py index 937966 DIR             # and the downloads of gen_asml.py and gen_asml_2010.py, if the sheet is to be rebuilt from nothing
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2014-01-01 --to 2017-12-31 --forms 6-K 6-K/A 20-F 20-F/A
    python3 -I retro/generators/asml/gen_asml_2014.py DIR     # -> retro/facts/ASML.json, DIR/checklist_asml_2014.json (--check compares; --urls lists documents)
    python3 -I retro/tools/verbatim.py DIR/checklist_asml_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_asml_2010.py writes. To rebuild from nothing,
run gen_asml.py, gen_asml_2010.py, then this file. A release gives its figures in EUR millions, each read by its row label from the table of five quarters:
newest first to January 2015, oldest first after it. Asserted: sales less cost of sales give the gross profit; the operating result adds up; the printed
margins; the column order by the sales of the quarter before; each quarter shown again against that quarter's own release (Q2 2013's gross
profit and result, and the inventories of June and September 2013, moved with the later accounting for the purchase of Cymer, ADJ); the quarters add to the year; each full year agrees between the release and
the 20-F after it; a later 20-F repeats EPS, sales and shares of the earlier ones; regions add to sales; the one-off test; and the closes agree with every
year's and quarter's high and low the 20-Fs print. Only filings dated to 2017-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_asml.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_asml.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "c3b32cabf9968a99f8080e730b8cc798f80cd462c6286c9e4c1530eeac6bf63e"
# accession, dateline as printed (None: a 20-F, dated by its acceptance), its day, title, what it supports
SRC = {
    "AM49": ("0001193125-14-016872", "January 22, 2014", "2014-01-22", "Q4 and full-year 2013 results", "the Q4 2013 print, the FY2013 figures, the dividend proposed for 2013 and the outlook for Q1 2014"),
    "AM50": ("0001193125-14-046822", None, None, "FY2013 Form 20-F", "the FY2013 history vintage; the business, industry and dividend sentences"),
    "AM51": ("0001193125-14-145233", "16 April 2014", "2014-04-16", "Q1 2014 results", "the Q1 2014 print and the outlook for Q2 2014"),
    "AM52": ("0001193125-14-270125", "16 July 2014", "2014-07-16", "Q2 2014 results", "the Q2 2014 print and the outlook for Q3 2014"),
    "AM53": ("0001193125-14-372252", "15 October 2014", "2014-10-15", "Q3 2014 results", "the Q3 2014 print and the outlook for Q4 2014"),
    "AM54": ("0001193125-14-423554", "24 November 2014", "2014-11-24", "Investor Day 2014", "the opportunity named for 2020 and TSMC's order of EUV systems"),
    "AM55": ("0001193125-15-015629", "21 January 2015", "2015-01-21", "Q4 and full-year 2014 results", "the Q4 2014 print, the FY2014 figures, the dividend proposed for 2014, the share buyback program and the outlook for Q1 2015"),
    "AM56": ("0001193125-15-042676", None, None, "FY2014 Form 20-F", "the FY2014 history vintage; the business, industry and dividend sentences"),
    "AM57": ("0001193125-15-130633", "15 April 2015", "2015-04-15", "Q1 2015 results", "the Q1 2015 print and the outlook for Q2 2015"),
    "AM58": ("0001193125-15-141046", "22 April 2015", "2015-04-22", "Agreement for at least 15 EUV systems", "the agreement with a US customer"),
    "AM59": ("0000937966-15-000005", "15 July 2015", "2015-07-15", "Q2 2015 results", "the Q2 2015 print and the outlook for Q3 2015"),
    "AM60": ("0000937966-15-000008", "October 14, 2015", "2015-10-14", "Q3 2015 results", "the Q3 2015 print and the outlook for Q4 2015"),
    "AM61": ("0000937966-16-000010", "January 20, 2016", "2016-01-20", "Q4 and full-year 2015 results", "the Q4 2015 print, the FY2015 figures, the dividend proposed for 2015, the share buyback program and the outlook for Q1 2016"),
    "AM62": ("0000937966-16-000017", None, None, "FY2015 Form 20-F", "the FY2015 history vintage; the business, industry and dividend sentences"),
    "AM63": ("0000937966-16-000020", "April 20, 2016", "2016-04-20", "Q1 2016 results", "the Q1 2016 print and the outlook for Q2 2016"),
    "AM64": ("0001193125-16-622975", "16 June 2016", "2016-06-16", "ASML to acquire HMI", "the agreement to acquire Hermes Microvision"),
    "AM65": ("0000937966-16-000024", "July 20, 2016", "2016-07-20", "Q2 2016 results", "the Q2 2016 print and the outlook for Q3 2016"),
    "AM66": ("0000937966-16-000027", "October 19, 2016", "2016-10-19", "Q3 2016 results", "the Q3 2016 print and the outlook for Q4 2016"),
    "AM67": ("0001341004-16-001720", "31 October 2016", "2016-10-31", "Affirms 2020 growth opportunity", "the opportunity named for 2020"),
    "AM68": ("0001341004-16-001726", "3 November 2016", "2016-11-03", "ZEISS and ASML strengthen partnership", "the agreement on 24.9% of Carl Zeiss SMT"),
    "AM69": ("0000937966-17-000003", "January 18, 2017", "2017-01-18", "Q4 and full-year 2016 results", "the Q4 2016 print, the FY2016 figures, the completed purchase of HMI, the dividend proposed for 2016 and the outlook for Q1 2017"),
    "AM70": ("0000937966-17-000007", None, None, "FY2016 Form 20-F", "the FY2016 history vintage; the business, industry and dividend sentences"),
    "AM71": ("0000937966-17-000010", "April 19, 2017", "2017-04-19", "Q1 2017 results", "the Q1 2017 print and the outlook for Q2 2017"),
    "AM72": ("0001341004-17-000261", "24 April 2017", "2017-04-24", "Statement on Nikon's legal action", "Nikon's patent claims"),
    "AM73": ("0000937966-17-000014", "July 19, 2017", "2017-07-19", "Q2 2017 results", "the Q2 2017 print, the completed purchase of 24.9% of Carl Zeiss SMT and the outlook for Q3 2017"),
    "AM74": ("0000937966-17-000017", "October 18, 2017", "2017-10-18", "Q3 2017 results", "the Q3 2017 print and the outlook for Q4 2017"),
}
RESULTS = {"Q4 FY13": "AM49", "Q1 FY14": "AM51", "Q2 FY14": "AM52", "Q3 FY14": "AM53", "Q4 FY14": "AM55", "Q1 FY15": "AM57", "Q2 FY15": "AM59", "Q3 FY15": "AM60", "Q4 FY15": "AM61",
           "Q1 FY16": "AM63", "Q2 FY16": "AM65", "Q3 FY16": "AM66", "Q4 FY16": "AM69", "Q1 FY17": "AM71", "Q2 FY17": "AM73", "Q3 FY17": "AM74"}
TWENTYF = {2013: "AM50", 2014: "AM56", 2015: "AM62", 2016: "AM70"}
STATEMENTS = {"AM52": "EX-99.4", "AM55": "EX-99.4"}            # the U.S. GAAP statements are EX-99.3 in every other release
DOC = {s: {"t": "20-F"} if v[1] is None else {"t": "EX-99.1", "f": STATEMENTS.get(s, "EX-99.3")} if s in RESULTS.values() else {"t": "EX-99.2" if s == "AM67" else "EX-99.1"} for s, v in SRC.items()}
exec(compile(_part("FILE, TXT, LINES, CHECK", "# ── prices as traded ──"), "gen_asml.py (readers)", "exec"))
KIND["pc"] = r"\(?\d[\d,]*\.\d%?"

# ── the 2008-2013 sheet, unchanged ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if v["published"] < RANGE_START}
sheet["sixk_accepted"] = {k: v for k, v in sheet["sixk_accepted"].items() if k in sheet["sources"]}
for k in ("history_vintages", "prints", "guides", "notes", "dividends", "share_exchanges"):
    sheet[k] = [x for x in sheet[k] if x["published"] < RANGE_START]
sheet["one_off_tests"] = {y: v for y, v in sheet["one_off_tests"].items() if v["source"] in sheet["sources"]}
for k in ("high_low", "single_closes"):
    sheet["price_basis"][k] = {y: v for y, v in sheet["price_basis"][k].items() if v["source"] in sheet["sources"]}
base = hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest()
assert base == BASE_SHA, ("the 2008-2013 facts are not the ones gen_asml_2010.py writes", base)


# ── prices as traded: the vendor's factors of 2007 and 2012 undone ──
def prices():
    c = retro_tool.chart("ASML.AS")
    f = retro_tool.split_factor(c, RANGE_END)
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    booked = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() for v in c.get("events", {}).get("splits", {}).values()}
    fixes = [sheet["price_series_fix"], *sheet["later_price_series_fixes"]]
    assert {d for d in booked if "2003-12-31" < d <= RANGE_END} == {x["before"] for x in fixes}
    out = {}
    for i, t in enumerate(c["timestamp"]):
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if q["close"][i] is not None and d <= RANGE_END:
            out[d] = q["close"][i] * f * math.prod(x["factor"][0] / x["factor"][1] for x in fixes if d < x["before"])
    return out


PX = prices()
DAYS = sorted(PX)
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
for sid, (acc, line, day, title, supports) in SRC.items():
    t = dt.datetime.fromisoformat(ACC[acc][1].replace("Z", "+00:00")).astimezone(AMS)
    if line:
        assert re.search(rf"(?:(?i:VELDHOVEN)|LONDON|NEW YORK).{{0,75}}{line}", load(sid)), (sid, line)
        need(sid, line)
        assert day <= t.date().isoformat() and day in PX, sid
        how, form = "dated by the release's own dateline; hour unknown", "Form 6-K"
        sheet["sixk_accepted"][sid] = f"{t:%Y-%m-%d %H:%M} Amsterdam"
    else:
        day, form = t.date().isoformat(), None
        assert day in PX and (t.hour, t.minute) < (17, 30), sid
        how = f"accepted {t:%Y-%m-%d %H:%M} Amsterdam time"
    load(sid)
    name = os.path.basename(FILE[(sid, "t")]).split("__", 1)[1].replace(".rows.txt", "")
    assert RANGE_START <= day <= RANGE_END
    PUB[sid] = day
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"ASML Holding N.V., {title} ({form + ', ' if form else ''}accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/937966/{acc.replace('-', '')}/{name}.htm", "supports": supports}
if "--urls" in sys.argv:
    for sid in SRC:
        x = [os.path.basename(glob.glob(os.path.join(DIR, "other", SRC[sid][0], DOC[sid]["f"] + "__*.rows.txt"))[0]).split("__", 1)[1].replace(".rows.txt", ".htm")] if "f" in DOC[sid] else []
        print(f"{sid}  {sheet['sources'][sid]['url']}" + (f"  (+ {x[0]})" if x else ""))
    sys.exit()

# ── price proof: every year's and quarter's high and low close in the 20-Fs of 2014-2017 ──
# The FY2016 20-F prints the days before the dividend of May 2016 less that dividend (the vendor's usual adjustment, 1 - 1.05 / the close before the ex-day),
# both for the high and for the low of the first quarter; the FY2015 20-F prints January 2016's low close as traded.
_d16 = [v for v in retro_tool.chart("ASML.AS")["events"]["dividends"].values() if dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m") in ("2016-04", "2016-05")]
assert len(_d16) == 1
EX16 = dt.datetime.fromtimestamp(_d16[0]["date"] + 7200, dt.timezone.utc).date().isoformat()
ADJ16 = 1 - 1.05 / PX[max(d for d in DAYS if d < EX16)]
as_printed = lambda sid, d: PX[d] * (ADJ16 if sid == "AM70" and "2016-01-01" <= d < EX16 else 1)
HL, n_proof = sheet["price_basis"]["high_low"], 0
for y0, sid in TWENTYF.items():
    for y in range(y0 - 4, y0 + 1):
        v = row(sid, str(y), 4, "eps", "t", after="Annual Information")
        z = [round(as_printed(sid, d), 2) for d in DAYS if d[:4] == str(y)]
        assert abs(max(z) - v[2]) < 0.0111 and abs(min(z) - v[3]) < 0.0111, (sid, y, v, max(z), min(z))
        n_proof += 2
        if y == 2016:
            jan = row("AM62", "January 2016", 4, "eps", "t")[3]
            assert round(min(PX[d] for d in DAYS if d[:4] == "2016"), 2) == jan == 71.75 and v[3] == 70.86
            HL["2016"] = {"source": sid, "high": v[2], "low": jan, "note": "the low close as AM62 prints it for January 2016; AM70 prints 70.86, less the dividend of May 2016"}
        HL.setdefault(str(y), {"source": sid, "high": v[2], "low": v[3]})
    for y in (y0 - 1, y0):
        for q, o in enumerate(("1st", "2nd", "3rd", "4th"), 1):
            v = row(sid, f"{o} quarter {y}", 4, "eps", "t")
            z = [round(as_printed(sid, d), 2) for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
            assert abs(max(z) - v[2]) < 0.0111 and abs(min(z) - v[3]) < 0.0111, (sid, y, q, v, max(z), min(z))
            n_proof += 2
            HL.setdefault(f"Q{q} {y}", {"source": sid, "high": v[2], "low": v[3], **({"note": "days before the dividend of May 2016 printed less that dividend"} if y == 2016 and q < 3 else {})})
print(f"price proof: {n_proof} highs and lows of the 20-Fs equal the closes; the days before {EX16} in AM70 at {ADJ16:.5f}")

# ── the prints ──
NEXT = {1: "Q2 {} print (the quarter ends around the end of June)", 2: "Q3 {} print (the quarter ends around the end of September)",
        3: "Q4 {} print (the quarter ends in December)", 4: "Q1 {} print (the quarter ends around the end of March)"}
NEW_FIRST = {"AM49", "AM51", "AM52", "AM53", "AM55"}
ADJ = need("AM53", "As a result of the Cymer acquisition, we have adjusted the Q2 2013 figures for the changes made to a) the provisional purchase price allocation and b) the settlement of the pre-existing "
           "relationships and the cost of the liability to upgrade the first 11 3300 EUV sources. These adjustments were already included in Q4 2013.", "f")
ORD14 = need("AM55", "As of Q4 2014 we also include EUV in our backlog starting with our NXE:3350B systems. As a result, two NXE:3350B systems are now included in our systems backlog and net bookings.", "f")
ORD15 = need("AM59", "As of Q2 2015, our systems backlog and net bookings include all system sales orders for which written authorizations have been accepted (for EUV starting as of the NXE:3350B). "
             "This change has no impact on the comparative figures.", "f")
ORD17 = need("AM71", "As per January 1, 2017 our systems backlog and net bookings also include metrology and inspection systems.", "f")
PR = []
OWN = {p["quarter"]: {"sales": p["raw"]["sales_k"] / 1000, "gp": p["raw"]["gross_profit_k"] / 1000, "oi": p["raw"]["op_income_k"] / 1000, "rd": p["raw"]["rd_k"] / 1000,
                      "sga": p["raw"]["sga_k"] / 1000, "inv": p["raw"]["inventory_m"], "eps": p["eps_q"]} for p in sheet["prints"]}
qkey = lambda q, back: (lambda i: f"Q{i % 4 + 1} FY{i // 4:02d}")(int(q[-2:]) * 4 + int(q[1]) - 1 - back)
LINE = {"sales": "Total net sales", "cogs": "Total cost of sales", "gp": "Gross profit", "other": "Other income", "rd": "Research and development costs",
        "sga": "Selling, general and administrative costs", "oi": "Income from operations", "ni": "Net income"}
OPS, RAT, BAL = "Quarterly Summary U.?S.? GAAP Consolidated Statements of Operations", "Quarterly Summary Ratios", "Quarterly Summary U.?S.? GAAP Consolidated Balance Sheets"


def five(sid, label, kind="m", after=OPS, optional=False):
    """Five quarters, oldest first. A footnote number in a cell of its own drops out of a row of whole numbers."""
    load(sid, "f")
    L = LINES[(sid, "f")]
    a = next(i for i, x in enumerate(L) if re.search(after, x))
    hits = [x for x in L[a:] if re.match(rf"(?:{label})(?: ?\d(?:, ?\d)*)? \|", x)]
    if not hits and optional:
        return None
    cells = [c.strip() for c in hits[0].split(" | ")[1:]]
    v = [(num(c.rstrip("%")) if c not in ("—", "-") else 0.0, c) for c in cells if re.fullmatch(KIND[kind] + r"\)?|—|-", c)]
    while len(v) > 5:
        v.remove(next(x for x in v if re.fullmatch(r"[1-9]", x[1])))
    assert len(v) == 5, (sid, label, hits[0])
    check(sid, hits[0], "f")
    v = [x[0] for x in v]
    return v[::-1] if sid in NEW_FIRST else v


def add_print(q, quote, cash_return=None, note=None):
    sid, n, y = RESULTS[q], int(q[1]), 2000 + int(q[-2:])
    F = {k: five(sid, lab, optional=k == "other") for k, lab in LINE.items()}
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
    E = "(?: excluding EUV)?"
    bv, bu, lv, lu = (five(sid, lab, "int", RAT) for lab in (rf"Value of booked systems{E} \(EUR millions?\)", rf"Net bookings(?: lithography systems)?{E} \(in units\)",
                                                            rf"Value of systems backlog{E} \(EUR millions?\)", rf"(?:Systems|Lithography systems) backlog{E} \(in units\)"))
    sold, asp = five(sid, r"Sales of (?:lithography )?systems \(in units\)", "int", RAT), five(sid, r"Average selling price of system sales \(EUR millions?\)", "m", RAT, True)
    assert (asp is None) == (y == 2017)
    ex = " excluding EUV" if any(x.startswith("Net bookings excluding EUV") for x in LINES[(sid, "f")]) else ""
    assert bool(ex) == (PUB[sid] < "2015-01-01")
    k1 = lambda k, i: round(F[k][i] * 1000)
    raw = dict(sales_k=k1("sales", 4), sales_prior_k=k1("sales", 0), sales_m=F["sales"][4], sales_prev_q_m=F["sales"][3], gross_profit_k=k1("gp", 4), gross_profit_prior_k=k1("gp", 0),
               op_income_k=k1("oi", 4), op_income_prior_k=k1("oi", 0), rd_k=k1("rd", 4), rd_prior_k=k1("rd", 0), sga_k=k1("sga", 4), sga_prior_k=k1("sga", 0), inventory_m=inv[4], inventory_prior_m=inv[0])
    s1, s0 = raw["sales_k"], raw["sales_prior_k"]
    gm, gm0, om, om0 = raw["gross_profit_k"] / s1 * 100, raw["gross_profit_prior_k"] / s0 * 100, raw["op_income_k"] / s1 * 100, raw["op_income_prior_k"] / s0 * 100
    margin = f"reported gross margin {gm:.1f}% against {gm0:.1f}% a year before, operating margin {om:.1f}% against {om0:.1f}%"
    margin += f"; other income of €{oth[4]:.1f}M, the customers' contributions to research, is in the operating result and not netted from research costs"
    # what the bookings and the backlog hold, in the words of the release's own footnote
    s = "lithography systems" if y == 2017 else "systems"
    scope = {2017: "; the values include metrology and inspection systems, and EUV from the NXE:3350B on"}.get(y, "" if ex else "; EUV is included from the NXE:3350B on")
    if q == "Q4 FY14":
        scope += ", the first quarter to do so"
    ox, g = pct(raw["rd_prior_k"] + raw["sga_prior_k"], raw["rd_k"] + raw["sga_k"]), pct(s0, s1)
    ctext = f"cash and cash equivalents of €{cash[4]:,.1f}M and short-term investments of €{sti[4]:,.1f}M"
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[sid], "source": sid, "release": f"released {PUB[sid]}", "raw": raw,
               "sales_b": round(s1 / 1e6, 6), "sales_pct": r1(g), "seq_pct": r1(pct(F["sales"][3], F["sales"][4])), "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100),
               "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(ox), "opex_gap_pp": r1(ox - g),
               "inventory_b": round(inv[4] / 1000, 4), "inventory_pct": r1(pct(inv[0], inv[4])), "inventory_gap_pp": r1(pct(inv[0], inv[4]) - g), "eps_q": eps[4], "eps_q_prior": eps[0],
               "sales_note": f"net sales €{s1 / 1000:,.1f}M against €{s0 / 1000:,.1f}M", "margin_note": margin, "inventory_note": f"inventories €{inv[4]:,.1f}M against €{inv[0]:,.1f}M a year before",
               "eps_note": f"net income €{F['ni'][4]:,.1f}M, basic EPS {eur(basic[4])}",
               "activity_note": f"net bookings{ex} €{bv[4]:,.0f}M for {bu[4]:.0f} {s} ({bu[0]:.0f} a year before); backlog{ex} €{lv[4]:,.0f}M for {lu[4]:.0f} {s} (€{lv[0]:,.0f}M for {lu[0]:.0f} a year before){scope}; "
                                f"{sold[4]:.0f} {s} sold ({sold[0]:.0f} a year before)" + (f" at an average selling price of €{asp[4]:.1f}M" if asp else ""),
               "diluted_shares_m": round(sh[4], 3), "cash_text": ctext, "debt_note": f"long-term debt €{debt[4]:,.1f}M", "next_print": NEXT[n].format(f"FY{(y + (n == 4)) % 100:02d}"),
               "cash_return_text": need(sid, cash_return) if cash_return else None, "note": need(sid, note) if note else None, "outlook": need(sid, quote)})
    OWN[q] = {k: F[k][4] for k in ("sales", "gp", "rd", "sga", "oi", "ni")} | {"inv": inv[4], "eps": eps[4], "five": F["sales"]}


P, RESTATED = add_print, {}
BB14 = "ASML has announced its intention to purchase up to EUR 1.0 billion of its shares in 2013-2014."
BB16 = "ASML in January 2016 announced its intention to purchase up to EUR 1.5 billion of shares to be executed within the 2016-2017 time frame."

P("Q4 FY13", "ASML reiterates H1 2014 expected sales of around EUR 3 billion, excluding EUV", cash_return="Through 31 December 2013, ASML has acquired 4.6 million shares under this program for total consideration of EUR 300.0 million.",
  note="This important acquisition is enhancing our Extreme Ultraviolet (EUV) development and integration, yet it also lowered full-year 2013 net income by EUR 139 million, mainly due to non-cash purchase price allocation effects.")
P("Q1 FY14", "Based on these recent developments, we currently estimate second and third quarter 2014 sales at a total of around EUR 3 billion.",
  cash_return="Through 30 March 2014, ASML has acquired 6.9 million shares under this program for total consideration of EUR 447 million.",
  note="This means first-half 2014 sales will be around EUR 3 billion including sales from Extreme Ultraviolet (EUV) systems, versus earlier guidance of around EUR 3 billion which excluded EUV.")
P("Q2 FY14", "ASML sees full-year 2014 net sales of around EUR 5.6 billion as logic customers re-evaluate the timing of the capacity ramps for their next nodes and 3 EUV systems will now ship in 2015 due to customer requests for the latest upgrades",
  cash_return="Up until 29 June 2014, ASML has acquired 9.5 million shares under this program for total consideration of EUR 611 million.")
P("Q3 FY14", "Looking ahead, we see a solid start to 2015. In memory, we expect higher sales in H1 driven by the strong backlog.",
  cash_return="Through 28 September 2014, ASML has acquired 11.8 million shares under this program for a total consideration of EUR 776 million.",
  note="We are on track to meet our full-year 2014 forecast of at least EUR 5.6 billion of net sales.")
P("Q4 FY14", "Looking ahead to H1 2015, we expect both our sales to the memory segment and our service and field option business to continue to be strong and sales to the logic segment to increase from H2 2014 to H1 2015, underpinned by the EUR 2.8 billion backlog",
  cash_return="ASML intends to purchase up to EUR 750 million of shares which it intends to cancel upon repurchase. In addition, ASML intends to purchase as part of this program up to 3.3 million shares to cover employee stock and stock option plans.")
P("Q1 FY15", "Our Q2 guidance of around 1.6 billion euros of net sales confirms our earlier expectation that the first half of 2015 will be stronger than the second half of 2014.",
  cash_return="Through 29 March 2015, ASML has acquired 1.4 million shares under this program for a total consideration of EUR 129 million.")
P("Q2 FY15", "We expect to see continued overall business strength in the second half of 2015 due to increased demand from memory and foundry customers compared with our previous expectations.",
  cash_return="Through 28 June 2015, ASML has acquired 3.0 million shares under this program for a total consideration of EUR 285 million.",
  note="As part of a previously announced volume purchasing agreement with a major U.S. customer, we took orders for six EUV systems in the quarter.")
P("Q3 FY15", "Compared to our expectation of three months ago, foundry customers are slightly more cautious with their investment plans. As a result, we expect Q4 sales below the Q3 level, but we remain on track for a record year in terms of sales.",
  cash_return="In total ASML has acquired 4.6 million shares under the program for a total consideration of EUR 426.1 million.")
P("Q4 FY15", "As we indicated three months ago, we expect our logic customers to take shipments of our leading edge immersion tools in the second quarter in preparation of their 10 nanometer node ramp. As a result, we expect second-quarter sales to increase significantly from the first-quarter level",
  cash_return="ASML intends to purchase shares up to EUR 1.5 billion, which includes an amount of approximately EUR 500 million remaining from the prior")
P("Q1 FY16", "We expect our second-quarter net sales to increase substantially from the first quarter, as our leading-edge logic customers begin to ramp the 10 nanometer node.",
  cash_return="Through April 3, 2016, ASML has acquired 2.7 million shares under this program for a total consideration of EUR 223 million.",
  note="In accordance with applicable accounting standards we can only recognize part of the system revenue but must recognize the full cost.")
P("Q2 FY16", "Confirming our previous statements on overall business trends, we now expect our full-year 2016 sales to exceed our 2015 record year.",
  cash_return="We will pause our share buyback program for a few quarters while we are in the midst of the HMI acquisition process.",
  note="Our second-quarter net sales included around EUR 100 million in partial revenue recognition for two NXE:3350B EUV systems, which we had shipped in the fourth quarter of 2015.")
P("Q3 FY16", "For the remainder of the year, a mix of sales to both logic and memory customers keeps us on track to finish the year with record annual sales, for the third consecutive year",
  cash_return="The share buyback program is currently paused while we are in the midst of the HMI acquisition process.",
  note="This lifted third-quarter net sales above guidance but also decreased our gross margin by 1.4 percentage points.")
P("Q4 FY16", "Together with solid growth in net service and field option sales, this has led to record 2016 net sales of EUR 6.8 billion. These trends are expected to continue into 2017, as evidenced by our first-quarter guidance.",
  cash_return="As announced on November 3, 2016, the share buyback program is currently paused.",
  note="Q4 net sales of EUR 1.91 billion, gross margin 47.2 percent, including the effects of purchase price allocation for the HMI acquisition, which closed as planned in Q4")
P("Q1 FY17", "A positive industry environment provided a strong start to 2017 and healthy demand is expected to continue throughout the rest of the year.",
  cash_return="As announced on November 3, 2016, the share buyback program is currently paused.", note="EUV backlog grows to 21 systems valued at EUR 2.3 billion")
P("Q2 FY17", "With these strong results in the second quarter, ASML is on track to achieving net sales growth of about 25 percent for the full year.",
  cash_return="Following the successful completion of the acquisition of a 24.9% interest in Carl Zeiss SMT, ASML will resume its current share buyback program.",
  note="In the second quarter, ASML also completed the acquisition of a 24.9% interest in Carl Zeiss SMT")
P("Q3 FY17", "With our fourth-quarter guidance, we are confirming our view that 2017 net sales will be at least 25 percent higher than 2016 net sales.",
  cash_return="Through October 1, 2017, ASML has acquired 6.0 million shares under this program for a total consideration of EUR 569 million.",
  note="third-quarter net sales that exceed our guidance, partially due to the revenue recognition of an additional EUV system")
print("quarters shown again on other figures than their own release:", *(f"{k[0]} {k[1]} {v}" for k, v in RESTATED.items()), sep="\n  ")
assert set(RESTATED) == {("Q2 FY13", k) for k in ("gp", "oi", "eps", "inv")} | {("Q3 FY13", "inv")}, RESTATED      # ADJ, from the release of 2014-01-22 on
need("AM49", BB14)
need("AM63", BB16)
PQ = {p["quarter"]: p for p in PR}
sheet["prints"] += PR

# ── the full years: the Q4 release, then the 20-F ──
YEARS = {}
CYMER = need("AM49", "Net income | 1,154.0 | (20.2) | (25.0) | (23.5) | (69.8) | 1,015.5", "f")
NOTE = {2013: "FY2013 as released on 2014-01-22, with the costs and the accounting of the purchase of Cymer: the release gives net income without Cymer and them (€1,154.0 million against €1,015.5 million), but no EPS",
        2014: "FY2014 as released on 2015-01-21", 2015: "FY2015 as released on 2016-01-20",
        2016: "FY2016 as released on 2017-01-18, with the effects of the purchase of HMI: no figure for the year without them is given"}
for y, sid in TWENTYF.items():
    order = (lambda v: v) if y > 2014 else (lambda v: v[::-1])
    g5 = lambda lab, kind="k": order(row(sid, lab, 5, kind, "t"))
    YEARS[y] = v = {"revenue": g5("Net sales"), "gp": g5("Gross profit"), "oi": g5(r"Income(?: \(loss\))? from operations"), "pt": g5(r"Income(?: \(loss\))? before income taxes"),
                    "tx": g5(r"\(?Provision for\)?(?: benefit from)? income taxes"), "ni": g5(r"Net income(?: \(loss\))?"), "eps": g5(r"Diluted net income(?: \(loss\))? per ordinary share", "eps"), "sh": g5("Diluted"),
                    "cfo": g5(r"Net cash provided by(?: \(used in\))? operating activities"), "cx": g5("Purchases? of property, plant and equipment")}
    assert [a + b for a, b in zip(v["pt"], v["tx"])] == v["ni"], (y, v["pt"], v["tx"], v["ni"])
    r, fy = RESULTS[f"Q4 FY{y % 100:02d}"], f"FY{y % 100:02d}"
    k4 = lambda lab, kind="m", u=1000: [x * u for x in (lambda z: z[2:4][::-1] if r in NEW_FIRST else z[2:4])(row(r, lab, 4, kind))]
    A = {k: k4(LINE[k]) for k in ("sales", "gp", "oi")}
    A.update(pt=k4("Income before income taxes"), tx=k4(r"Benefit from \(provision for\) income taxes"), sh=k4("Diluted"))
    e = k4("Diluted net income per ordinary share", "eps", 1)
    for k, kk in (("sales", "revenue"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tx", "tx"), ("sh", "sh")):
        assert all(abs(A[k][i] - v[kk][3 + i]) <= 110 for i in (0, 1)), (y, k, A[k], v[kk][3:])
    assert e == v["eps"][3:], (y, e)
    assert abs(sum(OWN[f"Q{q} {fy}"]["sales"] for q in range(1, 5)) - v["revenue"][4] / 1000) < 0.21, y
    PQ[f"Q4 {fy}"]["fy_actual"] = {
        "fy": y, "fy_label": fy, "eps_normalized": e[1], "revenue_eur_b": round(A["sales"][1] / 1e6, 6), "diluted_shares_m": round(A["sh"][1] / 1000, 3), "normalization_note": NOTE[y],
        "op_margin": round(A["oi"][1] / A["sales"][1] * 100, 2), "op_margin_note": f"{fy}, {r}", "pretax_margin": round(A["pt"][1] / A["sales"][1] * 100, 2), "pretax_margin_note": f"{fy}, {r}",
        "gross_margin": round(A["gp"][1] / A["sales"][1] * 100, 2), "sales_growth": r1(pct(*A["sales"])), "tax_rate": round(-A["tx"][1] / A["pt"][1], 4), "tax_note": f"{fy} income taxes over pre-tax income"}
assert [PQ[f"Q4 FY{y}"]["fy_actual"]["eps_normalized"] for y in (13, 14, 15, 16)] == [2.34, 2.72, 3.21, 3.44]

prevv = sheet["history_vintages"][-1]
chain = list(prevv["sources"])
assert chain[0] == "AM44" and prevv["fy_label"] == "FY12"
LEAD = {2013: "one of the world’s leading providers of lithography equipment", 2014: "one of the world’s leading providers of lithography equipment",
        2015: "one of the world’s leading manufacturers of chip-making equipment", 2016: "one of the world’s leading manufacturers of chip-making equipment"}
CYC1 = {2013: "The Semiconductor Industry is Highly Cyclical and We May Be Adversely Affected by Any Downturn", 2014: "The Semiconductor Industry Is Highly Cyclical and We May Be Adversely Affected by Any Downturn",
        2015: "The semiconductor industry is highly cyclical and we may be adversely affected by any downturn", 2016: "The semiconductor industry is highly cyclical and we may be adversely affected by any downturn"}
FEW = {2013: "A High Percentage of Net Sales Is Derived from a Few Customers", 2014: "A High Percentage of Net Sales is Derived From a Few Customers", 2015: "A high percentage of net sales is derived from a few customers",
       2016: "A high percentage of net sales is derived from a few customers"}
CASH = {y: f"In addition to dividend payments, we intend to return cash to our shareholders on a regular basis through share buybacks or capital {'repayment' if y < 2015 else 'repayments'}, subject to our actual and anticipated "
           "level of liquidity requirements, our current share price, other market conditions and other relevant factors." for y in TWENTYF}
DIVQ = {2013: (0.61, "For 2013, a proposal to declare a dividend of EUR 0.61 per ordinary share of EUR 0.09 nominal value will be submitted to the AGM to be held on April 23, 2014."),
        2014: (0.70, "For 2014, a proposal to declare a dividend of EUR 0.70 per ordinary share of EUR 0.09 nominal value will be submitted to the 2015 AGM."),
        2015: (1.05, "For 2015, a proposal to declare a dividend of EUR 1.05 per ordinary share of EUR 0.09 nominal value will be submitted to the 2016 AGM."),
        2016: (1.20, "For 2016, a proposal to declare a dividend of EUR 1.20 per ordinary share will be submitted to the 2017 AGM.")}
N06, N07 = "FY06 and FY07 as restated for award credits (FY07 also for a tax correction)", "FY07 as restated for award credits and a tax correction"
N08 = "FY08 with its restructuring and impairment charges of €138 million: no figure for the year without them is given; FY09, a loss, left out"
N12 = "FY12 with its tax benefit of €92.5 million from released tax liabilities: no figure for the year without it is given"
N13, N16 = "FY13 with the costs and the accounting of the purchase of Cymer: no EPS without them is given", "FY16 with the effects of the purchase of HMI: no figure for the year without them is given"
# the words of each later theme are looked for in the whole 20-F; the models show a reading only once its theme is live
THEMES = {"CLOUD": ("cloud",), "ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail", "online shopping"), "STREAMING": ("streaming", "cord-cutting", "video on demand"),
          "ENERGY_TRANSITION": ("energy transition", "decarboni", "fossil", "renewable")}
SAY = {"CLOUD": "is not named in the FY{} 20-F", "ECOMMERCE": "is not named in the FY{} 20-F", "STREAMING": "is not named in the FY{} 20-F", "ENERGY_TRANSITION": "is not named in the FY{} 20-F"}
for y, sid in TWENTYF.items():
    v, fy = YEARS[y], f"FY{y % 100:02d}"
    H = {k: dict(prevv[k]) for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")}
    for i, z in enumerate(str(z) for z in range(y - 4, y + 1)):       # each year from the latest 20-F that prints it; the ones that repeat it must agree
        new = {"eps_normalized": v["eps"][i], "revenue_eur_b": round(v["revenue"][i] / 1e6, 6), "diluted_shares_m": round(v["sh"][i] / 1000, 3)}
        for k, x in new.items():
            assert z not in H[k] or H[k][z] == x, (sid, z, k, H[k][z], x)
            if k != "eps_normalized" or x > 0:
                H[k][z] = x
            else:
                assert z == "2009" and x == -0.35
    H = {k: {z: h[z] for z in sorted(h) if int(z) > y - 10} for k, h in H.items()}       # the ten fiscal years to the latest
    chain.insert(0, sid)
    L = LINES[(sid, "t")]
    st = next(i for i, x in enumerate(L) if "attributed to the geographic location in which the customers" in x)

    def region(z):
        i = next(j for j in range(st, len(L)) if L[j] == str(z))
        out = {}
        for x in L[i + 1:]:
            c = x.split(" | ")
            # the Netherlands, a line of its own from this 20-F on (and none in 2012), is shown with the rest of Europe, as before
            z = "Europe" if c[0] in ("Netherlands", "Rest of Europe") and y < 2016 else "EMEA" if c[0] == "Netherlands" else c[0]
            out[z] = out.get(z, 0) + (0 if c[1] == "-" else int(c[1].replace(",", "")))
            check(sid, x)
            if c[0] == "Total":
                return out
    r0, r1_ = region(y - 1), region(y)
    names = [z for z in r1_ if z != "Total"]
    assert set(r0) == set(r1_) and len(names) == (7 if y < 2016 else 8)
    assert sum(r1_[z] for z in names) == r1_["Total"] == v["revenue"][4] and sum(r0[z] for z in names) == r0["Total"] == v["revenue"][3], (sid, r0, r1_)
    lead, cyc, few = need(sid, LEAD[y]), need(sid, CYC1[y]), need(sid, FEW[y])
    cyc2 = need(sid, "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, of which the timing, duration and volatility are difficult to predict.")
    div, dq = DIVQ[y]
    need(sid, dq)
    low = load(sid).lower()
    assert not [w for ws in THEMES.values() for w in ws if w in low], sid
    vint = {
        "published": PUB[sid], "sources": list(chain), "fy_label": fy, "company": "ASML Holding N.V.", "exchange": "Euronext Amsterdam", "symbol": "ASML",
        "business_line": "lithography systems for makers of integrated circuits", "kind": "CYCLICAL",
        "why": f"The FY{y} 20-F calls ASML '{lead}' and names as a risk: '{cyc}'; '{cyc2}' It adds: '{few}'",
        **{k: H[k] for k in H}, "eps_excluded": {"2009": prevv["eps_excluded"]["2009"]}, "eps_first_excluded": {"2003": prevv["eps_first_excluded"]["2003"]}, "pe_window_start": "2004-01-01",
        "normalization": "; ".join(["U.S. GAAP diluted EPS", N06 if y < 2016 else N07, N08, N12, N13] + ([N16] if y == 2016 else [])),
        "prev_fy_op_margin": round(v["oi"][4] / v["revenue"][4] * 100, 2), "prev_fy_op_margin_note": f"{fy}, {sid}", "prev_fy_pretax_margin": round(v["pt"][4] / v["revenue"][4] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy}, {sid}", "prev_fy_gross_margin": round(v["gp"][4] / v["revenue"][4] * 100, 2), "prev_fy_sales_growth": r1(pct(v["revenue"][3], v["revenue"][4])),
        "tax_rate": round(-v["tx"][4] / v["pt"][4], 4), "tax_note": f"{fy} income taxes over pre-tax income, {sid}",
        "margin_signal_name": "Operating margin change", "groups": [[z, round(r1_[z] / 1e6, 6), r1(pct(r0[z], r1_[z]))] for z in sorted(names, key=lambda z: -r1_[z])],
        "groups_basis": f"{fy} net sales by customer location", "fcf_label": fy, "fcf_b": round((v["cfo"][4] + v["cx"][4]) / 1e6, 4),
        "fcf_note": f"operating cash flow €{v['cfo'][4] / 1000:,.1f}M less property, plant and equipment €{-v['cx'][4] / 1000:,.1f}M",
        "dividend_annual": div, "dividend_note": f"proposed for {y} ({sid})", "cash_return_text": need(sid, CASH[y]), "theme_reads": {k: s.format(y) for k, s in SAY.items()}}
    sheet["history_vintages"].append(vint)
    prevv = vint
assert prevv["eps_normalized"] == {"2007": 1.41, "2008": 0.74, "2010": 2.33, "2011": 3.42, "2012": 2.68, "2013": 2.34, "2014": 2.72, "2015": 3.21, "2016": 3.44}


# ── outlooks: next-quarter net sales as a level against the year-ago quarter, in every release of the range ──
def guide(q, quote, level, display=None):
    """The outlook for the quarter after q, from q's release; the year-ago quarter is the second of its five quarters."""
    sid, nq = RESULTS[q], qkey(q, -1)
    p = OWN[q]["five"][1]
    assert abs(OWN[qkey(nq, 4)]["sales"] - p) < 0.111
    sheet["guides"].append({"published": PUB[sid], "source": sid, "doc": f"release of {PUB[sid]}", "quarter": nq, "fy": 2000 + int(nq[-2:]), "quote": need(sid, quote), "display": need(sid, display) if display else None,
                            "level_m": level, "prior_sales_m": p, "prior_source": sid, "prior_label": f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}", "yoy_pct": [r1(pct(p, x)) for x in level]})


guide("Q4 FY13", "For the first quarter of 2014, ASML expects net sales of around EUR 1.4 billion, a gross margin of around 42 percent, R&D costs of about EUR 280 million", [1400, 1400],
      "Similar to Q4 2013, the expected Q1 2014 gross margin includes a negative impact from one NXE:3300B EUV system, without which the gross margin would be 1.9 percentage points higher.")
guide("Q1 FY14", "For the second quarter of 2014, ASML expects net sales of around EUR 1.6 billion, including EUV sales, a gross margin of 44 to 45 percent, R&D costs of about EUR 270 million", [1600, 1600])
guide("Q2 FY14", "For the third quarter of 2014, ASML expects net sales of around EUR 1.4 billion, a gross margin of around 42 percent, R&D costs of about EUR 260 million", [1400, 1400],
      "For the 2014 full year we expect total net sales of around EUR 5.6 billion.")
guide("Q3 FY14", "For the fourth quarter of 2014, ASML expects net sales of around EUR 1.3 billion, a gross margin of around 43 percent, R&D costs of about EUR 260 million", [1300, 1300],
      "ASML expects 2014 net sales of at least EUR 5.6 billion")
guide("Q4 FY14", "For the first quarter of 2015, ASML expects net sales of around EUR 1.6 billion, a gross margin of around 47 percent, R&D costs of about EUR 260 million", [1600, 1600])
guide("Q1 FY15", "For the second quarter of 2015, ASML expects net sales of around EUR 1.6 billion, a gross margin of around 45 percent, R&D costs of about EUR 265 million", [1600, 1600])
guide("Q2 FY15", "For the third quarter of 2015, ASML expects net sales at between EUR 1.5 and 1.6 billion, a gross margin of around 45 percent, R&D costs of about EUR 275 million", [1500, 1600],
      "this will allow for a stable business outlook at expected Q3 levels for the balance of the year with some upside opportunity")
guide("Q3 FY15", "For the fourth-quarter of 2015, ASML expects net sales at approximately € 1.4 billion, a gross margin of around 45%, R&D costs of about € 270 million", [1400, 1400])
guide("Q4 FY15", "For the first-quarter of 2016, ASML expects net sales at approximately EUR 1.3 billion, a gross margin of around 42%, R&D costs of about EUR 275 million", [1300, 1300])
guide("Q1 FY16", "For the second-quarter of 2016, ASML expects net sales at approximately EUR 1.7 billion, a gross margin of around 42 percent, R&D costs of about EUR 270 million", [1700, 1700],
      "Our second-quarter net sales guidance includes about EUR 110 million sales for two EUV systems.")
guide("Q2 FY16", "For the third-quarter of 2016, ASML expects net sales at approximately EUR 1.7 billion, a gross margin of around 47 percent, R&D costs of about EUR 275 million", [1700, 1700])
guide("Q3 FY16", "For the fourth-quarter of 2016, ASML expects net sales between EUR 1.7 and 1.8 billion, a gross margin between 47 and 48 percent, R&D costs of about EUR 275 million", [1700, 1800],
      "SG&A costs of about EUR 100 million (which includes one-off acquisition-related costs of around EUR 10 million)")
guide("Q4 FY16", "For the first-quarter of 2017, ASML expects net sales at approximately EUR 1.8 billion, a gross margin of around 47 percent, R&D costs of about EUR 320 million", [1800, 1800])
guide("Q1 FY17", "For the second-quarter of 2017, ASML expects net sales between EUR 1.9 and 2.0 billion which includes approximately EUR 200 million EUV revenue, a gross margin between 43 and 44 percent", [1900, 2000])
guide("Q2 FY17", "For the third-quarter of 2017, ASML expects net sales around EUR 2.2 billion which includes approximately EUR 300 million EUV revenue, a gross margin around 43 percent", [2200, 2200])
guide("Q3 FY17", "For the fourth-quarter of 2017, ASML expects net sales around EUR 2.1 billion, a gross margin around 44 percent, R&D costs of about EUR 315 million", [2100, 2100])

for sid, x, words in (("AM49", 0.61, "we will submit a proposal to the 2014 Annual General Meeting of Shareholders (AGM) to declare a dividend in respect of 2013 of EUR 0.61 per ordinary share"),
                      ("AM55", 0.70, "we will submit a proposal to the 2015 Annual General Meeting of Shareholders (AGM) to declare a dividend in respect of 2014 of EUR 0.70 per ordinary share"),
                      ("AM61", 1.05, "we will submit a proposal to the 2016 Annual General Meeting of Shareholders (AGM) to declare a dividend in respect of 2015 of EUR 1.05 per ordinary share"),
                      ("AM69", 1.20, "ASML will submit a proposal to the 2017 Annual General Meeting of Shareholders to declare a dividend in respect of 2016 of EUR 1.20 per ordinary share")):
    sheet["dividends"].append({"published": PUB[sid], "source": sid, "annual": x, "note": f"the release of {PUB[sid]}: '{need(sid, words)}'"})


def note(sid, *quotes, tail=""):
    sheet["notes"].append({"published": PUB[sid], "source": sid, "topic": "action", "text": "; ".join(f"'{need(sid, s)}'" for s in quotes) + tail})


AIM = " (an aim for a later year, not an outlook: no model input)"
note("AM54", "ASML Holding N.V. (ASML) will today outline its expected opportunity to grow net sales to about EUR 10 billion and to triple earnings per share by 2020.", tail=AIM)
note("AM54", "Taiwan Semiconductor Manufacturing Company Ltd. (TSMC) has ordered two NXE:3350B EUV systems for delivery in 2015 with the intention to use those systems in production.")
note("AM58", "it has signed an agreement with one of its major US customers to deliver a minimum of 15 ASML EUV lithography systems")
note("AM64", "they have entered into an agreement under which ASML will acquire all outstanding shares of HMI in a cash transaction valued at about TWD 100 billion (approximately EUR 2.75 billion at current exchange rates)",
     "ASML expects to finance the acquisition of HMI with approximately EUR 1.5 billion of debt, approximately EUR 500 million of ASML equity to be purchased by HEC and the relevant HMI officers as noted above, and the remainder from available cash.")
note("AM67", "an annual revenue opportunity of EUR 10 billion in 2020", "together with expected higher sales to a rise in earnings per share to more than 8 euros", tail=AIM)
note("AM68", "they have agreed on a 24.9% minority stake of ASML in ZEISS’s subsidiary Carl Zeiss SMT, for which ASML will pay ZEISS EUR 1 billion in cash",
     "ASML will support Carl Zeiss SMT`s research and development (R&D) for approximately EUR 220 million as well as capital expenditures and other supply chain investments for approximately EUR 540 million over the next 6 years")
note("AM72", "Nikon has filed a legal claim for alleged patent infringement against ASML in three countries", "ASML believes that Nikon’s claim is without merit.")

# the one-off test, EUR millions: reported net income against that without the listed items
need("AM50", "In 2013, we incurred EUR 7.8 million transaction costs relating to the acquisition of Cymer.")
ONE = {"2013": {"items": {"amortization of Cymer's intangible assets, after tax": -23.5, "Cymer's inventory at fair value and transaction costs, after tax": -69.8}, "source": "AM49", "quote": CYMER},
       "2014": {"items": {}, "source": "AM56"}, "2015": {"items": {}, "source": "AM62"},
       "2016": {"items": {"currency gain on the purchase of HMI, before tax": 55.2, "costs of the purchase of HMI, before tax": -29, "purchase price allocation of HMI": -13.7}, "source": "AM70",
                "quote": need("AM70", "in 2016 we recognized EUR 55.2 million gain on foreign currency revaluations on transactions and balances relating to the HMI acquisition in Interest and other, net.")}}
need("AM70", "HMI contributed EUR 25.7 million to net sales and a loss of EUR 5.4 million to net income (including a charge of EUR 13.7 million related to the purchase price allocation adjustments)")
need("AM70", "EUR 29 million of acquisition related costs incurred in 2016")
for y, o in ONE.items():
    o = ONE[y] = {"net_income": r1(YEARS[int(y)]["ni"][4] / 1000), **o}
    clean = o["net_income"] - sum(o["items"].values())
    o["net_income_without"] = r1(clean)
    assert 0.5 * clean < o["net_income"] < 2 * clean
    o["verdict"] = "kept"
sheet["one_off_tests"].update(ONE)

out = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_asml_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} outlooks, {sum(map(len, CHECK.values()))} strings on the new checklist")
