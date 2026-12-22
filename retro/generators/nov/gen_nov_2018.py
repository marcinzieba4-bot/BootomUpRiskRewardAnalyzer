#!/usr/bin/env python3
"""
Extend retro/facts/NOV.json (Novo Nordisk A/S, B shares, Copenhagen; never NOV Inc.) with 2018-2021, asserting every 2008-2017 fact
unchanged (retro/README.md, "NOV 2018-2021"). The readers (need(), num(), published()) are gen_nov.py's own, taken from its source.

    python3 retro/tools/edgar.py index 353278 DIR
    python3 retro/tools/edgar.py fetch 353278 DIR --from 2017-10-15 --to 2021-12-31 --forms 6-K
    python3 -I retro/generators/nov/gen_nov_2018.py DIR       # -> retro/facts/NOV.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut back to the facts of the three earlier generators; the cut sheet must have BASE_SHA. To rebuild from
nothing, run those first. From 2018 some filings are tables and some are page text with the cells run together, and the Annual Report 2018 has
stray blanks inside figures: sq() finds every figure by its label with all blanks and cell bars removed, and the checklist gets the filing's
own characters. The same identities are asserted as before: segments add to total sales, printed margins follow from the figures, each year-ago
quarter equals that quarter's own announcement, the four quarters add to the year, each year agrees between the reports that carry it.

IFRS 9 and 15 (2018) and IFRS 16 (2019) were adopted without restating a comparative figure, so no year-ago quarter moves.

Operating profit without a one-off is used only where the announcement adjusts for it and states its amount (AERx, NNIT, the inflammation cost):
here the DKK 510M reversal of write-downs in Q1 2019. The severance cost of Q3 2018, the priority review voucher of Q4 2018 and the COVID-19 stocking
of Q1 2020 are adjusted for in growth rates only, without an amount, so those quarters stay as reported.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_nov.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_nov.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "7bc9e75a63aa9606752100bce31d4ed7767b466f078f8706a50257dcecd004e0"

F3, F6, F9, F12 = ("Financial report for the period 1 January {y} to " + e for e in ("31 March {y}", "30 June {y}", "30 September {y}", "31 December {y}"))
SRC = {
    "NN66": ("0001171843-18-000838", "2018-02-01", F12.format(y=2017), "the Q4 2017 print, the 2017 figures, the 2018 outlook, the total dividend of DKK 7.85"),
    "NN67": ("0001628280-18-001261", None, "Annual Report 2017", "the FY2017 history vintage: the summary 2013-2017; the business and competition sentences"),
    "NN68": ("0001628280-18-005610", "2018-05-02", F3.format(y=2018), "the Q1 2018 print and the 2018 outlook"),
    "NN69": ("0001628280-18-010747", "2018-08-08", F6.format(y=2018), "the Q2 2018 print and the 2018 outlook"),
    "NN70": ("0001628280-18-013244", "2018-11-01", F9.format(y=2018), "the Q3 2018 print and the 2018 outlook"),
    "NN71": ("0001628280-19-000771", "2019-02-01", F12.format(y=2018), "the Q4 2018 print, the 2018 figures, the 2019 outlook, the total dividend of DKK 8.15"),
    "NN72": ("0001628280-19-000870", None, "Annual Report 2018", "the FY2018 history vintage: the summary 2014-2018; the business and competition sentences"),
    "NN73": ("0001628280-19-005746", "2019-05-03", F3.format(y=2019), "the Q1 2019 print, the reversal of write-downs, the 2019 outlook"),
    "NN74": ("0001628280-19-010524", "2019-08-09", F6.format(y=2019), "the Q2 2019 print and the 2019 outlook"),
    "NN75": ("0001628280-19-013014", "2019-11-01", F9.format(y=2019), "the Q3 2019 print and the 2019 outlook"),
    "NN76": ("0001628280-20-001025", "2020-02-05", F12.format(y=2019), "the Q4 2019 print, the 2019 figures, the 2020 outlook, the total dividend of DKK 8.35"),
    "NN77": ("0001628280-20-001017", None, "Annual Report 2019", "the FY2019 history vintage: the summary 2015-2019; the business and competition sentences"),
    "NN78": ("0001628280-20-006532", "2020-05-06", F3.format(y=2020), "the Q1 2020 print and the 2020 outlook"),
    "NN79": ("0001628280-20-011922", "2020-08-06", F6.format(y=2020), "the Q2 2020 print and the 2020 outlook"),
    "NN80": ("0001171843-20-006970", "2020-10-08", "Novo Nordisk raises sales and operating profit outlook for 2020", "the 2020 outlook raised between two announcements"),
    "NN81": ("0001628280-20-015134", "2020-10-30", F9.format(y=2020), "the Q3 2020 print and the 2020 outlook"),
    "NN82": ("0001628280-21-001337", "2021-02-03", F12.format(y=2020), "the Q4 2020 print, the 2020 figures, the 2021 outlook, the total dividend of DKK 9.10"),
    "NN83": ("0001628280-21-001358", None, "Annual Report 2020", "the FY2020 history vintage: the summary 2016-2020; the business and competition sentences"),
    "NN84": ("0001628280-21-008956", "2021-05-05", F3.format(y=2021), "the Q1 2021 print and the 2021 outlook"),
    "NN85": ("0001628280-21-015488", "2021-08-04", F6.format(y=2021), "the Q2 2021 print and the 2021 outlook"),
    "NN86": ("0001171843-21-007309", "2021-10-29", "Novo Nordisk raises sales and operating profit outlook for 2021", "the 2021 outlook raised between two announcements"),
    "NN87": ("0001628280-21-021307", "2021-11-03", F9.format(y=2021), "the Q3 2021 print and the 2021 outlook"),
}
exec(compile(_part("ROWS_FILE, TXT, ROWS, CHECK", "# ── Yahoo's rows ──"), "gen_nov.py (readers)", "exec"))
exec(compile(_part("def series():", "def bad_rows(s):"), "gen_nov.py (Yahoo's rows)", "exec"))
SQ = {}


def squash(sid):
    if sid not in SQ:
        load(sid)
        t = TXT[sid]
        at = [i for i, c in enumerate(t) if not c.isspace() and c != "|"]
        SQ[sid] = ("".join(t[i] for i in at), at)
    return SQ[sid]


def sq(sid, pattern, lo=0, hi=None):
    """The groups of a pattern matched with every blank and cell bar removed; the filing's own characters go on the checklist."""
    s, at = squash(sid)
    m = re.compile(pattern).search(s, lo, len(s) if hi is None else hi)
    assert m, (sid, "not in the filing", pattern)
    need(sid, TXT[sid][at[m.start()]:at[m.end() - 1] + 1])
    return m.groups()


THOU, CENT, PCT, MILL, DEC, WHOLE = r"(\d{1,3}(?:,\d{3})+)", r"(\d{1,2}\.\d\d)", r"(\d\d\.\d)%", r"(\d,\d{3},\d{3})", r"(\d,\d{3}\.\d)", r"(\d{3})"
sqn = lambda sid, label, kind, n, *w: [num(x) for x in sq(sid, label + kind * n, *w)]


def quote(sid, s):
    """A quotation in ordinary spacing, asserted against the filing without its blanks and cell bars."""
    sq(sid, re.escape(re.sub(r"[\s|]+", "", s)))
    return s


# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
LISTS = ("history_vintages", "prints", "guides", "dividends", "buybacks", "splits", "events", "company_names", "listings")


def cut_back(s):
    s = json.loads(json.dumps(s))
    s["sources"] = {k: v for k, v in s["sources"].items() if k not in SRC}
    for k in LISTS:
        s[k] = [x for x in s[k] if x.get("source") not in SRC]
    s["price_exclusions"] = {d: r for d, r in s["price_exclusions"].items() if d < RANGE_START}
    return s


sheet = cut_back(sheet)
dump = lambda s: json.dumps(s, ensure_ascii=False, indent=1) + "\n"
base_text = dump(sheet)
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_nov_2014.py's sheet"

# ── Yahoo's rows: the same data rule as before, no volume ──
S = series()
NEW_BAD = {d: "no volume: the last close carried forward" for d, r in sorted(S.items()) if RANGE_START <= d <= RANGE_END and not r[4]}
sheet["price_exclusions"].update(NEW_BAD)
DAYS = sorted(d for d in S if d not in sheet["price_exclusions"])
_t = [d for d in DAYS if "2017-12-01" <= d <= RANGE_END]
for a, b in zip(_t, _t[1:]):
    assert 0.8 < S[b][3] / S[a][3] < 1.25, (a, b, "a jump left in Yahoo's rows")
    assert (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days <= 6, (a, b, "a gap in Yahoo's rows")

next_day = lambda d: min(x for x in DAYS if x > d)
for sid, (acc, day, title, supports) in SRC.items():
    load(sid)
    d, how, t = published(sid)
    if day:
        when = dt.date.fromisoformat(day)
        printed = f"{when.day} {when:%B} {when.year}"
        assert re.search(rf"\b0?{printed}", TXT[sid]), (sid, d, "the printed date")
        if sid == "NN80":          # no time printed; the call is the next morning and the 6-K came at 21:23
            need(sid, "On 9 October 2020 at 08.30 CEST, corresponding to 2.30 am EDT, a conference call will be held")
            assert t.date() == when and t.hour >= 17
            d, how = next_day(day), "the announcement prints no time and calls investors for 08.30 CEST on 9 October 2020: counted from that day, before the 17:00 Copenhagen close"
            assert d == "2020-10-09"
        elif sid == "NN86":
            assert t.date() == when and t.hour < 17
            how = f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, before the 17:00 close"
        else:
            call = re.search(rf"On {printed} at (\d\d)\.00 (CES?T), corresponding to [\d.]+ [AP]M E[DS]T, an? (conference|earnings) call will be held", TXT[sid], re.I)
            assert call, (sid, "no conference call time")
            need(sid, call.group(0))
            if call.group(1) == "13":
                how = CALL.replace("13.00 CET", f"13.00 {call.group(2)}")
            else:
                assert (sid, call.group(1)) == ("NN85", "19") and t.date() == when and t.hour >= 17
                d, how = next_day(day), f"the announcement's earnings call is at 19.00 CEST on {printed}, after the 17:00 Copenhagen close: counted from the next trading day"
    sheet["sources"][sid] = {"published": d, "release_time": how, "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time",
                             "title": f"Novo Nordisk A/S, {title} (6-K, accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/353278/{acc.replace('-', '')}/{ACC[acc][4]}", "supports": supports}
    assert RANGE_START <= d <= RANGE_END
pub = lambda sid: sheet["sources"][sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r1 = lambda x, d: round(x + 0.0, d)

# ── annual figures: each report's five-year summary; shares, tax and segments from its statements and notes (three years) ──
AR = {"NN67": 2017, "NN72": 2018, "NN77": 2019, "NN83": 2020}
CLOSE = {2017: 334.50, 2018: 297.90, 2019: 386.65, 2020: 427.0}
A = {}
for sid, last in AR.items():
    years, three = list(range(last - 4, last + 1)), [last, last - 1, last - 2]
    note8, new = r"8" if last <= 2018 else "", last == 2020
    a = {k: dict(zip(years, sqn(sid, x, THOU, 5))) for k, x in dict(sales="Netsales", op="Operatingprofit", pbt="Profitbeforeincometaxes", np=r"Netprofit(?:fortheyear)?").items()}
    a["eps"] = dict(zip(years, sqn(sid, r"Dilutedearningspershare/ADRinDKK" + ("2" if new else "1,8" if last <= 2018 else "1"), CENT, 5)))
    seg = sqn(sid, "Totalnetsales", THOU, 9)
    a["dc"], a["bio"] = dict(zip(three, seg[:3])), dict(zip(three, seg[3:6]))
    assert seg[6:] == [a["sales"][y] for y in three]
    a["sh"] = (dict(zip(three, sqn(sid, r"includingdilutiveeffectofoutstandingsharepoolinmillionshares", DEC, 3))) if new else
               dict(zip(three, [v / 1000 for v in sqn(sid, r"includingdilutiveeffectofoutstandingsharepoolin1,000shares", MILL, 3)])))
    a["tax"] = dict(zip(three, sqn(sid, r"Incometaxes2\.6", THOU, 3)))
    a["dps"] = sqn(sid, "DividendpershareinDKK" + note8, CENT, 5)[-1]
    c5 = sqn(sid, r"Closingshareprice\(DKK\)", WHOLE if new else r"(\d{3}\.\d\d)", 5)
    assert c5[-1] == CLOSE[last]
    y_close = S[max(d for d in DAYS if d < f"{last + 1}")][3] * 2          # Yahoo's series is on a 1:2 basis of these years' share
    assert abs(y_close / CLOSE[last] - 1) < 0.005, (last, y_close)
    for y in three:
        assert abs(a["dc"][y] + a["bio"][y] - a["sales"][y]) <= 1, (sid, y, "the segments and total sales")
        assert a["pbt"][y] - a["tax"][y] == a["np"][y] and abs(a["np"][y] / a["sh"][y] - a["eps"][y]) < 0.006, (sid, y, "tax, net profit and EPS")
    A[sid] = a
hist0 = sheet["history_vintages"][-1]
assert hist0["source"] == "NN62"
EPS15 = 12.58          # without the NNIT gain; no annual report prints it, so the sheet's own value (from NN56) is carried
EPS15_NOTE = f"2015 is DKK {EPS15:.2f}, without the gain on the partial divestment of NNIT, as the company publishes it (reported DKK 13.52)"
assert hist0["eps_normalized"]["2015"] == EPS15 and hist0["eps_source"]["2015"] == "NN56" and EPS15_NOTE in hist0["eps_basis"]
for y in ("2013", "2014", "2015", "2016"):          # the reports of FY2016 and FY2017 agree
    assert A["NN67"]["sales"][int(y)] / 1000 == hist0["revenue_dkk_b"][y] and A["NN67"]["np"][int(y)] == hist0["net_profit_m"][y]
    assert A["NN67"]["eps"][int(y)] == (13.52 if y == "2015" else hist0["eps_normalized"][y] / (1 if hist0["eps_published"][y] >= "2014-01-02" else 5))
for x, z in zip(list(AR), list(AR)[1:]):
    for k in ("sales", "dc", "bio", "op", "pbt", "np", "eps", "sh"):
        for y in set(A[x][k]) & set(A[z][k]):
            assert abs(A[x][k][y] - A[z][k][y]) <= (0.06 if k == "sh" else 0), (x, z, y, k, A[x][k][y], A[z][k][y])

# ── history vintages ──
CLOUD = "is read as out of scope: its registered scope names no health care business, and no Novo Nordisk annual report of FY2009-FY{} contains the word cloud"
SHOP = "is read as out of scope: its registered scope is physical retail, the Annual Report {} contains neither 'e-commerce' nor 'Amazon', and the company's customers are '{}'"
TV = "is read as out of scope: its registered scope is television networks and pay-TV, no medicine maker, and the Annual Report {} does not name them"
GREEN = "is read as out of scope: its registered scope is fossil fuel reserves and refining, and energy is only an input here ('{}', the Annual Report {})"
CARS = "is read as out of scope: its registered scope is car makers, their suppliers and fuel retail, and {}"
COINS = ("is read as out of scope: its registered scope is payments networks, banks, exchanges and remittance, no medicine maker, and the Annual Report {} contains neither "
         "'crypto' nor 'blockchain'")
US = "a US healthcare environment in which competitive pricing pressure and product discounting are growing trends"
CUST = "government agencies, wholesalers, retail pharmacies, {}other customers"
# (shown, the words as the filing's text has them: columns of the 2018 and 2019 reports are interleaved, so a sentence can come in pieces)
WHY = {
    "NN67": [("Novo Nordisk is the world leader in diabetes care with a global value market share of 27%.", None),
             ("The launch of biosimilar products in the insulin segment, combined with stronger buyers’ power and lower willingness to pay for innovation, makes for a challenging "
              "business environment.", None)],
    "NN72": [("Novo Nordisk is the world leader in diabetes care with a global value market share of 27.9%", ["Novo Nordisk is the world leader in 30 diabetes care with a global value market share of 279%"]),
             (US, [US.replace("growing", "grow- ing")])],
    "NN77": [("Novo Nordisk has improved its global diabetes value market share over the last 12 months from 27.8% to 28.6%",
              ["Novo Nordisk has improved", "its global diabetes value market share over", "the last 12 months from 27.8% to 28.6%"]), (US, None)],
    "NN83": [("Novo Nordisk has improved the global diabetes value market share over the last 12 months from 28.6% to 29.3%, driven by market share gains in both International Operations "
              "and North America Operations.", None), (US, None)],
}
CUSTOMERS = {"NN67": (CUST.format("Managed Care and "), None), "NN72": (CUST.format("Managed Care and "), ["government agencies, wholesalers, retail", "pharmacies, Managed Care and other customers"]),
             "NN77": (CUST.format("and ").replace("pharmacies, and", "pharmacies and"), None), "NN83": (CUST.format("and ").replace("pharmacies, and", "pharmacies and"), None)}
ENERGY = {"NN67": "based on renewable energy", "NN72": "shifting to renewable energy", "NN77": "only renewable power", "NN83": "using 100% renewable power across global production"}
FLEET = {"NN72": ("encourages shifting to hybrid and electric cars", "the Annual Report 2018 names electric cars only for the company's own car policy, which '{}'"),
         "NN77": ("hybrid and electric vehicles", "the Annual Report 2019 names electric vehicles only for the company's own fleet ('{}')"),
         "NN83": ("", "the Annual Report 2020 names no electric vehicle")}
NAMES = {"NN67": ("Diabetes care & obesity", "Biopharmaceuticals"), "NN72": ("Diabetes & obesity", "Biopharmaceuticals"),
         "NN77": ("Diabetes & Obesity care", "Biopharm"), "NN83": ("Diabetes & Obesity care", "Biopharm")}
LINE = {"NN67": "diabetes care and obesity", "NN72": "diabetes and obesity", "NN77": "Diabetes and Obesity care", "NN83": "Diabetes and Obesity care"}
need("NN71", "Novo Nordisk is the world leader in diabetes care with a global value market share of 27.9%")          # the report's decimal point is displaced


def asserted(sid, shown, pieces):
    for x in pieces or [shown]:
        quote(sid, x)
    return shown


new_ar = []
COLS = ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "net_profit_m")
for sid, last in AR.items():
    new_ar.append(sid)
    flat = squash(sid)[0]
    for bad in (r"(?<!non-)cyclical", "cloud", r"e-commerce|amazon|televisionnetwork|pay-?tv|cord-?cutting", "crypto|blockchain|bitcoin|digitalcurrenc", "combustionengine"):
        assert not re.search(bad, flat, re.I), (sid, bad, "a word that needs a reading")
    cars = re.findall(r"electric(?:car|vehicle)", flat, re.I)
    assert bool(cars) == (last in (2018, 2019)), (sid, len(cars), "electric cars")
    why_ = [asserted(sid, *w) for w in WHY[sid]]
    v = dict(published=pub(sid), source=sid, sources=None, fy_label=f"FY{last % 100:02d}")
    cols = {k: {} for k in ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "diluted_shares_m", "shares_published", "net_profit_m")}
    ssrc = {}
    for y in range(last - 9, last + 1):
        k = str(y)
        s = [x for x in new_ar if y in A[x]["eps"]]
        if s:
            a, s = A[s[-1]], s[-1]
            new = (a["eps"][y], pub(s), s, a["sales"][y] / 1000, a["np"][y])
        else:
            new = tuple(hist0[c][k] for c in COLS)
        for c, x in zip(COLS, new):
            cols[c][k] = x
        if y == 2015:
            for c in COLS[:3]:
                cols[c][k] = hist0[c][k]
        s = [x for x in new_ar if y in A[x]["sh"]]
        cols["diluted_shares_m"][k], cols["shares_published"][k] = (A[s[-1]]["sh"][y], pub(s[-1])) if s else (hist0["diluted_shares_m"][k], hist0["shares_published"][k])
        ssrc[k] = s[-1] if s else next(i for i, x in sheet["sources"].items() if x["published"] == hist0["shares_published"][k])
    a = A[sid]
    g = lambda k: r1((a[k][last] / a[k][last - 1] - 1) * 100, 1)
    v.update(cols)
    v["sources"] = list(dict.fromkeys(list(cols["eps_source"].values()) + list(ssrc.values()) + [sid]))
    quote(sid, ENERGY[sid])
    reads = {"CLOUD": CLOUD.format(last), "ECOMMERCE": SHOP.format(last, asserted(sid, *CUSTOMERS[sid])), "STREAMING": TV.format(last), "ENERGY_TRANSITION": GREEN.format(ENERGY[sid], last)}
    if sid in FLEET:          # the vintages in force from 2020-01-01 on
        words, text = FLEET[sid]
        reads["EV"] = CARS.format(text.format(quote(sid, words) if words else ""))
    if last >= 2019:          # ... and from 2020-10-21 on
        reads["CRYPTO"] = COINS.format(last)
    v.update(eps_basis=hist0["eps_basis"], prev_fy_op_margin=r1(a["op"][last] / a["sales"][last] * 100, 2), op_margin_note="as reported",
             check_pretax_margin=r1(a["pbt"][last] / a["sales"][last] * 100, 2), tax_rate=round(a["tax"][last] / a["pbt"][last], 4), prev_fy_sales_growth=g("sales"),
             groups=[[NAMES[sid][0], a["dc"][last] / 1000, g("dc")], [NAMES[sid][1], a["bio"][last] / 1000, g("bio")]],
             why=f"the {SRC[sid][2]}: " + "; ".join(f"'{w}'" for w in why_) + f"; {LINE[sid]} {a['dc'][last] / a['sales'][last] * 100:.0f}% of {last} sales", theme_reads=reads)
    sheet["history_vintages"].append(v)

# ── quarterly prints: column 0 is the quarter, column 4 the year-ago quarter ──
PRINTS = [("Q4 2017", "NN66", 8), ("Q1 2018", "NN68", 5), ("Q2 2018", "NN69", 6), ("Q3 2018", "NN70", 7), ("Q4 2018", "NN71", 8),
          ("Q1 2019", "NN73", 5), ("Q2 2019", "NN74", 6), ("Q3 2019", "NN75", 7), ("Q4 2019", "NN76", 8),
          ("Q1 2020", "NN78", 5), ("Q2 2020", "NN79", 6), ("Q3 2020", "NN81", 7), ("Q4 2020", "NN82", 8),
          ("Q1 2021", "NN84", 5), ("Q2 2021", "NN85", 6), ("Q3 2021", "NN87", 7)]
W3, W6, W9 = ("inancial statement for the first " + w + " months of " for w in ("three", "six", "nine"))
NEXT = {"Q4 2017": "2 May 2018 | Financial Statement for the first three months of 2018", "Q1 2018": "8 August 2018 | Financial statement for first six months of 2018",
        "Q2 2018": "1 November 2018 | Financial statement for first nine months of 2018", "Q3 2018": "1 February 2019 | Financial statement for 2018",
        "Q4 2018": f"3 May 2019 | F{W3}2019", "Q1 2019": f"9 August 2019 | F{W6}2019", "Q2 2019": f"1 November 2019 | F{W9}2019", "Q3 2019": "5 February 2020 | Financial statement for 2019",
        "Q4 2019": f"6 May 2020 | F{W3}2020", "Q1 2020": f"6 August 2020 | F{W6}2020", "Q2 2020": f"30 October 2020 | F{W9}2020", "Q3 2020": "3 February 2021 | Financial statement for 2020",
        "Q4 2020": f"5 May 2021 | F{W3}2021", "Q1 2021": f"5 August 2021 | F{W6}2021", "Q2 2021": f"3 November 2021 | F{W9}2021", "Q3 2021": "2 February 2022 | Financial statement for 2021"}
DC = {"Q4 2017": "Diabetes care and obesity", "Q4 2018": "Diabetes and obesity", "Q4 2019": "Diabetes and Obesity care"}          # each from the first print that uses it
BIO = {"Q4 2017": "Biopharmaceuticals", "Q4 2019": "Biopharm"}
Q_LAB = dict(sales=("Netsales", THOU), gp=("Grossprofit", THOU), gm=("Grossmargin", PCT), op=("Operatingprofit", THOU), opm=("Operatingmargin", PCT), pbt=("Profitbeforeincometaxes", THOU),
             np=("Netprofit", THOU), eps=(r"Dilutedearningspershare/ADR\(inDKK\)", CENT), sh=(r"Averagenumberofdilutedsharesoutstanding\(million\)", DEC))
KEYS = ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")
QV = {p["quarter"]: {k: p["raw"][f"{k}_m"] for k in KEYS} | {"eps": p["raw"]["eps_q"]} for p in sheet["prints"] if p["fy"] >= 2016}
yq = lambda s, n: f"{s[:2]} {int(s[3:]) - n}"
REV = 510.0          # Q1 2019: write-downs on prelaunch inventory reversed
dc_name = bio_name = None
for q, sid, ncol in PRINTS:
    flat = squash(sid)[0]
    lo = max(m.start() for m in re.finditer(r"(?i)Appendix1:QuarterlynumbersinDKK", flat))
    hi = min([m.start() for m in re.finditer(r"(?i)Appendix2:", flat) if m.start() > lo] or [len(flat)])
    dc_name, bio_name = DC.get(q, dc_name), BIO.get(q, bio_name)
    v = {k: sqn(sid, lab, kind, ncol, lo, hi) for k, (lab, kind) in Q_LAB.items()}
    v["dc"], v["bio"] = (sqn(sid, x.replace(" ", "") + "total", THOU, ncol, lo, hi) for x in (dc_name, bio_name))
    v["opx"] = list(v["op"])
    note = "operating profit as reported"
    if q == "Q1 2019":
        quote(sid, "Adjusting for the positive impact from the reversal of write-downs of oral semaglutide prelaunch inventory operating profit growth was 4% at CER.")
        quote(sid, "write-downs on prelaunch inventory have been reversed with a net positive income statement effect of DKK 510 million on Research and development costs")
        v["opx"][0] -= REV
        note = (f"operating profit without the DKK {REV:,.0f}M reversal of write-downs on prelaunch inventory, which the announcement adjusts for (reported: DKK {v['op'][0]:,.0f}M vs "
                f"DKK {v['op'][4]:,.0f}M),")
    for i in range(5):
        assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "segments")
        for x, m in (("gp", v["gm"]), ("op", v["opm"])):
            assert abs(v[x][i] / v["sales"][i] * 100 - m[i]) < 0.06, (q, i, x)
    for back in range(1, 5):          # every column shown equals that quarter's own announcement, the year-ago one included
        qx = int(q[1]) - back
        o = f"Q{qx if qx > 0 else qx + 4} {int(q[3:]) - (qx <= 0)}"
        for k in ("sales", "gp", "op", "pbt", "np", "dc", "bio"):
            assert QV[o][k] == v[k][back], (q, o, k, QV[o][k], v[k][back], "the quarter's own announcement")
        assert abs(QV[o]["eps"] - v["eps"][back]) < 0.0101, (q, o, QV[o]["eps"], v["eps"][back])
    QV[q] = {k: v[k][0] for k in KEYS + ("eps",)}
    raw = {f"{k}_m": v[k][0] for k in KEYS}
    raw.update({f"{k}_prior_m": v[k][4] for k in KEYS})
    raw.update(eps_q=v["eps"][0], eps_q_prior=v["eps"][4])
    g = lambda k: r1((v[k][0] / v[k][4] - 1) * 100, 1)
    m = lambda k, i: v[k][i] / v["sales"][i] * 100
    yr, qn = int(q[3:]), int(q[1])
    day, np_ = NEXT[q].split(" | ")
    sq(sid, re.escape(re.sub(r"\s+", "", day)) + re.escape(re.sub(r"\s+", "", np_)))
    p = dict(quarter=q, fy=yr, q=qn, published=pub(sid), source=sid, release=pub(sid), release_time=sheet["sources"][sid]["release_time"], raw=raw,
             sales_b=round(v["sales"][0] / 1000, 4), sales_pct=g("sales"), dc_pct=g("dc"), bio_pct=g("bio"),
             gross_margin=r1(m("gp", 0), 2), gross_margin_bp=r1((m("gp", 0) - m("gp", 4)) * 100, 1),
             op_margin=r1(m("opx", 0), 2), op_margin_bp=r1((m("opx", 0) - m("opx", 4)) * 100, 1), op_note=note,
             next_print=f"{'Q%d' % (qn % 4 + 1)} results: {np_}, {day}", dc_name=dc_name)
    if bio_name != "Biopharmaceuticals":
        p["bio_name"] = bio_name
    if qn == 4:
        a = A[{y: s for s, y in AR.items()}[yr]]
        fy5 = {k: sqn(sid, lab, kind, 5) for k, (lab, kind) in dict(sales=("Netsales", THOU), np=("Netprofit", THOU), eps=(r"Dilutedearningspershare/ADR\(inDKK\)(?:\d\))?", CENT)).items()}
        assert abs(sum(v["sales"][:4]) - fy5["sales"][0]) <= 1 and abs(sum(v["np"][:4]) - fy5["np"][0]) <= 1, (q, "the quarters add to the year")
        sh = round(sum(v["sh"][:4]) / 4, 1)
        assert abs(fy5["np"][0] / sh - fy5["eps"][0]) < 0.02, (q, fy5["np"][0] / sh, fy5["eps"][0], sh)
        assert (fy5["sales"][0], fy5["np"][0], fy5["eps"][0]) == (a["sales"][yr], a["np"][yr], a["eps"][yr]), (q, "the annual report that follows")
        p["fy_actual"] = dict(fy=yr, fy_label=f"FY{yr % 100:02d}", eps_normalized=fy5["eps"][0], revenue_dkk_b=fy5["sales"][0] / 1000, diluted_shares_m=sh,
                              sales_growth=r1((fy5["sales"][0] / fy5["sales"][1] - 1) * 100, 1), net_profit_m=fy5["np"][0],
                              normalization_note=f"diluted EPS DKK {fy5['eps'][0]:.2f} as reported; shares: the mean of the four quarters' diluted averages")
    sheet["prints"].append(p)

# ── the outlook: sales growth in local currencies, 'at CER' from Q1 2019 (BASE), as reported (the bridge) and the components (shown only) ──
# (year, source, range, points added to it as reported, the earlier range beside it, operating profit: range, earlier range, points; net financials; tax; (net financials M, tax %) for sens)
B_, N_ = "Gain of around DKK {} billion", "Loss of around DKK {} billion"
GUIDES = [
    (2018, "NN66", (2, 5), -7, None, (1, 5), None, -10, [B_.format("2.5")], ["20% to 22%"], (2500, 21)),
    (2018, "NN68", (3, 5), -6, (2, 5), (2, 5), (1, 5), -9, [B_.format("1.9"), B_.format("2.5")], ["20% to 22%"] * 2, (1900, 21)),
    (2018, "NN69", (3, 5), -5, (3, 5), (2, 5), (2, 5), -7, [B_.format("0.9"), B_.format("1.9")], ["19% to 20%", "20% to 22%"], (900, 19.5)),
    (2018, "NN70", (4, 5), -4, (3, 5), (2, 5), (2, 5), -7, [B_.format("0.5"), B_.format("0.9")], ["19% to 20%"] * 2, (500, 19.5)),
    (2019, "NN71", (2, 5), 2, None, (2, 6), None, 4, [N_.format("2.4")], ["20% to 22%"], (-2400, 21)),
    (2019, "NN73", (2, 5), 3, (2, 5), (2, 6), (2, 6), 5, [N_.format("3.3"), N_.format("2.4")], ["20% to 22%"] * 2, (-3300, 21)),
    (2019, "NN74", (4, 6), 3, (2, 5), (4, 6), (2, 6), 5, [N_.format("3.5"), N_.format("3.3")], ["20% to 22%"] * 2, (-3500, 21)),
    (2019, "NN75", (5, 6), 3, (4, 6), (4, 6), (4, 6), 5, [N_.format("3.9"), N_.format("3.5")], ["19% to 21%", "20% to 22%"], (-3900, 20)),
    (2020, "NN76", (3, 6), 1, None, (1, 5), None, 1, [N_.format("1.5")], ["20% to 22%"], (-1500, 21)),
    (2020, "NN78", (3, 6), 1, (3, 6), (1, 5), (1, 5), 1, [N_.format("2.5"), N_.format("1.5")], ["20% to 22%"] * 2, (-2500, 21)),
    (2020, "NN79", (3, 6), -2, (3, 6), (2, 5), (1, 5), -3, [N_.format("1.2"), N_.format("2.5")], ["20% to 22%"] * 2, (-1200, 21)),
    (2020, "NN80", (5, 8), -2, (3, 6), (5, 8), (2, 5), -3, None, None, (-1200, 21)),
    (2020, "NN81", (5, 8), -3, (3, 6), (5, 8), (2, 5), -4, [N_.format("1.4"), N_.format("1.2")], ["20% to 22%"] * 2, (-1400, 21)),
    (2021, "NN82", (5, 9), -4, None, (4, 8), None, -6, [B_.format("0.7")], ["20% to 22%"], (700, 21)),
    (2021, "NN84", (6, 10), -4, (5, 9), (5, 9), (4, 8), -6, [B_.format("0.7")] * 2, ["20% to 22%"] * 2, (700, 21)),
    (2021, "NN85", (10, 13), -4, (6, 10), (9, 12), (5, 9), -5, [B_.format("0.6"), B_.format("0.7")], ["19% to 21%", "20% to 22%"], (600, 20)),
    (2021, "NN86", (12, 15), -4, (10, 13), (12, 15), (9, 12), -5, None, None, (600, 20)),
    (2021, "NN87", (12, 15), -3, (10, 13), (12, 15), (9, 12), -4, [B_.format("0.3"), B_.format("0.6")], ["19% to 21%"] * 2, (300, 20)),
]
for fy, sid, lc, pts, was, op, opwas, oppts, fin, tax, (fin_m, tax_pc) in GUIDES:
    bars = lambda *xs: " | ".join(x for x in xs if x)
    if fin is None:          # an update between two announcements: ranges at CER only
        dash = lambda x: x and f"{x[0]}-{x[1]}%"
        q_, comp = f"Sales growth | {dash(lc)} | {dash(was)}", [f"Operating profit growth | {dash(op)} | {dash(opwas)}"]
        for s in [q_] + comp:
            quote(sid, s)
        quote(sid, "Outlook {} (CER) | Expectations".format(fy))
        old = sheet["guides"][-1]
        assert old["fy"] == fy and old["sales_dkk"][0] - old["sales_lc"][0] == pts
        note = f"the ranges only: the kroner effect of {abs(pts)} percentage points, the financial items and the tax rate are those of {old['published']}"
    else:
        cer = "at CER" if pub(sid) >= pub("NN73") else "in local currencies"
        to = lambda x: x and f"{x[0]}% to {x[1]}%"
        word = lambda n, sep: f"Around {abs(n)}{sep}" + ("lower" if n < 0 else "higher")
        sep = "%-points " if "Around 3%-points" in TXT[sid] else " percentage point " if abs(pts) == 1 else " percentage points "
        opsep = sep if "%" in sep or abs(oppts) == 1 else " percentage points "
        q_ = bars(cer, to(lc), to(was))
        quote(sid, f"Sales growth {q_} as reported {word(pts, sep)}")
        quote(sid, f"Operating profit growth {cer} {bars(to(op), to(opwas))} as reported {word(oppts, opsep)}")
        comp = [bars("Operating profit growth " + cer, to(op), to(opwas)), bars("as reported", word(oppts, opsep)), bars("Financial items (net)", *fin), bars("Effective tax rate", *tax)]
        for s in comp:
            quote(sid, s)
        note = ""
    sheet["guides"].append(dict(fy=fy, published=pub(sid), source=sid, doc=SRC[sid][2], sales_lc=[float(x) for x in lc], sales_dkk=[float(x + pts) for x in lc], kind="range",
                                quote=q_, components="; ".join(comp), note=note, sens_components=dict(op_growth_pct=sum(op) / 2 + oppts, net_financials_m=fin_m, tax_pct=tax_pc)))

# ── dividends and buybacks ──
TOT = "The expected total dividend for {} {} DKK {} per share"
for y, sid, dps, verb, interim in ((2017, "NN66", 7.85, "of", "3.00"), (2018, "NN71", 8.15, "of", "3.00"), (2019, "NN76", 8.35, "is", "3.00"), (2020, "NN82", 9.10, "is", "3.25")):
    quote(sid, TOT.format(y, verb, f"{dps:.2f}") + f", of which DKK {interim}")
    assert A[{y_: s for s, y_ in AR.items()}[y]]["dps"] == dps, (y, dps)
    sheet["dividends"].append(dict(year=y, annual=dps, published=pub(sid), source=sid,
                                   note=f"the {y} dividend proposed, DKK {dps:.2f} per share of DKK 0.20 (DKK {interim} of it paid as an interim dividend)"))
NEWP = "approved a new share repurchase programme of up to DKK {} billion to be executed during the coming 12 months"
for sid, words, note in (
        ("NN66", NEWP.format(14), "a new share repurchase programme of up to DKK 14 billion for the coming 12 months"),
        ("NN70", "an expansion of the 2018 share repurchase programme with DKK 1.0 billion to DKK 15 billion", "the 2018 share repurchase programme expanded by DKK 1.0 billion to DKK 15 billion"),
        ("NN71", NEWP.format(15), "a new share repurchase programme of up to DKK 15 billion for the coming 12 months"),
        ("NN76", NEWP.format(17), "a new share repurchase programme of up to DKK 17 billion for the coming 12 months"),
        ("NN82", NEWP.format(17), "a new share repurchase programme of up to DKK 17 billion for the coming 12 months"),
        ("NN84", "an expansion of the 2021 share repurchase programme with DKK 1.0 billion to DKK 18 billion", "the 2021 share repurchase programme expanded by DKK 1.0 billion to DKK 18 billion"),
        ("NN87", "an expansion of the 2021 share repurchase programme by DKK 2.0 billion to DKK 20 billion", "the 2021 share repurchase programme expanded by DKK 2.0 billion to DKK 20 billion")):
    quote(sid, words)
    sheet["buybacks"].append(dict(published=pub(sid), source=sid, note=note))
for sid in ("NN68", "NN69", "NN73", "NN74", "NN75", "NN78", "NN79", "NN81", "NN85"):
    assert not re.search(r"expansionofthe20\d\dsharerepurchase", squash(sid)[0]), (sid, "an expansion not recorded")

# ── every earlier fact unchanged, then write ──
assert dump(cut_back(sheet)) == base_text, "an earlier fact changed"
text = dump(sheet)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet unchanged" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(sheet['prints'])} prints, {len(sheet['history_vintages'])} vintages, {len(sheet['guides'])} guides; {len(NEW_BAD)} price rows newly excluded "
      f"{list(NEW_BAD)}; {sum(map(len, CHECK.values()))} strings to check")
for p in sheet["prints"][-len(PRINTS):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dc_pct"], p["bio_pct"], p["gross_margin_bp"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized", ""))
