#!/usr/bin/env python3
"""
Extend retro/facts/RHO.json (Roche Holding Ltd, SIX Swiss Exchange: RO, Swiss francs) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from the company's reports and releases.

    python3 retro/generators/rho/fetch_rho.py DIR
    python3 -I retro/generators/rho/gen_rho_2018.py DIR [--check]

The base is the committed 2008-2017 sheet; every fact of it is asserted unchanged. The EPS rule goes on: Core EPS with the amortisation of
intangible assets of the company's own table put back (the listed one-offs out, amortisation kept).
--check compares the output with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "RHO.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_rho import URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2018-01-01", "2021-12-31", 90
BASE_SHA = "a9d2537fe5915288b1bf214dbefc60817a5d92d5cb463af9708f7ccecbe75dcf"
CHECKLIST = {}
_c = retro_tool.chart("RO.SW")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): _q["close"][i] for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None and _q["volume"][i]}      # a row without volume is no trade
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2017 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "unreached_prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2018_2021", "price_basis_2018_2021", "release_dates_2018_2021")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2017 facts differ from the committed sheet"
F = copy.deepcopy(BASE)
norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    s = norm(s)
    assert s in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"(\(?[-–+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\)?|(?<= )–(?= ))"      # a figure: commas between thousands, a decimal point, brackets or a dash for a minus; a lone dash is nil


def num(t):
    if t in "–-":
        return 0.0
    neg = t.startswith("(") or t[0] in "-–"
    return (-1 if neg else 1) * float(re.sub(r"[(),+–-]", "", t))


def grab(f, pat, nth=0, after=None):
    """The figures at the '#' marks of the nth match of a pattern (after an anchor); the matched text goes to the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    ms = list(re.finditer(pat.replace("#", N), t[lo:]))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
# ══════════════════════════════════════════════════════════════════
# 1. Sources. Roche releases before the open; each counts from the next trading day. The Finance Report comes out with the year's results.
# ══════════════════════════════════════════════════════════════════
SID, PUB, DATES = {}, {}, {}
NEXT = "so used from the next trading day"
OWN, WWW = "the company's own server", "www.roche.com"
LONG = lambda day: f"{dt.date.fromisoformat(day):%B %d, %Y}"


def source(f, title, supports, day, evidence=None):
    """A page of www.roche.com carries its own date, which is asserted; a report's file date is the evidence for its day."""
    sid = f"RH{BASE_SOURCES + 1 + len(SID)}"
    published = nxt(day)
    if day in RESULTS:                          # as in every earlier range, a print keeps its release day; the weekly rule counts it from the next trading day
        published = day
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    if evidence is None:
        quote(f, LONG(day))
        evidence = f"the page is dated {LONG(day)}"
    DATES[sid] = evidence
    F["sources"][sid] = {"published": published, "filed": f"released {day}{' with the annual results' if f.startswith('fr') else ''}, {NEXT}", "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    return f


RESULTS = ("2018-02-01", "2018-04-26", "2018-07-26", "2018-10-17", "2019-01-31", "2019-04-17", "2019-07-25", "2019-10-16", "2020-01-30", "2020-04-22", "2020-07-23", "2020-10-15",
           "2021-02-04", "2021-04-21", "2021-07-22", "2021-10-20")
_rep = "{} Core results reconciled to IFRS, ten-year overview, dividend, share prices"
FR17 = source("fr2017", "Roche Finance Report 2017", _rep.format(2017), "2018-02-01", "the file was closed on 31 January 2018, published with the results")
Y17 = source("fy2017", f"Roche full-year 2017 release ({WWW})", "2018 outlook", "2018-02-01")
IGN2 = source("ignyta2", f"Roche release on the completed offer for Ignyta ({WWW})", "Ignyta shares accepted for payment", "2018-02-08")
FL1 = source("flatiron1", f"Roche release on its agreement to buy Flatiron Health ({WWW})", "Flatiron Health price", "2018-02-15")
FL2 = source("flatiron2", f"Roche release on the completed purchase of Flatiron Health ({WWW})", "Flatiron Health completion", "2018-04-06")
Q118 = source("q12018", f"Roche first-quarter 2018 sales release ({WWW})", "Q1 2018 sales growth, outlook", "2018-04-26")
FMI1 = source("fmi1", f"Roche release on its agreement to buy the rest of Foundation Medicine ({WWW})", "Foundation Medicine price", "2018-06-19")
H118 = source("h12018", f"Roche half-year 2018 release ({WWW})", "H1 2018 sales growth, outlook", "2018-07-26")
HY18 = source("hy2018", f"Roche Half-Year Report 2018 ({OWN})", "H1 2018 and H1 2017 Core results reconciled to IFRS", "2018-07-26", "the file was closed on 24 July 2018, published with the release")
FMI2 = source("fmi2", f"Roche release on the completed offer for Foundation Medicine ({WWW})", "Foundation Medicine shares accepted for payment", "2018-07-31")
S318 = source("9m2018", f"Roche nine-month 2018 sales release ({WWW})", "nine-month 2018 sales growth, outlook", "2018-10-17")
FR18 = source("fr2018", f"Roche Finance Report 2018 ({OWN})", _rep.format(2018), "2019-01-31", "the file was closed on 30 January 2019, published with the results")
Y18 = source("fy2018", f"Roche full-year 2018 release ({WWW})", "2019 outlook", "2019-01-31")
SP1 = source("spark1", f"Roche release on its agreement to buy Spark Therapeutics ({WWW})", "Spark Therapeutics price", "2019-02-25")
Q119 = source("q12019", f"Roche first-quarter 2019 sales release ({WWW})", "Q1 2019 sales growth, outlook", "2019-04-17")
H119 = source("h12019", f"Roche half-year 2019 release ({WWW})", "H1 2019 sales growth, Core EPS, outlook", "2019-07-25")
S319 = source("9m2019", f"Roche nine-month 2019 sales release ({WWW})", "nine-month 2019 sales growth, outlook", "2019-10-16")
SP2 = source("spark2", f"Roche release on the completed purchase of Spark Therapeutics ({WWW})", "Spark Therapeutics completion", "2019-12-17")
FR19 = source("fr2019", f"Roche Finance Report 2019 ({OWN})", _rep.format(2019), "2020-01-30", "the file was closed on 29 January 2020, published with the results")
Y19 = source("fy2019", f"Roche full-year 2019 release ({WWW})", "2020 outlook", "2020-01-30")
COV = source("covidtest", f"Roche release on its SARS-CoV-2 test ({WWW})", "emergency use authorisation of the test", "2020-03-13")
Q120 = source("q12020", f"Roche first-quarter 2020 sales release ({WWW})", "Q1 2020 sales growth, outlook", "2020-04-22")
H120 = source("h12020", f"Roche half-year 2020 release ({WWW})", "H1 2020 sales growth, outlook", "2020-07-23")
HY20 = source("hy2020", f"Roche Half-Year Report 2020 ({OWN})", "H1 2020 and H1 2019 Core results reconciled to IFRS", "2020-07-23", "the file was closed on 21 July 2020, published with the release")
S320 = source("9m2020", f"Roche nine-month 2020 investor update ({WWW})", "nine-month 2020 sales growth, outlook", "2020-10-15")
FR20 = source("fr2020", f"Roche Finance Report 2020 ({OWN})", _rep.format(2020), "2021-02-04", "this copy was saved in the afternoon of 4 February 2021, the results day; the release of the day prints the same Core EPS, Core operating profit growth and dividend")
Y20 = source("fy2020", f"Roche full-year 2020 release ({WWW})", "2021 outlook", "2021-02-04")
GM1 = source("genmark1", f"Roche release on its agreement to buy GenMark Diagnostics ({WWW})", "GenMark price", "2021-03-15")
Q121 = source("q12021", f"Roche first-quarter 2021 sales release ({WWW})", "Q1 2021 sales growth, outlook", "2021-04-21")
GM2 = source("genmark2", f"Roche release on the completed offer for GenMark Diagnostics ({WWW})", "GenMark shares accepted for payment", "2021-04-22")
H121 = source("h12021", f"Roche half-year 2021 release ({WWW})", "H1 2021 sales growth, outlook", "2021-07-22")
HY21 = source("hy2021", f"Roche Half-Year Report 2021 ({OWN})", "H1 2021 and H1 2020 Core results reconciled to IFRS", "2021-07-22", "the file was closed on 20 July 2021, published with the release")
S321 = source("9m2021", f"Roche nine-month 2021 sales release ({WWW})", "nine-month 2021 sales growth, outlook", "2021-10-20")
NO1 = source("novartis1", f"Roche release on the repurchase of its shares held by Novartis ({WWW})", "price, number and financing of the repurchase", "2021-11-04")
NO2 = source("novartis2", f"Roche release on its Extraordinary General Meeting ({WWW})", "capital reduction approved", "2021-11-26")
NO3 = source("novartis3", f"Roche release on the completed repurchase ({WWW})", "repurchase completed", "2021-12-06")

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: Core EPS with the amortisation of intangible assets put back, from the company's reconciliation of each year
# ══════════════════════════════════════════════════════════════════
YEARS = (2017, 2018, 2019, 2020)
FR = {2017: FR17, 2018: FR18, 2019: FR19, 2020: FR20}
SALES = {int(y): x * 1000 for v in BASE["history_vintages"] for y, x in v["revenue_chf_b"].items()}
ov = {}
for y, e3 in ((2017, "16,637"), (2018, "18,028"), (2019, "18,517"), (2020, "16,933")):      # the ten-year overviews: three years on one page, seven on the next
    ov[y] = dict(zip(range(y - 9, y + 1), grab(FR[y], rf"Sales # # # EBITDA {e3}") + grab(FR[y], " ".join(str(k) for k in range(y - 6, y + 1)) + " # # # # # # #")))
SALES.update({y: ov[y][y] for y in YEARS})
assert [SALES[y] for y in YEARS] == [53299, 56846, 61466, 58323] and all(abs(SALES[y] - x) < 0.5 for v in ov.values() for y, x in v.items()), "an overview restates an older year"
CORE = {y: grab(FR[y], r"Core earnings per share \(diluted\) \(CHF\) # #") for y in YEARS}
CNT = {y: grab(FR[y], r"calculate diluted earnings per share \(millions\) (?:27|29) # # (?=\S)") for y in YEARS}
assert CORE == {2017: [15.34, 14.53], 2018: [18.14, 15.34], 2019: [20.16, 18.14], 2020: [19.16, 20.16]} and CNT == {2017: [860, 860], 2018: [860, 860], 2019: [864, 860], 2020: [865, 864]}, (CORE, CNT)
# one row holds IFRS, global restructuring, intangibles amortisation, impairment, alliances, legal, pension plan settlements, two tax columns, core
ANCH = lambda y: rf"Core results reconciliation – {y} in millions of CHF"
row = lambda f, y, lab, n: grab(f, lab + " #" * n, 0, ANCH(y))
ROCHE = "––? Roche shareholders"
COLS, REC = 10, {}
for (y, f) in ((2016, FR17), (2017, FR17), (2017, FR18), (2018, FR18), (2018, FR19), (2019, FR19), (2019, FR20), (2020, FR20)):
    op, sh, sales = (row(f, y, lab, COLS) for lab in ("Operating profit", ROCHE, "Sales"))
    assert sales[0] == sales[-1] == SALES[y] and abs(sum(op[:-1]) - op[-1]) < 2.5 and abs(sum(sh[:-1]) - sh[-1]) < 2.5, (y, f, op, sh)
    v = {"core_op": op[-1], "amort_op": op[2], "core_net": sh[-1], "amort_net": sh[2], "ifrs_net": sh[0]}
    assert REC.setdefault(y, v) == v, (y, f, "a later report restates the table")
kept = lambda core, amort, shares: round(core - amort / shares, 2)      # Core EPS with the amortisation of intangible assets put back
EPS = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_normalized"].items()}
assert EPS[2016] == 13.49 == kept(CORE[2017][1], REC[2016]["amort_net"], CNT[2017][1]), "the 2017 report's own table gives another 2016"
NEW = {y: kept(CORE[y][0], REC[y]["amort_net"], CNT[y][0]) for y in YEARS}
assert NEW == {2017: 13.99, 2018: 16.86, 2019: 18.57, 2020: 17.70}, NEW
EPS.update(NEW)
REP = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_reported"].items()}
for y in YEARS:
    d = grab(FR[y], r"Diluted EPS \(CHF\) # #")
    assert d[1] == REP[y - 1], (y, d, "a year restated")
    REP[y] = d[0]
assert [REP[y] for y in YEARS] == [10.04, 12.21, 15.62, 16.52], REP
SH = {int(y): x for v in BASE["history_vintages"] for y, x in v["shares_m"].items()}
SH.update({y: CNT[y][0] for y in YEARS})
# the releases of the results days print the same Core EPS and dividends: the copy of the 2020 report was saved that afternoon
for f, s in ((Y17, "Board proposes dividend to increase to CHF 8.30"), (Y18, "Core EPS - diluted (CHF) 18.14 15.34 +19 +18"), (Y18, "Board proposes dividend to increase to CHF 8.70"), (Y19, "Core EPS - diluted (CHF) 20.16 18.14 +13 +11"),
             (Y19, "Board proposes dividend to increase to CHF 9.00"), (Y20, "Core EPS - diluted (CHF) 19.16 20.16 4 -5"), (Y20, "Board proposes dividend to increase to CHF 9.10"), (Y20, "The core operating profit increased 4%"),
             (Y20, "Group sales 58,323 61,466 1 -5")):
    quote(f, s)
# ── the accounts of the latest years ──
S2 = {y: [float(SALES[y]), float(SALES[y - 1])] for y in YEARS}
OP = {y: [REC[k]["core_op"] - REC[k]["amort_op"] for k in (y, y - 1)] for y in YEARS}
assert OP == {2017: [17321, 16637], 2018: [19211, 17321], 2019: [20947, 19211], 2020: [19786, 20947]}, OP
NET = {y: REC[y]["core_net"] - REC[y]["amort_net"] for y in YEARS}
PRE = {y: row(FR[y], y, "Profit before taxes", COLS)[0] for y in YEARS}
TAX = {y: row(FR[y], y, "Income taxes", COLS)[0] for y in YEARS}
CF = {y: grab(FR[y], r"Total cash flows from operating activities # #")[0] for y in YEARS}
CX = {y: [grab(FR[y], r"Purchase of property, plant and equipment # #")[0], grab(FR[y], r"Purchase of intangible assets # #")[0]] for y in YEARS}
DEBT = {y: grab(FR[y], r"Net debt # #")[0] for y in YEARS}
DIV = {y: grab(FR[y], r"Dividend per share \(CHF\) #(?:1|a)\) #")[0] for y in YEARS}
assert CF == {2017: 18024, 2018: 19979, 2019: 22385, 2020: 18566} and CX == {2017: [-3509, -704], 2018: [-4043, -879], 2019: [-3503, -1393], 2020: [-3528, -3162]}, (CF, CX)
assert DEBT == {2017: -6963, 2018: -5652, 2019: -2505, 2020: -1882} and DIV == {2017: 8.3, 2018: 8.7, 2019: 9.0, 2020: 9.1}, (DEBT, DIV)
DV = {y: grab(FR[y], rf"Revenues from external customers Sales # [\d,]+ # [\d,]+ – – {SALES[y]:,.0f}") for y in YEARS}
assert all(sum(DV[y]) == SALES[y] for y in YEARS), DV
LC = {y: [float(re.sub(r"[+ ]", "", quote(FR[y], re.search(rf"\b{g} {y} ([+–] ?[\d.]+) [\d.]+", text(FR[y])).group(0)).split(f"{g} {y} ")[1].rsplit(" ", 1)[0]).replace("–", "-")) for g in ("Pharmaceuticals", "Diagnostics", "Group")] for y in YEARS}
assert LC == {2017: [5.3, 5.0, 5.2], 2018: [7.2, 7.0, 7.1], 2019: [10.7, 2.9, 8.9], 2020: [-2.4, 13.9, 1.0]}, LC

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before in the same report
# ══════════════════════════════════════════════════════════════════
HR = r"Core results reconciliation – Six months ended 30 June {} in millions of CHF"
RES = {f"FY {y}": {"sales": S2[y], "op": OP[y], "eps": [EPS[y], EPS[y - 1]], "shares_m": CNT[y][0]} for y in YEARS}
HALF = {}
for y, f, n in ((2018, HY18, 9), (2020, HY20, 10), (2021, HY21, 10)):      # the 2018 report has one tax column
    b = y - 1
    t = {(lab, k): grab(f, pat + " #" * n, 0, HR.format(k)) for lab, pat in (("sales", "Sales"), ("op", "Operating profit"), ("net", ROCHE)) for k in (y, b)}
    assert all(abs(sum(v[:-1]) - v[-1]) < 2.5 for v in t.values()), t
    core, cnt = grab(f, r"Core earnings per share \(diluted\) \(CHF\) # #"), grab(f, r"calculate diluted earnings per share \(millions\) 14 # # (?=\S)")
    RES[f"H1 {y}"] = {"sales": [t["sales", k][0] for k in (y, b)], "op": [t["op", k][-1] - t["op", k][2] for k in (y, b)], "eps": [kept(core[i], t["net", k][2], cnt[i]) for i, k in enumerate((y, b))],
                      "shares_m": cnt[0], "core_op": [t["op", k][-1] for k in (y, b)], "amortisation": [t["op", k][2] for k in (y, b)], "core_eps": core}
    HALF[y] = core, cnt
assert HALF == {2018: ([9.84, 8.23], [859, 860]), 2020: ([10.44, 11.12], [866, 863]), 2021: ([10.56, 10.44], [862, 866])}, HALF
assert [RES[f"H1 {y}"]["eps"] for y in (2018, 2020, 2021)] == [[9.24, 7.48], [9.60, 10.36], [9.74, 9.60]], RES
assert RES["H1 2021"]["op"][1] == RES["H1 2020"]["op"][0] and RES["H1 2021"]["sales"][1] == RES["H1 2020"]["sales"][0], "a half-year restated"
# H1 2019: the release prints Core EPS and no amortisation, and the Half-Year Report 2019 was not reached. The results stand at the full year 2018 until the annual results.
quote(H119, "Core EPS - diluted (CHF) 11.12 9.84 +13 +13")
assert not re.search(r"(?i)amortisation|reconciliation", text(H119)), "the half-year 2019 release has the table after all"

# ══════════════════════════════════════════════════════════════════
# 4. The history vintages: the four annual reports
# ══════════════════════════════════════════════════════════════════
YR = {2017: Y17, 2018: Y18, 2019: Y19, 2020: Y20}
for f in (*FR.values(), *YR.values()):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "names the cycle")
QT = {2017: "reflecting the good underlying business performance", 2018: "reflecting the strong underlying business performance",
      2019: "driven by new products, more than compensating for impact of competition from biosimilars", 2020: "The new medicines (launched since 2012) continued their strong growth"}
for y, s in QT.items():
    quote(YR[y], s)
WHY = {y: f"'{s}' (release on the {y} results); the Finance Report {y} nowhere calls the business cyclical" for y, s in QT.items()}
quote(FR17, "The Group has majority shareholdings in Chugai and Foundation Medicine")
for f in (FR18, FR19, FR20):
    quote(f, "The Group has a majority shareholding in Chugai")
NORM = ("diluted EPS before the one-offs the company lists, amortisation kept, one figure for the share and the non-voting equity security: {}from 2009 Core EPS with the amortisation of intangible assets put back; 2012 as restated for IAS 19 revised")


def actuals(fy):
    l, f1 = f"FY{fy % 100:02d}", lambda a: f"CHF {a:,.0f}M"
    (o, o0), (s, s0) = OP[fy], S2[fy]
    return {"prev_fy_op_margin": round(o / s * 100, 2), "prev_fy_op_margin_note": f"{l} core operating profit less the amortisation of intangible assets {f1(o)} / sales {f1(s)}",
            "prev_fy_rec_margin": round(NET[fy] / s * 100, 2), "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(o, o0), "prev_fy_eps_growth": pct(EPS[fy], EPS[fy - 1]),
            "tax_rate": round(-TAX[fy] / PRE[fy], 4), "tax_note": f"{l} income taxes {f1(-TAX[fy])} / profit before taxes {f1(PRE[fy])}",
            "fcf_label": l, "cf_b": round(CF[fy] / 1000, 4), "fcf_b": round((CF[fy] + sum(CX[fy])) / 1000, 4), "net_debt_b": -DEBT[fy] / 1000,
            "groups": [["Pharmaceuticals", DV[fy][0] / 1000, LC[fy][0]], ["Diagnostics", DV[fy][1] / 1000, LC[fy][1]]],
            "groups_basis": f"{l} sales by division, growth in local currencies (the company's 'constant exchange rates')"}


FROM = {2008: "RH12", 2009: "RH28", 2010: "RH28", 2011: "RH34"}      # the report each year comes from
FROM.update({y: next(k for k, v in BASE["sources"].items() if v["file"] == f"fr{max(y, 2013)}.txt") for y in range(2012, 2017)})
FROM.update({y: SID[FR[y]] for y in YEARS})
START = {2017: "2008 'continuing businesses before exceptional items', "}
for fy in YEARS:
    f, ys = FR[fy], range(fy - 9, fy + 1)
    F["history_vintages"].append({
        "published": PUB[f], "sources": list(dict.fromkeys([SID[f], SID[YR[fy]], *(FROM[y] for y in reversed(ys))])), "company": "Roche Holding Ltd",
        "exchange": "SIX Swiss Exchange", "listed_symbol": "RO", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription medicines and diagnostics; Genentech fully owned, " + ("majority holdings in Chugai and Foundation Medicine" if fy == 2017 else "majority holding in Chugai") + ", consolidated",
        "eps_normalized": {str(y): round(EPS[y], 4) for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_chf_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "Group sales as reported in each year (the report's ten-year overview)", "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DIV[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01",
        "normalization": NORM.format(START.get(fy, ""))})

# ══════════════════════════════════════════════════════════════════
# 5. The prints: whole percentages in the releases, a decimal in the annual reports, for the months of the year so far
# ══════════════════════════════════════════════════════════════════
def table(f, total, pharma, diag):
    """The release's own table: growth at constant exchange rates and in francs, sales"""
    g, p, d = grab(f, total), grab(f, pharma), grab(f, diag)
    return [g[-2], g[-1], g[0] / 1000], p, d


SH4 = r" [\d.]+ [\d.]+"
a18 = [*grab(Q118, r"Group sales increase #% 1 at constant exchange rates and #% in Swiss francs"), grab(Q118, r"Group sales rose 6% to CHF # billion")], grab(Q118, r"Pharmaceuticals Division sales up #%"), grab(Q118, r"Diagnostics Division sales grow #%")
b18 = table(H118, r"Group sales # 26,344 # #", r"Pharmaceuticals Division 21,847 20,521 # \+6", r"Diagnostics Division 6,264 5,823 # \+8")
c18 = table(S318, rf"Group sales # 39,434{SH4} # #", rf"Pharmaceuticals Division 32,702 30,636{SH4} # \+7", rf"Diagnostics Division 9,378 8,798{SH4} # \+7")
a19 = table(Q119, rf"Group sales # 13,583{SH4} # #", rf"Pharmaceuticals Division 11,927 10,672{SH4} # \+12", rf"Diagnostics Division 2,899 2,911{SH4} # 0")
b19 = table(H119, r"Group sales # 28,111 # #", r"Pharmaceuticals Division 24,194 21,847 # \+11", r"Diagnostics Division 6,275 6,264 # 0")
c19 = table(S319, rf"Group sales # 42,080{SH4} # #", rf"Pharmaceuticals Division 36,559 32,702{SH4} # \+12", rf"Diagnostics Division 9,507 9,378{SH4} # \+1")
a20 = table(Q120, rf"Group sales # 14,826{SH4} # #", rf"Pharmaceuticals Division 12,262 11,927{SH4} # \+3", rf"Diagnostics Division 2,881 2,899{SH4} # -1")
b20 = table(H120, r"Group sales # 30,469 # #", r"Pharmaceuticals Division 23,202 24,194 # -4", r"Diagnostics Division 6,079 6,275 # -3")
quote(S320, "Group sales increase 1% 1 at constant exchange rates and decline 5% in Swiss francs")      # "decline" and "decrease" carry the minus in this update's words
c20 = [1.0, -5.0, grab(S320, r"Group sales increased 1% to CHF # billion")], -grab(S320, r"Pharmaceuticals Division sales decrease #%"), grab(S320, r"Diagnostics Division sales grow #%")
a21 = table(Q121, rf"Group sales # 15,143{SH4} # #", rf"Pharmaceuticals Division 10,600 12,262{SH4} # -14", rf"Diagnostics Division 4,330 2,881{SH4} # 50")
b21 = table(H121, r"Group sales # 29,281 # #", r"Pharmaceuticals Division 21,671 23,202 # -7", r"Diagnostics Division 9,042 6,079 # 49")
c21 = table(S321, rf"Group sales # 43,979{SH4} # #", rf"Pharmaceuticals Division 33,379 34,317{SH4} # -3", rf"Diagnostics Division 13,305 9,662{SH4} # 38")
assert [[*x[0], *x[1:]] for x in (a18, b18, c18, a19, b19, c19, a20, b20, c20, a21, b21, c21)] == [
    [6, 5, 13.6, 7, 5], [7, 7, 28.111, 7, 6], [7, 7, 42.08, 7, 6], [8, 9, 14.826, 10, 1], [9, 8, 30.469, 10, 2], [10, 9, 46.066, 12, 4],
    [7, 2, 15.143, 7, 5], [1, -4, 29.281, 1, 3], [1, -5, 44.0, -1, 9], [3, -1, 14.93, -9, 55], [8, 5, 30.713, -3, 51], [8, 6, 46.684, 0, 39]]
fy = lambda y: ([LC[y][2], pct(*S2[y]), S2[y][0] / 1000], LC[y][0], LC[y][1])
# quarter, source, other sources, span, (growth in local currencies, in francs, sales in CHF bn), pharmaceuticals, diagnostics, results on hand, what
P = [("Q4 2017", FR17, (Y17,), "full year 2017", *fy(2017), "FY 2017", "annual results"),
     ("Q1 2018", Q118, (), "first quarter of 2018", *a18, "FY 2017", "first-quarter sales"),
     ("Q2 2018", H118, (HY18,), "first half of 2018", *b18, "H1 2018", "half-year results"),
     ("Q3 2018", S318, (), "first nine months of 2018", *c18, "H1 2018", "nine-month sales"),
     ("Q4 2018", FR18, (Y18,), "full year 2018", *fy(2018), "FY 2018", "annual results"),
     ("Q1 2019", Q119, (), "first quarter of 2019", *a19, "FY 2018", "first-quarter sales"),
     ("Q2 2019", H119, (), "first half of 2019", *b19, "FY 2018", "half-year sales and Core results"),
     ("Q3 2019", S319, (), "first nine months of 2019", *c19, "FY 2018", "nine-month sales"),
     ("Q4 2019", FR19, (Y19,), "full year 2019", *fy(2019), "FY 2019", "annual results"),
     ("Q1 2020", Q120, (), "first quarter of 2020", *a20, "FY 2019", "first-quarter sales"),
     ("Q2 2020", H120, (HY20,), "first half of 2020", *b20, "H1 2020", "half-year results"),
     ("Q3 2020", S320, (), "first nine months of 2020", *c20, "H1 2020", "nine-month sales"),
     ("Q4 2020", FR20, (Y20,), "full year 2020", *fy(2020), "FY 2020", "annual results"),
     ("Q1 2021", Q121, (), "first quarter of 2021", *a21, "FY 2020", "first-quarter sales"),
     ("Q2 2021", H121, (HY21,), "first half of 2021", *b21, "H1 2021", "half-year results"),
     ("Q3 2021", S321, (), "first nine months of 2021", *c21, "H1 2021", "nine-month sales")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NXT = {1: "Q2 {y} print (half-year results, July)", 2: "Q3 {y} print (nine-month sales, October)", 3: "Q4 {y} print (annual results, late January or early February)", 4: "Q1 {n} print (first-quarter sales, April)"}
for quarter, f, more, span, (lc, chf, sb), pha, dia, per, what in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RES[per], PUB[f]
    mg = [r["op"][i] / r["sales"][i] * 100 for i in (0, 1)]
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": day, "source": SID[f], "also": [SID[x] for x in more], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"results": {k: x for k, x in r.items() if k != "shares_m"}}, "span": span, "sales_b": round(sb, 3), "sales_pct": chf, "lc_pct": lc,
        "pharma_pct": pha, "diag_pct": dia, "fwd_note": f"sales in local currencies {lc:+g}% in the {span}, as stated at constant exchange rates; {chf:+g}% in Swiss francs",
        "period": per, "results_new": what in ("annual results", "half-year results"), "op_margin": round(mg[0], 2), "op_margin_bp": round((mg[0] - mg[1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]), "shares_m": r["shares_m"], "next_print": NXT[qn].format(y=y, n=y + 1)})

# ══════════════════════════════════════════════════════════════════
# 6. Outlooks (words, or a target for Core EPS at constant exchange rates: no field), dividends, notes, theme readings
# ══════════════════════════════════════════════════════════════════
def guide(year, f, what, words, *parts):
    for s in parts:
        quote(f, s)
    F["guides"].append({"fy": year, "published": PUB[f], "source": SID[f], "doc": what, "words": words})


LINE = "; Core EPS to grow broadly in line with sales"
LOWMID = "low- to mid-single-digit sales growth at constant exchange rates" + LINE
XTAX = " (without the US tax reform, broadly in line with sales)"
IN = "Core earnings per share are targeted to grow broadly in line with sales, at constant exchange rates."
EX = "Excluding the US tax reform impact, core earnings per share are targeted to grow broadly in line with sales."
guide(2018, Y17, "release on the 2017 results", "stable to low-single-digit sales growth at constant exchange rates; Core EPS to grow high-single-digit" + XTAX,
      "Sales are expected to grow in the stable to low-single digit range (at constant exchange rates). Core earnings per share are targeted to grow high-single digit (at constant exchange rates). Excluding the US tax reform impact core earnings per share are targeted to grow broadly in line with sales.")
guide(2018, Q118, "first-quarter 2018 sales release", "raised: low-single-digit sales growth at constant exchange rates; Core EPS to grow high-single-digit" + XTAX,
      "Sales are now expected to grow low single-digit, at constant exchange rates. Core earnings per share are targeted to grow high single-digit, at constant exchange rates. " + EX)
for f, what, w in ((H118, "half-year 2018 release", "raised"), (S318, "nine-month 2018 sales release", "confirmed")):
    guide(2018, f, what, w + ": mid-single-digit sales growth at constant exchange rates; Core EPS to grow in the mid-teens" + XTAX,
          "Roche expects sales to grow mid-single digit, at constant exchange rates. Core earnings per share are targeted to grow in the mid-teen digits, at constant exchange rates. " + EX)
guide(2019, Y18, "release on the 2018 results", LOWMID, "Sales are expected to grow in the low- to mid-single digit range, at constant exchange rates. " + IN)
guide(2019, Q119, "first-quarter 2019 sales release", "raised: mid-single-digit sales growth at constant exchange rates" + LINE, "Sales are now expected to grow in the mid-single digit range, at constant exchange rates. " + IN)
guide(2019, H119, "half-year 2019 release", "raised: mid- to high-single-digit sales growth at constant exchange rates" + LINE, "Sales are now expected to grow in the mid- to high-single digit range, at constant exchange rates. " + IN)
guide(2019, S319, "nine-month 2019 sales release", "raised: high-single-digit sales growth at constant exchange rates" + LINE, "Sales are now expected to grow in the high-single digit range, at constant exchange rates. " + IN)
guide(2020, Y19, "release on the 2019 results", LOWMID, "Sales are expected to grow in the low- to mid-single digit range, at constant exchange rates. " + IN)
guide(2020, Q120, "first-quarter 2020 sales release", "confirmed on the current view of COVID-19: " + LOWMID, "Based on the current assessment of the COVID-19 impact sales are expected to grow in the low- to mid-single digit range, at constant exchange rates. " + IN)
for f, what in ((H120, "half-year 2020 release"), (S320, "nine-month 2020 investor update")):
    guide(2020, f, what, "confirmed on the current view of COVID-19: " + LOWMID, "Based on the current assessment of the COVID-19 impact, sales are expected to grow in the low- to mid-single digit range, at constant exchange rates. " + IN)
for f, what, w in ((Y20, "release on the 2020 results", ""), (Q121, "first-quarter 2021 sales release", "confirmed: "), (H121, "half-year 2021 release", "confirmed: ")):
    guide(2021, f, what, w + LOWMID, "Despite the continued strong impact of biosimilars, sales are expected to grow in the low- to mid-single digit range, at constant exchange rates. " + IN)
guide(2021, S321, "nine-month 2021 sales release", "raised: mid-single-digit sales growth at constant exchange rates" + LINE,
      "Sales are now expected to grow in the mid-single digit range, at constant exchange rates (before: in the low to mid-single digit range). " + IN)
F["dividends"] += [{"published": PUB[FR[y]], "source": SID[FR[y]], "annual": DIV[y], "note": f"the dividend for {y} the board proposed"} for y in YEARS]


def note(kind, f, en, *parts):
    for s in parts:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


note("results", FR17, "Results: the full year 2017, Core EPS (CHF 15.34) with amortisation put back; as reported diluted EPS was CHF 10.04 (11.13) after impairments of CHF 3.5 billion", "Diluted EPS (CHF) 10.04 11.13 –10 –10")
note("results", HY18, "Results: the first half of 2018, Core EPS (CHF 9.84) with amortisation put back; as reported diluted EPS was CHF 8.51 (6.37)", "Diluted EPS (CHF) 8.51 6.37 +34 +32")
note("results", FR18, "Results: the full year 2018, Core EPS (CHF 18.14) with amortisation put back; as reported diluted EPS was CHF 12.21 (10.04) after impairments of CHF 3.3 billion", "Diluted EPS (CHF) 12.21 10.04 +22 +23",
     "CHF 3.3 billion for the impairment of goodwill and intangible assets")
note("results", H119, "Results: they stand at the full year 2018. The half-year 2019 release gives Core EPS (CHF 11.12, was 9.84) but no amortisation, so EPS on this basis is not known for the half")
note("results", FR19, "Results: the full year 2019, Core EPS (CHF 20.16) with amortisation put back; as reported diluted EPS was CHF 15.62 (12.21)", "Diluted EPS (CHF) 15.62 12.21 +28 +30")
note("results", HY20, "Results: the first half of 2020, Core EPS (CHF 10.44) with amortisation put back; as reported diluted EPS was CHF 9.32 (9.99)", "Diluted EPS (CHF) 9.32 9.99 –7 +2")
note("results", FR20, "Results: the full year 2020, Core EPS (CHF 19.16) with amortisation put back; as reported diluted EPS was CHF 16.52 (15.62). The stronger franc took 9 points off the growth of Core EPS", "Diluted EPS (CHF) 16.52 15.62 +6 +17", "9 percentage points on Core EPS")
note("results", HY21, "Results: the first half of 2021, Core EPS (CHF 10.56) with amortisation put back; as reported diluted EPS was CHF 9.05 (9.32)", "Diluted EPS (CHF) 9.05 9.32 –3 +2")
note("taxreform", Y17, "US tax reform: Roche expects it to lift Core EPS in 2018; the target without it is growth broadly in line with sales")
note("taxreform", H118, "US tax reform: Core EPS grew 19% at constant exchange rates in the first half of 2018, 8% without it", "Core earnings per share grow ahead of sales at 19%, or 8% excluding the effect of the US tax reform")
note("taxreform", FR18, "US tax reform: Core EPS grew 19% at constant exchange rates in 2018, 8% without it; it took more than 7 points off the core tax rate of 19.7%", "excluding this, core earnings per share grew by 8%",
     "The effective core tax rate for 2018 was 19.7%, with the US tax reform decreasing this rate by more than 7 percentage points.")
note("tamiflu", FR17, "Tamiflu: sales fell 33% in 2017 as generics compete", "sales of Tamiflu fell by 33% due to generic competit")
note("tamiflu", H118, "Tamiflu: high sales at the start of 2018 on a severe influenza season", "Tamiflu contributed with high sales at the beginning of the year due to a severe flu season.")
note("intermune", FR17, "InterMune: bought in September 2014; its medicine Esbriet was written down by CHF 1.7 billion in 2017 on lower sales than forecast", "a charge of CHF 1,664 million for the partial impairment of the Esbriet product intangible acquired as part of the InterMune acquisition")
note("intermune", FR18, "InterMune: bought in September 2014; its goodwill was written down in 2018 and the medicine Esbriet written up to CHF 2.4 billion, which is amortised", "notably CHF 1.8 billion relating to the InterMune acquisition",
     "partially reversed and the asset concerned was written up to its estimated recoverable value of CHF 2.4 billion")
note("foundation", FMI1, "Foundation Medicine: on 19 June 2018 Roche agreed to buy the shares it did not own at $137.00 each, $2.4 billion in cash", "at a price of US$ 137.00 per share in cash. This corresponds to a total transaction value of US$ 2.4 billion")
note("foundation", FMI2, "Foundation Medicine: Roche accepted the shares tendered at $137.00 each on 31 July 2018 and completes the purchase of the rest by a merger", "has accepted for payment all shares validly tendered", "Roche intends to promptly complete the acquisition of Foundation Medicine through a merger")
note("biosimilars", FR17, "Biosimilars: the first copies of MabThera/Rituxan came to market in Europe from mid-2017 and cut its sales there by 11%; the Finance Report 2017 expects US patents of MabThera/Rituxan to begin to expire around mid-2018, of Herceptin and Avastin from mid-2019",
     "MabThera/Rituxan: from around mid-2018 in the US.", "Herceptin: from mid-2019 in the US.", "Avastin: from mid-2019 in the US", "contributed to a decrease of MabThera/Rituxan sales in Europe by 11%")
note("biosimilars", FR18, "Biosimilars: sales of MabThera/Rituxan and Herceptin in Europe and Japan fell by CHF 1.3 billion in 2018; their entry in the US was delayed", "where sales of MabThera/Rituxan and Herceptin fell by CHF 1.3 billion (CER) during 2018", "while biosimilar entry in the US was delayed")
note("biosimilars", FR19, "Biosimilars: they took an estimated CHF 1.5 billion off sales in 2019; the first copies of MabThera/Rituxan, Herceptin and Avastin came to market in the US in the second half of the year", "This more than offset the estimated CHF 1.5 billion (CER) impact of biosimilars",
     "the first biosimilar versions of MabThera/Rituxan, Herceptin and Avastin came to market in the second half of 2019")
note("biosimilars", FR20, "Biosimilars: US sales of Herceptin, Avastin and MabThera/Rituxan were CHF 3.8 billion lower in 2020", "US sales of these three products were CHF 3.8 billion (CER) lower in 2020")
note("biosimilars", S321, "Biosimilars: Roche says their impact is slowing down as expected; Pharmaceuticals sales fell 9% in the first quarter of 2021 and rose 5% in the third", "the biosimilar impact is slowing down as expected (Pharma sales: -9% in the first quarter, +4% in the second quarter and +5% in the third quarter)")
note("ignyta", IGN2, "Ignyta: Roche accepted the shares tendered at $27.00 each on 8 February 2018; the cancer medicine developer is bought", "has accepted for payment all shares validly tendered", "at a price of USD 27.00 per share in cash")
note("flatiron", FL1, "Flatiron Health: on 15 February 2018 Roche agreed to pay $1.9 billion for the cancer records software company", "Roche will make a payment of USD 1.9 billion to Flatiron Health on a fully diluted basis")
note("flatiron", FL2, "Flatiron Health: the cancer records software company was bought for $1.9 billion on 6 April 2018", "it has completed the acquisition of Flatiron Health", "was USD 1.9 billion on a fully diluted basis")
note("spark", SP1, "Spark Therapeutics: on 25 February 2019 Roche agreed to buy the gene therapy company for $114.50 a share, about $4.3 billion in cash", "at a price of US$ 114.50 per share in an all-cash transaction", "total transaction value of approximately US$ 4.3 billion")
note("spark", SP2, "Spark Therapeutics: the purchase of the gene therapy company at $114.50 a share was completed on 17 December 2019", "today announced the completion of the acquisition")
note("covid", COV, "COVID-19: Roche's laboratory test for the virus received a US emergency use authorisation on 13 March 2020", "has issued an Emergency Use Authorization (EUA) for the cobas® SARS-CoV-2 Test")
note("covid", Q120, "COVID-19: Roche confirms its 2020 outlook on the current view of the pandemic; Diagnostics sales in Asia-Pacific fell 11% in the first quarter on the shutdown in China", "In the Asia-Pacific region (-11%) sales were strongly impacted by the COVID-19 pandemic shutdown in China.")
note("covid", H120, "COVID-19: the pandemic cut Pharmaceuticals sales in the second quarter of 2020 and routine testing with them; tests for the virus lifted Molecular Diagnostics 61% in the half", "The COVID-19 pandemic had an overall negative impact on the division’s sales, especially in May.", "The business area Molecular Diagnostics (+61%)")
note("covid", S320, "COVID-19: Pharmaceuticals sales fell 6% in the second quarter of 2020 and 4% in the third; Diagnostics sales rose 18% in the third quarter on tests for the virus", "they decreased in the second quarter (-6%) and since summer first signals of recovery are seen (-4% in the third quarter)", "with particularly strong growth of 18% in the third quarter")
note("covid", FR20, "COVID-19: tests for the virus brought CHF 2.6 billion of sales in 2020, while routine testing fell and fewer patients saw doctors", "sales of COVID-19-related tests totalled CHF 2.6 billion and drove the 14% increase in divisional sales")
note("covid", Q121, "COVID-19: tests for the virus lifted Diagnostics sales 55% in the first quarter of 2021; the pandemic held Pharmaceuticals sales down", "mainly due to Roche’s comprehensive and growing portfolio of COVID-19 tests", "mainly because of the continued biosimilars competition and the COVID-19 pandemic")
note("covid", H121, "COVID-19: tests for the virus brought CHF 2.5 billion of sales in the first half of 2021 (0.7); Roche says demand for them is likely to decrease in the second half", "contributed total sales of CHF 2.5 billion (CHF 0.7 billion in 2020); the demand for COVID-19 tests is likely to decrease in the second half of 2021")
note("covid", S321, "COVID-19: demand for tests for the virus remained high in the third quarter of 2021, driven by the Delta variant", "Demand for COVID-19 testing remained high in the third quarter, driven primarily by the Delta variant.")
note("genmark", GM1, "GenMark Diagnostics: on 15 March 2021 Roche agreed to buy the maker of tests for many pathogens at once for $24.05 a share, about $1.8 billion in cash", "at a price of US$ 24.05 per share in an all-cash transaction", "total transaction value of approximately US$ 1.8 billion")
note("genmark", GM2, "GenMark Diagnostics: Roche accepted the shares tendered at $24.05 each on 22 April 2021; the maker of tests for many pathogens at once is bought", "has accepted for payment all shares validly tendered", "at a price of USD 24.05 per share in cash")
note("novartis", NO1, "Share repurchase: on 4 November 2021 Roche agreed to buy back the 53.3 million bearer shares Novartis holds at CHF 356.93 each, about CHF 19 billion, financed with debt; a general meeting must approve their cancellation",
     "repurchase by Roche of the 53.3 million Roche shares held by Novartis. The aggregate transaction value is approx. CHF 19 billion. The price per share is CHF 356.9341.", "which will be debt-financed by Roche")
note("novartis", NO2, "Share repurchase: the general meeting of 26 November 2021 approved cancelling the 53,309,000 bearer shares Roche buys back from Novartis at CHF 356.93 each, about CHF 19 billion, financed with debt",
     "Share capital reduction by cancellation of 53,309,000 bearer shares with a nominal value of CHF 1 each approved")
note("novartis", NO3, "Share repurchase: the purchase of 53,309,000 bearer shares from Novartis, about CHF 19 billion financed with debt, was completed on 6 December 2021; the shares are to be cancelled and no share count published so far leaves them out",
     "the 53,309,000 shares have now been repurchased by Roche", "The repurchased shares will be cancelled upon completion of the corresponding procedure.")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

# the themes, on the Finance Report and the release of each year's results. A theme that goes live while a vintage is in force is read on that vintage's documents.
SEARCH = {"CLOUD": (r"(?i)\bcloud", "cloud computing"), "ECOMMERCE": (r"(?i)\be-?commerce|\bamazon\b|\bonline (?:retail|pharmac|sale|shop)|mail-order", "online retail"),
          "STREAMING": (r"(?i)\bstreaming|cord[- ]cutt|linear (?:tv|television)", "streaming"), "ENERGY_TRANSITION": (r"(?i)energy transition|decarboni[sz]|stranded|fossil|low[- ]carbon", "the energy transition"),
          "EV": (r"(?i)electric (?:vehicle|car|mobility)|\be-mobility|battery[- ]electric", "electric vehicles"), "CRYPTO": (r"(?i)\bcrypto|\bbitcoin|\bblockchain|\bdigital currenc|decentrali[sz]ed finance", "cryptocurrencies")}
FROM_VINTAGE = {"EV": 2018, "CRYPTO": 2019}      # the vintages in force on 2020-01-01 and 2020-10-21
quote(Y18, "The Navify Tumor Board, a cloud-based software solution")
for y in YEARS:
    name = f"the Finance Report {y} and the release on the {y} results"
    for k, (pat, what) in SEARCH.items():
        if y < FROM_VINTAGE.get(k, 0):
            continue                                   # not live while this vintage is in force
        hits = [(f, m.start()) for f in (FR[y], YR[y]) for m in re.finditer(pat, text(f))]
        t = f"{name} nowhere name {what}"
        if (y, k) == (2018, "CLOUD"):
            assert len(hits) == 1 and hits[0][0] == Y18, hits
            t = f"{name} name the cloud only as where a Roche program for cancer care teams runs"
        else:
            assert not hits, (y, k, [(f, text(f)[max(0, i - 60):i + 60]) for f, i in hits])
        F["theme_reads"].append({"theme": k, "published": PUB[FR[y]], "source": SID[FR[y]], "applies": False, "text": t, "searched": pat})

# ══════════════════════════════════════════════════════════════════
# 7. The closes against the prices the company prints (daily closing prices of the bearer share)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f in FR.items():
    v = grab(f, r"Stock price of share b\) Opening" + r" [\d.]+" * 5 + r" High" + r" [\d.]+" * 4 + " # Low" + r" [\d.]+" * 4 + " # Year-end" + r" [\d.]+" * 4 + " #")
    c = [[PX[d] for d in DAYS if d < str(y)][-1]] + [PX[d] for d in DAYS if d[:4] == str(y)]      # the report's range counts the opening price, the last close of the year before
    have = [max(c), min(c), c[-1]]
    tol = [0.011, 0.011, 0.011]
    assert all(abs(a - b) < t for a, b, t in zip(v, have, tol)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v, "from_opening": True, "tolerance": tol}
F["price_basis_2018_2021"] = {"years": PB, "note": "each year's highest, lowest and last closing price of the bearer share as the finance reports print them, the opening price (the last close of the year before) counted; the series equals all twelve"}
F["release_dates_2018_2021"] = DATES
F["_doc_2018_2021"] = "2018-2021 appended by retro/generators/rho/gen_rho_2018.py (retro/README.md, 'RHO 2018-2021')."
for k in LISTS:                                    # every earlier fact stands unchanged, in its place
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
    new = [x["published"] for x in F[k][len(BASE[k]):]]
    assert new == sorted(new), (k, "not in date order")
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
out = dump({k: F[k] for k in [k for k in BASE] + list(NEW_KEYS)})
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_rho_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
