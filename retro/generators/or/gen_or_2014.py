#!/usr/bin/env python3
"""
Extend retro/facts/OR.json (L'Oréal S.A., Euronext Paris: OR) with 2014-2017: the facts public from 2014-01-01 to 2017-12-31, from the
company's releases in the register of regulated information, its documents de référence in the AMF's database and, for three releases of
2017 that no register holds, reprints (bnains.org, francebourse.com).

    python3 retro/generators/or/fetch_or.py DIR
    python3 -I retro/generators/or/gen_or.py DIR                   # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/or/gen_or_2010.py DIR              # 2010-2013
    python3 -I retro/generators/or/gen_or_2014.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_or_2014.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2013 sheet): this script only appends. Every figure is read by a
pattern in its own document, every rate is computed, every quoted French sentence is asserted with an English rendering beside it. A sales or
results release keeps its day and is used from the next trading day (all came after the 17:30 close); a deal release deposited after the close,
and every document de référence, is dated the next trading day.

Restatements (method r2, a recast is a vintage from its own day): the first release that prints a restated year adds a vintage of its own.
  2014-04-14  2013 sales without Galderma (IFRS 5) and Innéov (IFRS 11)
  2014-07-31  2013 results on the same basis: EPS before non-recurrent items 4.99 instead of 5.13
  2015-02-12  2012 on the same basis: 4.73 instead of 4.91
  2017-07-27  2016 without The Body Shop (IFRS 5): 6.41 instead of 6.46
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
OUT = os.path.join(ROOT, "retro", "facts", "OR.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_or import PAGES, URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2014-01-01", "2017-12-31", 59
BASE_SHA = "ed6e534a95668cb5f16f05e134e98908463d18b971c4ecba6e30ed36e7c77396"
CHECKLIST = {}
_c = retro_tool.chart("OR.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2013 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2014_2017", "price_basis_2014_2017", "one_off_tests_2014_2017")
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
    assert norm(s) in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"([-–+]?\s?\d{1,3}(?: \d{3})*(?:[,.]\d+)?)"      # a French figure: blanks between thousands, a decimal comma
num = lambda t: float(re.sub(r"\s", "", t).replace("–", "-").replace(",", "."))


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
SID, PUB = {}, {}
INFO, AMF = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/"


def source(f, title, supports, published, filed, register=INFO):
    sid = f"OR{BASE_SOURCES + 1 + len(SID)}"
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    F["sources"][sid] = {"published": published, "filed": filed, "title": title, "url": register, "supports": supports, "file": f + ".txt",
                         "document_url": URLS.get(f) or PAGES[f]}
    return f


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def release(f, title, supports, day=None, reprint=None):
    """a sales or results release, at 18:00 on its day: used from the next trading day"""
    day = day or f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    y, m, d = day.split("-")
    quote(f, f"Clichy, le {int(d)} {MOIS[int(m) - 1]} {y} à 18h00")
    assert day in PX
    name, url = reprint or ("", INFO)
    return source(f, f"L'Oréal {title}" + (f" (reprinted by {name})" if name else ""), supports, day,
                  f"released {day} 18:00 Paris time, after the close, so used from the next trading day", url)


def deal(f, title, hour, dateline):
    """a deal release: dated the next trading day when it came after the close"""
    quote(f, dateline)
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    assert day in PX
    if hour > "17:30":
        return source(f, f"L'Oréal release: {title}", "the transaction as announced", nxt(day), f"deposited {day} {hour} Paris time, after the close, so used from the next trading day")
    return source(f, f"L'Oréal release: {title}", "the matter as announced", day, f"deposited {day} {hour} Paris time, " + ("before the open" if hour < "09:00" else "before the close"))


def document(f, fy, day):
    quote(f + "-fiche", f"Fiche de dépôt n° {f} du {int(day[8:])} {MOIS[int(day[5:7]) - 1]} {day[:4]}")
    return source(f, f"L'Oréal document de référence {fy} (AMF {f})", "multi-year table, consolidated accounts, share prices", nxt(day),
                  f"filed with the AMF {day}, no hour given, so used from the next trading day", AMF)


# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order they came out
# ══════════════════════════════════════════════════════════════════
BN, FB = ("bnains.org", "https://www.bnains.org/"), ("France Bourse", PAGES["fb_128259"])
E13 = release("FCCNS123208_20140210", "2013 annual results release", "Q4 2013 sales, 2013 results, dividend")
X1 = deal("FCCNS123215_20140211", "a strategic transaction with Nestlé", "06:02", "Paris et Vevey, le 11 février 2014")
X2 = deal("FCCNS123503_20140220", "the contracts for Decléor and Carita are signed", "08:30", "Clichy, le 20 février 2014")
R13 = document("D.14-0136", 2013, "2014-03-12")
X3 = deal("FCCNS124146_20140324", "the contract to sell the stake in Galderma is signed", "08:30", "Clichy, le lundi 24 mars 2014")
X4 = deal("FCCNS124610_20140408", "the acquisition of Magic Holdings is completed", "09:30", "Clichy, le 8 avril 2014")
S114 = release("FCCNS124800_20140414", "first-quarter 2014 sales release", "Q1 2014 sales, 2013 sales restated, outlook")
X5 = deal("FCCNS125378_20140430", "the acquisition of Decléor and Carita is completed", "18:42", "Clichy, le 30 avril 2014")
X6 = deal("FCCNS126696_20140618", "L'Oréal agrees to acquire NYX Cosmetics", "18:45", "Clichy, le 18 juin 2014")
X7 = deal("FCCNS127193_20140708", "the strategic transaction with Nestlé is completed", "19:01", "Clichy, le 08 juillet 2014")
H114 = release("FCCNS127936_20140731", "first-half 2014 results release", "Q2 2014 sales, H1 2014 results, 2013 results restated, outlook")
X8 = deal("FCCNS128752_20140908", "L'Oréal agrees to acquire Niely Cosmeticos in Brazil", "09:31", "Clichy, le 8 septembre 2014")
S314 = release("FCCNS130030_20141103", "nine-month 2014 sales release", "Q3 2014 sales, outlook")
X9 = deal("FCCNS130683_20141127", "the joint venture Innéov is to end", "18:01", "Clichy, Vevey, le 27 novembre 2014")
X10 = deal("FCCNS131158_20141218", "the French competition authority's decision", "12:50", "Clichy - le 18 décembre 2014")
E14 = release("FCCNS132341_20150212", "2014 annual results release", "Q4 2014 sales, 2014 results, 2012 results restated, dividend")
R14 = document("D.15-0145", 2014, "2015-03-17")
X11 = deal("FCCNS133579_20150331", "the acquisition of Niely Cosmeticos is completed", "19:00", "Clichy, le 31 mars 2015")
S115 = release("FCCNS134175_20150420", "first-quarter 2015 sales release", "Q1 2015 sales, outlook")
H115 = release("FCCNS137302_20150730", "first-half 2015 results release", "Q2 2015 sales, H1 2015 results, outlook")
S315 = release("FCCNS139445_20151029", "nine-month 2015 sales release", "Q3 2015 sales, outlook")
X12 = deal("FCCNS140847_20160104", "L'Oréal USA acquires the assets of Raylon Corporation", "18:30", "Clichy, le 4 janvier 2016")
E15 = release("FCCNS141954_20160211", "2015 annual results release", "Q4 2015 sales, 2015 results, dividend, buyback")
R15 = document("D.16-0137", 2015, "2016-03-15")
S116 = release("FCCNS143788_20160418", "first-quarter 2016 sales release", "Q1 2016 sales, outlook")
X13 = deal("FCCNS145965_20160630", "L'Oréal agrees to acquire Atelier Cologne", "19:00", "Clichy, le 30 juin 2016")
X14 = deal("FCCNS146673_20160722", "L'Oréal agrees to acquire IT Cosmetics", "20:01", "Clichy, New-York le 22 juillet 2016")
H116 = release("FCCNS146937_20160728", "first-half 2016 results release", "Q2 2016 sales, H1 2016 results, outlook")
X15 = deal("FCCNS147603_20160831", "the acquisition of IT Cosmetics is completed", "19:30", "Clichy, New-York, le 31 août 2016")
S316 = release("FCCNS149305_20161103", "nine-month 2016 sales release", "Q3 2016 sales, outlook")
X16 = deal("FCCNS150887_20170110", "L'Oréal agrees to acquire CeraVe and two other brands", "08:32", "Clichy, New York – 10 janvier 2017")
E16 = release("bn_20170209", "2016 annual results release", "Q4 2016 sales, 2016 results, dividend, buyback", reprint=BN)
X17 = deal("FCCNS152263_20170306", "the acquisition of CeraVe, AcneFree and Ambi is completed", "08:30", "Clichy, New York – 6 mars 2017")
R16 = document("D.17-0168", 2016, "2017-03-14")
S117 = release("FCCNS153583_20170418", "first-quarter 2017 sales release", "Q1 2017 sales, outlook")
X18 = deal("FCCNS154146_20170502", "SalonCentric acquires assets of Four Star Salon Services", "08:30", "New York / Clichy, le 2 mai 2017")
X19 = deal("FCCNS155266_20170609", "exclusive talks with Natura about The Body Shop", "08:30", "Clichy – 9 juin 2017")
X20 = deal("FCCNS155636_20170627", "the contract to sell The Body Shop is signed", "08:30", "Clichy, le 27 juin 2017")
H117 = release("bn_20170727", "first-half 2017 results release", "Q2 2017 sales, H1 2017 results, 2016 results restated, outlook", reprint=BN)
X21 = deal("FCCNS157619_20170908", "the sale of The Body Shop is completed", "08:30", "Clichy, le 8 septembre 2017")
S317 = release("fb_128259", "nine-month 2017 sales release", "Q3 2017 sales, outlook", day="2017-11-02", reprint=FB)

# ══════════════════════════════════════════════════════════════════
# 2. Annual accounts: each year's own release and document
# ══════════════════════════════════════════════════════════════════
YEAR = {2013: (E13, R13), 2014: (E14, R14), 2015: (E15, R15), 2016: (E16, R16)}
OLD = F["history_vintages"][-1]
assert OLD["fy_label"] == "FY12"
CH = "Chiffre d['’]affaires "
AT = r"(?i)(?:Annexe )?2(?: :|\.) Comptes? de r[ée]sultat consolid[ée]s? compar[ée]s"
BNPA = (r"Résultat net dilué par action hors éléments non récurrents part du groupe (?:des activités poursuivies )?\((?:en )?euros\)(?: 10\.3)? ")
REPD = r"Résultat net dilué par action part du groupe \((?:en )?euros\) "
A = {2012: {"sales": 22462.7, "eps": 4.91, "eps_rep": 4.74, "op": 3697.3, "gm": 15875.0},
     2011: {"sales": 20343.1, "eps": 4.32, "eps_rep": 4.08, "op": 3292.6, "gm": 14491.6}}
for y, k in ((2012, "12"), (2011, "11")):
    assert abs(OLD["revenue_eur_b"][str(y)] * 1000 - A[y]["sales"]) < 1e-6 and OLD["eps_normalized"][str(y)] == A[y]["eps"] and OLD["eps_reported"][str(y)] == A[y]["eps_rep"]
AR = {}                                            # restated years, by the release that prints them first
for y, (e, r) in YEAR.items():
    g = {"sales": grab(e, CH + "# # #", 0, AT), "gm": grab(e, "Marge brute # # #", 0, AT), "op": grab(e, "Résultat d['’]exploitation # # #", 0, AT),
         "eps_rep": grab(e, REPD + "# # #", 0, AT), "eps": grab(e, BNPA + "# # #", 0, AT)}
    A[y] = {k: v[0] for k, v in g.items()}
    A[y].update(gm0=g["gm"][1], op0=g["op"][1], sales0=g["sales"][1], eps0=g["eps"][1])
    AR[y] = {y - i: {k: v[i] for k, v in g.items()} for i in (1, 2)}
same = lambda a, b: all(abs(a[k] - b[k]) < 1e-6 for k in ("sales", "eps", "eps_rep", "op", "gm"))
assert same(AR[2013][2012], A[2012]) and same(AR[2013][2011], A[2011]), "the 2013 release restates nothing"

# the restatement of 2013 (Galderma out under IFRS 5, Innéov at equity under IFRS 11): sales in April 2014, results in July 2014, 2012 in February 2015
RESTATED13 = {"sales": grab(S114, "Total année #")}
at14 = r"Annexe 2 : Comptes de résultat consolidés comparés"
for k, p in (("sales", CH + "11 174,6 11 342,4 #"), ("gm", "Marge brute 8 023,4 8 129,7 #"), ("op", "Résultat d['’]exploitation 2 029,0 2 025,9 #"),
             ("eps_rep", REPD + "2,85 2,81 #"), ("eps", BNPA + "2,92 2,92 #")):
    v = grab(H114, p, 0, at14)
    assert RESTATED13.setdefault(k, v) == v, "the July figure differs from April's"
assert same(AR[2014][2013], RESTATED13) and same(AR[2015][2013], RESTATED13), "2013 restated again"
RESTATED12 = AR[2014][2012]
assert same(AR[2015][2014], A[2014]) and same(AR[2016][2015], A[2015]) and same(AR[2016][2014], A[2014]), "2014 or 2015 restated"
assert (RESTATED13["sales"], RESTATED13["eps"], RESTATED12["sales"], RESTATED12["eps"]) == (22124.2, 4.99, 21638.4, 4.73)
quote(S114, "Suite à la cession, le 11 février 2014, de la participation de 50% dans Galderma, cette activité se voit appliquer la norme IFRS 5")
quote(S114, "En application de la norme IFRS 11 au 1er janvier 2014, l’entité Innéov est mise en équivalence.")
# the restatement of 2016 (The Body Shop out under IFRS 5), July 2017: columns H1 2017, H1 2016 and 2016 restated, H1 2016 and 2016 as published
RESTATED16 = {k: grab(H117, p, 0, AT) for k, p in (("sales", CH + r"13 411,9 12 496,0 # 12 894,6 25 837,1"), ("gm", r"Marge brute 9 631,4 9 048,3 # 9 333,4 18 495,4"),
              ("op", r"Résultat d['’]exploitation 2 530,4 2 385,7 # 2 363,6 4 539,9"), ("eps_rep", REPD + "3,62 2,62 # 2,62 5,50"), ("eps", BNPA + "3,88 3,63 # 3,59 6,46"))}
assert (RESTATED16["sales"], RESTATED16["op"], RESTATED16["eps"]) == (24916.3, 4506.1, 6.41), RESTATED16
quote(H117, "norme IFRS 5 sur les activités cédées")
assert [A[y]["eps"] for y in YEAR] == [5.13, 5.34, 6.18, 6.46] and [A[y]["eps_rep"] for y in YEAR] == [4.87, 8.39, 5.84, 5.5], A

# the documents de référence repeat each year's EPS and share count
quote(R13, "3,36 3,49 3,42 4,01 4,32 4,91 5,13")
quote(R14, "3,49 3,42 4,01 4,32 4,73 4,99(8) 5,34")
quote(R14, "(8) Le résultat net par action, hors éléments non récurrents, part du groupe, publié au 31 décembre 2013 s'établissait à 5,13€.")
quote(R15, "3,42 4,01 4,32 4,73 4,99 (5) 5,34 6,18")
quote(R16, "4,01 4,32 4,73 4,99 (5) 5,34 6,18 6,46")
S3 = r"(\d{3} \d{3} \d{3})"
for y, before in ((2013, "597 633 103 605 305 458"), (2014, "605 305 458 608 001 407"), (2015, "608 001 407 585 238 674"), (2016, "585 238 674 564 891 388")):
    A[y]["shares"] = grab(YEAR[y][1], f"{before} {S3}") / 1e6
    quote(YEAR[y][0], f"{A[y]['shares'] * 1e6:,.0f}".replace(",", " "))

ONEOFF = {}
for y in YEAR:                                     # the one-off tests of method r2, each year on its own release
    x = A[y]
    assert x["eps"] / 2 < x["eps_rep"] < 2 * x["eps"], (y, "one-off test")
    ONEOFF[str(y)] = {"eps_reported": x["eps_rep"], "eps_before_non_recurrent": x["eps"], "source": SID[YEAR[y][0]], "kept": True}

# ── detail: profit before non-recurrent items, tax, cash flow, investment, net debt, dividend ──
PRE = {y: grab(YEAR[y][0], f"Résultat avant impôt hors éléments non récurrents {b} #") for y, b in {2013: "3 999,7", 2014: "4 056,4", 2015: "4 197,7", 2016: "4 710,8"}.items()}
TAX = {y: grab(YEAR[y][0], "Impôt sur les résultats hors éléments non récurrents # #")[1] for y in YEAR}
PRE["13R"] = grab(H114, "Résultat avant impôt et sociétés mises en équivalence, 2 340,4 # 2 352,0")
TAX["13R"] = grab(H114, "Impôt sur les résultats hors éléments non récurrents - 564,8 # - 575,4")
assert all(0.24 < -TAX[y] / PRE[y] < 0.29 for y in PRE), (TAX, PRE)
REC = {2013: grab(R13, "2 582,9 2 971,7 #"), 2014: grab(R14, "2 861,5 3 032,4 #"), 2015: grab(R15, "3 032,4 3 125,3 #"), 2016: grab(R16, "3 125,3 3 489,8 #")}
REC["13R"] = grab(H114, "1 774,5 # 1 773,5")
assert (REC["13R"], REC[2013], REC[2016]) == (3032.4, 3117.5, 3647.2)
for k, (e, sh) in {2013: (5.13, A[2013]["shares"]), "13R": (4.99, A[2013]["shares"]), 2014: (5.34, A[2014]["shares"]), 2015: (6.18, A[2015]["shares"]), 2016: (6.46, A[2016]["shares"])}.items():
    assert abs(REC[k] / sh - e) < 0.006, (k, REC[k] / sh, e)
REC["16R"] = RESTATED16["eps"] * A[2016]["shares"]   # the release gives the EPS and the share count, not the profit itself
MBA = {y: grab(YEAR[y][0], "Marge brute d['’]autofinancement # # #")[0] for y in YEAR}
CAPEX = {y: grab(YEAR[y][0], "Acquisitions d['’]immobilisations corporelles et incorporelles # # #")[0] for y in YEAR}
MBA["13R"] = grab(H114, "Marge brute d['’]autofinancement 2 108,2 2 063,0 #")
CAPEX["13R"] = grab(H114, "Acquisitions d['’]immobilisations corporelles et incorporelles -484,8 -502,6 #")
MBA["16R"] = grab(H117, "Marge brute d['’]autofinancement 2 634,3 2 471,2 #")
CAPEX["16R"] = grab(H117, "Acquisitions d['’]immobilisations corporelles et incorporelles -641,9 -574,5 #")
DEBT = {2013: -grab(E13, "un excédent de trésorerie nette de # millions d’euros"), 2014: grab(E14, "une dette nette de # millions d’euros"),
        2015: -grab(E15, "La situation nette de trésorerie s’établit à # millions d’euros au 31 décembre 2015"),
        2016: -grab(E16, "situation nette de trésorerie est à nouveau positive et s’établit à # millions d’euros")}
assert DEBT == {2013: -2215, 2014: 671, 2015: -618, 2016: -481}, DEBT
DV = {2013: grab(E13, "dividende de # euros par action"), 2014: grab(E14, "dividende de # euros par action"), 2015: grab(E15, "dividende de # euros par action"),
      2016: grab(E16, "dividende de # euros, en croissance")}
assert DV == {2013: 2.5, 2014: 2.7, 2015: 3.1, 2016: 3.3}, DV

DIVN = [("Professional Products", "Produits Professionnels"), ("Consumer Products", "Produits Grand Public"), ("L'Oréal Luxe", "L’Oréal Luxe"), ("Active Cosmetics", "Cosmétique Active"),
        ("The Body Shop", "The Body Shop"), ("Dermatology", "Dermatologie")]
P = r"(?:- ?|\+ ?)?\d+,\d+ ?%"
G = {}
for y, (e, _) in YEAR.items():
    gs = []
    for en, frl in DIVN[:6 if y == 2013 else 5]:
        t = re.search(frl + rf" {N} ({P}) ({P}) {N} ({P}) ({P})", text(e))
        assert t, (y, en)
        quote(e, t.group(0))
        gs.append([en, num(t.group(4)), num(t.group(5).replace("%", ""))])
    gap = A[y]["sales"] - sum(x[1] for x in gs)
    assert abs(gap) < 0.6, (y, gap, gs)
    G[y] = [[n, round(v / 1000, 4), lc] for n, v, lc in gs]
G["13R"] = G[2013][:5]                             # the divisions of the 2013 release (Innéov's sales, €26M at most, still in them)
assert 0 < sum(x[1] for x in G["13R"]) * 1000 - RESTATED13["sales"] < 30
G["16R"] = G[2016][:4]
assert abs(sum(x[1] for x in G["16R"]) * 1000 - RESTATED16["sales"]) < 0.6

LINE = "hair care, hair colour, skin care, make-up and perfumes"
TR = "(translation: a particularly solid market, with steady growth while being very resilient in hard times; document de référence"
WHY = {}
for y, r, frs in ((2013, R13, ("C’est un marché particulièrement solide", "un développement régulier, tout en étant très résistant dans les")),
                  (2014, R14, ("C’est un marché particulièrement solide", "connaît un développement régulier, tout en étant très résistant")),
                  (2015, R15, ("C’est un marché particulièrement solide", "connaît un développement régulier, tout en étant très résistant")),
                  (2016, R16, ("C’est un marché particulièrement solide", "un développement régulier, tout en étant très résistant dans"))):
    for s in frs:
        quote(r, s)
    assert not re.search(r"(?i)\bcycli(que|ques|cité)\b", text(r)), (r, "read the wording first")
    WHY[y] = f"the cosmetics market: '{frs[0]}', with '{frs[1]}' {TR} {y})"



def actuals(y, r=None):
    """a year's figures as its own release prints them; r names a restatement ('13R', '16R'), which changes levels, not the growth the year's release showed"""
    c, l, z = A[y], f"FY{y % 100:02d}", r or y
    lv = {"13R": RESTATED13, "16R": RESTATED16}.get(r, c)
    tz = 2016 if r == "16R" else z                 # the July 2017 release does not restate 2016's tax before non-recurrent items
    basis = {"13R": ", restated without Galderma", "16R": ", restated without The Body Shop"}.get(r, "")
    lines = {2013: "by division, The Body Shop and dermatology", "13R": "by division and The Body Shop, without dermatology", "16R": "by division, without The Body Shop"}.get(z, "by division and The Body Shop")
    return {"prev_fy_op_margin": round(lv["op"] / lv["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit €{lv['op']:,.0f}M / sales €{lv['sales']:,.0f}M{basis}",
            "prev_fy_rec_margin": round(REC[z] / lv["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], c["sales0"]), "prev_fy_op_growth": pct(c["op"], c["op0"]),
            "prev_fy_eps_growth": pct(c["eps"], c["eps0"]), "tax_rate": round(-TAX[tz] / PRE[tz], 4),
            "tax_note": f"{l} income tax €{-TAX[tz]:,.0f}M / pre-tax profit €{PRE[tz]:,.0f}M, both before non-recurrent items" + (", as first published" if r == "16R" else basis),
            "fcf_label": l, "cf_b": round(MBA[z] / 1000, 4), "fcf_b": round((MBA[z] + CAPEX[z]) / 1000, 4), "net_debt_b": DEBT[y] / 1000,
            "groups": G[z], "groups_basis": f"{l} sales {lines}, growth at comparable structure and exchange rates"}


SG = {2013: 2.3, 2014: 1.8, 2015: 12.1, 2016: 2.3}
assert {y: pct(A[y]["sales"], A[y]["sales0"]) for y in YEAR} == SG
quote(E13, "+ 2,3 % à données publiées")
quote(E14, "+ 1,8 % à données publiées")
quote(E15, "+ 12,1 % à données publiées")
NORM = OLD["normalization"]
CONT = "; from 2012 the continuing operations, without Galderma (sold to Nestlé in July 2014)"


def hist(k, y, levels):
    if y in levels:
        return levels[y][k] / 1000 if k == "sales" else levels[y][k]
    key = {"sales": "revenue_eur_b", "eps": "eps_normalized"}[k]
    return OLD[key][str(y)]


def shares(y):
    return round(A[y]["shares"], 3) if y >= 2013 else OLD["shares_m"][str(y)] if str(y) in OLD["shares_m"] else None


def vintage(y, published, srcs, levels, act, line, normalization, whole=True):
    ys = range(y - 9, y + 1)
    return {"published": published, "sources": srcs, "company": "L'Oréal S.A.", "exchange": "Euronext Paris", "listed_symbol": "OR", "fy_label": f"FY{y % 100:02d}",
            "business_line": line, "eps_normalized": {str(x): hist("eps", x, levels) for x in ys},
            "eps_reported": {str(x): (levels[x]["eps_rep"] if x in levels else OLD["eps_reported"][str(x)]) for x in ys},
            "revenue_eur_b": {str(x): round(hist("sales", x, levels), 6) for x in ys}, "revenue_label": "consolidated sales (chiffre d'affaires consolidé)",
            "shares_m": {str(x): shares(x) for x in ys}, "margin_signal_name": "Operating margin change", **act,
            "dividend_annual": DV[y], "dividend_note": f"the dividend for {y}", "kind": "DURABLE", "why": WHY[y], "pe_window_start": f"{y - 9}-01-01", "normalization": normalization}


L13 = {2013: A[2013]}
R_A = {2013: {**A[2013], "sales": RESTATED13["sales"]}}              # April 2014: sales restated, the results not yet
R_B = {2013: {**RESTATED13}}
R_C = {2012: RESTATED12, 2013: RESTATED13}
L14 = {**R_C, 2014: A[2014]}
L15 = {**L14, 2015: A[2015]}
L16 = {**L15, 2016: A[2016]}
R_D = {**L15, 2016: RESTATED16}
ALONE = LINE + "; The Body Shop"
actA = {**actuals(2013), "groups": G["13R"], "groups_basis": actuals(2013, "13R")["groups_basis"]}
SOLD13 = "; 2013 restated without Galderma, whose sale to Nestlé was announced in February 2014"
V = [vintage(2013, PUB[R13], [SID[R13], SID[E13]], L13, actuals(2013), LINE + "; The Body Shop; half of Galderma (dermatology)", NORM),
     vintage(2013, PUB[S114], [SID[R13], SID[E13], SID[S114]], R_A, actA, ALONE, NORM + "; 2013 sales restated without Galderma, whose sale to Nestlé was announced in February 2014, the EPS not yet"),
     vintage(2013, PUB[H114], [SID[R13], SID[S114], SID[H114]], R_B, actuals(2013, "13R"), ALONE, NORM + SOLD13),
     vintage(2013, PUB[E14], [SID[R13], SID[H114], SID[E14]], R_C, actuals(2013, "13R"), ALONE, NORM + CONT),
     vintage(2014, PUB[R14], [SID[R14], SID[E14]], L14, actuals(2014), ALONE, NORM + CONT),
     vintage(2015, PUB[R15], [SID[R15], SID[E15]], L15, actuals(2015), ALONE, NORM + CONT),
     vintage(2016, PUB[R16], [SID[R16], SID[E16]], L16, actuals(2016), ALONE, NORM + CONT),
     vintage(2016, PUB[H117], [SID[R16], SID[E16], SID[H117]], R_D, actuals(2016, "16R"), LINE, NORM + CONT + "; 2016 restated without The Body Shop, whose sale to Natura was signed in June 2017")]
F["history_vintages"] += V

# ══════════════════════════════════════════════════════════════════
# 3. Results (a half-year or a year, each against the year before as its own income statement prints it) and quarterly sales
# ══════════════════════════════════════════════════════════════════
RES = {}
for y in YEAR:
    c = A[y]
    RES[f"FY {y}"] = {"sales": [c["sales"], c["sales0"]], "gm": [c["gm"], c["gm0"]], "op": [c["op"], c["op0"]], "eps": [c["eps"], c["eps0"]], "shares_m": c["shares"]}
for y, f in ((2014, H114), (2015, H115), (2016, H116), (2017, H117)):
    RES[f"H1 {y}"] = {k: grab(f, p + "# #", 0, AT) for k, p in (("sales", CH), ("gm", "Marge brute "), ("op", "Résultat d['’]exploitation "), ("eps", BNPA))}
SH = {2014: "607 829 132 608 001 407", 2015: "607 667 507 585 238 674", 2016: "564 094 688 564 891 388", 2017: "564 258 226 564 509 135"}
for y, f in ((2014, H114), (2015, H115), (2016, H116), (2017, H117)):
    RES[f"H1 {y}"]["shares_m"] = grab(f, SH[y] + " " + S3) / 1e6
for y in (2015, 2016):
    assert all(RES[f"H1 {y}"][k][1] == RES[f"H1 {y - 1}"][k][0] for k in ("sales", "gm", "op", "eps")), (y, "the half before restated")
assert RES["H1 2017"]["sales"] == [13411.9, 12496.0] and RES["H1 2017"]["op"] == [2530.4, 2385.7] and RES["H1 2017"]["eps"] == [3.88, 3.63]      # 2016 without The Body Shop
STATED = {"FY 2013": grab(E13, r"à 5,13 euros, est en croissance de #%"[:-1] + " ?%"), "FY 2014": grab(E14, "à 5,34 euros, est en croissance de # %"), "FY 2015": grab(E15, "à 6,18 euros, est en croissance de # %"),
          "FY 2016": grab(E16, "à 6,46 euros est en croissance de # %"), "H1 2015": grab(H115, "s’établit à 3,47 euros, en progression de # %"),
          "H1 2016": grab(H116, "à 3,59 euros est en progression de # %")}
STATED["H1 2014"] = 0.0                            # 2.92 on 2.92; the release prints both
quote(H117, "à 3,88 euros est en progression de + 8,1 % par rapport au premier semestre 2016")       # against 3.59 as published, The Body Shop in
STATED["H1 2017"] = pct(3.88, 3.63)                # against the restated half, the basis of the margins beside it
for k, r in RES.items():
    r["eps_pct"] = STATED[k]
    assert abs(r["eps_pct"] - pct(*r["eps"])) < 0.6, (k, r)

Q = {p["quarter"]: p["raw"]["rev_m"] for p in BASE["prints"]}
PC = r"((?:- ?|\+ ?)?\d+,\d+) ?%"
FN = r"(?:\*| ?\d| \[\d\])?"                       # a footnote mark after a line's name
SALES = {}
prior13 = {f"Q{i} 2013": grab(S114, f"Total {o} trimestre #") for i, o in ((2, "deuxième"), (3, "troisième"), (4, "quatrième"))}
prior13["Q1 2013"] = grab(S114, "Total premier trimestre # 5 638,6")
assert abs(sum(prior13.values()) - RESTATED13["sales"]) < 0.2
prior16 = {"Q2 2016": grab(H116, "Total Divisions cosmétiques # "), "Q3 2016": grab(S316, "Total Divisions cosmétiques # ")}
assert prior16 == {"Q2 2016": 6143.6, "Q3 2016": 5952.2}


def quarter(q, f, first=False, total="Total Groupe"):
    """a quarter's own columns: euros, like-for-like growth, reported growth; a first-quarter release prints both years' euros"""
    y = int(q[3:])
    out = []
    for lab in (total, "Europe de l'Ouest" + FN):
        m = next(re.finditer(lab + (rf" {N} {N} {PC} {PC}" if first else rf" {N} {PC} {PC}"), text(f)))
        quote(f, m.group(0))
        out.append([num(x) for x in m.groups()])
    t, w = out
    euros = t[1] if first else t[0]
    key = f"{q[:2]} {y - 1}"
    prior = {2014: prior13, 2017: {**prior16, "Q1 2016": Q.get("Q1 2016")}}.get(y, Q)[key]
    if first:
        assert abs(t[0] - prior) < 0.01, (q, t[0], prior)
    s = {"raw": [euros, prior], "pct": t[-1], "lfl": t[-2], "weu": w[-2]}
    assert abs(s["pct"] - (euros / prior - 1) * 100) < 0.0555, (q, s)
    Q[q] = euros
    SALES[q] = s


DIVTOT = "Total Divisions(?: opérationnelles)?"
for q, f in (("Q4 2013", E13), ("Q1 2014", S114), ("Q2 2014", H114), ("Q3 2014", S314), ("Q4 2014", E14), ("Q1 2015", S115), ("Q2 2015", H115), ("Q3 2015", S315), ("Q4 2015", E15),
             ("Q1 2016", S116), ("Q2 2016", H116), ("Q3 2016", S316), ("Q4 2016", E16), ("Q1 2017", S117), ("Q2 2017", H117), ("Q3 2017", S317)):
    quarter(q, f, first=q[:2] == "Q1", total=DIVTOT if q in ("Q2 2017", "Q3 2017") else "Total Groupe")
assert [SALES[q]["lfl"] for q in SALES] == [5.4, 3.5, 4.1, 2.3, 4.9, 4.0, 3.6, 3.7, 4.2, 4.2, 4.3, 5.6, 4.8, 4.2, 4.3, 5.1], [SALES[q]["lfl"] for q in SALES]
assert [SALES[q]["weu"] for q in SALES] == [1.6, 2.8, 2.8, -0.4, 4.3, 1.3, 2.6, 2.5, 2.7, 2.0, 1.4, 2.2, 4.6, SALES["Q1 2017"]["weu"], 3.1, 2.6], [SALES[q]["weu"] for q in SALES]
# the group's own reported growth of the two quarters after The Body Shop's sale was signed: against 2016 as published, The Body Shop in
GROUP = {"Q2 2017": grab(H117, "Total Groupe 6 564,2 [+] 4,3 % # %"), "Q3 2017": grab(S317, "Total Groupe 6 097,9 [+] 5,1 % # %")}
assert GROUP == {"Q2 2017": 3.5, "Q3 2017": -0.9}

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "Q2 {y} print (first-half sales, July)", 2: "Q3 {y} print (nine-month sales, autumn)", 3: "Q4 {y} print (annual sales and results, February)",
        4: "Q1 {n} print (first-quarter sales, spring)"}
WHAT = [("Q4 2013", E13, "annual sales and results", "FY 2013")]
for y, s1, h1, s3, e in ((2014, S114, H114, S314, E14), (2015, S115, H115, S315, E15), (2016, S116, H116, S316, E16), (2017, S117, H117, S317, None)):
    WHAT += [(f"Q1 {y}", s1, "first-quarter sales", f"FY {y - 1}"), (f"Q2 {y}", h1, "first-half sales and results", f"H1 {y}"),
             (f"Q3 {y}", s3, "nine-month sales", f"H1 {y}")] + ([(f"Q4 {y}", e, "annual sales and results", f"FY {y}")] if e else [])
for quarter_, f, what, per in WHAT:
    qn, y, s, r = int(quarter_[1]), int(quarter_[3:]), SALES[quarter_], RES[per]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    day = PUB[f]
    nx = NEXT[qn] if (qn, y) == (1, 2014) or qn != 1 else "Q2 {y} print (first-half sales and results, July)"      # one release for both from July 2014
    note = f"like-for-like sales {s['lfl']:+.1f}% in the quarter as stated (comparable structure and exchange rates); {s['pct']:+.1f}% as reported in the quarter"
    if quarter_ in GROUP:
        note += f" without The Body Shop in either year, {GROUP[quarter_]:+.1f}% with it in 2016"
    p = {"quarter": quarter_, "fy": y, "q": qn, "published": day, "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
         "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": s["raw"][0], "rev_prior_m": s["raw"][1], "results": {k: r[k] for k in ("sales", "gm", "op", "eps")}},
         "sales_b": round(s["raw"][0] / 1000, 4), "sales_pct": s["pct"], "lfl_pct": s["lfl"], "lfl_basis": "quarter", "weu_pct": s["weu"], "fwd_note": note,
         "period": per, "results_new": qn in (2, 4), "gross_margin": round(m("gm", 0), 2),
         "gross_margin_bp": round((m("gm", 0) - m("gm", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
         "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": r["eps_pct"], "shares_m": r["shares_m"], "next_print": nx.format(y=y, n=y + 1)}
    if qn == 4:
        l = f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": l, "eps_normalized": r["eps"][0], "revenue_eur_b": r["sales"][0] / 1000, "shares_m": round(r["shares_m"], 3), **actuals(y),
                          "normalization_note": f"{l} from the annual results release (€{r['eps'][0]:.2f} before non-recurrent items)"}
    F["prints"].append(p)

# ══════════════════════════════════════════════════════════════════
# 4. Objectives: every one of the range is in words, so none fills a field
# ══════════════════════════════════════════════════════════════════
def guide(fy, f, what, frw, en):
    quote(f, frw)
    assert not re.search(r"\d ?%", frw)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": what, "words": frw, "translation": en})


guide(2014, E13, "annual results release 2013", "surperformer de nouveau le marché en 2014 et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats", "outperform the market again in 2014 and achieve another year of growth in sales and profits")
guide(2014, S114, "first-quarter 2014 sales release", "surperformer de nouveau le marché en 2014 et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats", "outperform the market again in 2014 and achieve another year of growth in sales and profits")
guide(2014, H114, "first-half results release 2014", "surperformer de nouveau le marché en 2014 et à réaliser une nouvelle année de croissance du chiffre d’affaires à données comparables, d’amélioration de la rentabilité, et de progression du bénéfice net par action",
      "outperform the market again in 2014 and achieve another year of like-for-like sales growth, better profitability and higher earnings per share")
guide(2014, S314, "nine-month 2014 sales release", "une surperformance, sans doute légère, par rapport au marché cosmétique mondial, une amélioration de la rentabilité d’exploitation, et une progression du bénéfice net par action",
      "outperform the world cosmetics market, probably slightly, with better operating profitability and higher earnings per share")
guide(2015, E14, "annual results release 2014", "réaliser en 2015 une année de surperformance par rapport au marché, de croissance du chiffre d’affaires et des résultats",
      "make 2015 a year of outperforming the market and of growth in sales and profits")
guide(2015, S115, "first-quarter 2015 sales release", "nous confirmons notre confiance en une nouvelle année de surperformance par rapport au marché, de croissance du chiffre d’affaires et des résultats",
      "we confirm our confidence in another year of outperforming the market and of growth in sales and profits")
guide(2015, H115, "first-half results release 2015", "surperformer le marché cosmétique et à réaliser une année de croissance significative du chiffre d’affaires et des résultats",
      "outperform the cosmetics market and achieve a year of significant growth in sales and profits")
guide(2015, S315, "nine-month 2015 sales release", "Nous confirmons ainsi notre ambition de surperformer à nouveau le marché cosmétique en 2015 et de réaliser une croissance significative de notre chiffre d'affaires et de nos résultats",
      "we confirm our ambition of outperforming the cosmetics market again in 2015 and of achieving significant growth in sales and profits")
guide(2016, E15, "annual results release 2015", "l’ambition de surperformer le marché cosmétique et de réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "the ambition of outperforming the cosmetics market and achieving another year of growth in sales and profits")
guide(2016, S116, "first-quarter 2016 sales release", "Nous confirmons notre ambition de réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "we confirm our ambition of achieving another year of growth in sales and profits")
guide(2016, H116, "first-half results release 2016", "surperformer son marché et à réaliser en 2016 une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "outperform its market and achieve in 2016 another year of growth in sales and profits")
guide(2016, S316, "nine-month 2016 sales release", "réaliser, en 2016, une nouvelle année de progression du chiffre d’affaires et des résultats", "achieve in 2016 another year of growth in sales and profits")
guide(2017, E16, "annual results release 2016", "surperformer de nouveau le marché de la beauté en 2017 et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "outperform the beauty market again in 2017 and achieve another year of growth in sales and profits")
guide(2017, S117, "first-quarter 2017 sales release", "réaliser, en 2017, une nouvelle année de croissance du chiffre d’affaires et des résultats", "achieve in 2017 another year of growth in sales and profits")
guide(2017, H117, "first-half results release 2017", "surperformer à nouveau le marché cosmétique en 2017 et à faire progresser notre chiffre d'affaires et nos résultats",
      "outperform the cosmetics market again in 2017 and increase our sales and profits")
guide(2017, S317, "nine-month 2017 sales release", "surperformer à nouveau le marché cosmétique en 2017 et à faire progresser notre chiffre d'affaires et nos résultats",
      "outperform the cosmetics market again in 2017 and increase our sales and profits")
F["dividends"] += [{"published": PUB[e], "source": SID[e], "annual": DV[y], "note": f"the dividend for {y} the board proposed"} for y, (e, _) in YEAR.items()]

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (text only, the latest of each kind) and the readings of the live themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, en, *frs):
    for s in frs:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


for y, (e, _) in YEAR.items():
    d_ = grab(e, "Dividendes Sanofi # # #", 0, AT)[0]
    note("sanofi", e, f"Sanofi: its €{d_:,.0f}M dividend is {d_ / PRE[y] * 100:.0f}% of FY{y % 100:02d} pre-tax profit before non-recurrent items (€{PRE[y]:,.0f}M) and part of the EPS used here")
for y, f, b in ((2014, H114, "2 340,4 4 056,6"), (2015, H115, "2 352,0 4 197,6"), (2016, H116, "2 650,1 4 710,8"), (2017, H117, "2 711,9 4 867,1")):
    d_ = grab(f, "Dividendes Sanofi # #", 0, AT)[0]
    p_ = grab(f, f"Résultat avant impôt et sociétés mises en équivalence, {b} #")
    note("sanofi", f, f"Sanofi: its €{d_:,.0f}M dividend, received in the first half, is {d_ / p_ * 100:.0f}% of H1 {y} pre-tax profit before non-recurrent items (€{p_:,.0f}M) and part of the EPS used here")
for y, (e, _) in YEAR.items():
    v = grab(e, r"L'effet net de changement de structure est de # %")
    note("ysl", e, f"Changes in structure (acquisitions) added {v:.1f}% to {y} sales: like-for-like growth leaves them out")
note("ysl", H117, "Acquisitions added 1.0% to first-half 2017 sales and the sale of The Body Shop took 3.1% off them: like-for-like growth leaves both out", "+ 1,0 % du fait des acquisitions", "- 3,1 % du fait de la cession de The Body Shop")
note("ysl", S317, "Acquisitions added 1.0% to nine-month 2017 sales and the sale of The Body Shop took 3.2% off them: like-for-like growth leaves both out", "+ 1,0 % du fait des acquisitions", "- 3,2 % du fait de la cession de The Body Shop")
note("nestle", X1, "L'Oréal is to buy back 48.5M of its shares (8% of the capital) from Nestlé at €124.48 each, paid with its half of Galderma (€2.6B) and €3.4B in cash, and to cancel them, subject to antitrust clearance; "
     "the company expects over 5% more recurring EPS in a full year: no share count is changed for it", "124,48 euros", "(2,6 milliards", "pour un montant de 3,4 milliards d’euros", "un effet relutif de plus de 5% en année pleine sur le BNPA courant de L’Oréal")
note("nestle", X3, "L'Oréal has signed the sale of its half of Galderma to Nestlé, on which its buyback of 48.5M shares (8% of the capital) depends; both await antitrust clearance: no share count is changed for it",
     "L'Oréal a signé avec Nestlé le contrat de cession")
note("nestle", X7, "L'Oréal has bought back 48.5M of its shares (8% of the capital) from Nestlé, cancelled them and sold it its half of Galderma (8 July 2014); the company expects over 5% more EPS in a full year: the average "
     "share count falls only as the reports show it", "le rachat de 48 500 000 de ses propres actions (8% de son capital) détenues par Nestlé", "Les actions L’Oréal rachetées ont été immédiatement annulées.")
note("qmed", X1, "Galderma, half owned, is to go to Nestlé in the transaction announced on 11 February 2014", "la cession par L’Oréal à Nestlé de sa participation de 50% dans le")
note("qmed", X7, "Galderma, half owned until 8 July 2014, now belongs to Nestlé", "la cession de sa participation de 50% dans Galderma à Nestlé")
note("brand", X2, "L'Oréal has signed the contracts to acquire Decléor and Carita from Shiseido, subject to antitrust clearance", "avoir formalisé avec Shiseido les contrats de cession de Decléor et Carita")
note("brand", X5, "L'Oréal has completed the acquisition of Decléor and Carita (30 April 2014)", "avoir finalisé l’acquisition de Decléor et Carita")
note("brand", X6, "L'Oréal has agreed to acquire NYX Cosmetics, a U.S. make-up brand ($93M of sales in the twelve months to May 2014)", "93 millions de dollars")
note("brand", X8, "L'Oréal has agreed to acquire Niely Cosmeticos, hair care in Brazil (about €140M of 2013 sales)", "(soit 140 millions d’Euros) en 2013")
note("brand", X11, "L'Oréal has completed the acquisition of Niely Cosmeticos, hair care in Brazil (about €130M of 2014 sales)", "(soit 130 millions d’euros au taux moyen")
note("brand", X13, "L'Oréal has agreed to acquire Atelier Cologne, a niche perfume house (no price or sales given)", "la signature d’un accord en vue de l’acquisition de la Maison de Parfum Atelier Cologne")
note("brand", X14, "L'Oréal has agreed to acquire IT Cosmetics, a U.S. brand, for $1.2B in cash ($182M of sales in the last twelve months)", "un montant en numéraire de 1,2 milliards de dollars US", "182 millions de dollars US")
note("brand", X15, "L'Oréal has completed the acquisition of IT Cosmetics, a U.S. brand ($182M of sales in the last twelve months)", "la finalisation de l’acquisition de IT Cosmetics")
note("brand", X16, "L'Oréal has agreed to acquire the skin-care brands CeraVe, AcneFree and Ambi from Valeant for $1.3B in cash (about $168M of yearly sales)", "un montant en numéraire de 1,3 milliards de dollars US", "168 millions de dollars US")
note("brand", X17, "L'Oréal has completed the acquisition of the skin-care brands CeraVe, AcneFree and Ambi from Valeant (6 March 2017)", "avoir finalisé aujourd’hui l’acquisition des marques de soins de la peau de Valeant")
note("magic", X4, "L'Oréal has completed the acquisition of Magic Holdings in China (about €166M of 2013 sales), its largest in the Chinese beauty market", "un chiffre d’affaires d’environ 166 millions d’euros", "l’acquisition est maintenant effective")
note("salon", X12, "L'Oréal USA has agreed to acquire the assets of the salon distributor Raylon Corporation (no price or sales given)", "la signature d’un accord pour l’acquisition des actifs de Raylon Corporation")
note("salon", X18, "L'Oréal USA's SalonCentric acquires assets of the salon distributor Four Star Salon Services (no price or sales given)", "d'actifs de Four Star Salon Services")
note("inneov", X9, "27 November 2014: L'Oréal and Nestlé plan to end their food-supplement joint venture Innéov in the first quarter of 2015 (€52M of 2013 sales)", "un chiffre d’affaires de 52 millions d’euros", "au premier trimestre 2015")
note("antitrust", X10, "18 December 2014: the French competition authority has fined makers of household and hygiene products, L'Oréal among them, for conduct in the early 2000s; the company will appeal", "L’Oréal fera appel de cette décision.")
note("buyback", H115, "The board cancelled the 2,905,000 shares bought back under its decision of 29 November 2013 (22 April 2015)", "l’annulation de 2 905 000 actions acquises dans le cadre du programme de rachat décidé par le Conseil du 29 novembre 2013")
note("buyback", E15, "The board has decided to buy back up to €500M of shares in the first half of 2016, to be cancelled: no share count is changed for it", "au cours du premier semestre 2016 à des rachats d’actions L’Oréal pour un montant maximum de 500 millions d’euros")
note("buyback", S116, "L'Oréal bought back 3,202,500 shares, to be cancelled, between 15 February and 18 March 2016: no share count is changed for it", "3 202 500 de ses actions")
note("buyback", E16, "The board has decided to buy back up to €500M of shares in the first half of 2017, to be cancelled: no share count is changed for it", "au cours du premier semestre 2017 à des rachats d’actions L’Oréal pour un montant maximum de 500 millions d’euros")
note("buyback", H117, "L'Oréal cancelled 2,846,604 shares bought back under the board's decision of 9 February 2017 (31 May 2017)", "2 846 604 actions L’Oréal")
note("retail", E16, "L'Oréal is to explore every strategic option for the capital of The Body Shop; nothing is decided", "toutes les options stratégiques concernant le capital de The Body Shop")
note("retail", X19, "L'Oréal has a firm offer from Natura Cosméticos for The Body Shop (€1.0B of enterprise value, €921M of 2016 sales) and has exclusive talks", "The Body Shop à 1,0 milliard d’euros en valeur d’entreprise", "un chiffre d’affaires consolidé de 921 millions d’euros")
note("retail", X20, "L'Oréal has signed the sale of The Body Shop to Natura, subject to antitrust clearance", "avoir signé le contrat de cession avec Natura")
note("retail", X21, "L'Oréal has completed the sale of The Body Shop to Natura (7 September 2017)", "ont finalisé le 7 septembre 2017 l’accord définitif de cession de The Body Shop à Natura")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

# each document de référence is read for the themes live, or going live, while it is in force
EC = {2013: "e-commerce crée une proximité renforcée entre L’Oréal et ses", 2014: "digitale et du e-commerce crée une proximité", 2015: "Cela fait du e-commerce l’équivalent",
      2016: "Nos ventes e-commerce ont progressé de + 33 %"}
READS = []
for y, (_, r) in YEAR.items():
    t = text(r)
    doc = f"the document de référence {y}"
    assert not re.search(r"(?i)\bcloud|informatique en nuage|infonuagique|\bnuages? informatique|\bstreaming\b|transition énergétique|accord de paris|\bamazon\b", t), r
    quote(r, EC[y])
    row = lambda theme, txt, s: READS.append({"theme": theme, "published": PUB[r], "source": SID[r], "applies": False, "text": txt, "searched": s})
    row("CLOUD", f"{doc} nowhere names cloud computing", "cloud, informatique en nuage, infonuagique, nuage informatique")
    row("ECOMMERCE", f"{doc} names e-commerce only as a growing way to sell its brands, never as a risk to them", "e-commerce, vente en ligne, ventes en ligne, Amazon: every passage read")
    row("STREAMING", f"{doc} nowhere names streaming", "streaming")
    cop = len(re.findall(r"COP ?21", t))
    assert bool(cop) == (y >= 2015), (y, cop)
    row("ENERGY_TRANSITION", f"{doc} " + ("names the Paris climate conference only for its own commitments" if cop else "nowhere names an energy transition"), "transition énergétique, accord de Paris, COP21")
F["theme_reads"] += READS

# ══════════════════════════════════════════════════════════════════
# 6. Prices as traded, against the year's high, low and last price of each document
# ══════════════════════════════════════════════════════════════════
HLC = {2013: [grab(R13, "Cours le plus haut # euros"), grab(R13, "Cours le plus bas # euros"), grab(R13, "Cours au 31 décembre 2013 # euros")],
       2014: [grab(R14, r"Code Isin : FR0000120321\. # euros"), grab(R14, "le 30 décembre 2014 # euros"), grab(R14, "Cours au 31 décembre 2014 # euros")],
       2015: [grab(R15, "Cours le plus haut # euros"), grab(R15, "Cours le plus bas # euros"), grab(R15, "Cours au 31 décembre 2015 # euros")],
       2016: [float(quote(R16, "Cours le plus haut 177, 90 euros")[19:26].replace(" ", "").replace(",", ".")), grab(R16, "Cours le plus bas # euros"), grab(R16, "Cours au 30 décembre 2016 # EUROS")]}
PB = {}
for y, v in HLC.items():
    dd = [d for d in DAYS if d[:4] == str(y)]
    have = [max(PX[d][0] for d in dd), min(PX[d][1] for d in dd), PX[dd[-1]][2]]
    assert all(abs(a - b) < 0.011 for a, b in zip(v[:2], have)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[YEAR[y][1]], "high_low_close": v}
    if dd[-1] < f"{y}-12-30" or y == 2015:
        PB[str(y)]["series_ends"] = dd[-1]          # Yahoo's series has no 31 December session in 2015: the last price can't be compared
    else:
        assert abs(v[2] - have[2]) < 0.011, (y, v, have)
assert [x.get("series_ends") for x in PB.values()] == [None, None, "2015-12-30", None], PB
F["price_basis_2014_2017"] = {"years": PB, "note": "each year's high, low and last price on Euronext Paris as the documents de référence print them; Yahoo's series has no session on 24 and 31 December "
                              "2015, so that last price is not compared"}
F["one_off_tests_2014_2017"] = ONEOFF
F["_doc_2014_2017"] = "2014-2017 appended by retro/generators/or/gen_or_2014.py (retro/README.md, 'OR 2014-2017')."
for k in LISTS:                                    # every earlier fact stands unchanged, in its place
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
    new = [x["published"] for x in F[k][len(BASE[k]):]]
    assert new == sorted(new), (k, "not in date order")
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
order = [k for k in BASE] + [k for k in NEW_KEYS]
out = dump({k: F[k] for k in order})
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_or_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
