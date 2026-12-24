#!/usr/bin/env python3
"""
Generate retro/facts/SU.json (Schneider Electric SA, Euronext Paris: SU) for 2008-2009 from the documents' converted text.

    python3 retro/generators/su/fetch_su.py DIR
    python3 -I retro/generators/su/gen_su.py DIR [--check]

Schneider Electric files nothing with the SEC: fetch_su.py lists every document with its exact URL. Every figure is read from its own labelled
row, every rate is computed, every quoted French sentence is asserted present in its own document with an English rendering beside it (marked as
a translation), and DIR/checklist_su.json is written for verbatim.py. A document without an hour counts from the next Paris trading day; the
builder refuses a same-day print whose release before that day's close is not recorded.
--check compares the output with the committed fact sheet. Later ranges append to this sheet, so keep it byte-stable.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SU.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_su import PAGES, URLS  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
if "--out" in sys.argv:                            # gen_su_2010.py regenerates this range as its base
    OUT = sys.argv[sys.argv.index("--out") + 1]
CHECKLIST, SOURCES = {}, {}
RIGHTS_DAY, RIGHTS_FACTOR = "2007-03-12", 1.012041      # the March 2007 rights issue as the price series carries it, unlisted (section 7)
_c = retro_tool.chart("SU.PA")
_off = _c["meta"]["gmtoffset"]
_day = lambda t: dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
_later = math.prod(v["numerator"] / v["denominator"] for v in _c["events"]["splits"].values() if _day(v["date"]) > "2009-12-31")
PX = {_day(t): tuple(_q[k][i] * _later * (RIGHTS_FACTOR if _day(t) < RIGHTS_DAY else 1) for k in ("high", "low", "close"))
      for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

norm = lambda s: re.sub(r"\s+", " ", s).strip()
_TXT, _FLAT = {}, {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = fh.read()
    return _TXT[f]


def flat(f):
    """the document on one line, with a bar between table cells (two or more blanks apart) and between lines"""
    if f not in _FLAT:
        t = "\n".join(l.strip() for l in text(f).replace("\xa0", " ").split("\n") if l.strip())
        _FLAT[f] = re.sub(r"[ \t]{2,}|\t|\s*\n\s*", " | ", t)
    return _FLAT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert norm(s) in norm(text(f)), (f, s[:160])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if norm(s) not in lst:
        lst.append(norm(s))
    return s


NUM = r"(\(?[+\-–]?\s?\d{1,3}(?: ?\d{3})*(?:[,.]\d+)?\s?%?\)?)"


def num(t):
    t = t.strip().replace(" ", "").replace("–", "-").replace(",", ".").replace("%", "")
    neg = t.startswith(("(", "-"))
    v = float(t.strip("()-+"))
    return -v if neg else v


def grab(f, pattern, nth=0, n=None):
    """The numbers at the # marks of the pattern's nth match; ' | ' marks a table's column or a line's end."""
    rx = pattern.replace("#", NUM)
    m = list(re.finditer(rx, flat(f)))
    assert len(m) > nth and (n is None or len(m) == n), (f, pattern, len(m))
    quote(f, m[nth].group(0).replace(" | ", " "))
    v = [num(x) for x in m[nth].groups()]
    return v[0] if len(v) == 1 else v


def source(sid, f, title, supports, published, filed, where):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": SITE[where], "supports": supports, "file": f + ".txt",
                    "document_url": URLS.get(f) or PAGES[f]}
    if where == "dila":                            # the open licence asks for the source, the full address, the file's name and its date
        SOURCES[sid]["attribution"] = f"Info-financiere.gouv.fr/DILA, Licence Ouverte 2.0; file {f}.pdf, deposited {f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    return f


SITE = {"dila": "https://www.info-financiere.gouv.fr/", "balo": "https://www.journal-officiel.gouv.fr/pages/balo/", "co": "https://www.se.com/",
        "bnains": "https://www.bnains.org/", "am": "https://www.automation.com/"}
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
half_up = lambda x, unit: math.floor(x / unit + 0.5) * unit

# ══════════════════════════════════════════════════════════════════
# 1. Sources. 'file' and 'document_url' stay in the sheet: some register names carry a later deposit date, so no model prints them
# ══════════════════════════════════════════════════════════════════
AR = {}
for y, day in ((1999, "2000-03-27"), (2000, "2001-04-18"), (2001, "2002-04-10"), (2002, "2003-04-08"), (2003, "2004-03-24"), (2004, "2005-03-31"), (2005, "2006-03-27")):
    AR[y] = source(f"SU{y - 1998}", f"rd{y}", f"Schneider Electric document de référence {y}", f"accounts of {y} and the years before",
                   nxt(day), f"document of {day}, no hour given, so used from the next trading day", "bnains")
AR[2006] = source("SU8", "ra2006", "Schneider Electric rapport annuel 2006, document de référence (AMF D.07-223)", "accounts of 2004-2006, dividend, share prices",
                  nxt("2007-03-26"), "filed with the AMF 2007-03-26, no hour given, so used from the next trading day", "co")
S406 = source("SU9", "FCMAN151854_20091021", "Schneider Electric 2006 annual sales release", "2006 sales and organic growth by region", nxt("2007-01-19"),
              "release of 2007-01-19, no hour given, so used from the next trading day", "dila")
H107 = source("SU10", "bn_20070801", "Schneider Electric first-half 2007 results release", "H1 2007 results, Q2 2007 sales, 2007 objective", "2007-08-01",
              "release of 2007-08-01, no hour given, so used from the next trading day", "bnains")
A107 = source("SU11", "200708150713127", "Schneider Electric half-year accounts to 30 June 2007 (BALO of 2007-08-15)", "H1 2007 and H1 2006 cash flow and EBITA",
              "2007-08-15", "official gazette of 2007-08-15, no hour given, so used from the next trading day", "balo")
S307 = source("SU12", "am_20071023", "Schneider Electric third-quarter 2007 sales release (company text, English)", "Q3 2007 sales, 2007 objective", "2007-10-23",
              "release of 2007-10-23, no hour given, so used from the next trading day", "am")
B307 = source("SU13", "200711120717018", "Schneider Electric quarterly sales (BALO of 2007-11-12)", "Q3 2007 and Q3 2006 sales", "2007-11-12",
              "official gazette of 2007-11-12, no hour given, so used from the next trading day", "balo")
S407 = source("SU14", "am_20080122", "Schneider Electric 2007 annual sales release (company text, English)", "Q4 2007 and 2007 sales, 2008 objective", "2008-01-22",
              "release of 2008-01-22, no hour given, so used from the next trading day", "am")
E07 = source("SU15", "bn_20080220", "Schneider Electric 2007 annual results release", "2007 results, dividend, 2008 objectives", "2008-02-20",
             "release of 2008-02-20, no hour given, so used from the next trading day", "bnains")
AR[2007] = source("SU16", "FCMAN141234_20090914", "Schneider Electric rapport annuel 2007, document de référence", "accounts of 2006-2007, dividend, share prices",
                  nxt("2008-03-17"), "filed with the AMF 2008-03-17, no hour given, so used from the next trading day", "dila")
S108 = source("SU17", "200805120805796", "Schneider Electric quarterly sales (BALO of 2008-05-12)", "Q1 2008 and Q1 2007 sales", "2008-05-12",
              "official gazette of 2008-05-12, no hour given, so used from the next trading day", "balo")
H108 = source("SU18", "bn_20080801", "Schneider Electric first-half 2008 results release", "H1 2008 results, Q2 2008 sales, 2008 objectives", nxt("2008-08-01"),
              "release of 2008-08-01, a Friday, no hour given, so dated the next trading day", "bnains")
S308 = source("SU19", "FCECO009027_20081022", "Schneider Electric third-quarter 2008 sales release", "Q3 2008 sales, 2008 objectives", "2008-10-22",
              "release of 2008-10-22, no hour given, so used from the next trading day", "dila")
G08 = source("SU20", "FCECO009742_20081217", "Schneider Electric update on 2008 objectives", "2008 objectives lowered", "2008-12-17",
             "release of 2008-12-17, no hour given, so used from the next trading day", "dila")
ONE = source("SU21", "FCECO010189_20090128", "Schneider Electric release on its 2009-2011 programme", "2009 scenarios and margin floor", "2009-01-28",
             "release of 2009-01-28, no hour given, so used from the next trading day", "dila")
E08 = source("SU22", "FCECO010515_20090219", "Schneider Electric 2008 annual results release", "2008 results, Q4 2008 sales, dividend, 2009 scenarios", "2009-02-19",
             "release of 2009-02-19, no hour given, so used from the next trading day", "dila")
A08 = source("SU23", "FCECO010514_20090219", "Schneider Electric consolidated accounts 2008", "2008 income statement, cash flow, restructuring costs", "2009-02-19",
             "accounts published with the release of 2009-02-19, no hour given, so used from the next trading day", "dila")
AR[2008] = source("SU24", "FCMAN113453_20090921", "Schneider Electric rapport annuel 2008, document de référence", "accounts of 2007-2008, dividend, share prices",
                  "2009-03-18", "filed with the AMF 2009-03-17, announced 2009-03-18, no hour given, so used from the next trading day", "dila")
S109 = source("SU25", "FCECO011256_20090423", "Schneider Electric first-quarter 2009 sales release", "Q1 2009 sales, 2009 objectives", "2009-04-23",
              "release of 2009-04-23, no hour given, so used from the next trading day", "dila")
SCRIP = source("SU26", "FCECO011880_20090528", "Schneider Electric release on the dividend paid in shares", "11,967,608 new shares", "2009-05-28",
               "release of 2009-05-28, no hour given, so used from the next trading day", "dila")
H109 = source("SU27", "FCECO012685_20090731", "Schneider Electric first-half 2009 results release", "H1 2009 results, Q2 2009 sales, 2009 objectives", "2009-07-31",
              "deposited with the register 2009-07-31, file stamped 07:40 on its publisher's server, public by that day's Paris close", "dila")
A109 = source("SU28", "FCECO012684_20090731", "Schneider Electric half-year accounts to 30 June 2009", "H1 2009 cash flow and EPS", "2009-07-31",
              "accounts published with the release of 2009-07-31, public by that day's Paris close", "dila")
S309 = source("SU29", "FCECO013534_20091022", "Schneider Electric third-quarter 2009 sales release", "Q3 2009 sales, 2009 objectives", "2009-10-22",
              "release of 2009-10-22, no hour given, so used from the next trading day", "dila")
AREVA = source("SU30", "FCECO014070_20091202", "Schneider Electric release on the planned purchase of Areva Distribution", "exclusive talks, sales of the business", "2009-12-02",
               "release of 2009-12-02, no hour given, so used from the next trading day", "dila")
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = lambda f: SOURCES[SID[f]]["published"]
# each document names its own day
for f, s in ((AR[2006], "de l'Autorité des Marchés Financiers, le 26 mars 2007, sous le n° D 07-223"), (S406, "Rueil Malmaison, 19 janvier 2007"),
             (A107, "15 août 2007"), (S307, "Rueil Malmaison, October 23, 2007"), (B307, "12 novembre 2007"),
             (S407, "Rueil Malmaison, January 22, 2008"), (E07, "Rueil Malmaison, 20 février 2008"), (AR[2007], "le 17 mars 2008"), (S108, "12 mai 2008"),
             (G08, "le 17 décembre 2008"), (ONE, "le 28 janvier 2009"), (E08, "Rueil-Malmaison, 19 février 2009"),
             (AR[2008], "Marchés Financiers, le 17 mars 2009"), (S109, "le 23 avril 2009"), (SCRIP, "le 28 mai 2009"), (H109, "Rueil-Malmaison, le 31 juillet 2009"),
             (S309, "le 22 octobre 2009"), (AREVA, "le 2 Décembre, 2009"), ("FCECO010823_20090319", "a été déposé à l’Autorité des marchés financiers (AMF) le 17 mars 2009")):
    quote(f, s)
quote(H108, "Le Conseil de Surveillance, réuni le 31 juillet 2008")
quote(A08, "26 avril 2007 et 21 avril 2008")      # the shareholders' meetings: the day the sensitivity on the Q1 2008 sales uses (the release was not reached, README)

# ══════════════════════════════════════════════════════════════════
# 2. The annual accounts: each year from the latest document that prints it ('2004F': 2004 in French GAAP)
# ══════════════════════════════════════════════════════════════════
IS99, IS00, IS01, IS03, IS05, IS06 = AR[1999], AR[2000], AR[2001], AR[2003], AR[2005], AR[2006]
ys = lambda years, v: dict(zip(years, v))
SALES, OP, BASIC, DIL, CF = {}, {}, {}, {}, {}
t = [str(y) for y in (1999, 1998, 1997)]
drop2 = lambda v: [v[0], v[2], v[3]]                 # 1999's document prints a column without the Lexel acquisition beside the year: left out
SALES[1999] = ys(t, [grab(IS99, r"Chiffre d’affaires \| # \| # \| # \| # \| # \| Coûts des ventes")[i] for i in (0, 3, 4)])
OP[1999] = ys(t, [grab(IS99, r"Résultat d’exploitation \(3\) \| # \| # \| # \| # \| #", 0)[i] for i in (0, 3, 4)])
BASIC[1999] = ys(t, drop2(grab(IS99, r"par action \(note 20\) \(en euros/action\) \| # \| # \| # \| #")))
DIL[1999] = ys(t, drop2(grab(IS99, r"après dilution \(note 20\) \(en euros/action\) \| # \| # \| # \| #")))
CF[1999] = ys(t, [grab(IS99, r"Autofinancement d’exploitation \| # \| # \| # \| # \| #")[i] for i in (0, 3, 4)])
t = [str(y) for y in (2000, 1999, 1998)]
SALES[2000] = ys(t, grab(IS00, r"Chiffre d’affaires \| # \| # \| # \| Coûts des ventes"))
OP[2000] = ys(t, grab(IS00, r"Résultat d’exploitation \(3\) \| # \| # \| #"))
BASIC[2000] = ys(t, grab(IS00, r"par action \(note 20\) \(en euros/action\) \| # \| # \| #"))
DIL[2000] = ys(t, grab(IS00, r"après dilution \(note 20\) \(en euros/action\) \| # \| # \| #"))
CF[2000] = ys(t, grab(IS00, r"Autofinancement d’exploitation \| # \| # \| #"))
t = [str(y) for y in (2001, 2000, 1999)]
SALES[2001] = ys(t, grab(IS01, r"Chiffre d’affaires \| # \| # \| # \| Coûts des ventes"))
OP[2001] = ys(t, grab(IS01, r"Résultat d’exploitation \(1\) \| # \| # \| #"))
CF[2001] = ys(t, grab(IS01, r"Autofinancement d’exploitation \| # \| # \| #"))
REPORTED_2001 = grab(IS01, r"après dilution \(note 21\) \(en euros/action\) \| # \(a\) \| # \| #")[0]
# 2001 without the write-down of the Legrand shares, on the shares that count Legrand's: the company's own figure
xl = grab(IS01, r"Hors impact de la provision \| pour dépréciation des titres Legrand : \| Résultat net \(y compris actions Legrand\) \| part de Schneider Electric SA \| # \| # \| # \| #")
assert xl == [2.25, 2.23, 4.18, 4.13] and REPORTED_2001 == -5.32, (xl, REPORTED_2001)
BASIC[2001], DIL[2001] = {"2001": xl[0], "2000": xl[2]}, {"2001": xl[1], "2000": xl[3]}
t = [str(y) for y in (2002, 2001, 2000)]
R02 = AR[2002]
SALES[2002] = ys(t, grab(R02, r"Chiffre d’affaires \| # \| # \| # \| Coûts des ventes"))
OP[2002] = ys(t, grab(R02, r"Résultat d’exploitation \| # \| # \| # \| Résultat financier"))
CF[2002] = ys(t, grab(R02, r"Autofinancement d’exploitation \| # \| # \| #"))
BASIC[2002] = {"2002": grab(R02, r"\(en euros/action\) \(note 14\.7\) \| # \| # \| #")[0], "2001": xl[0]}
t = [str(y) for y in (2003, 2002, 2001)]
SALES[2003] = ys(t, grab(IS03, r"Chiffre d'affaires \| # \| # \| # \| Coûts des ventes"))
OP[2003] = ys(t, grab(IS03, r"Résultat d'exploitation \| # \| # \| #"))
CF[2003] = ys(t, grab(IS03, r"Autofinancement d'exploitation \| # \| # \| #"))
BASIC[2003] = ys(t, grab(IS03, r"par action \(en euros/action\) \(note 15\.6\) \| # \| # \| #"))
DIL[2003] = ys(t, grab(IS03, r"après dilution \(en euros/action\) \| # \| # \| #"))
t = ["2004F", "2003"]
SALES[2005] = ys(t, grab(IS05, r"31\.12\.2004 \| 31\.12\.2003 \| Chiffre d'affaires \| # \| #"))
OP[2005] = ys(t, grab(IS05, r"Résultat d'exploitation \| # \| # \| Résultat financier \| \(65,9\) \| \(53,1\)"))
BASIC[2005] = ys(t, grab(IS05, r"Résultat net \(part de Schneider Electric SA\) par action \(en euros/action\) \| # \| #"))
DIL[2005] = ys(t, grab(IS05, r"Résultat net \(part de Schneider Electric SA\) après dilution \(en euros/action\) \| # \| #"))
CF[2005] = ys(t, grab(IS05, r"Autofinancement d'exploitation \| (?=1 260,1)# \| #"))
t = ["2006", "2005", "2004"]
SALES[2006] = ys(t, grab(IS06, r"Chiffre d'affaires \| \(note 22\) \| # \| # \| #"))
OP[2006] = ys(t, grab(IS06, r"Résultat d'exploitation \| # \| # \| #"))
BASIC[2006] = ys(t, grab(IS06, r"\(en euros/action\) \| \(note 14\.3\) \| # \| # \| #", 0))
DIL[2006] = ys(t, grab(IS06, r"\(en euros/action\) \| \(note 14\.3\) \| # \| # \| #", 1))
CF[2006] = ys(t, grab(IS06, r"Autofinancement d'exploitation \| # \| # \| #"))
t = ["2007", "2006"]
R07, R08 = AR[2007], AR[2008]
SALES[2007] = ys(t, grab(R07, r"Chiffre d'affaires \| \(note 22\) \| # \| #"))
BASIC[2007] = ys(t, grab(R07, r"\(en euros/action\) \| \(note 14\.3\) \| # \| #", 0))
DIL[2007] = ys(t, grab(R07, r"\(en euros/action\) \| \(note 14\.3\) \| # \| #", 1))
CF[2007] = ys(t, grab(R07, r"Autofinancement d'exploitation \| # \| #"))
t = ["2008", "2007"]
SALES[2008] = ys(t, grab(A08, r"Chiffre d'affaires \| \(note 21\) \| # \| #"))
eb = [grab(A08, r"\(note 13\.3\) \| # \| #", i) for i in (0, 1)]
BASIC[2008], DIL[2008] = ys(t, eb[0]), ys(t, eb[1])
CF[2008] = ys(t, grab(A08, r"Autofinancement d'exploitation \| # \| #"))
grab(R08, r"Résultat net - part du Groupe \| 7,02 \| 7,00 \| # \| #")
EBITA = {2007: ys(["2007", "2006"], grab(R07, r"EBITA \(\*\) \| # \| #")), 2008: ys(["2008", "2007"], grab(A08, r"EBITA \(\*\) \| # \| #"))}
SHARES = {"1999": grab(IS99, r"Nombre d’actions retenues \| 148 759 \| # \| 150 819 \| #"), "2000": grab(IS00, r"Nombre d’actions retenues \| 149 354 \| #"),
          "2001": grab(IS01, r"Nombre d’actions retenues \| 183 786 \| #"), "2003": grab(IS03, r"Nombre d’actions retenues \| 223 146 \| # \| 228 511 \| #"),
          "2006": grab(IS06, r"Nombre moyen pondéré d’actions \| 220,003 \| # \| 218,206 \| # \| 220,923 \| #"),
          "2007": grab(R07, r"Nombre moyen pondéré d’actions \| 233 671 \| #"), "2008": grab(A08, r"239 444 \| (?=240 171)#")}
SH = {"1999": SHARES["1999"][0] / 1000, "1998": SHARES["1999"][1] / 1000, "2000": SHARES["2000"] / 1000, "2001": SHARES["2001"] / 1000,
      "2003": SHARES["2003"][0] / 1000, "2002": SHARES["2003"][1] / 1000, "2006": SHARES["2006"][0], "2005": SHARES["2006"][1], "2004": SHARES["2006"][2],
      "2007": SHARES["2007"] / 1000, "2008": SHARES["2008"] / 1000}      # 1997's diluted count is not printed in the documents reached
assert abs(SH["2005"] - 218.914) < 1e-9 and SH["2002"] == 229.252, SH


def latest(table, y, by):
    """year y from the latest annual document up to fiscal year 'by' that prints it"""
    k = max(d for d in table if d <= by and y in table[d])
    return table[k][y]


EPS = lambda y, by: latest({**DIL, 2002: {}}, y, by) if y != "2001" else xl[1]
eps_all = {str(y): EPS(str(y), 2008) for y in range(1997, 2009)}
assert eps_all == {"1997": 2.24, "1998": 2.63, "1999": 3.19, "2000": 4.13, "2001": 2.23, "2002": 1.84, "2003": 1.94, "2004": 3.72, "2005": 4.54, "2006": 5.9,
                   "2007": 6.7, "2008": 7.0}, eps_all
# the one-off tests on 2002, whose exceptional items (€509.2M) exceed its net income (€422.0M): the loss on the Legrand shares brought a tax saving
# larger than itself, so without both the year earns less, not more, and the reported figure is neither under half of it nor over twice it
exc, cur, tax2 = grab(R02, r"Résultat exceptionnel \(note 22\) \| # \| # \| #")[0], grab(R02, r"Résultat courant avant impôts \| # \| # \| #")[0], \
    grab(R02, r"Impôts sur les sociétés \(note 13\) \| # \| # \| #")[0]
rate = grab(R02, r"Taux d’impôt théorique \| # \| #")[0] / 100
wo = (422.0 - exc - (tax2 + cur * rate)) / SH["2002"]
assert 0.5 * wo < 1.84 < 2 * wo, wo
assert grab(R02, r"Cession Legrand \| \(a\) \| # \| #") == [-397.7, -1400.0]

# ── rule T: annual values 1998-2006 public on 2008-01-04, each change within one document and one accounting basis ──


def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return {"BEAR": half_up(2 * v[0] - med, unit), "BASE": half_up(v[0], unit), "BULL": half_up(med, unit), "XBULL": half_up(v[-1], unit)}


PAIR = {1998: (1999, "1998", "1997"), 1999: (1999, "1999", "1998"), 2000: (2000, "2000", "1999"), 2001: (2001, "2001", "2000"), 2002: (2002, "2002", "2001"),
        2003: (2003, "2003", "2002"), 2004: (2005, "2004F", "2003"), 2005: (2006, "2005", "2004"), 2006: (2006, "2006", "2005")}
RULE_T = {}
for k, unit, tb in (("sales", 1, SALES), ("ebita_margin", 10, OP), ("eps", 1, BASIC), ("cf", 1, CF)):
    raw, vals = {}, {}
    for y, (d, a, b) in PAIR.items():
        if k == "ebita_margin":
            raw[str(y)] = {"sales_m": [SALES[d][b], SALES[d][a]], "profit_m": [OP[d][b], OP[d][a]]}
            vals[str(y)] = round((OP[d][a] / SALES[d][a] - OP[d][b] / SALES[d][b]) * 10000, 1)
        else:
            raw[str(y)] = {"m": [tb[d][b], tb[d][a]]}
            vals[str(y)] = round((tb[d][a] / tb[d][b] - 1) * 100, 2)
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw, "sources": sorted({SID[AR[PAIR[y][0]]] for y in PAIR}, key=lambda s: int(s[2:])),
                 "thresholds": thresholds(vals, unit)}
quote(R02, "chiffre d’affaires")
org = {"2000": grab(IS00, r"à \+ 8,3 % \(# y compris les activités"), "2001": -grab(IS01, r"a baissé de #"), "2002": -grab(R02, r"est en retrait de # en 2002"),
       "2003": grab(IS03, r"d’affaires est en progression de #"), "2004": grab(AR[2004], r"forte croissance organique \| .{0,90}?de # et une contribution"),
       "2005": grab(IS05, r"constants\) de #, et une contribution"), "2006": grab(S406, r"Record de croissance organique : #")}
assert org == {"2000": 7.2, "2001": -0.4, "2002": -5.2, "2003": 1.4, "2004": 8.5, "2005": 7.9, "2006": 10.7}, org
RULE_T["organic"] = {"unit": 1, "lower_is_better": False, "values": org, "raw": {y: {"stated": v} for y, v in org.items()},
                     "sources": [SID[x] for x in (AR[2000], AR[2001], AR[2002], AR[2003], AR[2004], AR[2005], S406)], "thresholds": thresholds(org, 1)}

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
REG = (("Europe", r"Europe"), ("North America", r"Amérique du Nord"), ("Asia-Pacific", r"Asie – Pacifique"), ("Rest of the world", r"Reste du monde"))
G = {2006: [[en, x[2] / 1000, x[3]] for en, fr in REG for x in [grab(S406, fr + r" \| # \| # \| # \| #")]],
     2007: [[en, x[0] / 1000, x[1]] for en, fr in REG for x in [grab(E07, fr + r" \| # \| # \| # \| # \| #")]],
     2008: [[en, x[0] / 1000, x[1]] for en, fr in REG for x in [grab(E08, fr + r" \| # \| # \| # \| #")]]}
TOT = {2006: 13730, 2007: 17309, 2008: 18311}
for fy, g in G.items():
    assert abs(sum(x[1] for x in g) * 1000 - TOT[fy]) <= 1.5, (fy, g)
DEBT = {2006: grab(IS06, r"L’endettement financier net s’élève à # millions"), 2007: grab(R07, r"L’endettement financier net s’élève à # millions"),
        2008: grab(R08, r"L’endettement financier net s’élève à # millions")}
FCF = {2006: grab(IS06, r"\+30 %, à # millions d'euros"), 2007: grab(E07, r"Autofinancement libre \| # \| #")[0], 2008: grab(E08, r"Autofinancement libre \| # \| #")[0]}
assert DEBT == {2006: 1835, 2007: 4936, 2008: 4553} and FCF == {2006: 1107, 2007: 1530, 2008: 1735}, (DEBT, FCF)
TAX = {2006: grab(IS06, r"Impôts sur les sociétés \| \(note 12\) \| # \| # \| #")[0], 2007: grab(R07, r"Impôts sur les sociétés \| \(note 12\) \| # \| #")[0],
       2008: grab(A08, r"Impôts sur les sociétés \| \(note 11\) \| # \| #")[0]}
FIN = {2006: grab(IS06, r"Résultat financier \| \(note 26\) \| # \| # \| #")[0], 2007: grab(R07, r"Résultat financier \| \(note 26\) \| # \| #")[0],
       2008: grab(A08, r"Résultat financier \| \(note 26\) \| # \| #")[0]}
OPR = {2006: OP[2006]["2006"], 2007: grab(R07, r"Résultat d'exploitation \| # \| #")[0], 2008: grab(A08, r"Résultat d'exploitation \| # \| #")[0]}
NI = {2006: grab(IS06, r"dont part du Groupe \| # \| # \| #")[0], 2007: grab(R07, r"dont part du Groupe \| # \| #")[0], 2008: grab(A08, r"dont part du Groupe \| # \| #")[0]}
for y in (2006, 2007, 2008):                         # EPS, net income and shares agree
    assert abs(NI[y] / SH[str(y)] - eps_all[str(y)]) < 0.006, y
DV = {2006: grab(IS06, r"de l’exercice 2006 s’élève à # euros"), 2007: grab(E07, r"un dividende de \| # euros par action"), 2008: grab(E08, r"un dividende de # \| euros par action")}
assert DV == {2006: 3.0, 2007: 3.3, 2008: 3.45}, DV
# the margin: the operating result to 2006, EBITA (operating result before the amortization and write-down of acquired intangibles) from the
# release of August 2007; each year's own document prints both or only the first
M = {2006: (OP[2006]["2006"], OP[2006]["2005"], "operating result"), 2007: (EBITA[2007]["2007"], EBITA[2007]["2006"], "EBITA"), 2008: (EBITA[2008]["2008"], EBITA[2008]["2007"], "EBITA")}


def actuals(fy):
    l, y, b = f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    s, s0 = SALES[fy][y], SALES[fy][b]
    m, m0, what = M[fy]
    return {"prev_fy_op_margin": round(m / s * 100, 2), "prev_fy_op_margin_note": f"{l} {what} €{m:,.0f}M / sales €{s:,.0f}M", "profit_name": what,
            "prev_fy_net_margin": round(NI[fy] / s * 100, 2), "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(m, m0),
            "prev_fy_eps_growth": pct(DIL[fy][y], DIL[fy][b]), "tax_rate": round(-TAX[fy] / (OPR[fy] + FIN[fy]), 4),
            "tax_note": f"{l} income tax €{-TAX[fy]:,.0f}M / (operating result €{OPR[fy]:,.0f}M less net financial expense €{-FIN[fy]:,.0f}M)",
            "fcf_label": l, "cf_b": round(CF[fy][y] / 1000, 4), "fcf_b": round(FCF[fy] / 1000, 4), "debt_text": f"net debt €{DEBT[fy] / 1000:.2f}B",
            "groups": G[fy], "groups_basis": f"{l} sales by region, organic growth (comparable structure and exchange rates)"}


CYC = {2006: ("sur des marchés mondiaux, concurrentiels", "et cycliques"), 2007: ("sur des marchés mondiaux, concurrentiels", "et cycliques"),
       2008: ("Schneider Electric exerce ses activités sur des", "marchés mondiaux, concurrentiels et cycliques")}
VINTAGES = []
for fy in (2006, 2007, 2008):
    f, y0 = AR[fy], fy - 9
    for s in CYC[fy]:
        quote(f, s)
    used = [SID[f]] + [SID[AR[d]] for d in range(fy - 1, 1998, -1) if d not in (2002, 2004)]
    extra = {2006: [S406], 2007: [E07], 2008: [A08, E08]}[fy]
    seam = ", French GAAP to 2003 and IFRS from 2004 (goodwill was amortized under French GAAP)"
    VINTAGES.append({
        "published": PUB(f), "sources": used + [SID[x] for x in extra], "company": "Schneider Electric SA", "exchange": "Euronext Paris", "listed_symbol": "SU",
        "fy_label": f"FY{fy % 100:02d}", "business_line": "electrical distribution, automation and control" + ("" if fy == 2006 else ", critical power and cooling"),
        "eps_normalized": {str(y): EPS(str(y), fy) for y in range(y0, fy + 1)},
        "revenue_eur_b": {str(y): round(latest(SALES, str(y), fy) / 1000, 4) for y in range(y0, fy + 1)}, "revenue_label": "sales (chiffre d'affaires)",
        "shares_m": {str(y): round(SH[str(y)], 3) for y in range(max(y0, 1998), fy + 1)}, "margin_signal_name": "EBITA margin change",
        **actuals(fy), "dividend_annual": DV[fy], "dividend_note": f"the dividend for {fy} proposed to the shareholders (document de référence {fy})",
        "kind": "CYCLICAL", "why": ("the company says it sells in 'marchés mondiaux, concurrentiels et cycliques' (translation: worldwide, competitive and cyclical "
                                    f"markets; document de référence {fy}, risk factors)"),
        "pe_window_start": f"{y0}-01-01",
        "normalization": "diluted EPS as published" + seam + "; 2001 is the company's own figure without its write-down of the Legrand shares (€2.23 against -€5.32 as published)"})

# ══════════════════════════════════════════════════════════════════
# 4. The prints: sales every quarter, results every half; the 2007 results came in a release of their own, a month after the sales
# ══════════════════════════════════════════════════════════════════
R = {"H1 2007": {"sales": grab(H107, r"Chiffre d'affaires \| # \| # \| \+25%"), "ebita": grab(H107, r"EBITA\*\* \| # \| #"),
                 "eps": grab(H107, r"Bénéfice net par action \(€\) \| # \| #"), "cf": grab(A107, r"Autofinancement d.exploitation \| # \| #")},
     "FY 2007": {"sales": grab(E07, r"Chiffre d'affaires \| # \| #"), "ebita": grab(E07, r"EBITA\*\* \| # \| #"), "eps": grab(E07, r"Bénéfice net par action \(€\) \| # \| #"),
                 "cf": [grab(E07, r"L’autofinancement d’exploitation atteint # millions"), grab(IS06, r"L'autofinancement d'exploitation de .{0,160}? \| # millions d'euros représente")]},
     "H1 2008": {"sales": grab(H108, r"Chiffre d'affaires \| # \| #"), "ebita": grab(H108, r"EBITA \| # \| #"), "eps": grab(H108, r"Bénéfice net par action \(€\) \| # \| #"),
                 "cf": [grab(H108, r"L’autofinancement d’exploitation du premier semestre 2008 atteint # millions"), None]},
     "FY 2008": {"sales": grab(E08, r"Chiffre d'affaires \| # \| #"), "ebita": grab(E08, r"EBITA \| # \| #"), "eps": grab(E08, r"Bénéfice net par action \(€\) \| # \| #"),
                 "cf": grab(A08, r"Autofinancement d'exploitation \| # \| #")},
     "H1 2009": {"sales": [grab(H109, r"Total \| # \| -17,9%"), None], "ebita": grab(H109, r"EBITA \| # \| # \| -41,8%"),
                 "eps": grab(H109, r"Bénéfice par action \(€\) \| # \| #"), "cf": grab(A109, r"Autofinancement d'exploitation \| # \| # \| #")[:2]}}
quote(H108, "en | hausse de 16%".replace(" | ", " "))
R["H1 2008"]["cf"][1] = R["H1 2007"]["cf"][0]
R["H1 2009"]["sales"][1] = R["H1 2008"]["sales"][0]
assert R["H1 2007"]["sales"] == [8254, 6586] and R["FY 2007"]["cf"] == [2211, 1921] and R["H1 2009"]["cf"] == [770, 1199] and R["H1 2009"]["ebita"] == [791, 1359], R
assert R["H1 2009"]["eps"] == [1.43, 3.56] and R["H1 2008"]["eps"] == [3.56, 3.16] and abs(R["H1 2007"]["cf"][0] / 1000 - 1.0328) < 1e-6, R
Q = {"Q2 2007": (grab(B307, r"Schneider Electric \| 4 468 \| 3 480 \| # \| #"), 28.0, 14.2), "Q3 2007": (grab(B307, r"Schneider Electric \| # \| # \| 4 361"), 28.4, 13.8),
     "Q4 2007": ([4587.0, grab(S406, r"Total \| # \| \+10,6%")], 25.2, 13.9), "Q1 2008": (grab(S108, r"Schneider Electric \| # \| #"), None, None),
     "Q2 2008": ([grab(H108, r"Total \| 8 946 \| \+10,6% \| # \| \+11,6%"), 4361.0], 6.3, 11.6), "Q3 2008": ([grab(S308, r"Total \| # \| \+6,9% \| 13 598"), 4468.0], 4.1, 6.9),
     "Q4 2008": ([grab(E08, r"Total \| 18 311 \| \+6,6% \| # \| -0,4%", 0), 4587.0], 2.8, -0.4), "Q1 2009": ([grab(S109, r"Total \| # \| -15,9%"), 4311.0], -11.3, -15.9),
     "Q2 2009": ([grab(H109, r"Total \| 7 755 \| -17,9% \| # \| -19,7%"), 4635.0], -15.1, -19.7), "Q3 2009": ([grab(S309, r"Total \| # \| -17,0%"), 4652.0], -15.1, -17.0)}
for f, s in ((H107, "Total 4 361 +14,2% +16,8% -3,0% +28,0%"), (S307, "totaled €4,468 million, up a strong 28.4% on a current structure and exchange rate basis"),
             (S307, "sales growth was again high at 13.8% in the third quarter 2007"), (S407, "sales increased 25.2% on a current structure and exchange rate basis from the year-earlier period to €4,587 million"),
             (S407, "sales grew by a record 13.9% in the fourth quarter"), ("200802110801019", "Schneider Electric 4 587 4 468 4 361 3 893 17 309"),
             (H108, "Total 4 635 +11,6% +2,1% -7,4% +6,3%"), ("200808060811368", "Schneider Electric 4 635 4 361 4 311 3 893"), (S308, "Total 4 652 +6,9% +2,2% -5,0% +4,1%"),
             (E08, "Total 4 713 -0,4% +1,8% +1,4% +2,8%"), (S109, "Total 3 822 -15,9% +1,7% +2,9% -11,3%"),
             (H109, "en baisse de 15,1% à périmètre et taux de change courants. La croissance organique s’établit à -19,7%"),
             (S309, "en baisse de 15,1%, à périmètre et taux de change courants. La croissance organique s’établit à -17,0%")):
    quote(f, s)
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WHAT = [("Q2 2007", H107, "first-half results", "H1 2007", [A107]), ("Q3 2007", S307, "third-quarter sales", "H1 2007", [B307]), ("Q4 2007", S407, "annual sales", "H1 2007", []),
        ("Q4 2007", E07, "annual results", "FY 2007", []), ("Q1 2008", S108, "first-quarter sales in the official gazette", "FY 2007", []), ("Q2 2008", H108, "first-half results", "H1 2008", []),
        ("Q3 2008", S308, "third-quarter sales", "H1 2008", []), ("Q4 2008", E08, "annual results", "FY 2008", [A08]), ("Q1 2009", S109, "first-quarter sales", "FY 2008", []),
        ("Q2 2009", H109, "first-half results", "H1 2009", [A109]), ("Q3 2009", S309, "third-quarter sales", "H1 2009", [])]
quote(H107, "Le chiffre d’affaires du troisième trimestre 2007 sera communiqué le 23 octobre 2007")
quote(S407, "The annual financial results for 2007 will be presented on February 20, 2008")
quote(H108, "Le chiffre d’affaires du troisième trimestre 2008 sera publié le 22 octobre 2008")
quote(G08, "présentera ses résultats annuels 2008 le 19 février 2009")
quote(E08, "Le chiffre d’affaires du premier trimestre 2009 sera publié le 23 avril 2009")
quote(S109, "trimestre seront communiqués le 31 juillet 2009")
quote(S309, "seront communiqués le 18 février 2010")
NEXT = {H107: "Q3 2007 print (third-quarter sales, 23 October)", S307: "Q4 2007 print (annual sales, January)", S407: "Q4 2007 results print (annual results, 20 February)",
        E07: "Q1 2008 print (first-quarter sales: a release in spring, the official gazette by mid-May)", S108: "Q2 2008 print (first-half results, summer)",
        H108: "Q3 2008 print (third-quarter sales, 22 October)", S308: "Q4 2008 print (annual results, February)", E08: "Q1 2009 print (first-quarter sales, 23 April)",
        S109: "Q2 2009 print (first-half results, 31 July)", H109: "Q3 2009 print (third-quarter sales, autumn)", S309: "Q4 2009 print (annual results, 18 February)"}
PRINTS = []
RELEASED = {H108: "2008-08-01"}      # the release's own day where the print counts from the next one
for quarter, f, what, per, also in WHAT:
    (s, s0), stated, org_q = Q[quarter]
    rep = pct(s, s0) if stated is None else stated
    assert abs(rep - (s / s0 - 1) * 100) < 0.11, (quarter, rep, s, s0)
    r, day = R[per], PUB(f)
    m = [r["ebita"][i] / r["sales"][i] * 100 for i in (0, 1)]
    note = (f"organic sales {org_q:+.1f}% in the quarter as stated (comparable structure and exchange rates); {rep:+.1f}% as reported" if org_q is not None else
            f"sales {rep:+.1f}% as reported; the gazette gives no organic growth")
    p = {"quarter": quarter, "fy": int(quarter[3:]), "q": int(quarter[1]), "published": day, "source": SID[f], "also": [SID[x] for x in also],
         "release": f"{MON[int(RELEASED.get(f, day)[5:7]) - 1]} {int(RELEASED.get(f, day)[8:])}, {what}", "release_time": SOURCES[SID[f]]["filed"],
         "raw": {"rev_m": s, "rev_prior_m": s0, "results": r}, "sales_b": round(s / 1000, 4), "sales_pct": rep, "org_pct": org_q, "fwd_note": note, "period": per,
         "results_new": f in (H107, E07, H108, E08, H109), "ebita_margin": round(m[0], 2), "ebita_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
         "eps_pct": pct(*r["eps"]), "cf_m": r["cf"][0], "cf_prior_m": r["cf"][1], "cf_pct": pct(*r["cf"]), "next_print": NEXT[f]}
    if f in (E07, E08):
        fy = p["fy"]
        a = actuals(fy)
        if f == E07:                                 # what the release prints, before the document de référence: basic EPS, whole millions
            a.update(prev_fy_op_margin=round(2562 / 17309 * 100, 2), prev_fy_op_margin_note="FY07 EBITA €2,562M / sales €17,309M",
                     prev_fy_net_margin=round(grab(E07, r"Résultat net \| # \| #")[0] / 17309 * 100, 2), prev_fy_eps_growth=pct(6.78, 5.95),
                     prev_fy_op_growth=pct(2562, 2019), prev_fy_sales_growth=pct(17309, 13730), tax_rate=grab(E07, r"du taux effectif d’impôt à #") / 100,
                     tax_note="FY07 effective tax rate the release states")
            a["cf_b"], a["debt_text"] = 2.211, f"net debt {grab(E07, r'capitaux propres s’élève à # à'):g}% of equity"
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": 6.78 if f == E07 else DIL[2008]["2008"], "revenue_eur_b": r["sales"][0] / 1000,
                          "shares_m": None if f == E07 else round(SH["2008"], 3), **a,
                          "normalization_note": ("FY07 from the annual results release, which prints basic EPS only (€6.78)" if f == E07 else
                                                 "FY08 from the accounts published with the annual results release (€7.00 diluted)")}
    PRINTS.append(p)
assert grab(E07, r"du taux effectif d’impôt à #") == 27.1

# ══════════════════════════════════════════════════════════════════
# 5. Objectives. A range, or a figure 'around' or 'near' which a number stands, fills the field; a minimum is a one-sided bound and does not
# ══════════════════════════════════════════════════════════════════
GUIDES = []


def guide(fy, f, what, words, en, org=None, margin=None, org_bound=None, margin_bound=None, base=None, more=()):
    """base: the last full year's EBITA margin on the basis the margin objective names, with its note"""
    for s in (words, *more):
        quote(f, s)
    g = {"fy": fy, "published": PUB(f), "source": SID[f], "doc": what, "words": norm(words), "translation": en}
    for k, v in (("org_pct", org), ("margin_pct", margin), ("org_bound", org_bound), ("margin_bound", margin_bound)):
        if v is not None:
            g[k] = v
    if base:
        g["margin_base"], g["margin_base_note"], g["margin_base_source"] = base
    GUIDES.append(g)


restr = -grab(A08, r"Restructurations \| # \| #")[0]
assert restr == 164
ebita08 = grab(E08, r"EBITA \| # \| #")[0]
B1 = (round((ebita08 + restr) / 18311 * 100, 2), f"FY08 EBITA €2,754M before restructuring costs of €164M / sales €18,311M", SID[A08])
new = grab(H109, r"Nouvelle \| EBITA avant coûts de \| (?:présentation \| )?# \| # \| #")[:2]
B2 = (round(sum(new) / 18311 * 100, 2), f"FY08 EBITA before restructuring costs as the first-half 2009 release restates its two halves, €{new[0]:,.0f}M + €{new[1]:,.0f}M / sales €18,311M", SID[H109])
B0 = (14.8, "FY07 EBITA margin the annual results release states", SID[E07])
assert grab(E07, r"Marge EBITA \| #") == 14.8 and (B1[0], B2[0]) == (15.94, 16.04), (B1, B2)
guide(2007, H107, "first-half 2007 results release", "Objectif de croissance organique 2007 revu en hausse à +11%", "2007 organic growth objective raised to +11%", [11.0, 11.0])
guide(2007, S307, "third-quarter 2007 sales release", "revised upward to around 13% its organic sales growth target for full-year 2007", None, [13.0, 13.0])
guide(2008, S407, "annual sales release 2007", "Schneider Electric confirms its organic sales growth target of between 6% and 8% for 2008", None, [6.0, 8.0])
guide(2008, E07, "annual results release 2007", "Perspectives 2008 confirmées : croissance organique de +6% à +8% et marge EBITA de 15%",
      "2008 outlook confirmed: organic growth of +6% to +8% and an EBITA margin of 15%", [6.0, 8.0], [15.0, 15.0], base=B0)
guide(2008, H108, "first-half 2008 results release", "révise en hausse ses objectifs pour l’année 2008 à un minimum de : - 8% de croissance organique du chiffre d’affaires (contre 6% à 8% auparavant), - 15,0% de marge EBITA",
      "raises its 2008 objectives to a minimum of 8% organic sales growth (against 6% to 8% before) and a 15.0% EBITA margin", org_bound=8.0, margin_bound=15.0)
guide(2008, S308, "third-quarter 2008 sales release", "une croissance organique pour l’ensemble de l’année autour de 8% et est en bonne voie d’atteindre son objectif d’un minimum de 15,0% de marge EBITA",
      "organic growth of around 8% for the whole year, and on track for its objective of a minimum 15.0% EBITA margin", [8.0, 8.0], margin_bound=15.0)
guide(2008, G08, "update of 17 December 2008", "table à présent sur une croissance organique d'environ 5,5% pour l’année 2008", "now counts on organic growth of about 5.5% for 2008, with an EBITA margin still close to 15%",
      [5.5, 5.5], [15.0, 15.0], base=B0, more=("la marge EBITA restera proche de 15%",))
SC = ("marge EBITA minimum de 12% avant coûts de restructuration dans l’hypothèse la plus défavorable des scénarios de -5% à -15% de croissance organique en 2009",
      "a minimum 12% EBITA margin before restructuring costs in the worst of its scenarios of -5% to -15% organic growth in 2009")
guide(2009, ONE, "release of 28 January 2009 on the 2009-2011 programme", *SC, [-15.0, -5.0], margin_bound=12.0)
guide(2009, E08, "annual results release 2008", *SC, [-15.0, -5.0], margin_bound=12.0)
guide(2009, S109, "first-quarter 2009 sales release", "une baisse de 15% est aujourd’hui de plus en plus probable", "a fall of 15% is now more and more likely; the ambition for 2009 is an EBITA margin of 12% before restructuring costs",
      [-15.0, -15.0], [12.0, 12.0], base=B1, more=("notre ambition est de réaliser en 2009 une marge EBITA de 12% avant coûts de restructuration",))
guide(2009, H109, "first-half 2009 results release", "La variation organique du chiffre d’affaires au deuxième semestre devrait être en ligne avec celle du premier semestre",
      "the organic change in sales in the second half should be in line with that of the first; the objective of a 12% EBITA margin before restructuring costs for 2009 stands",
      None, [12.0, 12.0], base=B2, more=("Nous maintenons notre objectif de 12% de marge EBITA avant coûts de restructuration",))
guide(2009, S309, "third-quarter 2009 sales release", "le Groupe révise à la hausse son objectif 2009 de marge EBITA à environ 12,5% avant coûts de restructuration",
      "the Group raises its 2009 objective for the EBITA margin to about 12.5% before restructuring costs", None, [12.5, 12.5], base=B2,
      more=("estime que la baisse organique du chiffre d’affaires au deuxième semestre sera d’une ampleur légèrement moins importante que celle du premier semestre",))
for g in GUIDES:
    if g["translation"] is None:
        g["translation"], g["english"] = g["words"], True

DIVS = [{"published": PUB(f), "source": SID[f], "annual": DV[y], "note": f"the dividend for {y} proposed to the shareholders"} for y, f in ((2007, E07), (2008, E08))]
NOTES = []


def note(kind, f, en, *fr):
    for s in fr:
        quote(f, s)
    NOTES.append({"kind": kind, "published": PUB(f), "source": SID[f], "text": en})


note("apc", H107, "American Power Conversion is consolidated from 15 February 2007 (€733M of H1 2007 sales): organic growth leaves it out, reported growth holds it",
     "principalement le groupe APC consolidé depuis le 15 février 2007 pour 733 millions d’euros")
note("apc", E07, "American Power Conversion is consolidated from 15 February 2007 (€1,736M of 2007 sales): organic growth leaves it out, reported growth holds it; the capital "
     "increase of early 2007 paid for part of it, so EPS grew 14% and net income 21%", "principalement, APC pour 1 736 millions d’euros (consolidé depuis le 15 février 2007)",
     "l’augmentation de capital réalisée en début d’année pour financer en partie l’acquisition d’APC")
note("impairment", E08, "2008 net income is after €81M of write-downs of acquired intangibles, €70M of them in custom sensors (€6M in 2007); they stay in EPS",
     "Ce résultat reflète pour 81 millions d’euros (contre 6 millions d’euros en 2007) la dépréciation des actifs incorporels liée aux acquisitions, dont 70 millions au titre de l’activité capteurs adaptés")
note("impairment", H109, "H1 2009 net income is after €112M of restructuring costs (€52M in H1 2008) and €50M of write-downs in custom sensors (€6M); they stay in EPS",
     "Le résultat net inclut 50 millions d’euros de dépréciation de survaleurs et d’actifs incorporels, liés à l’activité capteurs adaptés, contre 6 millions d’euros au premier semestre 2008")
quote(A109, "112 millions d’euros de coûts de restructurations (contre 52 millions d’euros")
note("scrip", SCRIP, "Dividend for 2008 paid in cash or in shares at €43.46: 11,967,608 new shares (4.8% of the capital) from 29 May 2009; EPS and prices as published and as traded",
     "avec un prix d’émission fixé à 43,46 euros", "par la création de 11 967 608 actions nouvelles (4,8% du capital)")
note("areva", AREVA, "Pending: exclusive talks to buy the distribution business of Areva T&D (sales of about €1.7B in 2008) with Alstom, subject to approvals; in no figure here",
     "sa décision d’entrer en négociation exclusive avec Alstom et Schneider Electric", "un CA d’environ 1,7 milliard d’euros")

# ══════════════════════════════════════════════════════════════════
# 6. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
# The price series divides nothing and lists nothing for the rights issue of March 2007, yet every price before 2007-03-12 is the one printed
# divided by 1.012041: multiplied back, the closes sit on the market's €0.05 steps (cents from 2007-02-19) and equal the documents' highs, lows and last prices to the cent.
hl = lambda y: [max(v[0] for d, v in PX.items() if d[:4] == str(y)), min(v[1] for d, v in PX.items() if d[:4] == str(y)), PX[max(d for d in DAYS if d[:4] == str(y))][2]]
g5 = lambda rx: grab(IS06, rx + r" \| # \| # \| # \| # \| #")
hi, lo, cl = g5(r"- plus haut"), g5(r"- plus bas"), g5(r"Dernier cours de l’année \(en euros\)")
PB = {str(2006 - i): {"source": SID[IS06], "high_low_close": [hi[i], lo[i], cl[i]]} for i in range(5)}
# the 2007 document restates January and February 2007 for the rights issue, the year's low among them: its high and last price are compared
h7, c7 = grab(R07, r"- plus haut \| # \| #")[0], grab(R07, r"Dernier cours de l’année \(en euros\) \| # \| #")[0]
PB["2007"] = {"source": SID[R07], "high_low_close": [h7, None, c7]}
PB["2008"] = {"source": SID[R08], "high_low_close": [grab(R08, r"- plus haut \| # \| #")[0], grab(R08, r"- plus bas \| # \| #")[0], grab(R08, r"Dernier cours de l’année \(en euros\) \| # \| #")[0]]}
for y, x in PB.items():
    assert all(b is None or abs(a - b) < 0.0151 for a, b in zip(hl(y), x["high_low_close"])), (y, hl(y), x)
step = lambda ds: max(abs(PX[d][2] / 0.05 - round(PX[d][2] / 0.05)) for d in ds)
assert step([d for d in DAYS if "2006-01-01" <= d < "2007-02-19"]) < 0.02      # whole €0.05 steps, once the factor is undone; then cents
cents = lambda d: abs(PX[d][2] * 100 - round(PX[d][2] * 100))
assert max(cents(d) for d in DAYS if "2007-02-19" <= d < "2007-06-30") < 0.1
quote(IS06, "2007 Janvier 32 657 2 940,66 94,85 84,40")
jan = [d for d in DAYS if d[:7] == "2007-01"]
assert abs(max(PX[d][0] for d in jan) - 94.85) < 0.006 and abs(min(PX[d][1] for d in jan) - 84.40) < 0.006
assert [_day(v["date"]) for v in _c["events"]["splits"].values() if _day(v["date"]) <= "2009-12-31" and
        not (_day(v["date"])[:7] == "2007-03" and v["numerator"] == RIGHTS_FACTOR)] == [], "a factor with no encoding yet"      # retro_tool.py may add this one
PRICE = {"yahoo_symbol": "SU.PA", "years": PB, "rights_issue_2007": {"first_day_after": RIGHTS_DAY, "factor": RIGHTS_FACTOR},
         "note": "each year's high, low and last price on Euronext Paris as the documents de référence print them; prices before the first day after the rights "
                 "issue of March 2007 are put back on the basis they traded on"}

FACTS = {"_doc": ("Schneider Electric SA (Euronext Paris: SU) 2008-2009, generated by retro/generators/su/gen_su.py from the company's documents on the French registers and "
                  "in open archives (retro/README.md, 'SU'). Method r2. Do not edit by hand."),
         "ticker": "SU", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVS, "notes": NOTES,
         "events": [], "company_names": [], "splits": [], "distributions": [], "rule_t": RULE_T, "price_basis": PRICE,
         "record": {"published": "2008-05-12", "q1_2008_release": "2008-04-21", "note": "the Q1 2008 sales release was not reached and no document used names its day; 2008-04-21 is the day of the shareholders' "
                    "meeting, the earliest one assumed. The gazette of 2008-05-12 stands in for the release. For the sensitivity run only, in no model"}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_su.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
for k, v in RULE_T.items():
    print(k, v["thresholds"], v["values"])
