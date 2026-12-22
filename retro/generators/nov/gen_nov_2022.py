#!/usr/bin/env python3
"""
Extend retro/facts/NOV.json (Novo Nordisk A/S, B shares, Copenhagen; never NOV Inc.) with 2022-2026, asserting every 2008-2021 fact
unchanged (retro/README.md, "NOV 2022-2026"). The readers (need(), num(), published()) are gen_nov.py's own and squash(), sq() and quote()
gen_nov_2018.py's, taken from their source.

    python3 retro/tools/edgar.py index 353278 DIR
    python3 retro/tools/edgar.py fetch 353278 DIR --from 2021-10-25 --to 2026-12-22 --forms 6-K 20-F
    python3 -I retro/generators/nov/gen_nov_2022.py DIR       # -> retro/facts/NOV.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut back to the facts of the four earlier generators; the cut sheet must have BASE_SHA. From FY2021 the
annual report is no longer filed on Form 6-K but as exhibit 15.1 of the Form 20-F, on the day of the full-year results: that filing dates it.

The split of 13 September 2023 (one B share of DKK 0.20 into two of DKK 0.10) has its record. Every per-share figure keeps the basis it was
published on; comparisons across the split are halved here, and Yahoo's year-end closes are doubled before it only.

Operating profit without a one-off is used only where the announcement adjusts for it and states its amount: Q3 2025 (the company-wide
transformation, 'around DKK 9 billion'). From Q1 2026 the company publishes adjusted sales, gross profit and operating profit without the
reversal of 340B rebate provisions and without major impairments; the 2026 prints use them, both columns as the announcement's own table has
them, and the notes keep the reported figures. Its adjusted diluted EPS also leaves out every amortisation, so EPS stays as reported.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_nov.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_nov.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "8cd45086621190893b68cc3085bc0da49f9d1c35a448ce41cf14c4bf09214f45"

F3, F6, F9, F12 = ("Financial report for the period 1 January {y} to " + e for e in ("31 March {y}", "30 June {y}", "30 September {y}", "31 December {y}"))
SRC = {
    "NN88": ("0001628280-22-001621", "2022-02-02", F12.format(y=2021), "the Q4 2021 print, the 2021 figures, the 2022 outlook, the total dividend of DKK 10.40"),
    "NN89": ("0001628280-22-001639", None, "Annual Report 2021", "the FY2021 history vintage: the summary 2017-2021; the business and competition sentences"),
    "NN90": ("0001628280-22-011258", "2022-04-29", F3.format(y=2022), "the Q1 2022 print and the 2022 outlook"),
    "NN91": ("0001628280-22-020384", "2022-08-03", F6.format(y=2022), "the Q2 2022 print and the 2022 outlook"),
    "NN92": ("0001628280-22-027653", "2022-11-02", F9.format(y=2022), "the Q3 2022 print and the 2022 outlook"),
    "NN93": ("0001628280-23-001872", "2023-02-01", F12.format(y=2022), "the Q4 2022 print, the 2022 figures, the 2023 outlook, the total dividend of DKK 12.40"),
    "NN94": ("0001628280-23-001868", None, "Annual Report 2022", "the FY2022 history vintage: the summary 2018-2022; the business and competition sentences"),
    "NN95": ("0001171843-23-002273", "2023-04-13", "Novo Nordisk raises sales and operating profit outlook for 2023", "the 2023 outlook raised between two announcements"),
    "NN96": ("0001628280-23-015425", "2023-05-04", F3.format(y=2023), "the Q1 2023 print and the 2023 outlook"),
    "NN97": ("0001628280-23-028728", "2023-08-10", F6.format(y=2023), "the Q2 2023 print and the 2023 outlook"),
    "NN98": ("0001171843-23-005686", "2023-09-13", "Novo Nordisk conducts a two-for-one stock split", "the split of each B share of DKK 0.20 into two of DKK 0.10 on 13 September 2023"),
    "NN99": ("0001171843-23-006250", "2023-10-13", "Novo Nordisk raises sales and operating profit outlook for 2023", "the 2023 outlook raised between two announcements"),
    "NN100": ("0001628280-23-036198", "2023-11-02", F9.format(y=2023), "the Q3 2023 print and the 2023 outlook"),
    "NN101": ("0001628280-24-002639", "2024-01-31", F12.format(y=2023), "the Q4 2023 print, the 2023 figures, the 2024 outlook, the total dividend of DKK 9.40"),
    "NN102": ("0001628280-24-002635", None, "Annual Report 2023", "the FY2023 history vintage: the summary 2019-2023; the business and competition sentences"),
    "NN103": ("0001628280-24-019781", "2024-05-02", F3.format(y=2024), "the Q1 2024 print and the 2024 outlook"),
    "NN104": ("0001628280-24-035364", "2024-08-07", F6.format(y=2024), "the Q2 2024 print and the 2024 outlook"),
    "NN105": ("0001628280-24-045439", "2024-11-06", F9.format(y=2024), "the Q3 2024 print and the 2024 outlook"),
    "NN106": ("0001628280-25-003924", "2025-02-05", F12.format(y=2024), "the Q4 2024 print, the 2024 figures, the 2025 outlook, the total dividend of DKK 11.40"),
    "NN107": ("0001628280-25-003920", None, "Annual Report 2024", "the FY2024 history vintage: the summary 2020-2024; the business and competition sentences"),
    "NN108": ("0001628280-25-022877", "2025-05-07", F3.format(y=2025), "the Q1 2025 print and the 2025 outlook"),
    "NN109": ("0001171843-25-004760", "2025-07-29", "Novo Nordisk lowers sales and operating profit outlook for 2025", "the 2025 outlook lowered between two announcements"),
    "NN110": ("0001628280-25-038087", "2025-08-06", F6.format(y=2025), "the Q2 2025 print and the 2025 outlook"),
    "NN111": ("0001171843-25-005809", "2025-09-10", "Novo Nordisk to streamline operations and reinvest for growth", "the 2025 operating profit outlook lowered between two announcements"),
    "NN112": ("0000353278-25-000005", "2025-11-05", F9.format(y=2025), "the Q3 2025 print, the transformation costs, the 2025 outlook"),
    "NN113": ("0000353278-26-000006", "2026-02-03", F12.format(y=2025), "the Q4 2025 print, the 2025 figures, the 2026 outlook, the total dividend of DKK 11.70"),
    "NN114": ("0000353278-26-000012", None, "Annual Report 2025", "the FY2025 history vintage: the summary 2021-2025; the business and competition sentences"),
    "NN115": ("0000353278-26-000018", "2026-05-06", F3.format(y=2026), "the Q1 2026 print, the adjusted figures, the 2026 outlook"),
    "NN116": ("0000353278-26-000023", "2026-08-04", F6.format(y=2026), "the Q2 2026 print, the adjusted figures, the 2026 outlook"),
    "NN117": ("0001628280-26-069805", "2026-11-04", F9.format(y=2026), "the Q3 2026 print, the adjusted figures, the 2026 outlook"),
}
exec(compile(_part("ROWS_FILE, TXT, ROWS, CHECK", "# ── Yahoo's rows ──"), "gen_nov.py (readers)", "exec"))
exec(compile(_part("def series():", "def bad_rows(s):"), "gen_nov.py (Yahoo's rows)", "exec"))
_s18 = open(os.path.join(HERE, "gen_nov_2018.py"), encoding="utf-8").read()
exec(compile(_s18[_s18.index("SQ = {}"):_s18.index("# ── the 2008-2017 sheet ──")], "gen_nov_2018.py (readers without blanks)", "exec"))
_load6k = load


def load(sid):
    """gen_nov.py's reader, and for an annual report exhibit 15.1 of its Form 20-F."""
    if sid in TXT or SRC[sid][1]:
        return _load6k(sid)
    f, = glob.glob(os.path.join(DIR, "other", SRC[sid][0], "EX-15.1__*.rows.txt"))
    t = open(f, encoding="utf-8", errors="replace").read()
    ROWS_FILE[sid], TXT[sid] = f, norm(t)
    ROWS[sid] = [[norm(c) for c in l.split(" | ") if norm(c)] for l in t.splitlines()]


# ── the 2008-2021 sheet ──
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
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_nov_2018.py's sheet"

# ── Yahoo's rows: the same data rule as before, no volume ──
S = series()
NEW_BAD = {d: "no volume: the last close carried forward" for d, r in sorted(S.items()) if RANGE_START <= d <= RANGE_END and not r[4]}
sheet["price_exclusions"].update(NEW_BAD)
DAYS = sorted(d for d in S if d not in sheet["price_exclusions"])
_t = [d for d in DAYS if "2021-12-01" <= d <= RANGE_END]
BIG = {"2024-12-20", "2025-07-29"}          # two real falls, each on the day of a company announcement (6-Ks 0001171843-24-007023 and NN109)
for a, b in zip(_t, _t[1:]):
    r = S[b][3] / S[a][3]
    assert (b in BIG) == (not 0.8 < r < 1.25), (a, b, "a jump left in Yahoo's rows")
    if b in BIG:          # a trade, not a fault: five times the usual volume, and the next close stays there
        usual = sorted(S[d][4] for d in _t[_t.index(b) - 60:_t.index(b)])[30]
        assert 0.75 < r and S[b][4] > 5 * usual and 0.85 < S[_t[_t.index(b) + 1]][3] / S[b][3] < 1.15, (b, r)
    assert (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days <= 6, (a, b, "a gap in Yahoo's rows")


next_day = lambda d: min(x for x in DAYS if x > d)
for sid, (acc, day, title, supports) in SRC.items():
    load(sid)
    d, how, t = published(sid)
    if day:
        when = dt.date.fromisoformat(day)
        printed = f"{when.day} {when:%B} {when.year}"
        assert re.search(rf"\b0?{printed}", TXT[sid]), (sid, d, "the printed date")
        call = re.search(rf"On {printed} at (\d\d\.\d\d) (CES?T), corresponding to [\d.]+ [AP]M E[DS]T, an? (conference|earnings) call will be held", TXT[sid], re.I)
        same, late = t.date() == when, t.hour >= 17
        if sid in ("NN95", "NN98", "NN109", "NN111"):          # no call: the 6-K itself was accepted before the close
            assert not call and same and not late
            how = f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, before the 17:00 close"
        elif sid == "NN99":          # no time printed, no call, and the 6-K came the next Monday
            assert not call and t.date().isoformat() == next_day(day) == "2023-10-16" and not late
            d, how = next_day(day), "the announcement of Friday 13 October 2023 prints no time and calls no investors, and its 6-K came the next Monday before the close: counted from that day"
        elif sid in ("NN113", "NN116"):          # the report's own call line names 13.00 of the printed day, but the 6-K came that evening
            assert call and call.group(1) == "13.00" and same and late
            d, how = next_day(day), f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, after the 17:00 close of the printed day: counted from the next trading day"
        else:
            assert call, (sid, "no conference call time")
            need(sid, call.group(0))
            if call.group(1) == "13.00":
                how = CALL.replace("13.00 CET", f"13.00 {call.group(2)}")
            else:
                assert (sid, call.group(1)) == ("NN91", "19.30") and same and late
                d, how = next_day(day), f"the announcement's earnings call is at 19.30 CEST on {printed}, after the 17:00 Copenhagen close: counted from the next trading day"
    quote(sid, title)
    form = "6-K" if day else "20-F"
    how = how if day else how.replace("6-K", "20-F")
    sheet["sources"][sid] = {"published": d, "release_time": how, "filed": f"{form} accepted {t:%Y-%m-%d %H:%M} Copenhagen time",
                             "title": f"Novo Nordisk A/S, {title} ({form}{'' if day else ', exhibit 15.1'}, accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/353278/{acc.replace('-', '')}/{ACC[acc][4] if day else os.path.basename(ROWS_FILE[sid])[9:].replace('.rows.txt', '.htm')}",
                             "supports": supports}
    assert RANGE_START <= d <= RANGE_END
pub = lambda sid: sheet["sources"][sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r1 = lambda x, d: round(x + 0.0, d)

# ── the split ──
SPLIT = "2023-09-13"
quote("NN98", "the trading unit of the Novo Nordisk B shares listed on Nasdaq Copenhagen has been changed from DKK 0.20 to DKK 0.10 as of 13 September 2023")
quote("NN98", "in a two-for-one ratio")
quote("NN97", "The trading unit of the Novo Nordisk B shares listed on Nasdaq Copenhagen will as of 13 September 2023 be changed from DKK 0.20 to DKK 0.10.")
sheet["splits"].append(dict(effective=SPLIT, ratio=2.0, published=pub("NN98"), source="NN98", note="each B share of DKK 0.20 split into two of DKK 0.10, first traded 13 September 2023"))
basis = lambda sid: 1 if pub(sid) >= SPLIT else 2          # what a per-share figure of this source is divided by to stand on today's share

# ── annual figures: each report's five-year summary; shares, tax and segments from its statements and notes (three years) ──
AR = {"NN89": 2021, "NN94": 2022, "NN102": 2023, "NN107": 2024, "NN114": 2025}
CLOSE = {2021: 735, 2022: 938, 2023: 698, 2024: 624, 2025: 325}
FOOT = {2021: ("2", "", ""), 2022: ("2", "3", ""), 2023: ("3,5", "3,4,5", "3,5"), 2024: ("3", "4", ""), 2025: ("3", "4", "")}          # footnote marks of EPS, dividend, close
PAREN = r"\((\d{1,3}(?:,\d{3})+)\)"
A = {}
for sid, last in AR.items():
    years, three, (fe, fd, fc) = list(range(last - 4, last + 1)), [last, last - 1, last - 2], FOOT[last]
    a = {k: dict(zip(years, sqn(sid, x, THOU, 5))) for k, x in dict(sales="Netsales", op="Operatingprofit", pbt="Profitbeforeincometaxes", np="Netprofit").items()}
    a["eps"] = dict(zip(years, sqn(sid, "Dilutedearningspershare/ADRinDKK" + fe, CENT, 5)))
    seg = sqn(sid, "Totalnetsales" if last <= 2022 else "Netsales", THOU, 9)
    a["dc"], a["bio"] = dict(zip(three, seg[:3])), dict(zip(three, seg[3:6]))
    assert seg[6:] == [a["sales"][y] for y in three]
    a["sh"] = dict(zip(three, sqn(sid, "includingdilutiveeffect" + ("ofoutstandingsharepool" if last <= 2023 else "") + "inmillionshares", DEC, 3)))
    a["tax"] = dict(zip(three, sqn(sid, r"Incometaxes2\.6", PAREN, 3)))
    a["dps"] = sqn(sid, "DividendpershareinDKK" + fd, CENT, 5)[-1]
    c5 = sqn(sid, r"Closingshareprice\(DKK\)" + fc, WHOLE, 5)
    assert c5[-1] == CLOSE[last]
    y_close = S[max(d for d in DAYS if d < f"{last + 1}")][3] * basis(sid)          # Yahoo's series is on the basis after the split
    assert abs(y_close / CLOSE[last] - 1) < 0.005, (last, y_close)
    for y in three:
        assert abs(a["dc"][y] + a["bio"][y] - a["sales"][y]) <= 1, (sid, y, "the segments and total sales")
        assert a["pbt"][y] - a["tax"][y] == a["np"][y] and abs(a["np"][y] / a["sh"][y] - a["eps"][y]) < 0.006, (sid, y, "tax, net profit and EPS")
    A[sid] = a
hist0 = sheet["history_vintages"][-1]
assert hist0["source"] == "NN83"
EPS15 = 12.58          # without the NNIT gain; no annual report prints it, so the sheet's own value (from NN56) is carried
assert hist0["eps_normalized"]["2015"] == EPS15 and hist0["eps_source"]["2015"] == "NN56" and "DKK 12.58" in hist0["eps_basis"]
for y in ("2017", "2018", "2019", "2020"):          # the reports of FY2020 and FY2021 agree
    assert A["NN89"]["sales"][int(y)] / 1000 == hist0["revenue_dkk_b"][y] and A["NN89"]["np"][int(y)] == hist0["net_profit_m"][y]
    assert A["NN89"]["eps"][int(y)] == hist0["eps_normalized"][y]
for x, z in zip(list(AR), list(AR)[1:]):
    f = basis(x) / basis(z)
    for k in ("sales", "dc", "bio", "op", "pbt", "np", "eps", "sh"):
        for y in set(A[x][k]) & set(A[z][k]):
            v = A[x][k][y] * (1 / f if k == "eps" else f if k == "sh" else 1)
            assert abs(v - A[z][k][y]) <= (0.11 if k == "sh" and f > 1 else 0.0051 if k == "eps" and f > 1 else 0), (x, z, y, k, A[x][k][y], A[z][k][y])
assert [sum(A[s]["eps"][y] < A[s]["eps"][y - 1] for y in list(A[s]["eps"])[1:]) for s in AR] == [0] * 5          # no EPS fell

# ── history vintages ──
CLOUD = "is read as out of scope: its registered scope names no health care business, and no Novo Nordisk annual report of FY2009-FY{} contains the word cloud"
SHOP = "is read as out of scope: its registered scope is physical retail, the Annual Report {} {}, and the company's discounts go to '{}'"
TV = "is read as out of scope: its registered scope is television networks and pay-TV, no medicine maker, and the Annual Report {} does not name them"
GREEN = "is read as out of scope: its registered scope is fossil fuel reserves and refining, and energy is only an input here ('{}', the Annual Report {})"
CARS = "is read as out of scope: its registered scope is car makers, their suppliers and fuel retail, and {}"
COINS = ("is read as out of scope: its registered scope is payments networks, banks, exchanges and remittance, no medicine maker, and the Annual Report {} contains neither "
         "'crypto' nor 'blockchain'")
AI = "is read as out of scope: its registered scope is software, services and information that generative AI substitutes, the core product here is a medicine, and the Annual Report {} {}"
GLP = ("is read as out of scope: its registered scope is the businesses these medicines take demand from, and Novo Nordisk makes them ('{}', the Annual Report {})")
CUST = "distributors, wholesalers, hospitals, pharmacies, etc."
WHY = {
    "NN89": ["Novo Nordisk has improved the global diabetes value market share over the last 12 months from 29.3% to 30.1%.",
             "continued pricing pressure within Diabetes care, especially in the US, is expected to negatively impact sales development"],
    "NN94": ["we increased our value market share by 1.8 percentage points to 31.9%, driven by strong growth for our GLP-1 products across both North America and International Operations",
             "Intensifying competition and continued pricing pressure within Diabetes care are included in the guidance."],
    "NN102": ["Novo Nordisk has improved the global diabetes value market share over the last 12 months to 33.8% from 31.9%.",
              "Intensifying competition and continued pricing pressure within Diabetes and Obesity Care are included in the guidance."],
    "NN107": ["Novo Nordisk's global diabetes value market share remains unchanged over the last 12 months at 33.7%",
              "Intensifying competition and continued pricing pressure within Diabetes and Obesity care is included in the guidance."],
    "NN114": ["Novo Nordisk's global diabetes value market share decreased by 3.6 percentage points over the last 12 months to 30.1%.", "Market conditions have evolved, competition has intensified"],
}
ENERGY = {"NN89": "using 100% renewable power across our global production network", "NN94": "sourcing 100% renewable power", "NN102": "sourcing 100% renewable power",
          "NN107": "converting to renewable electricity in our own operations", "NN114": "switching to renewable energy"}
FLEET = {"NN89": ("converting our fleet of cars to electric vehicles", "the Annual Report 2021 names electric vehicles only for the company's own fleet ('{}')"),
         "NN94": ("the availability of electric vehicles and charging infrastructure remains limited in many countries", "the Annual Report 2022 names electric vehicles only for its own transport emissions ('{}')"),
         "NN102": ("", "the Annual Report 2023 names no electric vehicle"), "NN107": ("", "the Annual Report 2024 names no electric vehicle"),
         "NN114": ("transition to electric vehicles", "the Annual Report 2025 names electric vehicles only for its own operations ('{}')")}
AI_WORDS = {"NN89": ("New digital technologies could bring new competitors into the pharmaceutical industry.", "names no artificial intelligence, only that '{}'"),
            "NN94": ("accelerate R&D using artificial intelligence and big data", "names it only as a research tool ('{}')"),
            "NN102": ("expanding our use of human data, artificial intelligence and machine learning", "names it only as a research tool and an ethics topic ('{}')"),
            "NN107": ("a risk of digital disruption leading to increased competition through accelerated and enhanced drug discovery and development",
                      "names artificial intelligence as a research tool and sees in new digital technologies '{}'"),
            "NN114": ("disruption by intensifying competition through accelerated and enhanced drug discovery and development", "names artificial intelligence as a research tool and says new digital technologies also risk '{}'")}
GLP_WORDS = {"NN94": "we remain the global market leader in the GLP-1 segment", "NN102": "Novo Nordisk remains the market leader in the GLP-1 market with a value share of 54.8%",
             "NN107": "Novo Nordisk is the global market leader in the GLP-1 segment with a 55.1% value market share", "NN114": "we hold close to 43% market share of global volumes"}
NAMES = {"NN89": ("Diabetes & Obesity care", "Biopharm"), "NN94": ("Diabetes & Obesity care", "Rare disease"), "NN102": ("Diabetes & Obesity care", "Rare disease"),
         "NN107": ("Diabetes & Obesity care", "Rare disease"), "NN114": ("Obesity & Diabetes care", "Rare disease")}
new_ar = []
COLS = ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "net_profit_m")
for sid, last in AR.items():
    new_ar.append(sid)
    flat = squash(sid)[0]
    for bad in (r"(?<!non-)cyclical", "cloud", r"e-commerce|televisionnetwork|pay-?tv|cord-?cutting", "crypto|blockchain|bitcoin|digitalcurrenc", "combustionengine"):
        assert not re.search(bad, flat, re.I), (sid, bad, "a word that needs a reading")
    assert len(re.findall("amazon", flat, re.I)) == len(re.findall("Amazonrainforest", flat)) == (last == 2025), (sid, "Amazon")
    assert bool(re.findall(r"electric(?:car|vehicle)", flat, re.I)) == (last in (2021, 2022, 2025)), (sid, "electric cars")
    ai = re.findall(r"artificialintelligence|(?<![A-Za-z])AI(?![A-Za-z])", TXT[sid] + " " + flat)
    assert bool(ai) == (last >= 2022) and not re.search("ChatGPT|generativeAI|generativeartificial|largelanguage", flat, re.I), (sid, len(ai), "artificial intelligence")
    heads = [n.replace("&", "and").replace(" ", "") for n in NAMES[sid]]
    sq(sid, re.escape(heads[0] + heads[1] + "Total"))          # the segment note's own column heads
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
        s = [x for x in new_ar if y in A[x]["sh"]]
        cols["diluted_shares_m"][k], cols["shares_published"][k] = (A[s[-1]]["sh"][y], pub(s[-1])) if s else (hist0["diluted_shares_m"][k], hist0["shares_published"][k])
        ssrc[k] = s[-1] if s else next(i for i, x in sheet["sources"].items() if x["published"] == hist0["shares_published"][k])
    a = A[sid]
    g = lambda k: r1((a[k][last] / a[k][last - 1] - 1) * 100, 1)
    v.update(cols)
    v["sources"] = list(dict.fromkeys(list(cols["eps_source"].values()) + list(ssrc.values()) + [sid]))
    words, cars = FLEET[sid]
    reads = {"CLOUD": CLOUD.format(last),
             "ECOMMERCE": SHOP.format(last, "contains neither 'e-commerce' nor 'Amazon'" if last < 2025 else "contains no 'e-commerce', and 'Amazon' only as a rainforest", quote(sid, CUST)),
             "STREAMING": TV.format(last), "ENERGY_TRANSITION": GREEN.format(quote(sid, ENERGY[sid]), last), "EV": CARS.format(cars.format(quote(sid, words) if words else "")),
             "CRYPTO": COINS.format(last), "GENAI": AI.format(last, AI_WORDS[sid][1].format(quote(sid, AI_WORDS[sid][0])))}
    if sid in GLP_WORDS:          # the vintages in force from 2023-08-08 on
        reads["GLP1"] = GLP.format(quote(sid, GLP_WORDS[sid]), last)
    note = "as reported"
    if last == 2025:
        quote("NN113", "Had Novo Nordisk not incurred costs related to the company-wide transformation of around DKK 8 billion, operating profit would have increased by 6% in Danish kroner and 13% at CER.")
        note = "as reported, with around DKK 8 billion of costs for the company-wide transformation"
    v.update(eps_basis=hist0["eps_basis"] if last - 9 <= 2015 else hist0["eps_basis"].split("; 2015 is")[0], prev_fy_op_margin=r1(a["op"][last] / a["sales"][last] * 100, 2), op_margin_note=note,
             check_pretax_margin=r1(a["pbt"][last] / a["sales"][last] * 100, 2), tax_rate=round(a["tax"][last] / a["pbt"][last], 4), prev_fy_sales_growth=g("sales"),
             groups=[[NAMES[sid][0], a["dc"][last] / 1000, g("dc")], [NAMES[sid][1], a["bio"][last] / 1000, g("bio")]],
             why=f"the {SRC[sid][2]}: " + "; ".join(f"'{quote(sid, w)}'" for w in WHY[sid])
                 + f"; {NAMES[sid][0].replace('&', 'and')} {a['dc'][last] / a['sales'][last] * 100:.0f}% of {last} sales", theme_reads=reads)
    sheet["history_vintages"].append(v)

# ── quarterly prints: column 0 is the quarter, column 4 (from Q1 2026, column 1) the year-ago quarter ──
PRINTS = [("Q4 2021", "NN88", 8), ("Q1 2022", "NN90", 5), ("Q2 2022", "NN91", 6), ("Q3 2022", "NN92", 7), ("Q4 2022", "NN93", 8),
          ("Q1 2023", "NN96", 5), ("Q2 2023", "NN97", 6), ("Q3 2023", "NN100", 7), ("Q4 2023", "NN101", 8),
          ("Q1 2024", "NN103", 5), ("Q2 2024", "NN104", 6), ("Q3 2024", "NN105", 7), ("Q4 2024", "NN106", 8),
          ("Q1 2025", "NN108", 5), ("Q2 2025", "NN110", 6), ("Q3 2025", "NN112", 7), ("Q4 2025", "NN113", 8),
          ("Q1 2026", "NN115", 2), ("Q2 2026", "NN116", 2), ("Q3 2026", "NN117", 2)]
FS, FR = "Financial statement for ", "Financial results for the first "
NEXT = {"Q4 2021": f"4 May 2022 | {FS}the first three months of 2022", "Q1 2022": f"4 August 2022 | {FS}the first six months of 2022", "Q2 2022": f"2 November 2022 | {FS}the first nine months of 2022",
        "Q3 2022": f"1 February 2023 | {FS}2022", "Q4 2022": f"4 May 2023 | {FS}the first three months of 2023", "Q1 2023": f"10 August 2023 | {FS}the first six months of 2023",
        "Q2 2023": f"2 November 2023 | {FS}the first nine months of 2023", "Q3 2023": f"31 January 2024 | {FS}2023", "Q4 2023": f"2 May 2024 | {FR}three months of 2024",
        "Q1 2024": f"7 August 2024 | {FR}half of 2024", "Q2 2024": f"6 November 2024 | {FR}nine months of 2024", "Q3 2024": f"5 February 2025 | {FS}2024", "Q4 2024": f"7 May 2025 | {FR}three months of 2025",
        "Q1 2025": f"6 August 2025 | {FR}six months of 2025", "Q2 2025": f"5 November 2025 | {FR}nine months of 2025", "Q3 2025": f"4 February 2026 | {FS}2025", "Q4 2025": f"6 May 2026 | {FR}three months of 2026",
        "Q1 2026": f"5 August 2026 | {FR}six months of 2026", "Q2 2026": f"4 November 2026 | {FR}nine months of 2026", "Q3 2026": f"3 February 2027 | {FS}2026 and Annual Report 2026"}
DC = {"Q4 2021": "Diabetes and Obesity care", "Q4 2025": "Obesity and Diabetes care", "Q3 2026": "Obesity and Diabetes"}          # each from the first print that uses it
BIO = {"Q4 2021": "Biopharm", "Q1 2022": "Rare disease", "Q3 2026": "Blood & endocrine disorders"}
Q_LAB = dict(sales=("Netsales", THOU), gp=("Grossprofit", THOU), gm=("Grossmargin", PCT), op=(r"Operatingprofit(?:\(EBIT\))?", THOU), opm=("Operatingmargin", PCT), pbt=("Profitbeforeincometaxes", THOU),
             np=("Netprofit", THOU), eps=(r"Dilutedearningspershare/ADR\(inDKK\)1?", CENT), sh=(r"Averagenumberofdilutedsharesoutstanding\(million\)1?", DEC))
KEYS = ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")
QV = {p["quarter"]: {k: p["raw"][f"{k}_m"] for k in KEYS} | {"eps": p["raw"]["eps_q"], "basis": 2} for p in sheet["prints"] if p["fy"] >= 2020}
COST = 9000.0          # Q3 2025: the company-wide transformation, 'around DKK 9 billion'
M_ = lambda x: f"DKK {x:,.0f}M"


def adjusted(sid, q, v):
    """The company's adjusted figures of a 2026 quarter and its year-ago quarter: the non-IFRS table's first two blocks, reported | 340B | impairments | legal | adjusted."""
    at = [i for i, r in enumerate(ROWS[sid]) if r[:5] == ["DKK million", "Reported", "340B provision reversal", "Major impairments", "Major legal matters"]]
    out, reported = {}, {}
    for k, lab in (("sales", "Net sales"), ("gp", "Gross profit"), ("op", "Operating profit")):
        rows = [r for r in ROWS[sid][at[0]:] if r[0] == lab][:2]
        for i, r in enumerate(rows):
            need(sid, " | ".join(r))
            rep, r340, imp, legal, adj = (num(x) for x in r[1:6])
            assert rep == v[k][i] and rep + r340 + imp + legal == adj and legal == 0, (q, k, i, r)
            out.setdefault(k, []).append(adj)
            reported.setdefault(k, []).append((rep, r340, imp))
    return out, reported


dc_name = bio_name = None
for q, sid, ncol in PRINTS:
    flat = squash(sid)[0]
    yr, qn = int(q[3:]), int(q[1])
    new = yr == 2026          # the condensed statements of 2026: the quarter and its year-ago quarter only
    lo = max(m.start() for m in re.finditer(r"(?i)Appendix1:" + ("Condensedincomestatement" if new else "QuarterlynumbersinDKK"), flat))
    hi = min([m.start() for m in re.finditer(r"(?i)Appendix2:", flat) if m.start() > lo] or [len(flat)])
    dc_name, bio_name = DC.get(q, dc_name), BIO.get(q, bio_name)
    last_ = 1 if new else 4
    if new:
        lab = {k: x for k, x in Q_LAB.items() if k not in ("gm", "opm", "sh")} | dict(op=("Operatingprofit", THOU), np=("NETPROFIT", THOU), eps=(r"Dilutedearningspershare\(DKK\)", CENT))
        v = {k: sqn(sid, x, kind, 2, lo, hi) for k, (x, kind) in lab.items()}
        v["dc"], v["bio"] = sqn(sid, dc_name.replace(" ", ""), THOU, 2, lo, hi), sqn(sid, bio_name.replace(" ", "") + ("1" if q == "Q3 2026" else ""), THOU, 2, lo, hi)
    else:
        v = {k: sqn(sid, x, kind, ncol, lo, hi) for k, (x, kind) in Q_LAB.items()}
        v["dc"], v["bio"] = (sqn(sid, x.replace(" ", "") + "total", THOU, ncol, lo, hi) for x in (dc_name, bio_name))
    v["opx"] = list(v["op"])
    note = "operating profit as reported"
    for i in range(last_ + 1):
        assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "segments")
        for x, m in (() if new else (("gp", v["gm"]), ("op", v["opm"]))):
            assert abs(v[x][i] / v["sales"][i] * 100 - m[i]) < 0.06, (q, i, x)
    f = 1 if pub(sid) >= SPLIT else 2
    for col, back in ([(1, 4)] if new else [(b, b) for b in range(1, 5)]):          # every column shown equals that quarter's own announcement
        qx = int(q[1]) - back
        o = f"Q{qx if qx > 0 else qx + 4} {yr - (qx <= 0)}"
        for k in ("sales", "gp", "op", "pbt", "np", "dc", "bio"):
            assert QV[o][k] == v[k][col], (q, o, k, QV[o][k], v[k][col], "the quarter's own announcement")
        assert abs(QV[o]["eps"] * f / QV[o]["basis"] - v["eps"][col]) < 0.0101, (q, o, QV[o]["eps"], v["eps"][col])
    QV[q] = {k: v[k][0] for k in KEYS + ("eps",)} | {"basis": f}
    if q == "Q3 2025":
        quote(sid, "Had Novo Nordisk not incurred such restructuring costs amounting to around DKK 9 billion, operating profit would have decreased by 2% in Danish kroner and increased by 7% at CER.")
        v["opx"][0] += COST
        assert -4 < (v["opx"][0] / v["op"][4] - 1) * 100 < -1.5
        note = (f"operating profit without the costs of around DKK 9 billion of the company-wide transformation, which the announcement adjusts for (reported: {M_(v['op'][0])} vs "
                f"{M_(v['op'][4])}),")
    if new:
        adj, rep = adjusted(sid, q, v)
        if q == "Q1 2026":          # the segments' adjusted sales are printed; the year-ago quarter has no adjustment
            dc, bio = sqn(sid, "ObesityandDiabetescaretotal", THOU, 1)[0], sqn(sid, "Rarediseasetotal", THOU, 1)[0]
            assert (dc, bio) == (65848.0, 4215.0) and adj["sales"][1] == v["sales"][1]
            seg0, seg1 = (dc, bio), (v["dc"][1], v["bio"][1])
            what = f"without the {M_(-rep['sales'][0][1])} reversal of 340B rebate provisions"
        elif q == "Q2 2026":          # the year-ago split of the DKK 2,649M is not printed: the adjusted growth rates printed (6%, 2% and rare endocrine disorders' 19%) leave this
            seg0 = (v["dc"][0], v["bio"][0])
            sq(sid, r"ObesityandDiabetescaretotal73,581—73,5812%3%6%7%")
            sq(sid, r"Rarediseasetotal4,907—4,9070%3%2%6%")
            sq(sid, r"Rareendocrinedisorders61,538—1,5388%13%19%24%")
            lo_, hi_ = max(4907 / 1.025, 4919 - 1420 + 1538 / 1.195), min(4907 / 1.015, 4919 - 1420 + 1538 / 1.185)
            assert 4786 < lo_ < hi_ < 4798 and QV["Q2 2025"]["bio"] == 4919
            bio = float(round((lo_ + hi_) / 2))
            seg1 = (adj["sales"][1] - bio, bio)
            for x, y, p_ in ((seg0[0], seg1[0], 6), (seg0[1], seg1[1], 2)):
                assert round((x / y - 1) * 100) == p_
            what = f"without the {M_(-rep['sales'][1][1])} reversal of 340B rebate provisions a year ago and {M_(rep['op'][0][2])} of major impairments in the quarter"
        else:
            seg0, seg1 = (v["dc"][0], v["bio"][0]), (v["dc"][1], v["bio"][1])
            assert adj["sales"] == v["sales"] and adj["op"][1] == v["op"][1]
            quote(sid, "a favourable comparison base following approximately DKK 9 billion of company-wide transformation costs recognised in Q3 2025")
            what = f"without {M_(rep['op'][0][2])} of major impairments in the quarter; the year-ago quarter keeps its transformation costs of approximately DKK 9 billion, as the announcement's own table has it"
        note = (f"the company's adjusted figures, {what} (reported: sales {M_(v['sales'][0])} vs {M_(v['sales'][1])}, operating profit {M_(v['op'][0])} vs {M_(v['op'][1])}); "
                "adjusted operating profit")
        for k, x in (("sales", adj["sales"]), ("gp", adj["gp"]), ("opx", adj["op"]), ("dc", [seg0[0], seg1[0]]), ("bio", [seg0[1], seg1[1]])):
            v[k] = list(x)
        for i in (0, 1):
            assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "adjusted segments")
    c = last_
    raw = {f"{k}_m": v[k][0] for k in KEYS}
    raw.update({f"{k}_prior_m": v[k][c] for k in KEYS})
    raw.update(eps_q=v["eps"][0], eps_q_prior=v["eps"][c])
    g = lambda k: r1((v[k][0] / v[k][c] - 1) * 100, 1)
    m = lambda k, i: v[k][i] / v["sales"][i] * 100
    day, np_ = NEXT[q].split(" | ")
    sq(sid, re.escape(re.sub(r"\s+", "", day)) + re.escape(re.sub(r"\s+", "", np_)))
    p = dict(quarter=q, fy=yr, q=qn, published=pub(sid), source=sid, release=pub(sid), release_time=sheet["sources"][sid]["release_time"], raw=raw,
             sales_b=round(v["sales"][0] / 1000, 4), sales_pct=g("sales"), dc_pct=g("dc"), bio_pct=g("bio"),
             gross_margin=r1(m("gp", 0), 2), gross_margin_bp=r1((m("gp", 0) - m("gp", c)) * 100, 1),
             op_margin=r1(m("opx", 0), 2), op_margin_bp=r1((m("opx", 0) - m("opx", c)) * 100, 1), op_note=note,
             next_print=f"{'Q%d' % (qn % 4 + 1)} results: {np_}, {day}", dc_name=dc_name, bio_name=bio_name)
    if qn == 4:
        a, n5 = A[{y: s for s, y in AR.items()}[yr]], 2 if yr == 2025 else 5
        fy5 = {k: sqn(sid, x, kind, n5) for k, (x, kind) in dict(sales=(r"Netsales(?:1\))?", THOU), np=("Netprofit", THOU), eps=(r"Dilutedearningspershare/ADR\(inDKK\)", CENT)).items()}
        assert abs(sum(v["sales"][:4]) - fy5["sales"][0]) <= 1 and abs(sum(v["np"][:4]) - fy5["np"][0]) <= 1, (q, "the quarters add to the year")
        sh = round(sum(v["sh"][:4]) / 4, 1)
        assert abs(fy5["np"][0] / sh - fy5["eps"][0]) < 0.02, (q, fy5["np"][0] / sh, fy5["eps"][0], sh)
        assert (fy5["sales"][0], fy5["np"][0], fy5["eps"][0]) == (a["sales"][yr], a["np"][yr], a["eps"][yr]), (q, "the annual report of the same day")
        p["fy_actual"] = dict(fy=yr, fy_label=f"FY{yr % 100:02d}", eps_normalized=fy5["eps"][0], revenue_dkk_b=fy5["sales"][0] / 1000, diluted_shares_m=sh,
                              sales_growth=r1((fy5["sales"][0] / fy5["sales"][1] - 1) * 100, 1), net_profit_m=fy5["np"][0],
                              normalization_note=f"diluted EPS DKK {fy5['eps'][0]:.2f} as reported; shares: the mean of the four quarters' diluted averages")
    sheet["prints"].append(p)

# ── the outlook: sales growth at CER (BASE), as reported (the bridge) and the components (shown only) ──
# (year, source, range, points added to it as reported, the earlier range beside it, operating profit: range, earlier range, points; net financials; tax; (net financials M, tax %) for sens)
B_, N_, B2, N2 = "Gain of around DKK {} billion", "Loss of around DKK {} billion", "Gain of around {} bDKK", "Loss of around {} bDKK"
T1, T2, T3 = "20% to 22%", "19% to 21%", "21% to 23%"
GUIDES = [
    (2022, "NN88", (6, 10), 5, None, (4, 8), None, 7, [N_.format("2.8")], [T1], (-2800, 21)),
    (2022, "NN90", (10, 14), 7, (6, 10), (9, 13), (4, 8), 11, [N_.format("4.1"), N_.format("2.8")], [T1, T1], (-4100, 21)),
    (2022, "NN91", (12, 16), 9, (10, 14), (11, 15), (9, 13), 14, [N_.format("5.5"), N_.format("4.1")], [T1, T1], (-5500, 21)),
    (2022, "NN92", (14, 17), 10, (12, 16), (13, 16), (11, 15), 15, [N_.format("6.6"), N_.format("5.5")], [T1, T1], (-6600, 21)),
    (2023, "NN93", (13, 19), -4, None, (13, 19), None, -5, [B_.format("2.4")], [T2], (2400, 20)),
    (2023, "NN95", (24, 30), -4, (13, 19), (28, 34), (13, 19), -5, None, None, (2400, 20)),
    (2023, "NN96", (24, 30), -6, (13, 19), (28, 34), (13, 19), -9, [B_.format("3.0"), B_.format("2.4")], [T2, T2], (3000, 20)),
    (2023, "NN97", (27, 33), -6, (24, 30), (31, 37), (28, 34), -9, [B_.format("2.8"), B_.format("3.0")], [T2, T2], (2800, 20)),
    (2023, "NN99", (32, 38), -6, (27, 33), (40, 46), (31, 37), -9, None, None, (2800, 20)),
    (2023, "NN100", (32, 38), -4, (27, 33), (40, 46), (31, 37), -7, [B_.format("1.6"), B_.format("2.8")], [T2, T2], (1600, 20)),
    (2024, "NN101", (18, 26), -1, None, (21, 29), None, -2, [B_.format("1.3")], [T2], (1300, 20)),
    (2024, "NN103", (19, 27), 0, (18, 26), (22, 30), (21, 29), 0, [N2.format("0.7"), B_.format("1.3")], [T2, T2], (-700, 20)),
    (2024, "NN104", (22, 28), -1, (19, 27), (20, 28), (22, 30), -1, [N2.format("0.5"), N2.format("0.7")], [T2, T2], (-500, 20)),
    (2024, "NN105", (23, 27), -1, (22, 28), (21, 27), (20, 28), -2, [N2.format("0.1"), N2.format("0.5")], ["20% to 21%", T2], (-100, 20.5)),
    (2025, "NN106", (16, 24), 3, None, (19, 27), None, 5, [N2.format("9")], [T3], (-9000, 22)),
    (2025, "NN108", (13, 21), -3, (16, 24), (16, 24), (19, 27), -5, [B2.format("0.9"), N2.format("9")], [T3, T3], (900, 22)),
    (2025, "NN109", (8, 14), -4, (13, 21), (10, 16), (16, 24), -7, None, None, (3000, 22)),
    (2025, "NN110", (8, 14), -3, (13, 21), (10, 16), (16, 24), -5, [B2.format("1.6"), B2.format("0.9")], [T3, T3], (1600, 22)),
    (2025, "NN111", (8, 14), -3, None, (4, 10), (10, 16), -5, None, None, (1600, 22)),
    (2025, "NN112", (8, 11), -4, (8, 14), (4, 7), (4, 10), -6, [B2.format("2.6"), B2.format("1.6")], [T3, T3], (2600, 22)),
    (2026, "NN113", (-13, -5), -3, None, (-13, -5), None, -5, [B2.format("2.3")], [T3], (2300, 22)),
    (2026, "NN115", (-12, -4), -2, None, (-12, -4), None, -3, [N2.format("0.6"), B2.format("2.3")], [T3, T3], (-600, 22)),
    (2026, "NN116", (-6, 0), -1, None, (-6, 0), None, -2, [N2.format("1.1"), N2.format("0.6")], [T3, T3], (-1100, 22)),
    (2026, "NN117", (-2, 2), 0, None, (-2, 2), None, 0, [N2.format("1.6"), N2.format("1.1")], [T3, T3], (-1600, 22)),
]
bars = lambda *xs: " | ".join(x for x in xs if x)
dash = lambda x: x and f"{x[0]}-{x[1]}%"
to = lambda x: x and f"{x[0]}% to {x[1]}%"
rep_ = lambda n: "In line with CER growth" if n == 0 else f"Around {abs(n)} percentage point{'s' if abs(n) > 1 else ''} {'lower' if n < 0 else 'higher'} than at CER"
FORMS = {"NN103": ("Between 22% and 30%", None), "NN104": ("20% and 28%", "22% and 30%"), "NN105": ("21% and 27%", "20% and 28%"), "NN106": ("19% and 27%", None)}          # as printed there
for fy, sid, lc, pts, was, op, opwas, oppts, fin, tax, (fin_m, tax_pc) in GUIDES:
    note = ""
    old = sheet["guides"][-1]
    if sid in ("NN95", "NN99", "NN109"):          # an update between two announcements: ranges at CER
        q_, comp = f"Sales growth | {dash(was)} | {dash(lc)}", [f"Operating profit growth{'' if sid == 'NN95' else ' (EBIT)'} | {dash(opwas)} | {dash(op)}"]
        if sid == "NN109":          # the new range stands first there, and the kroner effect is stated
            q_, comp = f"Sales growth | {dash(lc)} | {dash(was)}", [f"Operating profit growth (EBIT) | {dash(op)} | {dash(opwas)}"]
            quote(sid, "Sales and operating profit growth reported in Danish kroner is now expected to be 4 and 7 percentage points lower than at CER, respectively")
            quote(sid, "Novo Nordisk now expects financial items (net) for 2025 to amount to a gain of around DKK 3 billion.")
            note = f"the tax rate is that of {old['published']}"
        else:
            assert old["fy"] == fy and old["sales_dkk"][0] - old["sales_lc"][0] == pts
            note = f"the ranges only: the kroner effect of {abs(pts)} percentage points, the financial items and the tax rate are those of {old['published']}"
        for s in [q_] + comp:
            quote(sid, s)
        quote(sid, f"Outlook {fy} (CER) | Expectations")
    elif sid == "NN111":          # the operating profit outlook only
        assert old["fy"] == fy and tuple(old["sales_lc"]) == lc and old["sales_dkk"][0] - old["sales_lc"][0] == pts
        q_, comp = f"Operating profit growth (EBIT) at CER | {dash(op)} | {dash(opwas)}", ["This change in expectations for 2025 only factors in the one-off restructuring costs described above."]
        for s in [q_] + comp:
            quote(sid, s)
        note = f"the operating profit outlook only, for the costs of the company-wide transformation: the sales outlook and the rest are those of {old['published']}"
    elif fy == 2026:          # adjusted growth, written from the upper end to the lower except in the last
        w = {"NN113": ("", "-5% to -13%"), "NN115": ("now ", "-4% to -12%"), "NN116": ("now ", "0% to -6%"), "NN117": ("now ", "-2% to +2%")}[sid]
        assert sorted(int(x) for x in re.findall(r"[-+]?\d+", w[1])) == list(lc) == list(op)
        q_ = f"Adjusted sales growth is {w[0]}expected to be {w[1]} at CER"
        unit = lambda n: "In line with CER growth" if n == 0 else f"Around {abs(n)} percentage points lower than at CER"
        fl = squash(sid)[0]
        row_ = re.compile(r"Adjustedsalesgrowth(?:atCER)" + r"'?[-+]?\d+%to[-+]?\d+%1?(?:'?[-+]?\d+%to[-+]?\d+%)?asreportedinDanishkroner" + re.escape(unit(pts).replace(" ", "")))
        row2 = re.compile(r"Adjustedoperatingprofitgrowth(?:atCER)" + r"'?[-+]?\d+%to[-+]?\d+%1?(?:'?[-+]?\d+%to[-+]?\d+%)?asreportedinDanishkroner" + re.escape(unit(oppts).replace(" ", "")))
        for r_ in (row_, row2):
            sq(sid, r_.pattern)
        comp = [f"Adjusted operating profit growth is {w[0]}expected to be {w[1]} at CER", bars("as reported in Danish kroner", unit(oppts)), bars("Financial items (net)", *fin), bars("Effective tax rate", *tax)]
        for s in [q_] + comp:
            if not s.startswith("as reported"):
                quote(sid, s)
        note = "adjusted sales leave out the reversals of 340B rebate provisions, USD 4.2 billion in 2026 and USD 400 million in 2025"
        if sid == "NN113":
            quote(sid, "In 2025, USD 400 million has been excluded, and in 2026 USD 4.2 billion has been excluded.")
    else:
        now_, was_ = FORMS.get(sid, (None, None))
        q_ = bars("at CER", to(lc), to(was))
        prev = GUIDES[[g_[1] for g_ in GUIDES].index(sid) - 1]
        while prev[1] in ("NN95", "NN99", "NN109", "NN111"):          # the column beside is the last full table's
            prev = GUIDES[[g_[1] for g_ in GUIDES].index(prev[1]) - 1]
        two = was is not None
        if sid == "NN112":          # its second column carries footnote marks
            sq(sid, r"SalesgrowthatCER8%to11%8%to14%1asreportedAround4percentagepointslowerthanatCERAround3percentagepointslowerthanatCER1")
            sq(sid, r"OperatingprofitgrowthatCER4%to7%4%to10%2asreportedAround6percentagepointslowerthanatCERAround5percentagepointslowerthanatCER1")
            sq(sid, r"Financialitems\(net\)Gainofaround2\.6bDKKGainofaround1\.6bDKK1Effectivetaxrate21%to23%21%to23%1")
        else:
            quote(sid, f"Sales growth {q_} as reported {bars(rep_(pts), rep_(prev[3]) if two else None)}")
            quote(sid, f"Operating profit growth at CER {bars(now_ or to(op), was_ or to(opwas))} as reported {bars(rep_(oppts), rep_(prev[7]) if two else None)}")
        comp = [bars("Operating profit growth at CER", now_ or to(op), was_ or to(opwas)), bars("as reported", rep_(oppts)), bars("Financial items (net)", *fin), bars("Effective tax rate", *tax)]
        for s in comp if sid != "NN112" else []:
            quote(sid, s)
    sheet["guides"].append(dict(fy=fy, published=pub(sid), source=sid, doc=SRC[sid][2], sales_lc=[float(x) for x in lc], sales_dkk=[float(x + pts) for x in lc], kind="range",
                                quote=q_, components="; ".join(comp), note=note, sens_components=dict(op_growth_pct=sum(op) / 2 + oppts, net_financials_m=fin_m, tax_pct=tax_pc)))

# ── dividends and buybacks ──
TOT = "The expected total dividend for {} is DKK {} per share, of which DKK {} was paid as interim dividend in August {}."
for y, sid, dps, interim, text, unit in (
        (2021, "NN88", 10.40, "3.50", None, "0.20"), (2022, "NN93", 12.40, "4.25", None, "0.20"), (2023, "NN101", 9.40, "3.00", None, "0.10"),
        (2024, "NN106", 11.40, "3.50", "The expected total dividend for 2024 will increase 21% to DKK 11.40 per share, of which DKK 3.50 was paid as interim dividend in August 2024.", "0.10"),
        (2025, "NN113", 11.70, "3.75", "The total dividend for 2025 of DKK 11.70 for each Novo Nordisk A and B share of DKK 0.10 includes both the interim dividend of DKK 3.75", "0.10")):
    quote(sid, text or TOT.format(y, f"{dps:.2f}", interim, y))
    quote(sid, f"DKK {dps:.2f} for each Novo Nordisk A and B share of DKK {unit}")
    assert A[{y_: s for s, y_ in AR.items()}[y]]["dps"] == dps, (y, dps)
    sheet["dividends"].append(dict(year=y, annual=dps, published=pub(sid), source=sid,
                                   note=f"the {y} dividend proposed, DKK {dps:.2f} per share of DKK {unit} (DKK {interim} of it paid as an interim dividend)"))
NEWP = "approved a new share repurchase programme of up to DKK {} billion to be executed during the coming 12 months"
NEWN = "a new share repurchase programme of up to DKK {} billion for the coming 12 months"
for sid, words, note in (
        ("NN88", NEWP.format(22), NEWN.format(22)),
        ("NN90", "an expansion of the 2022 share repurchase programme by DKK 2 billion to DKK 24 billion", "the 2022 share repurchase programme expanded by DKK 2 billion to DKK 24 billion"),
        ("NN93", NEWP.format(28), NEWN.format(28)),
        ("NN96", "an expansion of the 2023 share repurchase programme by DKK 2 billion to DKK 30 billion", "the 2023 share repurchase programme expanded by DKK 2 billion to DKK 30 billion"),
        ("NN101", NEWP.format(20), NEWN.format(20)),
        ("NN106", "as part of the overall share repurchase programme of up to DKK 20 billion to be executed during a 12-month period beginning 6 February 2024",
         "the share repurchase programme of DKK 20 billion begun in February 2024 completed, and no new one announced with the results"),
        ("NN113", NEWP.format(15), NEWN.format(15))):
    quote(sid, words)
    sheet["buybacks"].append(dict(published=pub(sid), source=sid, note=note))
assert not re.search(r"new(?:12-month)?sharerepurchaseprogramme", squash("NN106")[0]), "a programme not recorded"
for sid in ("NN91", "NN92", "NN97", "NN100", "NN103", "NN104", "NN105", "NN108", "NN110", "NN112", "NN115", "NN116", "NN117"):
    assert not re.search(r"expansionofthe20\d\dsharerepurchase", squash(sid)[0]), (sid, "an expansion not recorded")
for sid in ("NN108", "NN110", "NN112"):
    assert not re.search(r"(?:20\d\d|overall)sharerepurchaseprogramme", squash(sid)[0]), (sid, "a programme not recorded")

# ── every earlier fact unchanged, then write ──
assert dump(cut_back(sheet)) == base_text, "an earlier fact changed"
text = dump(sheet)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet unchanged" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(sheet['prints'])} prints, {len(sheet['history_vintages'])} vintages, {len(sheet['guides'])} guides; {len(NEW_BAD)} price rows newly excluded "
      f"{list(NEW_BAD)}; {sum(map(len, CHECK.values()))} strings to check")
for p in sheet["prints"][-len(PRINTS):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dc_pct"], p["bio_pct"], p["gross_margin_bp"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized", ""))
