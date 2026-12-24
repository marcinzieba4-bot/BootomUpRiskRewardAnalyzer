#!/usr/bin/env python3
"""
Extend retro/facts/RHO.json (Roche Holding Ltd, SIX Swiss Exchange: RO, Swiss francs) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from the company's reports and releases.

    python3 retro/generators/rho/fetch_rho.py DIR
    python3 -I retro/generators/rho/gen_rho_2022.py DIR [--check]

The base is the committed 2008-2021 sheet; every fact of it is asserted unchanged. The EPS rule goes on: Core EPS with the amortisation of
intangible assets of the company's own table put back (the listed one-offs out, amortisation kept).
--check compares the output with the committed sheet (cut back to its base first).
The Finance Report 2023 is only on a server closed to this archive, so 2023 enters with the Finance Report 2024 and the dates between the two are refused.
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
FIRST, CUT, BASE_SOURCES = "2022-01-01", "2026-12-18", 126
BASE_SHA = "b84b109d81368f5843e922b7cc73a73e7a6be459913e9295285b898f7f980b92"
CHECKLIST = {}
_c = retro_tool.chart("RO.SW")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): _q["close"][i] for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None and _q["volume"][i]}      # a row without volume is no trade
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2021 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "unreached_prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2022_2026", "price_basis_2022_2026", "release_dates_2022_2026", "nonvoting_names")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2021 facts differ from the committed sheet"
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


N = r"(\(?[-–+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\)?|(?<= )[–-](?= ))"      # a figure: commas between thousands, a decimal point, brackets or a dash for a minus; a lone dash is nil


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
OWN, WWW, OTCM, RITZ = "the company's own server", "www.roche.com", "the company's file at OTC Markets", "the company's file at Ritzau"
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
    F["sources"][sid] = {"published": published, "filed": f"released {day}{' with the annual results' if f[:2] == 'fr' or f in ('i2024fy', 't2025fy') else ''}, {NEXT}", "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    return f


RESULTS = ("2022-02-03", "2022-04-25", "2022-07-21", "2022-10-18", "2023-02-02", "2023-04-26", "2023-07-27", "2023-10-19", "2024-02-01", "2024-04-24", "2024-07-25", "2024-10-23",
           "2025-01-30", "2025-04-24", "2025-07-24", "2025-10-23", "2026-01-29", "2026-04-23", "2026-07-23", "2026-10-22")
_rep = "{} Core results reconciled to IFRS, ten-year overview, dividend, share prices"
FR21 = source("fr2021", f"Roche Finance Report 2021 ({OWN})", _rep.format(2021), "2022-02-03", "the file was closed on 2 February 2022, published with the results")
Y21 = source("fy2021", f"Roche full-year 2021 release ({WWW})", "2022 outlook", "2022-02-03")
Q122 = source("q12022", f"Roche first-quarter 2022 sales release ({WWW})", "Q1 2022 sales growth, outlook", "2022-04-25")
H122 = source("h12022", f"Roche half-year 2022 release ({WWW})", "H1 2022 sales growth, outlook", "2022-07-21")
HY22 = source("hy2022", f"Roche Half-Year Report 2022 ({OWN})", "H1 2022 and H1 2021 Core results reconciled to IFRS", "2022-07-21", "the file was closed on 19 July 2022, published with the release")
S322 = source("9m2022", f"Roche nine-month 2022 sales release ({WWW})", "nine-month 2022 sales growth, outlook", "2022-10-18")
FR22 = source("fr2022", f"Roche Finance Report 2022 ({OWN})", _rep.format(2022), "2023-02-02", "the file was closed on 1 February 2023, published with the results")
Y22 = source("fy2022", f"Roche full-year 2022 release ({WWW})", "2023 outlook", "2023-02-02")
Q123 = source("q12023", f"Roche first-quarter 2023 sales release ({WWW})", "Q1 2023 sales growth, outlook", "2023-04-26")
H123 = source("h12023", f"Roche half-year 2023 release ({WWW})", "H1 2023 sales growth, outlook", "2023-07-27")
HY23 = source("hy2023", f"Roche Half-Year Report 2023 ({OWN})", "H1 2023 and H1 2022 Core results reconciled to IFRS", "2023-07-27",
              "this copy was saved in the afternoon of 27 July 2023, the results day; the release of the day prints the same sales, Core operating profit and Core EPS")
S323 = source("9m2023", f"Roche nine-month 2023 sales release ({WWW})", "nine-month 2023 sales growth, outlook", "2023-10-19")
TEL = source("telavant", f"Roche release on its agreement to buy Telavant ({WWW})", "Telavant price", "2023-10-23")
CAR = source("carmot", f"Roche release on its agreement to buy Carmot Therapeutics ({WWW})", "Carmot price and medicines", "2023-12-04")
LU1 = source("lumira1", f"Roche release on its agreement to buy parts of LumiraDx ({WWW})", "LumiraDx price", "2023-12-29")
Y23 = source("fy2023", f"Roche full-year 2023 release ({WWW})", "2023 dividend; no amortisation, so no EPS on this basis", "2024-02-01")
Q124 = source("q12024", f"Roche first-quarter 2024 sales release ({WWW})", "Q1 2024 sales growth, outlook", "2024-04-24")
H124 = source("h12024", f"Roche half-year 2024 release ({WWW})", "H1 2024 sales growth, outlook", "2024-07-25")
HY24 = source("hy2024", f"Roche Half-Year Report 2024 ({OTCM})", "H1 2024 and H1 2023 Core results reconciled to IFRS", "2024-07-25",
              "this copy was saved on 25 July 2024, the results day; the release of the day prints the same sales, Core operating profit and Core EPS")
S324 = source("9m2024", f"Roche nine-month 2024 sales release ({WWW})", "nine-month 2024 sales growth, outlook", "2024-10-23")
PO2 = source("poseida2", f"Roche release on the completed offer for Poseida Therapeutics ({WWW})", "Poseida shares accepted for payment", "2025-01-08")
FR24 = source("fr2024", "Roche Finance Report 2024 (the company's report, copy of East Money)", _rep.format("2024 and 2023"), "2025-01-30",
              "this copy was saved on 30 January 2025, the results day; the investor update of the day prints the same Core table for 2024; the address carries the date of its upload there, 19 May 2025")
Y24 = source("fy2024", f"Roche full-year 2024 release ({WWW})", "2025 outlook", "2025-01-30")
I24 = source("i2024fy", f"Roche investor update on the 2024 results ({OTCM})", "2024 Core results reconciled to IFRS, balance sheet", "2025-01-30", "the update is dated Basel, 30 January 2025")
ZEA = source("zealand", f"Roche release on its agreement with Zealand Pharma ({WWW})", "petrelintide payments", "2025-03-12")
USI = source("usinvest", f"Roche release on its investments in the United States ({WWW})", "size and term of the programme", "2025-04-22")
Q125 = source("q12025", f"Roche first-quarter 2025 sales release ({WWW})", "Q1 2025 sales growth, outlook", "2025-04-24")
CER = source("certificates", f"Roche release on its non-voting equity securities ({WWW})", "exchange for participation certificates, par value repaid on the bearer share", "2025-07-22")
H125 = source("h12025", f"Roche half-year 2025 release ({WWW})", "H1 2025 sales growth, outlook", "2025-07-24")
T1H25 = source("t2025h1", f"Roche appendix tables on the half-year 2025 results ({RITZ})", "H1 2025 Core results reconciled to IFRS", "2025-07-24", "attached to the release that Ritzau dates 24 July 2025")
BI1 = source("bio89a", f"Roche release on its agreement to buy 89bio ({WWW})", "89bio price", "2025-09-18")
S325 = source("9m2025", f"Roche nine-month 2025 sales release ({WWW})", "nine-month 2025 sales growth, outlook", "2025-10-23")
BI2 = source("bio89b", f"Roche release on the completed offer for 89bio ({WWW})", "89bio shares accepted for payment", "2025-10-30")
T25 = source("t2025fy", f"Roche appendix tables on the 2025 results ({RITZ})", "2025 Core results reconciled to IFRS, balance sheet, cash flows", "2026-01-29", "attached to the release that Ritzau dates 29 January 2026")
Y25 = source("fy2025", f"Roche full-year 2025 release ({WWW})", "2026 outlook", "2026-01-29")
AGM = source("agm2026", f"Roche release on its Annual General Meeting 2026 ({WWW})", "par value of the bearer share cut, exchange approved, new ticker symbol", "2026-03-10")
Q126 = source("q12026", f"Roche first-quarter 2026 sales release ({WWW})", "Q1 2026 sales growth, outlook", "2026-04-23")
PAI = source("pathai", f"Roche release on its agreement to buy PathAI ({WWW})", "PathAI price", "2026-05-07")
H126 = source("h12026", f"Roche half-year 2026 release ({WWW})", "H1 2026 sales growth, outlook", "2026-07-23")
T1H26 = source("t2026h1", f"Roche appendix tables on the half-year 2026 results ({RITZ})", "H1 2026 Core results reconciled to IFRS", "2026-07-23", "attached to the release that Ritzau dates 23 July 2026")
S326 = source("9m2026", f"Roche nine-month 2026 sales release ({WWW})", "nine-month 2026 sales growth, outlook", "2026-10-22")
quote(I24, "Basel, 30 January 2025")

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: Core EPS with the amortisation of intangible assets put back, from the company's reconciliation of each year
# ══════════════════════════════════════════════════════════════════
YEARS = (2021, 2022, 2024, 2025)                 # the vintages: no document on hand gives the table of 2023 before the Finance Report 2024
SALES = {int(y): x * 1000 for v in BASE["history_vintages"] for y, x in v["revenue_chf_b"].items()}
ov = {}
for f, y in ((FR21, 2021), (FR22, 2022), (FR24, 2024)):      # the ten-year overviews: seven years on the second page
    ov[y] = dict(zip(range(y - 6, y + 1), grab(f, " ".join(str(k) for k in range(y - 6, y + 1)) + " # # # # # # #")))
SALES.update({2021: ov[2021][2021], 2022: ov[2022][2022], 2023: ov[2024][2023], 2024: ov[2024][2024], 2025: grab(Y25, r"Group sales # 60,495 7 2")})
assert [SALES[y] for y in range(2021, 2026)] == [62801, 63281, 58716, 60495, 61516] and all(abs(SALES[y] - x) < 0.5 for v in ov.values() for y, x in v.items()), "an overview restates an older year"
CORE, CNT = {}, {}
for f, y in ((FR21, 2021), (FR22, 2022), (FR24, 2024)):
    CORE[y], CORE[y - 1] = grab(f, r"Core earnings per share \(diluted\) \(CHF\) # #")
    CNT[y], CNT[y - 1] = grab(f, r"calculate diluted earnings per share \(millions\) 29 # # (?=\S)")
assert CORE == {2020: 19.16, 2021: 19.81, 2022: 20.30, 2023: 18.57, 2024: 18.80} and CNT == {2020: 865, 2021: 860, 2022: 808, 2023: 804, 2024: 802}, (CORE, CNT)
# one row holds IFRS, global restructuring, intangibles amortisation, impairment, alliances, legal, pension plan settlements, two tax columns, core
ANCH = lambda y: rf"Core results reconciliation – {y} in millions of CHF"
TANCH = lambda y: rf"10\. Roche Group core results reconciliation – {y} in millions"      # the same table in the appendix of a release
row = lambda f, y, lab, n: grab(f, lab + " #" * n, 0, ANCH(y))
trow = lambda f, y, lab, n=10: grab(f, lab + " #" * n, 0, TANCH(y))
ROCHE = "––? Roche shareholders"
COLS, REC = 10, {}


def table_of(op, sh, sales, y, f):
    assert sales[0] == sales[-1] == SALES[y] and abs(sum(op[:-1]) - op[-1]) < 2.5 and abs(sum(sh[:-1]) - sh[-1]) < 2.5, (y, f, op, sh)
    v = {"core_op": op[-1], "amort_op": op[2], "core_net": sh[-1], "amort_net": sh[2], "ifrs_net": sh[0]}
    assert REC.setdefault(y, v) == v, (y, f, "a later report restates the table")


for (y, f) in ((2020, FR21), (2021, FR21), (2021, FR22), (2022, FR22), (2023, FR24), (2024, FR24)):
    table_of(*(row(f, y, lab, COLS) for lab in ("Operating profit", ROCHE, "Sales")), y, f)
for (y, f) in ((2024, I24), (2025, T25)):
    table_of(*(trow(f, f"Full Year {y}", lab) for lab in ("Operating profit", "Attributable to - Roche", "Sales")), y, f)
# 2025: no document on hand prints the count; the shareholders' net income over the EPS gives it, as reported and on the Core basis
SHARES = lambda net, eps: round(net / eps)
CORE[2025], REP25 = (trow(T25, "Full Year 2025", r"EPS - diluted \(CHF\)")[i] for i in (-1, 0))
CNT[2025] = SHARES(REC[2025]["ifrs_net"], REP25)
assert (CORE[2025], REP25, CNT[2025]) == (19.46, 16.04, 803) and CNT[2025] == SHARES(REC[2025]["core_net"], CORE[2025]) and SHARES(REC[2024]["core_net"], CORE[2024]) == CNT[2024]
kept = lambda core, amort, shares: round(core - amort / shares, 2)      # Core EPS with the amortisation of intangible assets put back
EPS = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_normalized"].items()}
assert EPS[2020] == 17.70 == kept(CORE[2020], REC[2020]["amort_net"], CNT[2020]), "the 2021 report's own table gives another 2020"
NEW = {y: kept(CORE[y], REC[y]["amort_net"], CNT[y]) for y in range(2021, 2026)}
assert NEW == {2021: 18.25, 2022: 19.25, 2023: 17.74, 2024: 17.90, 2025: 18.77}, NEW
EPS.update(NEW)
REP = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_reported"].items()}
for f, y in ((FR21, 2021), (FR22, 2022), (FR24, 2024)):
    d = grab(f, r"Diluted EPS \(CHF\) # #")
    assert REP.setdefault(y - 1, d[1]) == d[1], (y, d, "a year restated")
    REP[y] = d[0]
REP[2025] = REP25
assert [REP[y] for y in range(2021, 2026)] == [16.20, 15.37, 14.31, 10.31, 16.04], REP
SH = {int(y): x for v in BASE["history_vintages"] for y, x in v["shares_m"].items()}
SH.update({y: float(CNT[y]) for y in range(2021, 2026)})
for f, s in ((Y21, "Board proposes dividend increase to CHF 9.30."), (Y21, "Core EPS - diluted (CHF) 19.81 19.16 6 3"), (Y22, "Board proposes dividend increase to CHF 9.50."), (Y22, "Core EPS – diluted (CHF) 20.30 19.81 5 2"),
             (Y23, "Core EPS – diluted (CHF) 18.57 20.30 6 -9"), (Y24, "Core EPS – diluted (CHF) 18.80 18.57 7 1"), (Y24, "Board proposes dividend increase to CHF 9.70."),
             (Y25, "Core EPS – diluted (CHF) 19.46 18.80 11 4"), (Y25, "Board proposes a dividend increase to CHF 9.80 per share and non-voting equity security.")):
    quote(f, s)
assert not re.search(r"(?i)amortisation", text(Y23)), "the full-year 2023 release has the table after all"
# ── the accounts of the latest years ──
S2 = {y: [float(SALES[y]), float(SALES[y - 1])] for y in YEARS}
OP = {y: [float(REC[k]["core_op"] - REC[k]["amort_op"]) for k in (y, y - 1)] for y in YEARS}
assert OP == {2021: [20341, 19786], 2022: [21240, 20341], 2024: [20087, 18529], 2025: [21164, 20087]}, OP
NET = {y: REC[y]["core_net"] - REC[y]["amort_net"] for y in YEARS}
FR = {2021: FR21, 2022: FR22, 2024: FR24}
YR = {2021: Y21, 2022: Y22, 2024: Y24, 2025: Y25}
VD = {**FR, 2025: T25}                          # the document each vintage comes from: the release's own tables for 2025
PRE = {y: (row(FR[y], y, "Profit before taxes", COLS) if y in FR else trow(T25, "Full Year 2025", "Profit before taxes"))[0] for y in YEARS}
TAX = {y: (row(FR[y], y, "Income taxes", COLS) if y in FR else trow(T25, "Full Year 2025", "Income taxes"))[0] for y in YEARS}
CF = {y: grab(VD[y], r"Total cash flows from operating activities # #")[0] for y in YEARS}
CX = {y: [grab(VD[y], r"Purchase of property, plant and equipment # #")[0], grab(VD[y], r"Purchase of intangible assets # #")[0]] for y in YEARS}
DEBT = {y: grab(FR[y], r"Net debt # #")[0] for y in FR}
bal = [grab(T25, lab + " # # #") for lab in ("Long-term debt", "Short-term debt", "Marketable securities", "Cash and cash equivalents")]
assert sum(b[1] for b in bal) == DEBT[2024], "net debt is not debt less marketable securities and cash"      # the report's own definition, on 2024
DEBT[2025] = sum(b[0] for b in bal)
# 2024: the company's own update at OTC Markets prints the same statements, so its figures are the ones read; the copy of the Finance Report must equal them
own = {"PRE": trow(I24, "Full Year 2024", "Profit before taxes")[0], "TAX": trow(I24, "Full Year 2024", "Income taxes")[0], "CF": grab(I24, r"Total cash flows from operating activities # #")[0],
       "CX": [grab(I24, r"Purchase of property, plant and equipment # #")[0], grab(I24, r"Purchase of intangible assets # #")[0]],
       "DEBT": sum(grab(I24, lab + " # # #")[0] for lab in ("Long-term debt", "Short-term debt", "Marketable securities", "Cash and cash equivalents"))}
assert own == {"PRE": PRE[2024], "TAX": TAX[2024], "CF": CF[2024], "CX": CX[2024], "DEBT": DEBT[2024]}, ("the copy differs from the company's update", own)
PRE[2024], TAX[2024], CF[2024], CX[2024], DEBT[2024] = (own[k] for k in ("PRE", "TAX", "CF", "CX", "DEBT"))
assert (SALES[2024], CORE[2024]) == (grab(Y24, r"Group sales # 58,716 7 3"), grab(Y24, r"Core EPS – diluted \(CHF\) # 18.57 7 1")), "the copy differs from the release of 30 January 2025"
DIV = {2021: 9.3, 2022: 9.5, 2024: 9.7, 2025: 9.8}
for y in FR:
    assert grab(FR[y], r"Dividend per share \(CHF\) # ?a\) #")[0] == DIV[y], y
assert DIV[2024] == grab(Y24, r"Board proposes dividend increase to CHF #\."), "the copy differs from the release of 30 January 2025"
assert CF == {2021: 20976, 2022: 18415, 2024: 20094, 2025: 18852} and CX == {2021: [-3693, -856], 2022: [-3449, -1103], 2024: [-3529, -1480], 2025: [-3748, -2031]}, (CF, CX)
assert DEBT == {2021: -18167, 2022: -15584, 2024: -17337, 2025: -16160}, DEBT
DV = {y: [grab(YR[y], rf"{g} Division # [\d,]+ -?\d+ -?\d+") for g in ("Pharmaceuticals", "Diagnostics")] for y in YEARS}
assert all(sum(DV[y]) == SALES[y] for y in YEARS), DV
LC = {y: [float(re.sub(r"[+ ]", "", quote(FR[y], re.search(rf"\b{g} {y} ([+–] ?[\d.]+) [\d.]+", text(FR[y])).group(0)).split(f"{g} {y} ")[1].rsplit(" ", 1)[0]).replace("–", "-")) for g in ("Pharmaceuticals", "Diagnostics", "Group")] for y in FR}
LC[2025] = [grab(Y25, p) for p in (r"Pharmaceuticals Division 47,669 46,171 # 3", r"Diagnostics Division 13,847 14,324 # -3", r"Group sales 61,516 60,495 # 2")]      # whole percentages: the release has no decimal
assert LC == {2021: [3.1, 29.5, 9.3], 2022: [2.1, 2.5, 2.2], 2024: [8.2, 3.5, 7.0], 2025: [9, 2, 7]}, LC

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before
# ══════════════════════════════════════════════════════════════════
HR = r"Core results reconciliation – Six months ended 30 June {}(?: \(restated\) a\))? in millions of CHF"      # the 2023 report moves costs between lines of H1 2022: no total changes
RES = {f"FY {y}": {"sales": S2[y], "op": OP[y], "eps": [EPS[y], EPS[y - 1]], "shares_m": float(CNT[y])} for y in YEARS}
HALF, HT, HC = {}, {}, {}
for y, f in ((2022, HY22), (2023, HY23), (2024, HY24)):
    b = y - 1
    for k in (y, b):
        t = {lab: grab(f, pat + " #" * COLS, 0, HR.format(k)) for lab, pat in (("sales", "Sales"), ("op", "Operating profit"), ("net", ROCHE))}
        assert HT.setdefault(k, t) == t, (y, k, "a half-year restated")
    core, cnt = grab(f, r"Core earnings per share \(diluted\) \(CHF\) # #"), grab(f, r"calculate diluted earnings per share \(millions\) 14 # # (?=\S)")
    for i, k in enumerate((y, b)):
        assert HC.setdefault(k, (core[i], cnt[i])) == (core[i], cnt[i]), k
for y, f in ((2025, T1H25), (2026, T1H26)):      # the appendix gives its own half-year; the one before is in the last document
    HT[y] = {lab: trow(f, f"Half Year {y}", pat) for lab, pat in (("sales", "Sales"), ("op", "Operating profit"), ("net", "Attributable to - Roche"))}
    e = trow(f, f"Half Year {y}", r"EPS - diluted \(CHF\)")
    n = SHARES(HT[y]["net"][0], e[0])
    assert abs(HT[y]["net"][-1] / e[-1] - n) < 1, (y, n)
    HC[y] = (e[-1], float(n))
assert all(abs(sum(v[:-1]) - v[-1]) < 2.5 for t in HT.values() for v in t.values()), HT
assert HC == {2021: (10.56, 862), 2022: (11.76, 810), 2023: (10.10, 804), 2024: (10.23, 802), 2025: (11.08, 803), 2026: (10.85, 806)}, HC
for f, s in ((H123, "Group sales 29,779 32,295 -2 -8"), (H123, "Core operating profit 10,911 12,668 -6 -14"), (H123, "Core EPS – diluted (CHF) 10.10 11.76 -5 -14"), (H124, "Group sales 29,848 29,779 5 0"),
             (H124, "Core operating profit 11,293 10,911 11 4"), (H124, "Core EPS – diluted (CHF) 10.23 10.10 9 1"), (H125, "Core operating profit 12,010 11,293 11 6"), (H125, "Core EPS – diluted (CHF) 11.08 10.23 12 8"),
             (H126, "Core operating profit 11,856 12,010 10 -1"), (H126, "Core EPS – diluted (CHF) 10.85 11.08 9 -2")):      # the releases of the days print the same totals
    quote(f, s)
HE = {k: kept(HC[k][0], HT[k]["net"][2], HC[k][1]) for k in HT}
assert HE[2021] == 9.74 and HE == {2021: 9.74, 2022: 11.24, 2023: 9.68, 2024: 9.82, 2025: 10.72, 2026: 10.46}, HE
for y in range(2022, 2027):
    p = (y, y - 1)
    RES[f"H1 {y}"] = {"sales": [HT[k]["sales"][0] for k in p], "op": [HT[k]["op"][-1] - HT[k]["op"][2] for k in p], "eps": [HE[k] for k in p], "shares_m": float(HC[y][1]),
                      "core_op": [HT[k]["op"][-1] for k in p], "amortisation": [HT[k]["op"][2] for k in p], "core_eps": [HC[k][0] for k in p]}

# ══════════════════════════════════════════════════════════════════
# 4. The history vintages: the annual results of 2021, 2022, 2024 and 2025
# ══════════════════════════════════════════════════════════════════
for f in (*FR.values(), *YR.values(), T25):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "names the cycle")
QT = {2021: "continued strong demand for newly launched medicines more than offsets impact of biosimilars", 2022: "continued strong growth of newer medicines more than compensating for the impact of biosimilars",
      2024: "The fourth quarter was the third consecutive quarter of 9% sales growth", 2025: "driven by higher sales and efficiency gains"}
for y, s in QT.items():
    quote(YR[y], s)
WHY = {y: f"'{s}' (release on the {y} results); " + (f"the Finance Report {y} nowhere calls" if y in FR else "the release and its tables nowhere call") + " the business cyclical" for y, s in QT.items()}
for f in FR.values():
    quote(f, "has a majority shareholding in Chugai")
quote(Y25, "Chugai")
NORM = ("diluted EPS before the one-offs the company lists, amortisation kept, one figure for the share and the non-voting equity security: from 2009 Core EPS with the amortisation of intangible assets put back{}")


def actuals(fy):
    l, f1 = f"FY{fy % 100:02d}", lambda a: f"CHF {a:,.0f}M"
    (o, o0), (s, s0) = OP[fy], S2[fy]
    return {"prev_fy_op_margin": round(o / s * 100, 2), "prev_fy_op_margin_note": f"{l} core operating profit less the amortisation of intangible assets {f1(o)} / sales {f1(s)}",
            "prev_fy_rec_margin": round(NET[fy] / s * 100, 2), "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(o, o0), "prev_fy_eps_growth": pct(EPS[fy], EPS[fy - 1]),
            "tax_rate": round(-TAX[fy] / PRE[fy], 4), "tax_note": f"{l} income taxes {f1(-TAX[fy])} / profit before taxes {f1(PRE[fy])}",
            "fcf_label": l, "cf_b": round(CF[fy] / 1000, 4), "fcf_b": round((CF[fy] + sum(CX[fy])) / 1000, 4), "net_debt_b": -DEBT[fy] / 1000,
            "groups": [["Pharmaceuticals", DV[fy][0] / 1000, LC[fy][0]], ["Diagnostics", DV[fy][1] / 1000, LC[fy][1]]],
            "groups_basis": f"{l} sales by division, growth in local currencies (the company's 'constant exchange rates')"}


FROM = {y: next(k for k, v in BASE["sources"].items() if v["file"] == f"fr{max(y, 2013)}.txt") for y in range(2012, 2021)}      # the report each year comes from
FROM.update({2021: SID[FR21], 2022: SID[FR22], 2023: SID[FR24], 2024: SID[FR24], 2025: SID[T25]})
for fy in YEARS:
    f, ys = VD[fy], range(fy - 9, fy + 1)
    ids = [SID[f], SID[YR[fy]]] + ([SID[I24]] if fy == 2024 else [])
    F["history_vintages"].append({
        "published": PUB[f], "sources": list(dict.fromkeys([*ids, *(FROM[y] for y in reversed(ys))])), "company": "Roche Holding Ltd",
        "exchange": "SIX Swiss Exchange", "listed_symbol": "RO", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription medicines and diagnostics; Genentech fully owned, majority holding in Chugai, consolidated",
        "eps_normalized": {str(y): round(EPS[y], 4) for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_chf_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "Group sales as reported in each year" + (" (the report's ten-year overview)" if fy in FR else ""), "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DIV[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01",
        "normalization": NORM.format("; 2012 as restated for IAS 19 revised" if fy - 9 <= 2012 else "")})
F["unreached_prints"].append({"quarter": "Q4 2023", "published": PUB[Y23], "until": PUB[FR24], "what": "Core tables of the annual results 2023, with the amortisation that EPS on this basis needs,",
                              "evidence": "the release of 1 February 2024 gives Core EPS (CHF 18.57) and no amortisation; the Finance Report 2023 and the tables are only on assets.roche.com, closed to this archive"})

# ══════════════════════════════════════════════════════════════════
# 5. The prints: whole percentages in the releases, a decimal in the finance reports, for the months of the year so far
# ══════════════════════════════════════════════════════════════════
def table(f, total, prior):
    """The release's own table: Group, Pharmaceuticals, Diagnostics: sales, growth at constant exchange rates and in francs ('100.0' are shares of sales)"""
    out = []
    for lab, pr in zip((total, "Pharmaceuticals Division", "Diagnostics Division"), prior):
        out.append(grab(f, rf"{lab} # {pr}(?: \d+\.\d \d+\.\d)? ([+-]?\d+) ([+-]?\d+)(?= )".replace("([+-]?\\d+)", "#")))
    g, p, d = out
    assert abs(g[0] - p[0] - d[0]) < 1.5, (f, out)
    return [g[1], g[2], g[0] / 1000], p[1], d[1]


T = {"Q1 2022": table(Q122, "Group sales", ("14,930", "10,600", "4,330")), "Q2 2022": table(H122, "Group sales", ("30,713", "21,671", "9,042")), "Q3 2022": table(S322, "Group sales", ("46,684", "33,379", "13,305")),
     "Q1 2023": table(Q123, "Group", ("16,445", "11,159", "5,286")), "Q2 2023": table(H123, "Group sales", ("32,295", "22,347", "9,948")), "Q3 2023": table(S323, "Group", ("47,037", "33,189", "13,848")),
     "Q1 2024": table(Q124, "Group", ("15,322", "11,608", "3,714")), "Q2 2024": table(H124, "Group sales", ("29,779", "22,511", "7,268")), "Q3 2024": table(S324, "Group", ("44,053", "33,372", "10,681")),
     "Q1 2025": table(Q125, "Group", ("14,399", "10,921", "3,478")), "Q2 2025": table(H125, "Group sales", ("29,848", "22,637", "7,211")), "Q3 2025": table(S325, "Group", ("44,984", "34,257", "10,727")),
     "Q1 2026": table(Q126, "Group", ("15,440", "11,949", "3,491")), "Q2 2026": table(H126, "Group sales", ("30,944", "23,985", "6,959")), "Q3 2026": table(S326, "Group", ("45,862", "35,555", "10,307"))}
assert [[*x[0], *x[1:]] for x in T.values()] == [
    [11, 10, 16.445, 6, 24], [5, 5, 32.295, 3, 11], [2, 1, 47.037, 0, 6], [-3, -7, 15.322, 9, -28], [-2, -8, 29.779, 8, -23], [1, -6, 44.053, 9, -18], [2, -6, 14.399, 2, 2], [5, 0, 29.848, 5, 5],
    [6, 2, 44.984, 7, 5], [6, 7, 15.44, 8, 0], [7, 4, 30.944, 10, 0], [7, 2, 45.862, 9, 1], [6, -5, 14.722, 7, 3], [6, -2, 30.364, 6, 3], [6, 1, 46.493, 7, 4]], T
T.update({f"Q4 {y}": ([LC[y][2], pct(*S2[y]), S2[y][0] / 1000], LC[y][0], LC[y][1]) for y in YEARS})
SPAN = {1: "first quarter of", 2: "first half of", 3: "first nine months of", 4: "full year"}
WHAT = {1: "first-quarter sales", 2: "half-year results", 3: "nine-month sales", 4: "annual results"}
# quarter, source, other sources, results on hand (after the annual results 2023, whose table is not on hand, those of the half-year 2023)
P = [("Q4 2021", FR21, (Y21,), "FY 2021"), ("Q1 2022", Q122, (), "FY 2021"), ("Q2 2022", H122, (HY22,), "H1 2022"), ("Q3 2022", S322, (), "H1 2022"),
     ("Q4 2022", FR22, (Y22,), "FY 2022"), ("Q1 2023", Q123, (), "FY 2022"), ("Q2 2023", H123, (HY23,), "H1 2023"), ("Q3 2023", S323, (), "H1 2023"),
     ("Q1 2024", Q124, (), "H1 2023"), ("Q2 2024", H124, (HY24,), "H1 2024"), ("Q3 2024", S324, (), "H1 2024"),
     ("Q4 2024", FR24, (Y24, I24), "FY 2024"), ("Q1 2025", Q125, (), "FY 2024"), ("Q2 2025", H125, (T1H25,), "H1 2025"), ("Q3 2025", S325, (), "H1 2025"),
     ("Q4 2025", T25, (Y25,), "FY 2025"), ("Q1 2026", Q126, (), "FY 2025"), ("Q2 2026", H126, (T1H26,), "H1 2026"), ("Q3 2026", S326, (), "H1 2026")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NXT = {1: "Q2 {y} print (half-year results, July)", 2: "Q3 {y} print (nine-month sales, October)", 3: "Q4 {y} print (annual results, late January or early February)", 4: "Q1 {n} print (first-quarter sales, April)"}
for quarter, f, more, per in P:
    (lc, chf, sb), pha, dia = T[quarter]
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RES[per], PUB[f]
    span, what = f"{SPAN[qn]} {y}", WHAT[qn]
    mg = [r["op"][i] / r["sales"][i] * 100 for i in (0, 1)]
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": day, "source": SID[f], "also": [SID[x] for x in more], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"results": {k: x for k, x in r.items() if k != "shares_m"}}, "span": span, "sales_b": round(sb, 3), "sales_pct": chf, "lc_pct": lc,
        "pharma_pct": pha, "diag_pct": dia, "fwd_note": f"sales in local currencies {lc:+g}% in the {span}, as stated at constant exchange rates; {chf:+g}% in Swiss francs",
        "period": per, "results_new": qn in (2, 4), "op_margin": round(mg[0], 2), "op_margin_bp": round((mg[0] - mg[1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]), "shares_m": r["shares_m"], "next_print": NXT[qn].format(y=y, n=y + 1)})

# ══════════════════════════════════════════════════════════════════
# 6. Outlooks (words, or a target for Core EPS at constant exchange rates: no field), dividends, notes, theme readings
# ══════════════════════════════════════════════════════════════════
def guide(year, f, what, words, *parts):
    for s in parts:
        quote(f, s)
    F["guides"].append({"fy": year, "published": PUB[f], "source": SID[f], "doc": what, "words": words})


G22 = "stable sales or low-single-digit growth at constant exchange rates, with COVID-19 sales down by about CHF 2 billion to around CHF 5 billion; Core EPS to grow in the low- to mid-single digits, the share repurchase included"
S22 = "Sales are expected to be stable or grow in the low-single digits (at constant exchange rates). Core earnings per share are targeted to grow in the low- to mid-single digit range (at constant exchange rates), including the accretive effect of the {} share repurchase."
C22 = "Roche anticipates sales of COVID-19 medicines and diagnostics to decrease by approximately CHF 2 billion to around CHF 5 billion"
guide(2022, Y21, "release on the 2021 results", G22, S22.format("recent"), C22)
guide(2022, Q122, "first-quarter 2022 sales release", "confirmed: " + G22, S22.format("2021"), C22)
guide(2022, H122, "half-year 2022 release", "confirmed: " + G22, S22.format("2021"), C22)
guide(2022, S322, "nine-month 2022 sales release", "confirmed: stable sales or low-single-digit growth at constant exchange rates; Core EPS to grow in the low- to mid-single digits",
      "Roche expects stable sales or sales growth in the low-single-digit range (at constant exchange rates). Core earnings per share are targeted to grow in the low- to mid-single-digit range (at constant exchange rates).")
G23 = "sales to decline in the low single digits at constant exchange rates, as COVID-19 sales fall by about CHF {} billion, with {} growth without them; Core EPS to develop broadly in line with sales"
S23 = "Due to the sharp decline in sales of COVID-19 products of roughly CHF {} billion, Roche expects a decrease in Group sales in the low single digit range"
for f, what, w, n, g in ((Y22, "release on the 2022 results", "", "5", "solid"), (Q123, "first-quarter 2023 sales release", "confirmed: ", "5", "solid"), (H123, "half-year 2023 release", "confirmed: ", "5", "solid"),
                         (S323, "nine-month 2023 sales release", "confirmed: ", "4.5", "strong")):
    guide(2023, f, what, w + G23.format(n, g), S23.format(n), f"Roche anticipates {g}", "Core earnings per share are targeted to develop broadly in line with")
MID = "mid-single-digit sales growth at constant exchange rates; Core EPS to {}"
UP24 = "Roche expects an increase in Group sales in the mid single digit range"
for f, what, w in ((Y23, "release on the 2023 results", ""), (Q124, "first-quarter 2024 sales release", "confirmed: ")):
    guide(2024, f, what, w + MID.format("develop broadly in line with sales, leaving out the tax disputes resolved in 2023"), UP24, "Core earnings per share are targeted to develop broadly in line with sales growth")
for f, what, w in ((H124, "half-year 2024 release", "raised: "), (S324, "nine-month 2024 sales release", "confirmed: ")):
    guide(2024, f, what, w + MID.format("grow in the high single digits, leaving out the tax disputes resolved in 2023"), UP24, "Core earnings per share are targeted to grow in the high single digit range (CER)")
UP, HIGH = "expects an increase in Group sales in the mid single digit range (CER)", "Core earnings per share are targeted to develop in the high single digit range (CER)."
for y, f, what, w in ((2025, Y24, "release on the 2024 results", ""), (2025, Q125, "first-quarter 2025 sales release", "confirmed: "), (2025, H125, "half-year 2025 release", "confirmed: ")):
    guide(y, f, what, w + MID.format("grow in the high single digits"), UP, HIGH)
guide(2025, S325, "nine-month 2025 sales release", "earnings outlook raised: " + MID.format("grow in the high single to low double digits"), UP, "Core earnings per share are targeted to develop in the high single to low double digit range (CER).")
for f, what, w in ((Y25, "release on the 2025 results", ""), (Q126, "first-quarter 2026 sales release", "confirmed: "), (H126, "half-year 2026 release", "confirmed: "), (S326, "nine-month 2026 sales release", "confirmed: ")):
    guide(2026, f, what, w + MID.format("grow in the high single digits"), UP, HIGH)
quote(Y23, "Board proposes dividend increase to CHF 9.60")
F["dividends"] += [{"published": PUB[f], "source": SID[f], "annual": a, "note": f"the dividend for {y} the board proposed"} for y, f, a in ((2021, FR21, 9.3), (2022, FR22, 9.5), (2023, Y23, 9.6), (2024, FR24, 9.7), (2025, Y25, 9.8))]


def note(kind, f, en, *parts):
    for s in parts:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


note("results", FR21, "Results: the full year 2021, Core EPS (CHF 19.81) with amortisation put back; as reported diluted EPS was CHF 16.20 (16.52)", "Diluted EPS (CHF) 16.20 16.52 –2 +1")
note("results", HY22, "Results: the first half of 2022, Core EPS (CHF 11.76) with amortisation put back; as reported diluted EPS was CHF 10.54 (9.05)", "Diluted EPS (CHF) 10.54 9.05 +16 +16")
note("results", FR22, "Results: the full year 2022, Core EPS (CHF 20.30) with amortisation put back; as reported diluted EPS was CHF 15.37 (16.20) after impairments of intangible assets of CHF 2.8 billion in Pharmaceuticals", "Diluted EPS (CHF) 15.37 16.20 –5 –1",
     "recorded impairment charges to intangible assets of CHF 2.8 billion")
note("results", HY23, "Results: the first half of 2023, Core EPS (CHF 10.10) with amortisation put back; as reported diluted EPS was CHF 8.87 (10.54)", "Diluted EPS (CHF) 8.87 10.54 –16 –6")
note("results", FR24, "Results: the full year 2024, Core EPS (CHF 18.80) with amortisation put back; as reported diluted EPS was CHF 10.31 (14.31) after goodwill of CHF 3.2 billion written off at Flatiron Health and Spark Therapeutics",
     "Diluted EPS (CHF) 10.31 14.31 –28 –20", "the goodwill impairment of CHF 3.2 billion for Flatiron Health and Spark Therapeutics")
note("results", T1H25, "Results: the first half of 2025, Core EPS (CHF 11.08) with amortisation put back; as reported diluted EPS was CHF 9.23 (7.80)", "Diluted (CHF) 9.23")
quote(HY24, "Diluted EPS (CHF) 7.80 8.87 –12 –4")
note("results", T25, "Results: the full year 2025, Core EPS (CHF 19.46) with amortisation put back; as reported diluted EPS was CHF 16.04 (10.31, after the goodwill written off in 2024)", "Diluted (CHF) 16.04")
note("results", T1H26, "Results: the first half of 2026, Core EPS (CHF 10.85, -2% in francs and +9% at constant exchange rates) with amortisation put back; as reported diluted EPS was CHF 8.52 (9.23)", "Diluted (CHF) 8.52")
note("taxreform", FR24, "Taxes: tax disputes resolved in 2023 had lifted Core EPS that year; they took about 5 points off its growth in 2024",
     "The Core EPS growth included a negative impact of approximately 5 percentage points from the base effect of the resolution of tax disputes in 2023.")
note("biosimilars", FR21, "Biosimilars: sales of MabThera/Rituxan, Herceptin and Avastin fell by CHF 4.5 billion at constant exchange rates to CHF 8.3 billion in 2021; Roche expects to lose about CHF 2.5 billion to biosimilars in 2022",
     "Global sales of these three products fell by CHF 4.5 billion (CER) to CHF 8.3 billion")
quote(Y21, "sales losses to biosimilars in the current year to be roughly CHF 2.5 billion")
note("biosimilars", FR22, "Biosimilars: sales of MabThera/Rituxan, Herceptin and Avastin fell by CHF 1.9 billion at constant exchange rates in 2022, less than in the years before", "decreased by a combined CHF 1.9 billion (CER), as the impact of biosimilar competition continued, but at a lower rate than in previous years")
note("biosimilars", FR24, "Biosimilars and generics: sales of Avastin, Herceptin, MabThera/Rituxan, Esbriet, Lucentis and Actemra/RoActemra fell by CHF 1.0 billion at constant exchange rates in 2024",
     "decreased by a combined CHF 1.0 billion (CER), as the impact of biosimilar and generic competition continued")
note("covid", FR21, "COVID-19: tests for the virus brought CHF 4.7 billion of sales in 2021 (2.6); Roche expects its COVID-19 sales, medicines included, to fall by about CHF 2 billion to around CHF 5 billion in 2022", "were CHF 4.7 billion (2020: CHF 2.6 billion)")
note("covid", H122, "COVID-19: the portfolio brought CHF 3.1 billion of sales in the first half of 2022 (2.5); Roche says demand for the tests is likely to decrease", "generated sales of CHF 3.1 billion in the first six months of the year", "The demand for COVID-19 tests is likely to decrease")
note("covid", S322, "COVID-19: demand for tests for the virus declined sharply in the third quarter of 2022, to CHF 0.6 billion of sales (1.0)", "the demand for COVID-19 tests declined sharply in the third quarter of 2022 (CHF 0.6 billion versus CHF 1.0 billion in the same period last year)")
note("covid", FR22, "COVID-19: tests for the virus brought CHF 4.1 billion of sales in 2022 (4.7); Roche expects sales of COVID-19 products to fall by roughly CHF 5 billion in 2023", "sales of CHF 4.1 billion (2021: CHF 4.7 billion), a decline of 10% at CER")
note("covid", Q123, "COVID-19: sales of tests for the virus dropped to CHF 0.3 billion in the first quarter of 2023 (1.9)", "as sales of COVID-19 tests dropped to CHF 0.3 billion in the first quarter of 2023 from CHF 1.9 billion in the same period last year")
note("covid", H123, "COVID-19: tests for the virus brought CHF 0.4 billion of sales in the first half of 2023 (3.1)", "CHF 0.4 billion in the first half of 2023, compared to CHF 3.1 billion in the first half of 2022")
note("covid", S323, "COVID-19: without COVID-19 products Group sales grew 9% at constant exchange rates in the first nine months of 2023; Roche now expects those products to lose roughly CHF 4.5 billion of sales in the year", "Excluding COVID-19 products, Group sales grew by 9%.")
note("covid", FR24, "COVID-19: tests for the virus brought CHF 0.2 billion of sales in 2024; without COVID-19 products Diagnostics grew 8% at constant exchange rates", "which generated sales of CHF 0.2 billion in 2024, a fall of 73% at CER")
note("novartis", FR21, "Share repurchase: the 53.3 million bearer shares bought from Novartis on 6 December 2021 for CHF 19.0 billion are treasury shares at the end of 2021 and are to be cancelled early in 2022; net debt rose to CHF 18.2 billion",
     "The repurchased shares are reported as treasury shares as at 31 December 2021 and are scheduled to be cancelled in early 2022")
note("novartis", FR22, "Share repurchase: the 53.3 million bearer shares bought from Novartis in December 2021 were cancelled in February 2022 and the loan that paid for them was repaid by May 2022",
     "The CHF 19.0 billion bridge loan facility drawn in 2021 to finance the share repurchase was fully repaid by May 2022")
note("telavant", TEL, "Telavant: on 23 October 2023 Roche agreed to pay $7.1 billion, and $150 million at a near-term milestone, for the rights in the US and Japan to a medicine in trials for inflammatory bowel disease",
     "Roche will pay a purchase price of US$ 7.1 billion upfront and a near-term milestone payment of US$ 150 million")
note("telavant", FR24, "Telavant: bought on 14 December 2023 for $7.1 billion in cash; its medicine for inflammatory bowel disease is in trials", "On 14 December 2023 the Group acquired a 100% controlling interest in Telavant Holdings, Inc.",
     "The cash consideration paid at the acquisition date was USD 7.1 billion.")
note("carmot", CAR, "Carmot Therapeutics: on 4 December 2023 Roche agreed to buy the maker of obesity and diabetes medicines in trials for $2.7 billion at closing and up to $400 million in milestones",
     "to treat obesity in patients with and without diabetes", "Roche will pay a purchase price of USD 2.7 billion upfront and additional milestone payments of up to USD 400 million")
note("carmot", FR24, "Carmot Therapeutics: bought on 26 January 2024; its medicines for obesity and diabetes are in clinical trials", "On 26 January 2024 the Group completed the acquisition of Carmot Therapeutics, Inc.",
     "three clinical-stage product candidates to treat obesity and diabetes")
note("lumiradx", LU1, "LumiraDx: on 29 December 2023 Roche agreed to buy its technology for tests at the point of care for $295 million", "Roche will pay a purchase price of USD 295 million")
note("lumiradx", FR24, "LumiraDx: the technology for tests at the point of care was bought on 26 July 2024 for $0.4 billion", "On 26 July 2024 the Group completed the acquisition of selected subsidiaries of LumiraDx Limited", "The purchase consideration was USD 0.4 billion in cash.")
note("poseida", PO2, "Poseida Therapeutics: Roche accepted the shares tendered at $9.00 each, plus up to $4.00 in contingent payments, on 8 January 2025; the developer of cell therapies is bought", "has accepted for payment all shares validly tendered", "$9.00 per share in cash")
note("poseida", FR24, "Poseida Therapeutics: the developer of cell therapies was bought in January 2025 for about $1.0 billion, and up to $1.5 billion with milestones",
     "for a total transaction value of approximately USD 1.0 billion, which was paid in cash at closing in January 2025, and up to USD 1.5 billion in total including milestone payments")
note("zealand", ZEA, "Zealand Pharma: on 12 March 2025 Roche agreed to develop and sell its obesity medicine petrelintide together, for $1.65 billion in upfront payments and more on milestones", "Zealand Pharma will receive upfront cash payments of USD 1.65 billion")
note("usinvest", USI, "United States: on 22 April 2025 Roche announced investments of $50 billion there over five years, among them a plant for weight loss medicines", "it will invest USD 50 billion into the United States of America in the next five years",
     "to support Roche’s expanding portfolio of next generation weight loss medicines")
note("certificates", CER, "Capital structure: the board proposes to the general meeting of March 2026 to exchange the non-voting equity securities for participation certificates with the same economic rights, and to repay CHF 0.999 of par value on each bearer share", "holders of bearer shares will receive, by way of a repayment of nominal value, CHF 0.999 in cash per bearer share")
note("certificates", AGM, "Capital structure: the general meeting of 10 March 2026 approved the exchange of the non-voting equity securities for participation certificates, to trade as ROP from 17 March 2026, and the cut of each bearer share's par value from CHF 1.00 to CHF 0.001, repaid in cash beside the dividend",
     "a reduction of the nominal value of each bearer share from CHF 1.00 to CHF 0.001", "ticker symbol (“ROP”), which are different from those previously used for the Genussscheine", "39th consecutive dividend increase to CHF 9.80 per share")
note("bio89", BI1, "89bio: on 18 September 2025 Roche agreed to buy the developer of a liver disease medicine for $14.50 a share, about $2.4 billion, plus up to $6.00 a share on milestones", "US$14.50 per share in cash", "approximately US$2.4 billion at closing")
note("bio89", BI2, "89bio: Roche accepted the shares tendered at $14.50 each on 30 October 2025; the developer of a liver disease medicine is bought", "has accepted for payment all shares validly tendered", "$14.50 per share in cash")
note("pathai", PAI, "PathAI: on 7 May 2026 Roche agreed to buy the maker of software that reads tissue images for $750 million and up to $300 million on milestones", "Roche will pay a purchase price of USD 750 million upfront and additional milestone payments of up to USD 300 million")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])
F["nonvoting_names"] = [{"published": nxt("2026-03-16"), "source": SID[AGM], "symbol": "ROP", "text": "the participation certificate, without a vote, trades beside it as ROP"}]      # its first trading day
assert F["nonvoting_names"][0]["published"] == "2026-03-17"
quote(AGM, "The first trading day of the Participation Certificates is expected to be 17 March 2026.")

# the themes, on the documents of each vintage. A theme that goes live while a vintage is in force is read on that vintage's documents.
SEARCH = {"CLOUD": (r"(?i)\bcloud", "cloud computing"), "ECOMMERCE": (r"(?i)\be-?commerce|\bamazon\b|\bonline (?:retail|pharmac|sale|shop)|mail-order", "online retail"),
          "STREAMING": (r"(?i)\bstreaming|cord[- ]cutt|linear (?:tv|television)", "streaming"), "ENERGY_TRANSITION": (r"(?i)energy transition|decarboni[sz]|stranded|fossil|low[- ]carbon", "the energy transition"),
          "EV": (r"(?i)electric (?:vehicle|car|mobility)|\be-mobility|battery[- ]electric", "electric vehicles"), "CRYPTO": (r"(?i)\bcrypto|\bbitcoin|\bblockchain|\bdigital currenc|decentrali[sz]ed finance", "cryptocurrencies"),
          "GENAI": (r"(?i:artificial intelligence|\bgenerative|machine learning|large language)|\bAI\b", "artificial intelligence"),
          "GLP1": (r"(?i)\bGLP-?1|\bobes|\bincretin|weight[- ]loss|semaglutide", "obesity medicines")}
FROM_VINTAGE = {"GLP1": 2022}      # GENAI goes live on 2022-11-30 while the vintage of 2021 is in force, GLP1 on 2023-08-08 while that of 2022 is
SAID = {(2021, "CLOUD"): ("This cloud-based platform brings multiple capabilities together", Y21, "name the cloud only as where a Roche platform for laboratories runs"),
        (2024, "CLOUD"): ("areas such as cloud-based solutions and artificial intelligence projects", FR24, "name the cloud only as something Roche spends on"),
        (2024, "GENAI"): ("areas such as cloud-based solutions and artificial intelligence projects", FR24, "name artificial intelligence only as something Roche spends on, not as a rival to its medicines or tests"),
        (2024, "GLP1"): ("three clinical-stage product candidates to treat obesity and diabetes", FR24, "name obesity medicines only as medicines of Roche's own in trials, not as a threat to its sales"),
        (2025, "GLP1"): ("Roche announces positive phase II results for its dual GLP-1/GIP receptor agonist CT-388", Y25, "name obesity medicines only as medicines of Roche's own in trials, not as a threat to its sales")}
for y in YEARS:
    docs = (FR[y], YR[y]) + ((I24,) if y == 2024 else ()) if y in FR else (T25, Y25)
    name = f"the Finance Report {y} and the release on the {y} results" if y in FR else f"the release on the {y} results and its tables"
    for k, (pat, what) in SEARCH.items():
        if y < FROM_VINTAGE.get(k, 0):
            continue                                   # not live while this vintage is in force
        hits = [(f, m.start()) for f in docs for m in re.finditer(pat, text(f))]
        t = f"{name} nowhere name {what}"
        if (y, k) in SAID:
            q, f, words = SAID[y, k]
            assert hits, (y, k)
            quote(f, q)
            t = f"{name} {words}"
        else:
            assert not hits, (y, k, [(f, text(f)[max(0, i - 60):i + 60]) for f, i in hits])
        F["theme_reads"].append({"theme": k, "published": PUB[docs[0]], "source": SID[docs[0]], "applies": False, "text": t, "searched": pat})

# ══════════════════════════════════════════════════════════════════
# 7. The closes against the prices the company prints (daily closing prices of the bearer share)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f, last in ((2021, FR21, 2021), (2022, FR22, 2022), (2023, FR24, 2024), (2024, FR24, 2024)):
    t = grab(f, r"Stock price of share b\) Opening" + " #" * 5 + " High" + " #" * 5 + " Low" + " #" * 5 + " Year-end" + " #" * 5)
    v = [t[k * 5 + 4 - (last - y)] for k in (1, 2, 3)]
    c = [[PX[d] for d in DAYS if d < str(y)][-1]] + [PX[d] for d in DAYS if d[:4] == str(y)]      # the report's range counts the opening price, the last close of the year before
    have = [max(c), min(c), c[-1]]
    tol = [0.011, 0.011, 0.011]
    assert all(abs(a - b) < t for a, b, t in zip(v, have, tol)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v, "from_opening": True, "tolerance": tol}
F["price_basis_2022_2026"] = {"years": PB, "note": "each year's highest, lowest and last closing price of the bearer share as the finance reports print them, the opening price (the last close of the year before) counted; the series equals all twelve"}
F["release_dates_2022_2026"] = DATES
F["_doc_2022_2026"] = "2022-2026 appended by retro/generators/rho/gen_rho_2022.py (retro/README.md, 'RHO 2022-2026')."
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
with open(os.path.join(D, "checklist_rho_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
