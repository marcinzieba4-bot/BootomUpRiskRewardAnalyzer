#!/usr/bin/env python3
"""
Extend retro/facts/RHO.json (Roche Holding Ltd, SIX Swiss Exchange: RO, Swiss francs) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from the company's reports and releases.

    python3 retro/generators/rho/fetch_rho.py DIR
    python3 -I retro/generators/rho/gen_rho_2014.py DIR [--check]

The base is the committed 2008-2013 sheet; every fact of it is asserted unchanged. The EPS rule goes on: Core EPS with the amortisation of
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
FIRST, CUT, BASE_SOURCES = "2014-01-01", "2017-12-31", 54
BASE_SHA = "ee401a241788e325543cecc0677662708665c73ad08999597c6b4c8a4c227c6c"
CHECKLIST = {}
_c = retro_tool.chart("RO.SW")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): _q["close"][i] for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None and _q["volume"][i]}      # a row without volume is no trade
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2013 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "unreached_prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2014_2017", "price_basis_2014_2017", "release_dates_2014_2017")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2013 facts differ from the committed sheet"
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
OWN, WWW, WP, MP = "the company's own server", "www.roche.com", "reprinted by World Pharma News", "reprinted by Marktpuls"


def source(f, title, supports, day, filed=None, evidence=None, published=None):
    sid = f"RH{BASE_SOURCES + 1 + len(SID)}"
    published = published or day
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    F["sources"][sid] = {"published": published, "filed": filed or f"released {day}, {NEXT}", "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    if evidence:
        DATES[sid] = evidence
    return f


REP_OF = "released with the annual results of {}, whose release prints the same Core table"
FR13 = source("fr2013", f"Roche Finance Report 2013 ({OWN})", "2012 and 2013 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2014-01-30", f"released 2014-01-30 with the annual results, {NEXT}",
              "the file was closed on 30 January 2014; " + REP_OF.format("30 January 2014"))
Y13 = source("fy2013", f"Roche full-year 2013 release ({WP})", "2013 results", "2014-01-30", evidence="the company's own copy is dated Basel, 30 January 2014; the reprint is dated 31 January 2014")
T13 = source("r2013fy", f"Roche full-year 2013 release ({OWN})", "2014 outlook", "2014-01-30", evidence="dated Basel, 30 January 2014")
Q114 = source("q12014", f"Roche first-quarter 2014 sales release ({WP})", "Q1 2014 sales growth, outlook", "2014-04-15", evidence="the reprint's date and the company's own copy")
T114 = source("r2014q1", f"Roche first-quarter 2014 sales release ({OWN})", "Q1 2014 sales growth in francs and by division", "2014-04-15", evidence="dated Basel, 15 April 2014")
H114 = source("r2014h1", f"Roche half-year 2014 release ({OWN})", "H1 2014 sales growth, outlook", "2014-07-24", evidence="dated Basel, 24 July 2014")
I114 = source("i2014h1", f"Roche half-year 2014 investor update ({OWN})", "H1 2014 Core results reconciled to IFRS", "2014-07-24", evidence="the file was closed on 23 July 2014, published with the release")
IM1 = source("intermune1", f"Roche release on its agreement to buy InterMune ({WP})", "InterMune price", "2014-08-24", published=nxt("2014-08-24"), evidence="the company's own copy is dated Basel, 24 August 2014, a Sunday; the reprint 25 August 2014")
IM2 = source("intermune2", "Schedule TO amendment on the completed offer for InterMune (SEC)", "InterMune shares accepted for payment", "2014-09-29", f"filed with the SEC on 2014-09-29, {NEXT}", published=nxt("2014-09-29"))
S314 = source("9m2014", f"Roche nine-month 2014 sales release ({WP})", "nine-month 2014 sales growth", "2014-10-16", evidence="the company's own copy is dated Basel, 16 October 2014; the reprint 19 October 2014")
T314 = source("r20149m", f"Roche nine-month 2014 sales release ({OWN})", "nine-month 2014 sales growth in francs and by division, outlook", "2014-10-16", evidence="dated Basel, 16 October 2014")
FM1 = source("foundation1", f"Roche release on its agreement with Foundation Medicine ({WP})", "Foundation Medicine stake and price", "2015-01-12", published=nxt("2015-01-12"), evidence="the reprint's date and the company's own copy")
FR14 = source("fr2014", "Roche Finance Report 2014", "2014 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2015-01-28", f"released 2015-01-28 with the annual results, {NEXT}",
              "this copy was saved again in February 2016; " + REP_OF.format("28 January 2015"))
Y14 = source("fy2014", f"Roche full-year 2014 investor update ({MP})", "2015 outlook", "2015-01-28", evidence="the reprint is stamped 28 January 2015, 07:16")
T14 = source("r2014fy", f"Roche full-year 2014 release ({OWN})", "2014 Core results reconciled to IFRS, as first published", "2015-01-28", evidence="dated Basel, 28 January 2015")
FM2 = source("foundation2", "Schedule TO amendment on the completed offer for Foundation Medicine (SEC)", "Foundation Medicine shares accepted for payment", "2015-04-07", f"filed with the SEC on 2015-04-07, {NEXT}", published=nxt("2015-04-07"))
Q115 = source("q12015", f"Roche first-quarter 2015 sales release ({WP})", "Q1 2015 sales growth", "2015-04-22", evidence="the company's own copy is dated Basel, 22 April 2015; the reprint 23 April 2015")
T115 = source("r2015q1", f"Roche first-quarter 2015 sales release ({OWN})", "Q1 2015 sales growth in francs and by division, outlook", "2015-04-22", evidence="dated Basel, 22 April 2015")
H115 = source("h12015", f"Roche half-year 2015 release ({MP})", "H1 2015 sales growth, Core EPS, outlook", "2015-07-23", evidence="the reprint is stamped 23 July 2015, 07:00")
S315 = source("9m2015", f"Roche nine-month 2015 sales release ({WP})", "nine-month 2015 sales growth", "2015-10-22", evidence="the company's own copy is dated Basel, 22 October 2015; the reprint 26 October 2015")
T315 = source("r20159m", f"Roche nine-month 2015 sales release ({OWN})", "nine-month 2015 sales growth in francs and by division, outlook", "2015-10-22", evidence="dated Basel, 22 October 2015")
NET15 = source("network", f"Roche release on its manufacturing network ({WP})", "four sites to be left, jobs", "2015-11-12", published=nxt("2015-11-12"), evidence="the Finance Report 2015 and the company's own copy name 12 November 2015; the reprint is dated 18 November 2015")
FR15 = source("fr2015", "Roche Finance Report 2015", "2015 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2016-01-28", f"released 2016-01-28 with the annual results, {NEXT}",
              "this copy was saved again on 2 February 2016; " + REP_OF.format("28 January 2016"))
Y15 = source("fy2015", f"Roche full-year 2015 release ({WWW})", "2016 outlook", "2016-01-28", evidence="the page is dated January 28, 2016")
T15 = source("r2015fy", f"Roche full-year 2015 release ({OWN})", "2015 Core results reconciled to IFRS, as first published", "2016-01-28", evidence="dated Basel, 28 January 2016")
Q116 = source("q12016", f"Roche first-quarter 2016 sales release ({WWW})", "Q1 2016 sales growth, outlook", "2016-04-19", evidence="the page is dated April 19, 2016")
H116 = source("h12016", f"Roche half-year 2016 release ({WWW})", "H1 2016 sales growth, outlook", "2016-07-21", evidence="the page is dated July 21, 2016")
HY16 = source("hy2016", f"Roche Half-Year Report 2016 ({OWN})", "H1 2016 and H1 2015 Core results reconciled to IFRS", "2016-07-21", evidence="the file was closed on 19 July 2016, published with the release")
S316 = source("9m2016", f"Roche nine-month 2016 sales release ({WWW})", "nine-month 2016 sales growth, outlook", "2016-10-20", evidence="the page is dated October 20, 2016")
FR16 = source("fr2016", "Roche Finance Report 2016", "2016 Core results reconciled to IFRS, ten-year overview, dividend, share prices, patents", "2017-02-01", f"released 2017-02-01 with the annual results, {NEXT}",
              "the file was closed on 1 February 2017")
Y16 = source("fy2016", f"Roche full-year 2016 release ({WWW})", "2017 outlook", "2017-02-01", evidence="the page is dated February 1, 2017")
Q117 = source("q12017", f"Roche first-quarter 2017 sales release ({WWW})", "Q1 2017 sales growth, outlook", "2017-04-27", evidence="the page is dated April 27, 2017")
H117 = source("h12017", f"Roche half-year 2017 release ({WWW})", "H1 2017 sales growth, outlook", "2017-07-27", evidence="the page is dated July 27, 2017")
I117 = source("i2017h1", f"Roche half-year 2017 investor update ({OWN})", "H1 2017 Core results reconciled to IFRS", "2017-07-27", evidence="the file was closed on 26 July 2017, published with the release")
S317 = source("9m2017", f"Roche nine-month 2017 sales release ({WWW})", "nine-month 2017 sales growth, outlook", "2017-10-19", evidence="the page is dated October 19, 2017")
IGN = source("ignyta", f"Roche release on its agreement to buy Ignyta ({WP})", "Ignyta price", "2017-12-22", published=nxt("2017-12-22"), evidence="the reprint's date")
for f, s in ((Y13, "31 January 2014"), (T13, "Basel, 30 January 2014"), (Q114, "15 April 2014"), (T114, "Basel, 15 April 2014"), (H114, "Basel, 24 July 2014"), (IM1, "25 August 2014"),
             (IM2, "on September 29, 2014, Purchaser accepted for payment"), (S314, "19 October 2014"), (T314, "Basel, 16 October 2014"), (FM1, "12 January 2015"), (Y14, "28. Januar 2015 - 07:16"),
             (T14, "Basel, 28 January 2015"), (FM2, "on April 7, 2015, Purchaser accepted for payment"), (Q115, "23 April 2015"), (T115, "Basel, 22 April 2015"), (H115, "23. Juli 2015 - 07:00"),
             (S315, "26 October 2015"), (T315, "Basel, 22 October 2015"), (NET15, "18 November 2015"), (FR15, "On 12 November 2015 the Pharmaceuticals Division announced"), (Y15, "January 28, 2016"),
             (T15, "Basel, 28 January 2016"), (Q116, "April 19, 2016"), (H116, "July 21, 2016"), (S316, "October 20, 2016"), (Y16, "February 01, 2017"), (Q117, "April 27, 2017"), (H117, "July 27, 2017"),
             (S317, "October 19, 2017"), (IGN, "22 December 2017")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: Core EPS with the amortisation of intangible assets put back, from the company's reconciliation of each year
# ══════════════════════════════════════════════════════════════════
YEARS = (2013, 2014, 2015, 2016)
FR = {2013: FR13, 2014: FR14, 2015: FR15, 2016: FR16}
SALES = {int(y): x * 1000 for v in BASE["history_vintages"] for y, x in v["revenue_chf_b"].items()}
ov = {}
for y, e3 in ((2013, "9,566"), (2014, "11,404"), (2015, "14,436")):      # the ten-year overviews: three years on one page, seven on the next
    ov[y] = dict(zip(range(y - 9, y + 1), grab(FR[y], rf"Sales # # # EBITDA {e3}") + grab(FR[y], " ".join(str(k) for k in range(y - 6, y + 1)) + " # # # # # # #")))
ov[2016] = dict(zip(range(2007, 2017), grab(FR16, r"2010 2011 2012 2013 2014 2015 2016 Income statement in millions of CHF Sales # # # # # # # # # # EBITDA")))
SALES.update({y: ov[y][y] for y in YEARS})
assert [SALES[y] for y in YEARS] == [46780, 47462, 48145, 50576] and all(abs(SALES[y] - x) < 0.5 for v in ov.values() for y, x in v.items()), "an overview restates an older year"
CORE = {y: grab(FR[y], r"Core earnings per share \(diluted\) \(CHF\) # #") for y in YEARS}
CNT = {y: grab(FR[y], r"calculate diluted earnings per share \(millions\) 27 # # Core") for y in YEARS}
assert CORE == {2013: [14.27, 13.49], 2014: [14.29, 14.27], 2015: [13.49, 14.29], 2016: [14.53, 13.49]} and CNT == {2013: [863, 855], 2014: [863, 863], 2015: [862, 863], 2016: [860, 862]}, (CORE, CNT)
# one row holds IFRS, global restructuring, intangibles amortisation, impairment, alliances, legal, (major debt restructuring,) pension plan settlements, tax benefit, core
ANCH = lambda y: rf"Core results reconciliation – {y} in millions of CHF"
row = lambda f, y, lab, n: grab(f, lab + " #" * n, 0, ANCH(y))
ROCHE = "–– Roche shareholders"
COLS = {(2012, FR13): 9, (2013, FR13): 9, (2013, FR14): 9, (2014, FR14): 10, (2014, FR15): 9, (2015, FR15): 10, (2015, FR16): 10, (2016, FR16): 10}
REC = {}
for (y, f), n in COLS.items():
    op, sh, sales = row(f, y, "Operating profit", n), row(f, y, ROCHE, n), row(f, y, "Sales", n)
    assert sales[0] == sales[-1] == SALES[y] and abs(sum(op[:-1]) - op[-1]) < 1.5 and abs(sum(sh[:-1]) - sh[-1]) < 2.5, (y, f, op, sh)
    v = {"core_op": op[-1], "amort_op": op[2], "core_net": sh[-1], "amort_net": sh[2], "ifrs_net": sh[0]}
    assert REC.setdefault(y, v) == v, (y, f, "a later report restates the table")
# the releases of the results days print the same tables: two finance reports are copies saved later
for f, s in ((T13, "Operating profit 16,376 166 503 650 32 196 (19) - 17,904"), (T13, "EPS 12.93 0.19 0.39 0.60 0.03 0.17 (0.01) (0.03) 14.27"), (T13, "Roche shareholders 11,164 164 334 519 28 141 (12) (22) 12,316"),
             (T14, "Operating profit 14,090 655 706 1,908 62 215 - - 17,636"), (T14, "EPS 10.81 0.48 0.54 1.84 0.04 0.22 0.32 0.04 14.29"),
             (T15, "Operating profit 13,821 1,062 1,672 69 753 170 - (5) - 17,542"), (T15, "EPS - diluted 10.28 1.00 0.99 0.05 0.69 0.16 0.29 - 0.03 13.49")):
    quote(f, s)
kept = lambda core, amort, shares: round(core - amort / shares, 2)      # Core EPS with the amortisation of intangible assets put back
EPS = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_normalized"].items()}      # 2012 stands as restated on 21 March 2013
assert EPS[2012] == 13.08 and kept(CORE[2013][1], REC[2012]["amort_net"], CNT[2013][1]) == 13.08, "the 2013 report's own table gives another 2012"
NEW = {y: kept(CORE[y][0], REC[y]["amort_net"], CNT[y][0]) for y in YEARS}
assert NEW == {2013: 13.88, 2014: 13.75, 2015: 12.51, 2016: 13.49}, NEW
EPS.update(NEW)
REP = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_reported"].items()}
for y in YEARS:
    d = grab(FR[y], r"Diluted EPS \(CHF\) # #")
    assert d[1] == REP[y - 1], (y, d, "a year restated")
    REP[y] = d[0]
assert [REP[y] for y in YEARS] == [12.93, 10.81, 10.28, 11.13], REP
SH = {int(y): x for v in BASE["history_vintages"] for y, x in v["shares_m"].items()}
SH.update({y: CNT[y][0] for y in YEARS})
# ── the accounts of the latest years ──
S2 = {y: [float(SALES[y]), float(SALES[y - 1])] for y in YEARS}
OP = {y: [REC[k]["core_op"] - REC[k]["amort_op"] for k in (y, y - 1)] for y in YEARS}
assert OP == {2013: [17401, 16630], 2014: [16930, 17401], 2015: [15870, 16930], 2016: [16637, 15870]}, OP
NET = {y: REC[y]["core_net"] - REC[y]["amort_net"] for y in YEARS}
PRE = {y: row(FR[y], y, "Profit before taxes", COLS[y, FR[y]])[0] for y in YEARS}
TAX = {y: row(FR[y], y, "Income taxes", COLS[y, FR[y]])[0] for y in YEARS}
CF = {y: grab(FR[y], r"Total cash flows from operating activities # #")[0] for y in YEARS}
CX = {y: [grab(FR[y], r"Purchase of property, plant and equipment # #")[0], grab(FR[y], r"Purchase of intangible assets # #")[0]] for y in YEARS}
DEBT = {y: grab(FR[y], r"Net debt # #")[0] for y in YEARS}
DIV = {y: grab(FR[y], r"Dividend per share \(CHF\) 1\) # #")[0] for y in YEARS}
assert CF == {2013: 15772, 2014: 15930, 2015: 15251, 2016: 15001} and CX == {2013: [-2451, -403], 2014: [-2966, -368], 2015: [-3468, -642], 2016: [-4144, -1001]}, (CF, CX)
assert DEBT == {2013: -6708, 2014: -14011, 2015: -14080, 2016: -13248} and DIV == {2013: 7.8, 2014: 8.0, 2015: 8.1, 2016: 8.2}, (DEBT, DIV)
DV = {y: grab(FR[y], rf"Sales # # – {SALES[y]:,.0f}") for y in YEARS}
assert all(sum(DV[y]) == SALES[y] for y in YEARS), DV
LC = {y: [grab(FR[y], rf"{g} {y} # [\d.]+") for g in ("Pharmaceuticals", "Diagnostics", "Group")] for y in YEARS}
assert LC == {2013: [6.7, 4.3, 6.2], 2014: [4.5, 6.4, 4.9], 2015: [5.1, 5.9, 5.3], 2016: [3.3, 6.5, 4.0]}, LC

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before as public on its day
# ══════════════════════════════════════════════════════════════════
half = lambda core, amort, sales, eps, eps_amort, shares: {
    "sales": [float(x) for x in sales], "op": [a - b for a, b in zip(core, amort)], "eps": [round(a - b, 2) for a, b in zip(eps, eps_amort)], "shares_m": shares,
    "core_op": core, "amortisation": amort, "core_eps": eps}
h13 = next(p for p in BASE["prints"] if p["quarter"] == "Q2 2013")["raw"]["results"]      # H1 2013, from the Half-Year Report 2013
quote(I114, "Operating profit 8,152 274 242 580 3 159 - 9,410")
quote(I114, "EPS 6.41 0.24 0.19 0.57 0.00 0.16 0.00 7.57")
c14, o14, s14 = grab(H114, r"Core earnings per share – diluted # # \+7 0"), grab(H114, r"Core operating profit # # \+7 -1"), grab(H114, r"Group sales # # \+5 -1")
assert c14 == [7.57, 7.58] and o14 == [9410, 9488] and s14 == [22974, 23295] and (h13["core_eps"][0], h13["core_op"][0], h13["sales"][0]) == (c14[1], o14[1], s14[1]), (c14, o14, s14)
HR = r"Core results reconciliation – six months ended 30 June {} in millions of CHF"
r16 = {(lab, y): grab(HY16, f"{pat}" + " #" * 9, 0, HR.format(y)) for lab, pat in (("op", "Operating profit"), ("net", ROCHE)) for y in (2016, 2015)}
e16, n16 = grab(HY16, r"Core earnings per share \(diluted\) \(CHF\) # #"), grab(HY16, r"calculate diluted earnings per share \(millions\) 14 # # Core")
s16 = grab(HY16, r"Core results Sales # # \+6 \+5")
assert e16 == [7.74, 7.22] and n16 == [861, 862] and s16 == [25022, 23585], (e16, n16, s16)
assert [r16["op", y][i] for y in (2016, 2015) for i in (-1, 2)] == [9854, 896, 9236, 800] and [r16["net", y][2] for y in (2016, 2015)] == [590, 524], r16
quote(I117, "Operating profit 7,795 321 906 1,475 (197) (165) - 10,135")
quote(I117, "EPS - diluted 6.37 0.33 0.76 1.14 (0.23) (0.14) - 8.23")
e17, o17, s17 = grab(I117, r"Core EPS - diluted \(CHF\) # # \+6 \+6"), grab(I117, r"Core operating profit # # \+3 \+3"), grab(I117, r"Group sales # # \+5 \+5")
assert e17 == [8.23, 7.74] and o17 == [10135, 9854] and s17 == [26344, 25022], (e17, o17, s17)
RES = {**{f"FY {y}": {"sales": S2[y], "op": OP[y], "eps": [EPS[y], EPS[y - 1]], "shares_m": CNT[y][0]} for y in YEARS},
       "H1 2014": half(o14, [242.0, h13["amortisation"][0]], s14, c14, [0.19, round(h13["core_eps"][0] - h13["eps"][0], 2)], CNT[2013][0]),      # the update prints its own per-share column and no share count: the last one published stands
       "H1 2016": half([9854.0, 9236.0], [896.0, 800.0], s16, e16, [590 / n16[0], 524 / n16[1]], n16[0])}
RES["H1 2017"] = half(o17, [906.0, 896.0], s17, e17, [0.76, round(7.74 - RES["H1 2016"]["eps"][0], 2)], CNT[2016][0])
assert [RES[k]["eps"] for k in ("H1 2014", "H1 2016", "H1 2017")] == [[7.38, 7.39], [7.05, 6.61], [7.47, 7.05]], RES
# H1 2015: the release prints Core figures and no amortisation, and the Half-Year Report 2015 was not reached. The results stand at the full year 2014 until the annual results.
quote(H115, "7.22 7.57 +2 +7 -5 +1")
assert not re.search(r"(?i)intangibles amorti|reconciliation", text(H115)), "the half-year 2015 release has the table after all"

# ══════════════════════════════════════════════════════════════════
# 4. The history vintages: the four annual reports
# ══════════════════════════════════════════════════════════════════
YR = {2013: Y13, 2014: Y14, 2015: Y15, 2016: Y16}
for f in (*FR.values(), *YR.values()):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "names the cycle")
QT = {2013: "strong demand for Roche's biologic medicines", 2014: "solid growth in both divisions driven by our newly launched medicines and diagnostic tests",
      2015: "strong business results in both Pharmaceuticals and Diagnostics, driven by our newly launched medicines and diagnostic platforms", 2016: "we have again reached all our financial targets"}
for y, s in QT.items():
    quote(YR[y], s)
WHY = {y: f"'{s}' (release on the {y} results); the Finance Report {y} nowhere calls the business cyclical" for y, s in QT.items()}
quote(FR15, "The Group has majority shareholdings in Chugai and Foundation Medicine")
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


FROM = {2004: "RH5", 2005: "RH6", 2006: "RH9", 2007: "RH9", 2008: "RH12", 2009: "RH28", 2010: "RH28", 2011: "RH34", 2012: SID[FR13], 2013: SID[FR13], 2014: SID[FR14], 2015: SID[FR15], 2016: SID[FR16]}      # the report each year comes from
also = {2013: (T13,), 2014: (T14,), 2015: (T15,), 2016: ()}
for fy in YEARS:
    f, ys = FR[fy], range(fy - 9, fy + 1)
    F["history_vintages"].append({
        "published": PUB[f], "sources": list(dict.fromkeys([SID[f], SID[YR[fy]], *(SID[x] for x in also[fy]), *(FROM[y] for y in reversed(ys))])), "company": "Roche Holding Ltd",
        "exchange": "SIX Swiss Exchange", "listed_symbol": "RO", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription medicines and diagnostics; Genentech fully owned, " + ("majority holding in Chugai" if fy < 2015 else "majority holdings in Chugai and Foundation Medicine") + ", consolidated",
        "eps_normalized": {str(y): round(EPS[y], 4) for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_chf_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "Group sales as reported in each year (the report's ten-year overview)", "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DIV[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01",
        "normalization": NORM.format(f"{fy - 9}-2008 'continuing businesses before exceptional items', " if fy < 2016 else "2007 and 2008 'continuing businesses before exceptional items', ")})

# ══════════════════════════════════════════════════════════════════
# 5. The prints: whole percentages in the releases, a decimal in the annual reports, for the months of the year so far
# ══════════════════════════════════════════════════════════════════
def table(f, total, pharma, diag):
    """The release's own table: sales, the year before, growth at constant exchange rates and in francs"""
    g, p, d = grab(f, total), grab(f, pharma), grab(f, diag)
    return [g[-2], g[-1], g[0] / 1000], p, d


quote(Q114, "Group sales rose 5% in the first quarter")
a14 = table(T114, r"Group # 11,589 100 100 # #", r"Pharmaceuticals Division 9,040 9,170 79 79 # -1", r"Diagnostics Division 2,456 2,419 21 21 # \+2")
b14 = table(H114, r"Group sales # 23,295 # #", r"Pharmaceuticals Division 17,834 18,162 # -2", r"Diagnostics Division 5,140 5,133 # 0")
quote(S314, "34.8 billion Swiss francs, 5% higher at constant exchange rates and stable in Swiss francs")
c14 = table(T314, r"Group Sales # 34,867 100 100 # #", r"Pharmaceuticals Division 26,965 27,190 78 78 # -1", r"Diagnostics Division 7,792 7,677 22 22 # 1")
a15 = table(T115, r"Group Sales # 11,496 100 100 # #", r"Pharmaceuticals Division 9,322 9,040 79 79 # \+3", r"Diagnostics Division 2,511 2,456 21 21 # \+2")
b15 = table(H115, r"Group sales # 22,974 # #", r"Pharmaceuticals Division 18,350 17,834 # \+3", r"Diagnostics Division 5,235 5,140 # \+2")
quote(S315, "Sales of the Roche Group increased 6% to CHF 35.5 billion in the first nine months.")
c15 = table(T315, r"Group sales # 34,757 100 100 # #", r"Pharmaceuticals Division 27,690 26,965 78 78 # \+3", r"Diagnostics Division 7,835 7,792 22 22 # \+1")
a16 = table(Q116, r"Group Sales # 11,833 100 100 # #", r"Pharmaceuticals Division 9,800 9,322 79 79 # \+5", r"Diagnostics Division 2,614 2,511 21 21 # \+4")
b16 = [*grab(H116, r"Group sales increased by #% 1 at constant exchange rates, #% in Swiss francs"), 25.022], grab(H116, r"Pharmaceuticals Division sales up #%"), grab(H116, r"Diagnostics Division sales grew #%")
c16 = [*grab(S316, r"Group sales increase #% 1 at constant exchange rates, #% in Swiss francs"), grab(S316, r"Group sales increased 4% to CHF # billion")], grab(S316, r"Pharmaceuticals Division sales up #%"), grab(S316, r"Diagnostics Division sales grow #%")
SAME = r"Group sales increase #% 1 at constant exchange rates and in Swiss francs"
a17, c17 = (([grab(f, SAME)] * 2 + [grab(f, r"Group sales rose \d% to CHF # billion")], grab(f, r"Pharmaceuticals Division sales up #%"), grab(f, r"Diagnostics Division sales grow #%")) for f in (Q117, S317))
b17 = [grab(H117, SAME)] * 2 + [26.344], grab(H117, r"Pharmaceuticals Division sales up #%"), grab(H117, r"Diagnostics Division sales grow #%")
assert [[*x[0], *x[1:]] for x in (a14, b14, c14, a15, b15, c15, a16, b16, c16, a17, b17, c17)] == [
    [5, -1, 11.496, 4, 7], [5, -1, 22.974, 4, 6], [5, 0, 34.757, 4, 6], [5, 3, 11.833, 4, 6], [6, 3, 23.585, 5, 7], [6, 2, 35.525, 6, 6],
    [4, 5, 12.414, 4, 5], [5, 6, 25.022, 4, 6], [4, 6, 37.5, 4, 7], [4, 4, 12.9, 3, 6], [5, 5, 26.344, 5, 5], [5, 5, 39.4, 5, 5]]
fy = lambda y: ([LC[y][2], pct(*S2[y]), S2[y][0] / 1000], LC[y][0], LC[y][1])
# quarter, source, other sources, span, (growth in local currencies, in francs, sales in CHF bn), pharmaceuticals, diagnostics, results on hand, what
P = [("Q4 2013", FR13, (Y13, T13), "full year 2013", *fy(2013), "FY 2013", "annual results"),
     ("Q1 2014", Q114, (T114,), "first quarter of 2014", *a14, "FY 2013", "first-quarter sales"),
     ("Q2 2014", H114, (I114,), "first half of 2014", *b14, "H1 2014", "half-year results"),
     ("Q3 2014", S314, (T314,), "first nine months of 2014", *c14, "H1 2014", "nine-month sales"),
     ("Q4 2014", FR14, (Y14, T14), "full year 2014", *fy(2014), "FY 2014", "annual results"),
     ("Q1 2015", Q115, (T115,), "first quarter of 2015", *a15, "FY 2014", "first-quarter sales"),
     ("Q2 2015", H115, (), "first half of 2015", *b15, "FY 2014", "half-year sales and Core results"),
     ("Q3 2015", S315, (T315,), "first nine months of 2015", *c15, "FY 2014", "nine-month sales"),
     ("Q4 2015", FR15, (Y15, T15), "full year 2015", *fy(2015), "FY 2015", "annual results"),
     ("Q1 2016", Q116, (), "first quarter of 2016", *a16, "FY 2015", "first-quarter sales"),
     ("Q2 2016", H116, (HY16,), "first half of 2016", *b16, "H1 2016", "half-year results"),
     ("Q3 2016", S316, (), "first nine months of 2016", *c16, "H1 2016", "nine-month sales"),
     ("Q4 2016", FR16, (Y16,), "full year 2016", *fy(2016), "FY 2016", "annual results"),
     ("Q1 2017", Q117, (), "first quarter of 2017", *a17, "FY 2016", "first-quarter sales"),
     ("Q2 2017", H117, (I117,), "first half of 2017", *b17, "H1 2017", "half-year results"),
     ("Q3 2017", S317, (), "first nine months of 2017", *c17, "H1 2017", "nine-month sales")]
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


LOW, MID = "low- to mid-single-digit sales growth at constant exchange rates; Core EPS to grow ahead of sales", "mid-single-digit sales growth at constant exchange rates; Core EPS to grow ahead of sales"
XF = " (without the 2014 gain on the filgrastim rights)"
guide(2014, T13, "release on the 2013 results", LOW, "In 2014, Roche expects low- to mid-single digit growth in Group sales at constant exchange rates. Core EPS is targeted to grow (at CER) ahead of sales.")
guide(2014, Q114, "first-quarter 2014 sales release", "confirmed: " + LOW, "In 2014, Roche expects low-to mid-single digit growth in Group sales at constant exchange rates. Core EPS is targeted to grow ahead of sales.")
for f, what in ((H114, "half-year 2014 release"), (T314, "nine-month 2014 sales release")):
    guide(2014, f, what, "confirmed: " + LOW, "Roche expects low- to mid-single digit growth in Group sales at constant exchange rates. Core EPS is targeted to grow ahead of sales.")
guide(2015, Y14, "investor update on the 2014 results", LOW + XF, "In 2015, Roche expects sales to grow low- to mid-single digit, at constant exchange rates. Core earnings per share are targeted to grow ahead of sales at constant exchange rates(6).",
      "This outlook excludes the benefit of 428m Swiss francs related to the divestment of filgrastim rights in 2014.")
guide(2015, T115, "first-quarter 2015 sales release", "confirmed: " + LOW + XF, "Full-year outlook confirmed", "earnings per share are targeted to grow ahead of sales at constant exchange rates")
guide(2015, H115, "half-year 2015 release", "confirmed: " + LOW + XF, "Roche continues to expect sales to grow low- to mid-single digit at constant exchange rates in 2015.")
guide(2015, T315, "nine-month 2015 sales release", "raised: " + MID, "Raised outlook for 2015", "in the mid-single digit range, at constant exchange rates. Core earnings per share are targeted to grow ahead")
guide(2016, Y15, "release on the 2015 results", LOW, "In 2016, Roche expects sales to grow low- to mid-single digit, at constant exchange rates. Core earnings per share are targeted to grow ahead of sales at constant exchange rates.")
for f, what, s in ((Q116, "first-quarter 2016 sales release", "In 2016, Roche expects sales to grow low- to mid-single digit at constant exchange rates."), (H116, "half-year 2016 release", "Roche continues to expect sales to grow low- to mid-single digit at constant exchange rates in 2016."),
                   (S316, "nine-month 2016 sales release", "Roche expects sales to grow low- to mid-single digit at constant exchange rates in 2016.")):
    guide(2016, f, what, "confirmed: " + LOW, s, "Core earnings per share are targeted to grow ahead of sales at constant exchange rates.")
IN = "Core earnings per share are targeted to grow broadly in line with sales, at constant exchange rates."
guide(2017, Y16, "release on the 2016 results", "low- to mid-single-digit sales growth at constant exchange rates; Core EPS to grow broadly in line with sales", "In 2017, Roche expects sales to grow low- to mid-single digit, at constant exchange rates. " + IN)
guide(2017, Q117, "first-quarter 2017 sales release", "confirmed: low- to mid-single-digit sales growth at constant exchange rates; Core EPS to grow broadly in line with sales", "In 2017, Roche expects sales to grow low- to mid-single digit, at constant exchange rates. " + IN)
guide(2017, H117, "half-year 2017 release", "raised: mid-single-digit sales growth at constant exchange rates; Core EPS to grow broadly in line with sales", "In 2017, Roche now expects sales to grow mid-single digit, at constant exchange rates. " + IN)
guide(2017, S317, "nine-month 2017 sales release", "confirmed: mid-single-digit sales growth at constant exchange rates; Core EPS to grow broadly in line with sales", "In 2017, Roche expects sales to grow mid-single digit, at constant exchange rates. " + IN)
F["dividends"] += [{"published": PUB[FR[y]], "source": SID[FR[y]], "annual": DIV[y], "note": f"the dividend for {y} the board proposed"} for y in YEARS]


def note(kind, f, en, *parts):
    for s in parts:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


note("results", FR13, "Results: the full year 2013, Core EPS (CHF 14.27) with amortisation put back; as reported diluted EPS was CHF 12.93 (11.03)", "Diluted EPS (CHF) 12.93 11.03 +17 +22")
note("results", I114, "Results: the first half of 2014, Core EPS (CHF 7.57) with amortisation put back; as reported diluted EPS was CHF 6.41 (6.88) after impairments of CHF 0.6 billion", "Diluted (CHF) 6.41")
note("results", FR14, "Results: the full year 2014, Core EPS (CHF 14.29) with amortisation put back; as reported diluted EPS was CHF 10.81 (12.93) after impairments of CHF 1.9 billion. "
     "A gain of CHF 428 million on selling the filgrastim rights stays in, as the company leaves it in Core EPS", "Diluted EPS (CHF) 10.81 12.93 –16 –11", "Impairment charges of 1.9 billion Swiss francs were recorded for goodwill and intangible assets, mainly in the Tissue Diagnostics business.",
     "divestment gain of 428 million Swiss francs from the sale of the filgrastim franchise rights back to Amgen")
note("results", H115, "Results: they stand at the full year 2014. The half-year 2015 release gives Core EPS (CHF 7.22, was 7.57) but no amortisation, so EPS on this basis is not known for the half",
     "Core EPD-diluted (CHF) excl. filgrastim 2 7.22 7.57")
note("results", FR15, "Results: the full year 2015, Core EPS (CHF 13.49) with amortisation put back, which rose to CHF 1.7 billion with InterMune; as reported diluted EPS was CHF 10.28 (10.81)", "Diluted EPS (CHF) 10.28 10.81 –5 +7", "CHF 1.7 billion for the amortisation of intangible assets")
note("results", HY16, "Results: the first half of 2016, Core EPS (CHF 7.74) with amortisation put back; as reported diluted EPS was CHF 6.24 (5.98)", "Diluted EPS (CHF) 6.24 5.98 +4 +3")
note("results", FR16, "Results: the full year 2016, Core EPS (CHF 14.53) with amortisation put back; as reported diluted EPS was CHF 11.13 (10.28). Income of CHF 426 million from changes to the Swiss pension plans stays in, "
     "as the company leaves it in Core EPS", "Diluted EPS (CHF) 11.13 10.28 +8 +5", "In 2016 there was a significant income item in the core results of CHF 426 million from changes to the Group’s pension plans")
note("results", I117, "Results: the first half of 2017, Core EPS (CHF 8.23) with amortisation put back; as reported diluted EPS was CHF 6.37 (6.24) after impairments of CHF 1.5 billion", "Diluted (CHF) 6.37")
note("genentech", FR13, "Genentech: fully owned since March 2009; 67% of the debt raised for it had been repaid by the end of 2013, when net debt was CHF 6.7 billion", "Of the debt raised in early 2009, 67% had already been repaid by 31 December 2013.",
     "Net debt position improved by 3.9 billion Swiss francs to 6.7 billion Swiss francs.")
note("genentech", FR14, "Genentech: fully owned since March 2009; 74% of the debt raised for it had been repaid by the end of 2014", "Of the debt raised in early 2009, 74% had been repaid by 31 December 2014.")
note("ventana", H114, "Ventana: bought in February 2008, the Tissue Diagnostics business of Diagnostics; the first half of 2014 holds impairments of CHF 414 million on it",
     "impairment charges of 414 million Swiss francs related to intangible assets in Tissue Diagnostics")
note("tamiflu", FR14, "Tamiflu: sales rose 54% in 2014 on a severe influenza season in the US", "Tamiflu sales increased 54% mainly due to a severe influenza season in the US.")
note("tamiflu", FR15, "Tamiflu: sales fell in 2015 on a mild influenza season", "Tamiflu sales fell due to a relatively mild influenza season.")
note("tamiflu", FR16, "Tamiflu: sales fell 14% in 2016 on a weaker influenza season", "Tamiflu sales declined by 14% due to a weaker influenza season.")
note("tamiflu", Q117, "Tamiflu: sales fell in the first quarter of 2017 as generics compete", "Sales of Tamiflu declined due to competition from generics.")
note("programme", NET15, "Manufacturing: on 12 November 2015 Roche announced it would leave four sites that make small-molecule medicines", "Roche plans to exit four manufacturing sites in Clarecastle, Ireland; Leganes, Spain; Segrate, Italy; and Florence, United States.")
note("intermune", IM1, "InterMune: on 24 August 2014 Roche agreed to buy the maker of the lung medicine Esbriet for $74.00 a share, $8.3 billion in cash", "at a price of US$ 74.00 per share in an all-cash transaction", "total transaction value of US$ 8.3 billion")
note("intermune", IM2, "InterMune: Roche accepted the shares tendered at $74.00 each on 29 September 2014; the maker of the lung medicine Esbriet is bought", "All conditions to the Offer having been satisfied or waived, on September 29, 2014")
note("intermune", FR14, "InterMune: bought in September 2014; paying for it raised net debt by CHF 7.3 billion to CHF 14.0 billion at the end of 2014", "Net debt increased by 7.3 billion Swiss francs to 14.0 billion Swiss francs, mainly due to the InterMune acquisition.")
note("intermune", FR15, "InterMune: bought in September 2014; its medicine Esbriet is amortised over the years to come (CHF 6.8 billion left at the end of 2015); net debt was CHF 14.1 billion", "InterMune acquisition Roche Pharmaceuticals 6,779 6 years", "Net debt (14,080) (14,011)")
note("intermune", FR16, "InterMune: bought in September 2014; CHF 5.8 billion of its medicine Esbriet was left to amortise at the end of 2016; net debt was CHF 13.2 billion", "InterMune acquisition Roche Pharmaceuticals 5,767 5 years", "Net debt (13,248) (14,080)")
note("foundation", FM1, "Foundation Medicine: on 12 January 2015 Roche agreed to take a majority of the cancer genome testing company at $50 a share", "a minimum of 52.4% and a maximum of 56.3% of FMI on a fully diluted basis", "tender offer at a per share price of USD 50")
note("foundation", FM2, "Foundation Medicine: Roche accepted 15.6 million shares tendered at $50 on 7 April 2015 and holds a majority", "Purchaser accepted for payment 15,604,288 Shares")
note("foundation", FR15, "Foundation Medicine: a 61.3% holding since 7 April 2015, bought for $1.0 billion", "acquired a 61.3% controlling interest in Foundation Medicine", "for USD 1.0 billion")
note("biosimilars", FR16, "Biosimilars: the Finance Report 2016 says the first copies of the biologic medicines whose EU patents have expired, Herceptin among them, could come to market in Europe from 2017 on, and that the US patents of MabThera/Rituxan begin to expire around mid-2018",
     "the Group currently anticipates that first biosimilar versions of these biologic medicines could come to market in Europe", "MabThera/Rituxan: from around mid-2018 in the US.", "ceptin in the EU have expired.")
note("ignyta", IGN, "Ignyta: on 22 December 2017 Roche agreed to buy the cancer medicine developer for $27.00 a share, $1.7 billion in cash", "at a price of US$ 27.00 per share in an all-cash transaction", "total transaction value of US$ 1.7 billion")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

# the themes, on the Finance Report and the release of each year's results. A theme that goes live while a vintage is in force is read on that vintage's documents.
SEARCH = {"CLOUD": (r"(?i)\bcloud", "cloud computing"), "ECOMMERCE": (r"(?i)\be-?commerce|\bamazon\b|\bonline (?:retail|pharmac|sale|shop)|mail-order", "online retail"),
          "STREAMING": (r"(?i)\bstreaming|cord[- ]cutt|linear (?:tv|television)", "streaming"), "ENERGY_TRANSITION": (r"(?i)energy transition|decarboni[sz]|stranded|fossil|low[- ]carbon", "the energy transition")}
METER = "blood glucose meter with connectivity to smartphones, mobile applications and cloud"
quote(Y14, METER)
for y in YEARS:
    name = f"the Finance Report {y} and the release on the {y} results"
    for k, (pat, what) in SEARCH.items():
        if y == 2013 and k in ("STREAMING", "ENERGY_TRANSITION"):
            continue                                   # not live while the vintage of 2013 is in force
        hits = [(f, m.start()) for f in (FR[y], YR[y]) for m in re.finditer(pat, text(f))]
        t = f"{name} nowhere name {what}"
        if (y, k) == (2014, "CLOUD"):
            assert len(hits) == 1 and hits[0][0] == Y14, hits
            t = f"{name} name the cloud only as something a blood glucose meter connects to"
        else:
            assert not hits, (y, k, [(f, text(f)[max(0, i - 60):i + 60]) for f, i in hits])
        F["theme_reads"].append({"theme": k, "published": PUB[FR[y]], "source": SID[FR[y]], "applies": False, "text": t, "searched": pat})

# ══════════════════════════════════════════════════════════════════
# 7. The closes against the prices the company prints (daily closing prices of the bearer share)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f in FR.items():
    v = grab(f, r"Stock price of share b\) Opening" + r" [\d.]+" * 5 + r" High" + r" [\d.]+" * 4 + " # Low" + r" [\d.]+" * 4 + " # Year-end" + r" [\d.]+" * 4 + " #")
    c = [[PX[d] for d in DAYS if d < str(y)][-1]] + [PX[d] for d in DAYS if d[:4] == str(y)]      # from 2013 the report's range counts the opening price, the last close of the year before
    have = [max(c), min(c), c[-1]]
    tol = [0.011, 1.11 if y == 2016 else 0.011, 0.011]      # the known difference: the report's low of 2016 is CHF 223.50, the series' CHF 224.60 (2 December)
    assert all(abs(a - b) < t for a, b, t in zip(v, have, tol)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v, "from_opening": True, "tolerance": tol}
F["price_basis_2014_2017"] = {"years": PB, "note": "each year's highest, lowest and last closing price of the bearer share as the finance reports print them, the opening price (the last close of the year before) counted: it is the low of 2013 and the high of 2016; the series equals eleven of the twelve; the low of 2016 is CHF 223.50 in the report and 224.60 (2 December) in the series"}
F["release_dates_2014_2017"] = DATES
F["_doc_2014_2017"] = "2014-2017 appended by retro/generators/rho/gen_rho_2014.py (retro/README.md, 'RHO 2014-2017')."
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
with open(os.path.join(D, "checklist_rho_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
