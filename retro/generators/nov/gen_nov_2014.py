#!/usr/bin/env python3
"""
Extend retro/facts/NOV.json (Novo Nordisk A/S, B shares, Copenhagen; never NOV Inc.) with 2014-2017, asserting every 2008-2013 fact
unchanged (retro/README.md, "NOV 2014-2017"). The readers (row(), need(), num(), published()) are gen_nov.py's own, taken from its source.

    python3 retro/tools/edgar.py index 353278 DIR
    python3 retro/tools/edgar.py fetch 353278 DIR --from 2013-12-01 --to 2017-12-31 --forms 6-K
    python3 -I retro/generators/nov/gen_nov_2014.py DIR       # -> retro/facts/NOV.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut back to the facts of gen_nov.py and gen_nov_2010.py; the cut sheet must have BASE_SHA. To rebuild from
nothing, run those two first. Every figure is read from its own row by label and the same identities are asserted: segments add to total
sales, printed margins follow from the figures, each year-ago quarter equals that quarter's own announcement (÷5 for the per-share figures
published before the split of 2 January 2014), the four quarters add to the year, each year agrees between the reports that carry it.

The Annual Reports 2014-2016 were filed as page text whose words and figures hold stray blanks ('Net p r ofi t'): sq() finds a pattern with
all blanks removed, and the checklist gets the filing's own characters. A quotation from them is shown with ordinary spacing.

The NNIT gain (Q1 2015, DKK 2,376M, tax-free). The announcements print diluted EPS and the operating margin without it, so EPS (FY2015 DKK
12.58, reported 13.52) and the operating margin use those figures (the rule for a one-off with a company-published figure, as for AERx). The
income from out-licensing (DKK 449M over 2015) and the cost of leaving inflammation (DKK 600M, Q3 2014) have no such EPS or margin: they
stay in, except where the Q3 2015 announcement itself adjusts the year-ago quarter's operating profit for the DKK 600M.

Dates. As before: an announcement counts from the date it prints (its investor call is the same afternoon, before the 17:00 close), an annual
report from its 6-K's acceptance. Only filings dated to 2017-12-31 are read. Extending: a new BASE_SHA, a later RANGE_END; Yahoo's next
factor needs its own 'splits' record.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_nov.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_nov.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "990267afb6391b906ba240c1964cce88ca7134b38c39e2edd1f9bc6b52fd1d2b"
SPLIT = 5.0          # each B share of DKK 1 into five of DKK 0.20, first traded 2 January 2014

F3, F6, F9 = ("Financial report for the period 1 January {y} to " + e for e in ("31 March {y}", "30 June {y}", "30 September {y}"))
SRC = {
    "NN45": ("0001208646-13-000339", "2013-12-10", "Stock split information", "the 5:1 split of the B shares, first traded in the new unit on 2 January 2014"),
    "NN46": ("0001208646-14-000038", "2014-01-30", "Financial statement for 2013", "the Q4 2013 print, the 2013 figures, the 2014 outlook, the proposed dividend of DKK 4.50"),
    "NN47": ("0001208646-14-000044", None, "Annual Report 2013", "the FY2013 history vintage: the summary 2009-2013; the business and competition sentences"),
    "NN48": ("0001171843-14-002099", "2014-05-01", F3.format(y=2014), "the Q1 2014 print and the 2014 outlook"),
    "NN49": ("0001171843-14-003895", "2014-08-07", F6.format(y=2014), "the Q2 2014 print and the 2014 outlook"),
    "NN50": ("0001171843-14-005296", "2014-10-30", F9.format(y=2014), "the Q3 2014 print and the 2014 outlook"),
    "NN51": ("0001171843-15-000541", "2015-01-30", "Financial statement for 2014", "the Q4 2014 print, the 2014 figures, the 2015 outlook, the proposed dividend of DKK 5.00"),
    "NN52": ("0001171843-15-000624", None, "Annual Report 2014", "the FY2014 history vintage: the summary 2010-2014; the business and competition sentences"),
    "NN53": ("0001171843-15-002482", "2015-04-30", F3.format(y=2015), "the Q1 2015 print, the NNIT gain and the figures without it, the 2015 outlook"),
    "NN54": ("0001171843-15-004463", "2015-08-06", F6.format(y=2015), "the Q2 2015 print and the 2015 outlook"),
    "NN55": ("0001171843-15-005843", "2015-10-29", F9.format(y=2015), "the Q3 2015 print and the 2015 outlook"),
    "NN56": ("0001171843-16-007677", "2016-02-03", "Financial statement for 2015", "the Q4 2015 print, the 2015 figures and diluted EPS without the NNIT gain, the 2016 outlook, the proposed dividend of DKK 6.40"),
    "NN57": ("0001171843-16-007794", None, "Annual Report 2015", "the FY2015 history vintage: the summary 2011-2015; the business and competition sentences"),
    "NN58": ("0001171843-16-009608", "2016-04-29", F3.format(y=2016), "the Q1 2016 print and the 2016 outlook"),
    "NN59": ("0001171843-16-011562", "2016-08-05", F6.format(y=2016), "the Q2 2016 print and the 2016 outlook"),
    "NN60": ("0001171843-16-012769", "2016-10-28", F9.format(y=2016), "the Q3 2016 print and the 2016 outlook"),
    "NN61": ("0001171843-17-000664", "2017-02-02", "Financial report for the period 1 January 2016 to 31 December 2016", "the Q4 2016 print, the 2016 figures, the 2017 outlook, the total dividend of DKK 7.60"),
    "NN62": ("0001171843-17-000779", None, "Annual Report 2016", "the FY2016 history vintage: the summary 2012-2016; the business and competition sentences"),
    "NN63": ("0001171843-17-002818", "2017-05-03", F3.format(y=2017), "the Q1 2017 print and the 2017 outlook"),
    "NN64": ("0001171843-17-004911", "2017-08-09", F6.format(y=2017), "the Q2 2017 print and the 2017 outlook"),
    "NN65": ("0001171843-17-006523", "2017-11-01", F9.format(y=2017), "the Q3 2017 print and the 2017 outlook"),
}
exec(compile(_part("ROWS_FILE, TXT, ROWS, CHECK", "# ── Yahoo's rows ──"), "gen_nov.py (readers)", "exec"))
exec(compile(_part("def series():", "def bad_rows(s):"), "gen_nov.py (Yahoo's rows)", "exec"))
SQ = {}


def squash(sid):
    if sid not in SQ:
        load(sid)
        t = TXT[sid]
        at = [i for i, c in enumerate(t) if not c.isspace()]
        SQ[sid] = ("".join(t[i] for i in at), at)
    return SQ[sid]


def sq(sid, pattern):
    """The groups of a pattern matched with every blank removed; the filing's own characters go on the checklist."""
    s, at = squash(sid)
    m = re.search(pattern, s)
    assert m, (sid, "not in the filing", pattern)
    need(sid, TXT[sid][at[m.start()]:at[m.end() - 1] + 1])
    return m.groups()


THOU, CENT, MILL = r"(\(?\d{1,3}(?:,\d{3})+\)?)", r"(\d{1,2}\.\d\d)", r"(\d,\d{3},\d{3})"
sqn = lambda sid, label, kind, n: [num(x) for x in sq(sid, label + kind * n)]


def quote_sq(sid, s):
    """A quotation in ordinary spacing, asserted against the filing without blanks (hyphens at line ends dropped only where given)."""
    sq(sid, re.escape(re.sub(r"\s+", "", s)))
    return s


# ── the 2008-2013 sheet ──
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
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_nov_2010.py's sheet"

# ── Yahoo's rows: the same data rule as before, no volume ──
S = series()
NEW_BAD = {d: "no volume: the last close carried forward" for d, r in sorted(S.items()) if RANGE_START <= d <= RANGE_END and not r[4]}
sheet["price_exclusions"].update(NEW_BAD)
DAYS = sorted(d for d in S if d not in sheet["price_exclusions"])
_t = [d for d in DAYS if "2013-12-01" <= d <= RANGE_END]
for a, b in zip(_t, _t[1:]):
    assert 0.8 < S[b][3] / S[a][3] < 1.25, (a, b, "a jump left in Yahoo's rows")
    assert (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days <= 6, (a, b, "a gap in Yahoo's rows")

for sid, (acc, day, title, supports) in SRC.items():
    load(sid)
    d, how, t = published(sid)
    if day:
        when = dt.date.fromisoformat(day)
        assert re.search(rf"{when.day} {when:%B} {when.year}", TXT[sid], re.I), (sid, d, "the printed date")
    if sid == "NN45":
        how = f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, before the 17:00 close"
        assert t.date() == when and t.hour < 17
    elif day:
        call = re.search(rf"On {when.day} {when:%B} {when.year} at (1[23]\.[03]0 CES?T)[^.]*?a conference call will be held", TXT[sid].replace("7.00", "7:00").replace("8.00", "8:00").replace("7.30", "7:30"))
        assert call, (sid, "no conference call time")
        need(sid, f"On {when.day} {when:%B} {when.year} at {call.group(1)}")
        how = CALL.replace("13.00 CET", call.group(1))
    sheet["sources"][sid] = {"published": d, "release_time": how, "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time",
                             "title": f"Novo Nordisk A/S, {title} (6-K, accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/353278/{acc.replace('-', '')}/{ACC[acc][4]}", "supports": supports}
    assert sid == "NN45" or RANGE_START <= d <= RANGE_END
pub = lambda sid: sheet["sources"][sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r1 = lambda x, d: round(x + 0.0, d)

need("NN45", "On 2 January 2014, the Novo Nordisk A/S B shares traded on NASDAQ OMX Copenhagen will be split into five shares.")
need("NN45", "will be changed from DKK 1 to DKK 0.20")
sheet["splits"].append(dict(effective="2014-01-02", ratio=SPLIT, published=pub("NN45"), source="NN45",
                            note="each B share of DKK 1 split into five of DKK 0.20, first traded 2 January 2014"))

# ── annual figures: each report's five-year summary; shares, tax and segments from its statements and notes (three years) ──
AR = {"NN47": 2013, "NN52": 2014, "NN57": 2015, "NN62": 2016}
CLOSE = {2013: ("NN52", 198.80), 2014: ("NN52", 260.30), 2015: ("NN57", 399.90), 2016: ("NN62", 254.70)}
A = {}
for sid, last in AR.items():
    years, three = list(range(last - 4, last + 1)), [last, last - 1, last - 2]
    if sid == "NN47":
        top = "^DKK million " + " ".join(map(str, years))
        a = {k: dict(zip(years, row(sid, x, 5, after=top))) for k, x in dict(sales="Net sales", op="Operating profit", pbt="Profit before income taxes",
                                                                             np="Net profit for the year").items()}
        a["eps"] = dict(zip(years, row(sid, r"Diluted earnings per share/ADR in DKK1, 5", 5)))
        seg = "^DKK million " + " ".join(map(str, years[::-1]))
        a["dc"], a["bio"] = (dict(zip(years[::-1], row(sid, x, 5, after=seg))) for x in ("Diabetes care total", "Biopharmaceuticals total"))
        a["sh"] = dict(zip(three, [v / 1000 for v in row(sid, r"Average number of shares outstanding, including dilutive effect of options ‘in the money’", 3)]))
        a["tax"] = dict(zip(three, row(sid, "Income taxes", 4)[1:]))
        dps = row(sid, "Dividend per share in DKK5", 5)[-1]
    else:
        pro = r"[Pp]ro(?:fi|.)t"          # the 'fi' of 'profit' is one damaged character in the 2016 file
        a = {k: dict(zip(years, sqn(sid, x, THOU, 5))) for k, x in dict(sales="Netsales", op=f"Operating{pro}", pbt=f"{pro}beforeincometaxes", np=f"Net{pro}fortheyear").items()}
        a["eps"] = dict(zip(years, sqn(sid, r"Dilutedearningspershare/ADRinDKK1,\d", CENT, 5)))
        dc = "Diabetescaretotalsales" if sid == "NN52" else "Diabetesandobesitycaretotalsales"
        a["dc"], a["bio"] = (dict(zip(three, sqn(sid, x, THOU, 3))) for x in (dc, "Biopharmaceuticalstotalsales"))
        a["sh"] = dict(zip(three, [v / 1000 for v in sqn(sid, r"Averagenumberofsharesoutstanding,includingdilutiveeffectof\D+in1,000shares", MILL, 3)]))
        a["tax"] = dict(zip(three, sqn(sid, r"Incometaxes2\.6", THOU, 3)))
        dps = sqn(sid, r"DividendpershareinDKK\d", CENT, 5)[-1]
    a["dps"] = dps
    for y in a["dc"]:
        assert abs(a["dc"][y] + a["bio"][y] - a["sales"][y]) <= 1, (sid, y, "the segments and total sales")
    for y in three:
        assert a["pbt"][y] - a["tax"][y] == a["np"][y] and abs(a["np"][y] / a["sh"][y] - a["eps"][y]) < 0.006, (sid, y, "tax, net profit and EPS")
    A[sid] = a
hist0 = sheet["history_vintages"][-1]
for y in ("2009", "2010", "2011", "2012"):          # the reports of FY2012 and FY2013 agree, on the split basis
    assert A["NN47"]["sales"][int(y)] / 1000 == hist0["revenue_dkk_b"][y] and A["NN47"]["np"][int(y)] == hist0["net_profit_m"][y]
    assert abs(A["NN47"]["eps"][int(y)] - hist0["eps_normalized"][y] / SPLIT) < 0.0051
for x, z in zip(list(AR), list(AR)[1:]):
    for k in ("sales", "dc", "bio", "op", "pbt", "np", "eps", "sh"):
        for y in set(A[x][k]) & set(A[z][k]):
            assert A[x][k][y] == A[z][k][y], (x, z, y, k)
for y, (sid, q) in CLOSE.items():
    v = sqn(sid, r"Closingshareprice\(DKK\)\d", r"(\d{2,3}\.\d\d)", 5)
    assert v[y - AR[sid] + 4] == q, (y, v)
    c = S[max(d for d in DAYS if d < f"{y + 1}")][3] * 2          # Yahoo's series is on a 1:2 basis of these years' share
    assert abs(c / q - 1) < 0.005, (y, c, q)

# ── the NNIT gain: the company's own figures without it ──
NNIT = 2376.0
assert row("NN56", r"- Non-recurring income from the partial divestment of NNIT A/S", 1)[0] == NNIT
EPS15 = row("NN56", "non-recurring income from the partial", 5)[0]
need("NN56", "Diluted earnings per share / ADR adjusted for")
need("NN56", "Operating margin adjusted for the partial divestment of NNIT A/S | 43.6%")
assert EPS15 == 12.58 and row("NN61", r"Diluted earnings per share / ADR adjusted for non-recurring income from the partial divestment of NNIT A/S \(in DKK\)", 5)[1] == EPS15
assert abs((A["NN57"]["op"][2015] - NNIT) / A["NN57"]["sales"][2015] * 100 - 43.6) < 0.06
assert abs((A["NN57"]["np"][2015] - A["NN57"]["sh"][2015] * EPS15) / NNIT - 1) < 0.03          # tax-free: the EPS gap is the whole gain
EPS15_NOTE = f"2015 is DKK {EPS15:.2f}, without the gain on the partial divestment of NNIT, as the company publishes it (reported DKK 13.52)"

# ── history vintages ──
CLOUD = "is read as out of scope: its registered scope names no health care business, and no Novo Nordisk annual report of FY2009-FY{} contains the word cloud"
SHOP = ("is read as out of scope: its registered scope is physical retail, the Annual Report {} contains neither 'e-commerce' nor 'Amazon', and the company's customers are "
        "'government agencies, wholesalers, retail pharmacies, managed care and other customers'")
TV = "is read as out of scope: its registered scope is television networks and pay-TV, no medicine maker, and the Annual Report {} does not name them"
GREEN = "is read as out of scope: its registered scope is fossil fuel reserves and refining, and energy is only an input here ('{}', the Annual Report {})"
CUSTOMERS = "government agencies, wholesalers, retail pharmacies, managed care and other customers"
WHY = {
    "NN47": ["Novo Nordisk is the world leader in diabetes care and now holds a global value market share of 27% compared with 26% at the same time the previous year.",
             "So far, biosimilar competition hasn’t had a dramatic impact on the business, which has continued to grow at a global level."],
    "NN52": ["Novo Nordisk is the world leader in diabetes care and now holds a global value market share of 27% compared to 28% at the same time last year.",
             "Increased competition from producers of biosimilar medicines in key markets."],
    "NN57": ["Novo Nordisk is the world leader in diabetes care and holds a global value market share of 28%, compared to 27% at the same time last year.",
             "Increased competition from producers of biosimilar medicines."],
    "NN62": ["Novo Nordisk is the world leader in diabetes care with a global value market share of 27%.",
             "This translates to greater bargaining power for payers and pricing pressure on pharmaceutical companies."],
}
ENERGY = {"NN52": "conversion to renewable energy supplies", "NN57": "increasing the share of renewable energy", "NN62": "shifting to renewable energy"}
new_ar = []
COLS = ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "net_profit_m")
for sid, last in AR.items():
    new_ar.append(sid)
    flat = squash(sid)[0]
    assert not re.search(r"(?<!non-)cyclical", flat, re.I) and not re.search(r"cloud", flat, re.I), (sid, "a word that needs a reading")
    assert not re.search(r"e-commerce|amazon|televisionnetwork|pay-?tv|cord-?cutting", flat, re.I), (sid, "a word that needs a reading")
    for w in WHY[sid] + [CUSTOMERS] + ([ENERGY[sid]] if sid in ENERGY else []):
        need(sid, w) if sid == "NN47" else quote_sq(sid, w)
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
        if y == 2015:          # the one year with a company-published figure without a one-off; its source is the announcement
            cols["eps_normalized"][k], cols["eps_published"][k], cols["eps_source"][k] = EPS15, pub("NN56"), "NN56"
        s = [x for x in new_ar if y in A[x]["sh"]]
        cols["diluted_shares_m"][k], cols["shares_published"][k] = (A[s[-1]]["sh"][y], pub(s[-1])) if s else (hist0["diluted_shares_m"][k], hist0["shares_published"][k])
        ssrc[k] = s[-1] if s else next(i for i, x in sheet["sources"].items() if x["published"] == hist0["shares_published"][k])
    a = A[sid]
    g = lambda k: r1((a[k][last] / a[k][last - 1] - 1) * 100, 1)
    ob = last >= 2015
    opx = a["op"][last] - (NNIT if last == 2015 else 0)
    v.update(cols)
    v["sources"] = list(dict.fromkeys(list(cols["eps_source"].values()) + list(ssrc.values()) + [sid]))
    reads = {"CLOUD": CLOUD.format(last), "ECOMMERCE": SHOP.format(last), "STREAMING": TV.format(last)}
    if sid in ENERGY:
        reads["ENERGY_TRANSITION"] = GREEN.format(ENERGY[sid], last)
    v.update(eps_basis=hist0["eps_basis"] + (f"; {EPS15_NOTE}" if ob else ""),
             prev_fy_op_margin=r1(opx / a["sales"][last] * 100, 2),
             op_margin_note="without the gain on the partial divestment of NNIT, as the company prints it" if last == 2015 else "as reported",
             check_pretax_margin=r1(a["pbt"][last] / a["sales"][last] * 100, 2), tax_rate=round(a["tax"][last] / a["pbt"][last], 4), prev_fy_sales_growth=g("sales"),
             groups=[["Diabetes & obesity care" if ob else "Diabetes care", a["dc"][last] / 1000, g("dc")], ["Biopharmaceuticals", a["bio"][last] / 1000, g("bio")]],
             why=f"the {SRC[sid][2]}: " + "; ".join(f"'{w}'" for w in WHY[sid])
                 + f"; diabetes {'and obesity ' if ob else ''}care {a['dc'][last] / a['sales'][last] * 100:.0f}% of {last} sales", theme_reads=reads)
    sheet["history_vintages"].append(v)

# ── quarterly prints: column 0 is the quarter, column 4 the year-ago quarter ──
PRINTS = [("Q4 2013", "NN46", 8), ("Q1 2014", "NN48", 5), ("Q2 2014", "NN49", 6), ("Q3 2014", "NN50", 7), ("Q4 2014", "NN51", 8),
          ("Q1 2015", "NN53", 5), ("Q2 2015", "NN54", 6), ("Q3 2015", "NN55", 7), ("Q4 2015", "NN56", 8),
          ("Q1 2016", "NN58", 5), ("Q2 2016", "NN59", 6), ("Q3 2016", "NN60", 7), ("Q4 2016", "NN61", 8),
          ("Q1 2017", "NN63", 5), ("Q2 2017", "NN64", 6), ("Q3 2017", "NN65", 7)]
W3, W6, W9 = ("Financial statement for the first " + w + " months of " for w in ("three", "six", "nine"))
X3, X6, X9 = ("Financial Statement for first " + w + " months of " for w in ("three", "six", "nine"))
NEXT = {"Q4 2013": f"1 May 2014 | {W3}2014", "Q1 2014": f"7 August 2014 | {W6}2014", "Q2 2014": f"30 October 2014 | {W9}2014", "Q3 2014": "30 January 2015 | Financial statement for 2014",
        "Q4 2014": f"30 April 2015 | {W3}2015", "Q1 2015": f"6 August 2015 | {W6}2015", "Q2 2015": f"29 October 2015 | {W9}2015", "Q3 2015": "3 February 2016 | Financial statement for 2015",
        "Q4 2015": f"29 April 2016 | {X3}2016", "Q1 2016": f"5 August 2016 | {X6}2016", "Q2 2016": f"28 October 2016 | {X9}2016", "Q3 2016": "2 February 2017 | Financial Statement for 2016",
        "Q4 2016": f"3 May 2017 | {X3}2017", "Q1 2017": f"9 August 2017 | {X6}2017", "Q2 2017": f"1 November 2017 | {X9}2017", "Q3 2017": "1 February 2018 | Financial Statement for 2017"}
Q_LAB = dict(sales="(Net )?sales", gp="Gross profit", gm="Gross margin", op="Operating profit", opm="Operating margin", pbt="Profit before income taxes", np="Net profit",
             dc="Diabetes (and obesity )?care total", bio="Biopharmaceuticals total", eps=r"Diluted earnings per share( ?/ ?ADR)? \(in DKK\)( ?1\)| ?2\))?")
SHARES = r"(Average number of diluted shares )?outstanding \(million\)( ?\d\))?"
START, END = r"^Appendix 1: Quarterly numbers in DKK( \(unaudited\))?$", r"^Appendix 2:"
KEYS = ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")
QV = {p["quarter"]: {k: p["raw"][f"{k}_m"] for k in KEYS} | {"eps": p["raw"]["eps_q"] / SPLIT} for p in sheet["prints"]}
yq = lambda s, n: f"{s[:2]} {int(s[3:]) - n}"
for q, sid, ncol in PRINTS:
    v = {k: row(sid, lab, ncol, after=START, before=END) for k, lab in Q_LAB.items()}
    v["opx"] = list(v["op"])
    note = "operating profit as reported"
    eps_q, eps_p = v["eps"][0], v["eps"][4]
    if q == "Q1 2015":
        assert row(sid, r"Hereof non-recurring income from the initial public offering of NNIT A/S", 1)[0] == NNIT
        need(sid, "Adjusted for the DKK 2.4 billion non-recurring income related to the partial divestment of NNIT, operating profit in local currencies increased by 17%.")
        ex = row(sid, r"Diluted earnings per share / ADR adjusted for non-recurring income from NNIT IPO \(in DKK\)", 2)
        v["opx"][0] -= NNIT
        note = (f"operating profit without the DKK {NNIT:,.0f}M gain on the partial divestment of NNIT, which the announcement adjusts for (reported: DKK {v['op'][0]:,.0f}M vs "
                f"DKK {v['op'][4]:,.0f}M; diluted EPS DKK {ex[0]:.2f} without it, DKK {eps_q:.2f} reported),")
        assert ex[1] == eps_p
        eps_q = ex15 = ex[0]
    elif q == "Q1 2016":
        assert row(sid, r"Non-recurring income from the initial public offering of NNIT A/S", 2)[1] == NNIT
        need(sid, "Adjusted for the partial divestment of NNIT, net profit and diluted earnings per share increased by 20% and 23% respectively.")
        v["opx"][4] -= NNIT
        note = (f"operating profit, the year-ago quarter without the DKK {NNIT:,.0f}M gain on the partial divestment of NNIT (reported: DKK {v['op'][0]:,.0f}M vs "
                f"DKK {v['op'][4]:,.0f}M; diluted EPS a year ago DKK {ex15:.2f} without it, DKK {eps_p:.2f} reported),")
        assert round(eps_q / ex15 * 100 - 100) == 23
        eps_p = ex15
    elif q == "Q3 2015":
        need(sid, "Adjusted for the non-recurring costs of DKK 600 million in relation to the close-down of the inflammation activities in Q3 2014 the growth in local currencies was 9%.")
        v["opx"][4] += 600
        note = (f"operating profit, the year-ago quarter without the DKK 600M cost of closing the inflammation activities, as this announcement adjusts it (reported: "
                f"DKK {v['op'][0]:,.0f}M vs DKK {v['op'][4]:,.0f}M),")
    for i in range(5):
        assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "segments")
        for x, m in (("gp", v["gm"]), ("op", v["opm"])):
            assert abs(v[x][i] / v["sales"][i] * 100 - m[i]) < 0.06, (q, i, x)
    for k in ("sales", "gp", "op", "pbt", "np", "dc", "bio"):
        assert QV[yq(q, 1)][k] == v[k][4], (q, k, QV[yq(q, 1)][k], v[k][4], "the year-ago quarter's own announcement")
    assert abs(QV[yq(q, 1)]["eps"] - v["eps"][4]) < 0.0101, (q, QV[yq(q, 1)]["eps"], v["eps"][4])          # restated figures are rounded again after the split
    QV[q] = {k: v[k][0] for k in KEYS + ("eps",)}
    raw = {f"{k}_m": v[k][0] for k in KEYS}
    raw.update({f"{k}_prior_m": v[k][4] for k in KEYS})
    raw.update(eps_q=eps_q, eps_q_prior=eps_p)
    g = lambda k: r1((v[k][0] / v[k][4] - 1) * 100, 1)
    m = lambda k, i: v[k][i] / v["sales"][i] * 100
    yr, qn = int(q[3:]), int(q[1])
    # the Q3 2015 calendar misprints '3 February 2015'; the date stands in the Q2 2015 announcement's calendar
    day, np_ = need("NN54" if q == "Q3 2015" else sid, NEXT[q]).split(" | ")
    p = dict(quarter=q, fy=yr, q=qn, published=pub(sid), source=sid, release=pub(sid), release_time=sheet["sources"][sid]["release_time"], raw=raw,
             sales_b=round(v["sales"][0] / 1000, 4), sales_pct=g("sales"), dc_pct=g("dc"), bio_pct=g("bio"),
             gross_margin=r1(m("gp", 0), 2), gross_margin_bp=r1((m("gp", 0) - m("gp", 4)) * 100, 1),
             op_margin=r1(m("opx", 0), 2), op_margin_bp=r1((m("opx", 0) - m("opx", 4)) * 100, 1), op_note=note,
             next_print=f"{'Q%d' % (qn % 4 + 1)} results: {np_}, {day}")
    renamed = any(r and r[0] == "Diabetes and obesity care total" for r in ROWS[sid])
    assert renamed == (pub(sid) >= pub("NN54")), (q, "the segment's name")
    if renamed:
        p["dc_name"] = "Diabetes and obesity care"
    if qn == 4:
        a = A[{y: s for s, y in AR.items()}[yr]]
        fy5 = {k: row(sid, lab, 5) for k, lab in (("sales", "(Net )?sales"), ("np", "Net profit"))}
        fy5["eps"] = row(sid, r"\(in DKK\)", 5) if yr == 2015 else row(sid, Q_LAB["eps"], 5)
        assert abs(sum(v["sales"][:4]) - fy5["sales"][0]) <= 1 and abs(sum(v["np"][:4]) - fy5["np"][0]) <= 1, (q, "the quarters add to the year")
        sh = round(sum(row(sid, SHARES, 8, after=START, before=END)[:4]) / 4, 1)
        assert abs(fy5["np"][0] / sh - fy5["eps"][0]) < 0.02, (q, fy5["np"][0] / sh, fy5["eps"][0], sh)
        assert (fy5["sales"][0], fy5["np"][0], fy5["eps"][0]) == (a["sales"][yr], a["np"][yr], a["eps"][yr]), (q, "the annual report that follows")
        eps = EPS15 if yr == 2015 else fy5["eps"][0]
        words = (f"diluted EPS DKK {eps:.2f} without the gain on the partial divestment of NNIT, as the company publishes it (reported DKK {fy5['eps'][0]:.2f})" if yr == 2015
                 else f"diluted EPS DKK {eps:.2f} as reported")
        p["fy_actual"] = dict(fy=yr, fy_label=f"FY{yr % 100:02d}", eps_normalized=eps, revenue_dkk_b=fy5["sales"][0] / 1000, diluted_shares_m=sh,
                              sales_growth=r1((fy5["sales"][0] / fy5["sales"][1] - 1) * 100, 1), net_profit_m=fy5["np"][0],
                              normalization_note=f"{words}; shares: the mean of the four quarters' diluted averages")
    sheet["prints"].append(p)

# ── the outlook: sales growth in local currencies (BASE), as reported (the bridge) and the components (shown only) ──
# (year, source, LC range, points added to it as reported, the LC row, the shown rows, (operating profit growth as reported, net financials, tax) for sens only)
L, P = "in local currencies", "as reported | Around {} percentage point{} {}"
GUIDES = [
    (2014, "NN46", (8, 11), -3.5, f"{L} | 8-11%", [f"{L} | Around 10%", "as reported | Around 5.5 percentage points lower", "Net financials | Income of around DKK 750 million", "Effective tax rate | Around 22%"], (4.5, 750, 22)),
    (2014, "NN48", (7, 10), -4.5, f"{L} | 7-10% | 8-11%", ["as reported | Around 7.0 percentage points lower | Around 5.5 percentage points lower",
     "Net financials | Income of around DKK 850 million | Income of around DKK 750 million", "Effective tax rate | Around 22% | Around 22%"], (3, 850, 22)),
    (2014, "NN49", (7, 10), -3, f"{L} | 7-10% | 7-10%", ["as reported | Around 5 percentage points lower | Around 7.0 percentage points lower",
     "Net financials | Income of around DKK 300 million | Income of around DKK 850 million", "Effective tax rate | Around 22% | Around 22%"], (5, 300, 22)),
    (2014, "NN50", (7, 9), -2, f"{L} | 7-9% | 7-10%", ["as reported | Around 3 percentage points lower | Around 5 percentage points lower",
     "Net financials | Loss of around DKK 150 million | Income of around DKK 300 million", "Effective tax rate | 22-23% | Around 22%"], (7, -150, 22.5)),
    (2015, "NN51", (6, 9), 12, f"{L} | 6-9%", ["as reported | Around 19 percentage points higher", "Net financials | Loss of around DKK 5 billion", "Effective tax rate | Around 22%"], (29, -5000, 22)),
    (2015, "NN53", (7, 9), 16, f"{L} | 7-9% | 6-9%", ["as reported | Around 25 percentage points higher | Around 19 percentage points higher",
     "Net financials | Loss of around DKK 6 billion | Loss of around DKK 5 billion", "Effective tax rate | Around 21% | Around 22%"], (42, -6000, 21)),
    (2015, "NN54", (7, 9), 14, f"{L} | 7-9% | 7-9%", ["as reported | Around 23 percentage points higher | Around 25 percentage points higher",
     "Net financials | Loss of around DKK 5.7 billion | Loss of around DKK 6 billion", "Effective tax rate | Around 21% | Around 21%"], (42, -5700, 21)),
    (2015, "NN55", (7, 9), 13, f"{L} | 7-9% | 7-9%", [f"{L} | Around 20% | Around 19%", "as reported | Around 22 percentage points higher | Around 23 percentage points higher",
     "Net financials | Loss of around DKK 5.6 billion | Loss of around DKK 5.7 billion", "Effective tax rate | Around 20% | Around 21%"], (42, -5600, 20)),
    (2016, "NN56", (5, 9), -1, f"{L} | 5-9%", ["Net financials | Loss of around DKK 1.3 billion", "Effective tax rate | 20-22%"], (6, -1300, 21)),
    (2016, "NN58", (5, 9), -3, f"{L} | 5-9% | 5-9%", ["as reported | Around 4 percentage points lower | Around 1 percentage point lower",
     "Financial items (net) | Loss of around DKK 200 million | Loss of around DKK 1.3 billion", "Effective tax rate | 20-22% | 20-22%"], (3, -200, 21)),
    (2016, "NN59", (5, 7), -2, f"{L} | 5-7% | 5-9%", [f"{L} | 5-8% | 5-9%", "as reported | Around 3 percentage points lower | Around 4 percentage points lower",
     "Financial items (net) | Loss of around DKK 600 million | Loss of around DKK 200 million", "Effective tax rate | 20-22% | 20-22%"], (3.5, -600, 21)),
    (2016, "NN60", (5, 6), -2, f"{L} | 5-6% | 5-7%", [f"{L} | 5-7% | 5-8%", "as reported | Around 2 percentage points lower | Around 3 percentage points lower",
     "Financial items (net) | Loss of around DKK 600 million | Loss of around DKK 600 million", "Effective tax rate | 20-22% | 20-22%"], (4, -600, 21)),
    (2017, "NN61", (-1, 4), 2, f"{L} | -1% to 4%", [f"{L} | -2% to 3%", "Financial items (net) | Loss of around DKK 2.4 billion", "Effective tax rate | 21% to 23%"], (2.5, -2400, 22)),
    (2017, "NN63", (0, 3), 1, f"{L} | 0% to 3% | -1% to 4%", [f"{L} | -1% to 3% | -2% to 3%", "Financial items (net) | Loss of around DKK 1.8 billion | Loss of around DKK 2.4 billion",
     "Effective tax rate | 21% to 23% | 21% to 23%"], (2, -1800, 22)),
    (2017, "NN64", (1, 3), -3, f"{L} | 1% to 3% | 0% to 3%", [f"{L} | 1% to 5% | -1% to 3%", "as reported | Around 4 percentage points lower | Around 1 percentage point higher",
     "Financial items (net) | Loss of around DKK 0.2 billion | Loss of around DKK 1.8 billion", "Effective tax rate | 21% to 22% | 21% to 23%"], (-1, -200, 21.5)),
    (2017, "NN65", (2, 3), -2, f"{L} | 2% to 3% | 1% to 3%", [f"{L} | 3% to 6% | 1% to 5%", "as reported | Around 3 percentage points lower | Around 4 percentage points lower",
     "Financial items (net) | Loss of around DKK 0.3 billion | Loss of around DKK 0.2 billion", "Effective tax rate | 21% to 22% | 21% to 22%"], (1.5, -300, 21.5)),
]
for fy, sid, lc, pts, quote, comp, sens in GUIDES:
    for s in [quote] + comp:
        need(sid, s)
    # the sales rows stand first in the table: 'Sales growth', the LC row, the reported row
    rs = [" | ".join(r) for r in ROWS[sid]]
    i = max(k for k, r in enumerate(rs) if r == "Sales growth")
    word = P.format(f"{abs(pts):g}", "" if abs(pts) == 1 else "s", "lower" if pts < 0 else "higher")
    assert rs[i + 1].startswith(quote) and rs[i + 2].startswith(word), (sid, rs[i + 1:i + 3])
    need(sid, word)
    sheet["guides"].append(dict(fy=fy, published=pub(sid), source=sid, doc=SRC[sid][2], sales_lc=[float(x) for x in lc], sales_dkk=[float(x + pts) for x in lc], kind="range",
                                quote=quote, components="; ".join(comp), note="", sens_components=dict(zip(("op_growth_pct", "net_financials_m", "tax_pct"), sens))))

# ── dividends and buybacks ──
for y, sid, dps, quote in ((2013, "NN46", 4.5, "will propose a 25% increase in dividend to DKK 4.50 per share of DKK 0.20"), (2014, "NN51", 5.0, "will propose an 11% increase in dividend to DKK 5.00 per share of DKK 0.20"),
                           (2015, "NN56", 6.4, "will propose a 28% increase in dividend to DKK 6.40 per share of DKK 0.20"), (2016, "NN61", 7.6, "The expected total dividend for 2016 of DKK 7.60 per share, of which DKK 3.00 per share was paid as interim dividend in August 2016")):
    need(sid, quote)
    assert A[{y_: s for s, y_ in AR.items()}[y]]["dps"] == dps, (y, dps)
    sheet["dividends"].append(dict(year=y, annual=dps, published=pub(sid), source=sid, note=f"the {y} dividend proposed, DKK {dps:.2f} per share of DKK 0.20"
                                   + (" (DKK 3.00 of it paid as an interim dividend)" if y == 2016 else "")))
NEWP = "approved a new share repurchase programme of up to DKK {} billion to be executed during the coming 12 months"
for sid, quote, note in (
        ("NN46", NEWP.format(15), "a new share repurchase programme of up to DKK 15 billion for the coming 12 months"),
        ("NN51", NEWP.format(15), "a new share repurchase programme of up to DKK 15 billion for the coming 12 months"),
        ("NN53", "The 2015 share repurchase programme of up to DKK 15 billion has been expanded by DKK 2.5 billion to DKK 17.5 billion", "the 2015 share repurchase programme expanded by DKK 2.5 billion to DKK 17.5 billion"),
        ("NN56", NEWP.format(14), "a new share repurchase programme of up to DKK 14 billion for the coming 12 months"),
        ("NN60", "an expansion of the 2016 share repurchase programme of up to DKK 14 billion with DKK 1.0 billion to DKK 15.0 billion", "the 2016 share repurchase programme expanded by DKK 1.0 billion to DKK 15.0 billion"),
        ("NN61", NEWP.format(16), "a new share repurchase programme of up to DKK 16 billion for the coming 12 months"),
        ("NN65", "an expansion of the 2017 share repurchase programme with DKK 1.0 billion to DKK 17 billion", "the 2017 share repurchase programme expanded by DKK 1.0 billion to DKK 17 billion")):
    need(sid, quote)
    sheet["buybacks"].append(dict(published=pub(sid), source=sid, note=note))

# ── every earlier fact unchanged, then write ──
assert dump(cut_back(sheet)) == base_text, "an earlier fact changed"
text = dump(sheet)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet unchanged" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(sheet['prints'])} prints, {len(sheet['history_vintages'])} vintages, {len(sheet['guides'])} guides; {len(NEW_BAD)} price rows newly excluded "
      f"{list(NEW_BAD)}; {sum(map(len, CHECK.values()))} strings to check")
for p in sheet["prints"][-len(PRINTS):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dc_pct"], p["bio_pct"], p["gross_margin_bp"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized", ""))
