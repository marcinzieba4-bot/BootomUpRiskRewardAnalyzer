#!/usr/bin/env python3
"""
Generate retro/facts/OR.json (L'Oréal S.A., Euronext Paris: OR) for 2008-2009 from the documents' converted text.

    python3 retro/generators/or/fetch_or.py DIR
    python3 -I retro/generators/or/gen_or.py DIR [--check]

L'Oréal files nothing with the SEC: the documents come from three official French registers and, for five releases none of them holds, from
the reprints on francebourse.com (fetch_or.py lists the exact URLs). Every raw figure is read by a pattern in its own document, every rate is
computed here, every quotation is asserted, and DIR/checklist_or.json lists the strings for retro/tools/verbatim.py. The next range appends.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "OR.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_or import PAGES, URLS, balo_url  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}
_c = retro_tool.chart("OR.PA")
_off = _c["meta"]["gmtoffset"]
_day = lambda t: dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = re.sub(r"\s+", " ", fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert re.sub(r"\s+", " ", s) in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"([-–+]?\s?\d{1,3}(?: \d{3})*(?:[,.]\d+)?)"      # a French figure: blanks between thousands, a decimal comma


def num(t):
    t = re.sub(r"\s", "", t).replace("–", "-").replace(",", ".")
    return float(t)


def grab(f, pat, nth=0, after=None):
    """The figures at the '#' marks of the nth match of a pattern (after an anchor); the matched text goes to the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    ms = list(re.finditer(pat.replace("#", N), t[lo:]))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v


REGISTER = {"info": "https://www.info-financiere.gouv.fr/", "amf": "https://bdif.amf-france.org/", "balo": "https://www.journal-officiel.gouv.fr/pages/balo/"}


def source(sid, f, title, supports, published, filed, register):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": REGISTER.get(register) or PAGES[f], "supports": supports,
                    "file": f + ".txt", "document_url": URLS.get(f) or PAGES.get(f) or balo_url(f)}
    return f


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
AFTER = "after the close, so used from the next trading day"

# ══════════════════════════════════════════════════════════════════
# 1. Sources. 'file' and 'document_url' stay in the sheet and never reach a model
# ══════════════════════════════════════════════════════════════════
quote("D.07-0241-fiche", "Fiche de dépôt n° D.07-0241 du 29 mars 2007")
quote("D.08-0153-fiche", "Fiche de dépôt n° D.08-0153 du 27 mars 2008")
quote("D.09-0141-fiche", "Fiche de dépôt n° D.09-0141 du 20 mars 2009")
doc = lambda sid, f, fy, day: source(sid, f, f"L'Oréal document de référence {fy} (AMF {f})", "ten-year table, consolidated accounts, sales by division, share prices",
                                     nxt(day), f"filed with the AMF {day}, no hour given, so used from the next trading day", "amf")
E05 = source("OR0", "CP.06.028179", "L'Oréal 2005 annual results release (AMF CP.06.028179)", "2005 sales by region, like-for-like growth", "2006-02-16",
             "released 2006-02-16 08:55 Paris time, before the open", "amf")
R06 = doc("OR1", "D.07-0241", 2006, "2007-03-29")
H107 = source("OR2", "200709210714509", "L'Oréal half-year accounts and report to 30 June 2007 (BALO of 2007-09-21)",
              "H1 2007 and H1 2006 figures, 2007 sales objective", "2007-09-21", "official gazette of 2007-09-21, no hour given, so used from the next trading day", "balo")
S307 = source("OR3", "200711140717083", "L'Oréal nine-month 2007 sales (BALO of 2007-11-14)", "sales by quarter, 2007 and 2006, like-for-like growth",
              "2007-11-14", "official gazette of 2007-11-14, no hour given, so used from the next trading day", "balo")
S407 = source("OR4", "fb_22761", "L'Oréal 2007 annual sales release (reprinted by France Bourse)", "Q4 and full-year 2007 sales by division and region",
              "2008-01-24", f"released 2008-01-24 17:45 Paris time, {AFTER}", "page")
E07 = source("OR5", "fb_23729", "L'Oréal 2007 annual results release (reprinted by France Bourse)", "2007 results, dividend, 2008 sales objective",
             "2008-02-13", f"released 2008-02-13 18:00 Paris time, {AFTER}", "page")
R07 = doc("OR6", "D.08-0153", 2007, "2008-03-27")
S108 = source("OR7", "fb_26030", "L'Oréal first-quarter 2008 sales release (reprinted by France Bourse)", "Q1 2008 sales, 2008 sales objective",
              "2008-04-15", f"released 2008-04-15 17:45 Paris time, {AFTER}", "page")
S208 = source("OR8", "fb_28990", "L'Oréal first-half 2008 sales release (reprinted by France Bourse)", "Q2 and H1 2008 sales, 2008 sales objective",
              "2008-07-17", f"released 2008-07-17 17:45 Paris time, {AFTER}", "page")
S308 = source("OR9", "FCCNS014781_20081030", "L'Oréal nine-month 2008 sales release", "Q3 2008 sales, 2008 objectives", "2008-10-30",
              f"released 2008-10-30 17:45 Paris time, {AFTER}", "info")
E08 = source("OR10", "FCCNS017260_20090216", "L'Oréal 2008 annual results release", "Q4 2008 sales, 2008 results, dividend", "2009-02-16",
             f"released 2009-02-16 18:15 Paris time, {AFTER}", "info")
R08 = doc("OR11", "D.09-0141", 2008, "2009-03-20")
S109 = source("OR12", "FCCNS019261_20090506", "L'Oréal first-quarter 2009 sales release", "Q1 2009 sales, outlook", "2009-05-06",
              f"released 2009-05-06 17:50 Paris time, {AFTER}", "info")
S209 = source("OR13", "fb_49168", "L'Oréal first-half 2009 sales release (reprinted by France Bourse)", "Q2 and H1 2009 sales, outlook", "2009-07-30",
              f"released 2009-07-30 17:45 Paris time, {AFTER}", "page")
H109 = source("OR14", "FCCNS021890_20090827", "L'Oréal first-half 2009 results release", "H1 2009 and H1 2008 results, outlook", "2009-08-27",
              f"released 2009-08-27 18:00 Paris time, {AFTER}", "info")
S309 = source("OR15", "FCCNS023487_20091105", "L'Oréal nine-month 2009 sales release", "Q3 2009 sales, outlook", "2009-11-05",
              f"released 2009-11-05 17:55 Paris time, {AFTER}", "info")
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = lambda f: SOURCES[SID[f]]["published"]
for f, s in ((E05, "Clichy, le jeudi 16 février 2006, 8 h 55"), (S407, "Clichy, le 24 janvier 2008, 17h45"), (E07, "Clichy, le 13 février 2008 - 18h00"),
             (S108, "Clichy, le mardi 15 avril 2008 - 17h45"), (S208, "Clichy, le 17 juillet 2008 - 17h45"), (S308, "Clichy, le 30 octobre 2008 à 17 heures 45"),
             (E08, "Clichy, le 16 février 2009 à 18h15"), (S109, "Clichy, le 06 mai 2009 à 17h50"), (S209, "Clichy, le 30 juillet 2009 à 17h45"),
             (H109, "Clichy, le 27 août 2009 à 18h00"), (S309, "Clichy, le 5 novembre 2009 à 17h 55")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: the ten-year table of the document de référence 2006, then the income statements of the later ones
# ══════════════════════════════════════════════════════════════════
# French GAAP, 2003 back to 1996 with 1998 twice: '1998(1)' is pro forma on the accounting of 1999
KF = ["2003", "2002", "2001", "2000", "1999", "1998pf", "1998", "1997", "1996"]
quote(R06, "2003 2002 2001 2000(2) 1999(1)(2) 1998(1) 1998 1997 1996")
ONE = r"(\d{1,2} \d{3}|\d{3}|\d+,\d+)"            # one cell of the table: '1 125 979' is 1,125 and 979


def frow(first):
    v = grab(R06, re.escape(first) + " " + " ".join([ONE] * 8), 0, r"2003 2002 2001 2000\(2\) 1999\(1\)\(2\) 1998\(1\)")
    return dict(zip(KF, [num(first)] + v))


FR = {}
for k, first in (("sales", "14 029"), ("pretax", "1 870"), ("eps", "2,45"), ("div", "0,73")):
    FR[k] = frow(first)
sh = grab(R06, r"676 021 722 " + " ".join([r"(\d{3} \d{3} \d{3})"] * 8))
FR["shares"] = dict(zip(KF, [676.021722] + [x / 1e6 for x in sh]))
assert FR["pretax"] == dict(zip(KF, (1870, 1698, 1502, 1322, 1125, 979, 1339, 1183, 1011))) and FR["sales"]["1997"] == 10537 and FR["eps"]["1997"] == 0.95 and FR["eps"]["1996"] == 0.84 and FR["sales"]["1998pf"] == 9588 and FR["sales"]["1998"] == 11498
fr04 = {"sales": grab(R06, r"Chiffre d’affaires consolidé 15 790 14 533 13 641 13 641 Chiffre d’affaires consolidé #"),
        "pretax": grab(R06, r"des sociétés intégrées # En % du chiffre d’affaires 16,1"), "eps": grab(R06, r"part du groupe\(7\) # ")}
assert fr04 == {"sales": 14534.0, "pretax": 2063.0, "eps": 2.46}, fr04
# IFRS from 2004; 2004 is the pro forma column the company compares with (Sanofi-Synthélabo's dividend instead of its equity share)
IFRS = {}
sales06 = grab(R06, r"Chiffre d’affaires \(note 3\) # # #")
op06, gm06 = grab(R06, r"Résultat d’exploitation # # #", 0, r"Chiffre d’affaires \(note 3\)"), grab(R06, r"Marge brute # # #", 0, r"Chiffre d’affaires \(note 3\)")
eps06 = grab(R06, r"Résultat net dilué par action hors éléments non récurrents part du groupe \(euros\) \(note 9\) # # #")
rep06 = grab(R06, r"Résultat net dilué par action part du groupe \(euros\) \(note 9\) # # #")
rec06 = grab(R06, r"Résultat net hors éléments En % du chiffre d’affaires 11,4 non récurrents part du groupe # # #")
shr06 = [x / 1e6 for x in grab(R06, r"pondéré dilué " + " ".join([r"(\d{3} \d{3} \d{3})"] * 3))]
mba06 = grab(R06, r"Marge brute d’autofinancement # # #", 0, r"et dettes financières 2 175")
debt06 = grab(R06, r"courantes et non courantes # # # # et dettes financières")
for i, y in enumerate(("2006", "2005", "2004")):
    IFRS[y] = {"sales": sales06[i], "op": op06[i], "gm": gm06[i], "eps": eps06[i], "eps_rep": rep06[i], "rec": rec06[i], "shares": shr06[i], "mba": mba06[i],
               "debt": debt06[i]}
is07 = lambda pat, nth=0: grab(R07, pat, nth, r"COMPTES DE RÉSULTAT CONSOLIDÉS COMPARÉS En millions")
is08 = lambda pat, nth=0: grab(R08, pat, nth, r"1\.1\. Comptes de résultat consolidés comparés")
a07 = {"sales": is07(r"Chiffre d’affaires \(note 3\) # # #"), "gm": is07(r"Marge brute # # #"), "op": is07(r"Résultat d’exploitation # # #"),
       "eps": is07(r"Résultat net dilué par action hors éléments non récurrents part du groupe \(euros\) \(note 10\) # # #"),
       "eps_rep": is07(r"Résultat net dilué par action part du groupe \(euros\) \(note 10\) # # #")}
a08 = {"sales": is08(r"Chiffre d’affaires 3 # # #"), "gm": is08(r"Marge brute # # #"), "op": is08(r"Résultat d’exploitation # # #"),
       "eps": is08(r"Résultat net dilué par action hors éléments non récurrents part du groupe \(euros\) 10 # # #"),
       "eps_rep": is08(r"Résultat net dilué par action part du groupe \(euros\) 10 # # #")}
sh07 = grab(R07, r"649 598 404 649 598 404 630 892 470 615 723 220 (\d{3} \d{3} \d{3})")
sh08 = grab(R08, r"Résultat net hors éléments non récurrents dilué par action # (\d{3} \d{3} \d{3}) 3,49")
r08 = grab(R08, r"# 590 920 078 3,49")
r07 = grab(E07, r"Résultat net part du groupe hors éléments non récurrents \(1\) # # 11,20%")
IFRS["2007"] = {**{k: v[0] for k, v in a07.items()}, "rec": r07[1], "shares": sh07 / 1e6}
IFRS["2008"] = {**{k: v[0] for k, v in a08.items()}, "rec": r08, "shares": sh08[1] / 1e6}
for y, i in (("2006", 1), ("2005", 2)):
    assert all(a07[k][i] == IFRS[y][k] for k in a07), (y, "restated in the 2007 document")
for y, i in (("2007", 1), ("2006", 2)):
    assert all(a08[k][i] == IFRS[y][k] for k in a08), (y, "restated in the 2008 document")
assert abs(IFRS["2007"]["shares"] - 606.012471) < 1e-9 and abs(IFRS["2008"]["shares"] - 590.920078) < 1e-9 and r08 == 2063.6
for f in (R07, R08):                               # the ten-year tables of the later documents repeat the older years
    quote(f, "0,95 1,06 1,06 1,22 1,52 1,82" if f == R07 else "1,06 1,06 1,22 1,52 1,82")
quote(R07, "10 537 11 498 9 588 10 751 12 671 13 740")
quote(R08, "11 498 9 588 10 751 12 671 13 740")
quote(R07, "2,15 2,45 2,46")
quote(R08, "2,45 2,46")
quote(R06, "avant prise en compte de la provision pour dépréciation des actions propres, des plus et moins-values sur actifs immobilisés, des coûts de restructuration et de l’amortissement des écarts d’acquisition")
quote(R06, "en remplaçant la quote-part de résultat net de Sanofi-Synthélabo, soit 293,5 millions d’euros, par les dividendes perçus, soit 145,9 millions d’euros")


def hist(k, y):
    y = str(y)
    return IFRS[y][k] if y in IFRS else FR[k]["1998pf" if y == "1998" else y]


# the one-off tests of method r2 on the years kept: EPS as reported against EPS before the one-offs
for y, x in IFRS.items():
    assert x["eps"] / 2 < x["eps_rep"] < 2 * x["eps"], (y, "one-off test")


# ── rule T, each change on one accounting basis; public on 2008-01-04 ──
def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


PAIRS = {}
for y in range(1998, 2007):                        # 1999 against 1998 pro forma; 2004 against 2003 in French GAAP; IFRS from 2005
    if y >= 2005:
        PAIRS[y] = {k: [IFRS[str(y - 1)][j], IFRS[str(y)][j]] for k, j in (("sales", "sales"), ("profit", "op"), ("eps", "eps"))}
    else:
        a = {"2004": fr04}.get(str(y)) or {k: FR[k][str(y)] for k in fr04}
        b = {k: FR[k]["1998pf" if y == 1999 else str(y - 1)] for k in fr04}
        PAIRS[y] = {k: [b[j], a[j]] for k, j in (("sales", "sales"), ("profit", "pretax"), ("eps", "eps"))}
RULE_T = {}
for k, unit in (("sales", 1), ("op_margin", 10), ("weu", 1), ("gross_margin", 10), ("eps", 1)):
    raw, vals = {}, {}
    if k == "weu":
        w5 = grab(E05, r"Europe de l'Ouest 6 742 #")
        w6 = grab(R06, r"Europe de l’Ouest 6 992 #")
        raw, vals = {"2005": {"stated": w5}, "2006": {"stated": w6}}, {"2005": w5, "2006": w6}
    elif k == "gross_margin":
        for y in (2005, 2006):
            raw[str(y)] = {"sales_m": [IFRS[str(y - 1)]["sales"], IFRS[str(y)]["sales"]], "profit_m": [IFRS[str(y - 1)]["gm"], IFRS[str(y)]["gm"]]}
    elif k == "op_margin":
        raw = {str(y): {"sales_m": p["sales"], "profit_m": p["profit"]} for y, p in PAIRS.items()}
    else:
        raw = {str(y): {"m": p[k]} for y, p in PAIRS.items()}
    for y, r in raw.items():
        if "m" in r:
            vals[y] = round((r["m"][1] / r["m"][0] - 1) * 100, 2)
        elif "profit_m" in r:
            vals[y] = round((r["profit_m"][1] / r["sales_m"][1] - r["profit_m"][0] / r["sales_m"][0]) * 10000, 1)
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw, "source": "OR0, OR1" if k == "weu" else "OR1", "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before as its own document prints it
# ══════════════════════════════════════════════════════════════════
RES = {}
g = lambda pat, nth=0: grab(H107, pat, nth)
s7 = grab(H107, r"# 7 785,5 15 790,1 Coût des ventes")
gm7, op7 = g(r"Marge brute # # 11 221,0"), g(r"Résultat d'exploitation 3 (1 440,9) (1 333,4) 2 540,9")
ep7 = g(r"Résultat net dilué par action hors éléments non récurrents part du groupe \(euros\) 7 # # 2,98")
RES["H1 2007"] = {"sales": [s7, 7785.5], "gm": gm7, "op": op7, "eps": ep7, "eps_pct": g(r"le BNPA s’élève à 1,94 euro, en progression de #%"),
                  "shares_m": grab(H107, r"1 181,1 (\d{3} \d{3} \d{3}) 1,94") / 1e6}
assert s7 == 8514.3 and op7 == [1440.9, 1333.4] and gm7 == [6085.9, 5566.6]
Y7 = {"sales": [IFRS["2007"]["sales"], IFRS["2006"]["sales"]], "gm": [IFRS["2007"]["gm"], IFRS["2006"]["gm"]], "op": [IFRS["2007"]["op"], IFRS["2006"]["op"]]}
quote(E07, "Chiffre d'affaires 17 062,6 15 790,1 14 532,5")
quote(E07, "Marge brute 12 121,6")
quote(E07, "Marge brute 11 221 71,1% 12 122 71,0% +8,0%")
opm = grab(E07, r"Résultat d'exploitation # 16,1% # 16,6% \+11,3%")
assert opm == [2541.0, 2827.0]
Y7["op"] = [2827.0, 2541.0]                        # the release prints the two years' operating result in whole millions
RES["FY 2007"] = {**Y7, "gm": [12121.6, 11221.0], "eps": grab(E07, r"BNPA\(2\) \(en euro\) # # 13,00%")[::-1], "eps_pct": grab(E07, r"BNPA\(2\) \(en euro\) 2,98 3,36 #%"),
                  "shares_m": grab(E07, r"Nombre d'actions moyen dilué 615 723 220 (\d{3} \d{3} \d{3})") / 1e6}
e8 = lambda pat, nth=0: grab(E08, pat, nth)
RES["FY 2008"] = {"sales": e8(r"Chiffre d['’]affaires # # 15 790,1"), "gm": e8(r"Marge brute # # 11 221,0"), "op": e8(r"Résultat d['’]exploitation # # 2 540,9"),
                  "eps": e8(r"Résultat net dilué par action hors éléments non récurrents part du groupe \(euros\) # # 2,98"), "eps_pct": e8(r"\+ ?#% à données publiées", 1),
                  "shares_m": 590.920078}
quote(E08, "590 920 078")
h9 = lambda pat, nth=0: grab(H109, pat, nth)
c9 = lambda lab: (lambda v: [v[1], v[0]])(h9(lab))
RES["H1 2009"] = {"sales": c9(r"Chiffre d’affaires # 100% 17 541,8 100% # 100%"), "gm": c9(r"Marge brute # 71,4% 12 354,6 70,4% # 70,2%"),
                  "op": c9(r"Résultat d’exploitation # 17,3% 2 724,6 15,5% # 15,7%"), "eps": c9(r"BNPA \*\* \(en euro\) # 3,49 # -1,5%"),
                  "eps_pct": h9(r"BNPA \*\* \(en euro\) 2,11 3,49 2,08 #%"), "shares_m": h9(r"595 928 002 590 920 078 (\d{3} \d{3} \d{3})") / 1e6}
assert RES["FY 2008"]["eps_pct"] == 3.8 and RES["FY 2008"]["eps"] == [3.49, 3.36] and RES["H1 2009"]["eps"] == [2.08, 2.11], RES
quote(H109, "Les pertes et gains de change, précédemment présentés sur une ligne distincte, ont été reclassés dans les différentes lignes composant le résultat d'exploitation.")
for k, r in RES.items():
    assert abs(r["eps_pct"] - pct(*r["eps"])) < 0.6, (k, r)      # as stated, on unrounded per-share figures

# ══════════════════════════════════════════════════════════════════
# 4. Full-year detail and the history vintages
# ══════════════════════════════════════════════════════════════════
DIV = [("Professional Products", "Produits Professionnels"), ("Consumer Products", "Produits Grand Public"), ("Luxury Products", "Produits de Luxe"), ("Active Cosmetics", "Cosmétique Active")]
G = {}
quote(R06, "BRANCHE COSMÉTIQUE : chiffre d’affaires 2006")
G[2006] = [[en, *grab(R06, fr + r" # # %")] for en, fr in DIV] + [["The Body Shop", *grab(R06, r"The Body Shop \(4\) # # %")], ["Dermatology", *grab(R06, r"Dermatologie # # %", 0, r"The Body Shop \(4\) 435")]]
G[2007] = [[en, *grab(E07, fr + r" # # %", 0, r"I - Chiffre d'affaires par divisions")] for en, fr in DIV] + [
    ["The Body Shop", *grab(E07, r"The Body Shop # # %", 0, r"I - Chiffre d'affaires par divisions")], ["Dermatology", *grab(E07, r"Dermatologie\(1\) # # %")]]
tab = lambda f, lab: grab(f, lab + r" # # ?% # ?% # # ?% # ?%", 0, r"4ème trimestre 2008")
G[2008] = [[en, *tab(E08, fr)[3:5]] for en, fr in DIV] + [["The Body Shop", *tab(E08, "The Body Shop")[3:5]], ["Dermatology", *tab(E08, r"Dermatologie\(1\)")[3:5]]]
for y, gs in G.items():
    gap = IFRS[str(y)]["sales"] - sum(x[1] for x in gs)      # cosmetics sold outside the four divisions, mostly by mail order
    assert 0 < gap < 90, (y, gap, gs)
    G[y] = [[n, round(v / 1000, 4), lc] for n, v, lc in gs]
quote(R06, "est constitué, pour l’essentiel, de la vente à distance de produits cosmétiques")
capex = {2006: -grab(R06, r"Résultat net 2 062 # Investissements corporels et incorporels"), 2007: -grab(E07, r"Les investissements, à # millions d'euros"),
         2008: grab(E08, r"Acquisitions d'immobilisations corporelles et incorporelles # -776,0")}
mba = {2006: grab(R06, r"Marge brute d’autofinancement # 2 130 1 923 1 923"), 2007: grab(E07, r"La marge brute d'auto-financement au 31 décembre 2007, s'élève à # millions d'euros"),
       2008: grab(E08, r"Marge brute d'autofinancement # 2 720,4")}
debt = {2006: grab(R06, r"La dette nette du groupe au 31 décembre 2006 ressort à # millions"), 2007: grab(E07, r"La dette nette au 31 décembre 2007, ressort à # millions"),
        2008: round(sum(grab(E08, rf"Emprunts et dettes financières {w} #") for w in ("non courants", "courants")) - grab(E08, r"Trésorerie et équivalents de trésorerie #"))}
assert debt[2008] == 3700                          # borrowings less cash in the release's balance sheet, the figure of the document's ten-year table
quote(R08, "1 568 1 568 2 217 3 329 2 373 3 700")
TAX = {2006: grab(R06, r"Impôts sur les résultats hors éléments non récurrents – 730 #"), 2007: grab(E07, r"Impôt sur les résultats hors éléments non récurrents -803 #"),
       2008: -grab(E08, r"L’impôt ressort à # millions d’euros")}
PRE = {2006: grab(R06, r"hors éléments non récurrents 2 370 # \+ 11,3"), 2007: grab(E07, r"Résultat avant impôt hors éléments non récurrents 2 638 # 9,80%"),
       2008: grab(E08, r"Résultat avant impôt hors éléments non récurrents 2 896 #")}

WHY = {2006: ("its document de référence 2006 describes a maker of hair care, hair colour, skin care, make-up and perfumes, sold through salons, mass retail, "
              "department stores and pharmacies, and nowhere calls the business cyclical", []),
       2007: ("'notre activité s'est toujours révélée très résistante dans les périodes de crise' (translation: our business has always proved very resilient in "
              "periods of crisis; document de référence 2007)", ["s’est toujours révélée très résistante dans les périodes de crise"]),
       2008: ("'le marché cosmétique a toujours démontré une capacité de résistance en temps de crise' (translation: the cosmetics market has always shown "
              "a capacity to resist in times of crisis; document de référence 2008)", ["démontré une capacité de résistance en temps de crise"])}
for fy, f in ((2006, R06), (2007, R07), (2008, R08)):
    assert not re.search(r"(?i)\bcycli(que|ques|cité)\b", text(f)), (fy, "read the wording first")
quote(E07, "notre activité s'est toujours révélée très résistante dans les périodes de crise")
quote(E08, "marché cosmétique a toujours démontré une capacité de résistance en temps de crise")
DV = {2006: grab(R06, r"Dividende net\(3\)\(4\) #\(5\)"), 2007: grab(E07, r"le versement d'un dividende de # E par action"), 2008: grab(E08, r"versement d’un dividende de # € par action")}
assert DV == {2006: 1.18, 2007: 1.38, 2008: 1.44}

NORM = ("the company's net profit per share before non-recurrent items, diluted (résultat net dilué par action hors éléments non récurrents, part du groupe): it leaves out "
        "capital gains and losses, asset impairment and restructuring costs with their tax; to 2003 the French GAAP 'bénéfice net opérationnel part du groupe' "
        "per share, also before goodwill amortisation; from 2004 IFRS, 2004 pro forma with Sanofi's dividend in place of its equity share")


def actuals(fy):
    c, b, l = IFRS[str(fy)], IFRS[str(fy - 1)], f"FY{fy % 100:02d}"
    sg = {2006: 8.7, 2007: 8.1, 2008: 2.8}[fy]     # as the company states it
    assert abs(sg - pct(c["sales"], b["sales"])) < 0.06
    return {"prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
            "prev_fy_rec_margin": round(c["rec"] / c["sales"] * 100, 2), "prev_fy_sales_growth": sg, "prev_fy_op_growth": pct(c["op"], b["op"]),
            "prev_fy_eps_growth": pct(c["eps"], b["eps"]), "tax_rate": round(-TAX[fy] / PRE[fy], 4),
            "tax_note": f"{l} income tax €{-TAX[fy]:,.0f}M / pre-tax profit €{PRE[fy]:,.0f}M, both before non-recurrent items",
            "fcf_label": l, "cf_b": round(mba[fy] / 1000, 4), "fcf_b": round((mba[fy] + capex[fy]) / 1000, 4), "net_debt_b": debt[fy] / 1000,
            "groups": G[fy], "groups_basis": f"{l} sales by division, The Body Shop and dermatology, growth at comparable structure and exchange rates"}


VINTAGES = []
for fy, f, extra in ((2006, R06, []), (2007, R07, [E07]), (2008, R08, [E08])):
    ys = range(fy - 9, fy + 1)
    VINTAGES.append({
        "published": PUB(f), "sources": [SID[f]] + [SID[x] for x in extra], "company": "L'Oréal S.A.", "exchange": "Euronext Paris", "listed_symbol": "OR",
        "fy_label": f"FY{fy % 100:02d}", "business_line": "hair care, hair colour, skin care, make-up and perfumes; The Body Shop; half of Galderma (dermatology)",
        "eps_normalized": {str(y): hist("eps", y) for y in ys}, "eps_reported": {str(y): IFRS[str(y)]["eps_rep"] for y in ys if str(y) in IFRS},
        "revenue_eur_b": {str(y): hist("sales", y) / 1000 for y in ys}, "revenue_label": "consolidated sales (chiffre d'affaires consolidé); 1998 pro forma on the accounting of 1999",
        "shares_m": {str(y): round(hist("shares", y), 3) for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DV[fy], "dividend_note": f"the dividend for {fy}", "kind": "DURABLE", "why": WHY[fy][0], "pe_window_start": f"{fy - 9}-01-01",
        "normalization": NORM})
    for s in WHY[fy][1]:
        quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 5. The prints: sales every quarter; results twice a year, in releases of their own but for the 2008 annual release
# ══════════════════════════════════════════════════════════════════
b3 = lambda pat: grab(S307, pat)
q = {"Q2 2007": grab("200708060712404", r"Total deuxième trimestre # #"), "Q3 2007": b3(r"Total troisième trimestre # #")}
nine = b3(r"A données comparables, c'est-à-dire à structure et taux de change identiques, l'augmentation du chiffre d'affaires du groupe L'Oréal est de #")
half = grab("200708060712404", r"identiques, l'augmentation du chiffre d'affaires du groupe L'OREAL est de #")
assert nine == half == 7.7
SALES = {}
SALES["Q2 2007"] = {"raw": q["Q2 2007"], "pct": pct(*q["Q2 2007"]), "lfl": half, "basis": "first half", "weu": None, "fr": None, "en": None}
SALES["Q3 2007"] = {"raw": q["Q3 2007"], "pct": pct(*q["Q3 2007"]), "lfl": nine, "basis": "nine months", "weu": None, "fr": "à fin septembre 2007 à données publiées est de + 8,6 %", "en": None}
quote(S307, SALES["Q3 2007"]["fr"])
# the quarter's own columns: euros, like-for-like growth, reported growth
b8 = "200802080800929"                             # the gazette's later notices, in tenths of a million, check the reprinted releases
quarter7 = {n: grab(b8, rf"Total {w} trimestre # #") for n, w in (("Q1", "premier"), ("Q2", "deuxième"), ("Q3", "troisième"), ("Q4", "quatrième"))}
t4 = grab(S407, r"Total groupe 17 063 \+ 8,0 % \+ 8,1 % # # % # %")
w4 = grab(S407, r"Europe de l'Ouest 7 250 \+ 4,1 % \+ 3,7 % # # % # %")
SALES["Q4 2007"] = {"raw": quarter7["Q4"], "pct": t4[2], "lfl": t4[1], "weu": w4[1]}
t1, w1 = grab(S108, r"Total groupe 4 268 4 359 # % # %"), grab(S108, r"Europe de l'Ouest 1 920 1 939 # % # %")
SALES["Q1 2008"] = {"raw": grab("200805140806146", r"Total premier trimestre # #"), "pct": t1[1], "lfl": t1[0], "weu": w1[0]}
t2, w2 = grab(S208, r"Total groupe 4 287 #% #%"), grab(S208, r"Europe de l'Ouest 1 856 #% #%")
SALES["Q2 2008"] = {"raw": grab("200808130811405", r"Total deuxième trimestre # #"), "pct": t2[1], "lfl": t2[0], "weu": w2[0]}
t3, w3 = grab(S308, r"Total groupe # #% #% 12 912,3"), grab(S308, r"Europe de l'Ouest # #% #% 5 539,6")
SALES["Q3 2008"] = {"raw": [t3[0], q["Q3 2007"][0]], "pct": t3[2], "lfl": t3[1], "weu": w3[1]}
t4, w4 = grab(E08, r"Total groupe # #% #% 17 541,8"), grab(E08, r"Europe de l'Ouest # #% #% 7 381,5")
SALES["Q4 2008"] = {"raw": [t4[0], quarter7["Q4"][0]], "pct": t4[2], "lfl": t4[1], "weu": w4[1]}
t1, w1 = grab(S109, r"Total groupe # # #% #%"), grab(S109, r"Europe de l'Ouest # # #% #%")
SALES["Q1 2009"] = {"raw": [t1[1], t1[0]], "pct": t1[3], "lfl": t1[2], "weu": w1[2]}
t2, w2 = grab(S209, r"Total groupe 4 399 #% #%"), grab(S209, r"Europe de l'Ouest 1 805 #% #%")
SALES["Q2 2009"] = {"raw": [4399.0, 4287.4], "pct": t2[1], "lfl": t2[0], "weu": w2[0]}
assert grab(H109, r"Total groupe 4 399 #% #%") == t2 and grab(H109, r"Europe de l'Ouest 1 805 #% #%") == w2      # the register's own release repeats them
t3, w3 = grab(S309, r"Total groupe # # % # % 13 004,1"), grab(S309, r"Europe de l'Ouest # # % # % 5 321,9")
SALES["Q3 2009"] = {"raw": [t3[0], SALES["Q3 2008"]["raw"][0]], "pct": t3[2], "lfl": t3[1], "weu": w3[1]}
for k, s in SALES.items():
    s.setdefault("basis", "quarter")
    assert abs(s["pct"] - (s["raw"][0] / s["raw"][1] - 1) * 100) < 0.056, (k, s)
assert [SALES[k]["lfl"] for k in ("Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009")] == [9.0, 5.1, 5.5, 2.7, -0.6, -4.3, -2.1, 0.8]
assert [SALES[k]["weu"] for k in ("Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009")] == [5.3, 2.3, 0.4, -1.8, -1.9, -9.3, -6.6, -2.4]

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "Q2 {y} print (first-half sales, July)", 2: "Q3 {y} print (nine-month sales, autumn)",
        3: "Q4 {y} print (annual sales and results, January to February)", 4: "Q1 {n} print (first-quarter sales, spring)"}
WHAT = [("Q2 2007", H107, "half-year accounts in the official gazette", "H1 2007"), ("Q3 2007", S307, "nine-month sales in the official gazette", "H1 2007"),
        ("Q4 2007", S407, "annual sales", "H1 2007"), ("Q4 2007", E07, "annual results", "FY 2007"), ("Q1 2008", S108, "first-quarter sales", "FY 2007"),
        ("Q2 2008", S208, "first-half sales", "FY 2007"), ("Q3 2008", S308, "nine-month sales", "FY 2007"), ("Q4 2008", E08, "annual sales and results", "FY 2008"),
        ("Q1 2009", S109, "first-quarter sales", "FY 2008"), ("Q2 2009", S209, "first-half sales", "FY 2008"), ("Q2 2009", H109, "half-year results", "H1 2009"),
        ("Q3 2009", S309, "nine-month sales", "H1 2009")]
NEXT_AT = {S407: "Q4 2007 results print (annual results, mid-February)"}
PRINTS = []
for quarter, f, what, per in WHAT:
    qn, y, s, r = int(quarter[1]), int(quarter[3:]), SALES[quarter], RES[per]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    day = PUB(f)
    note = (f"like-for-like sales {s['lfl']:+.1f}% in the {s['basis']} as stated (comparable structure and exchange rates); {s['pct']:+.1f}% as reported in the quarter")
    PRINTS.append({
        "quarter": quarter, "fy": y, "q": qn, "published": day, "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SOURCES[SID[f]]["filed"],
        "raw": {"rev_m": s["raw"][0], "rev_prior_m": s["raw"][1], "results": {k: r[k] for k in ("sales", "gm", "op", "eps")}},
        "sales_b": round(s["raw"][0] / 1000, 4), "sales_pct": s["pct"], "lfl_pct": s["lfl"], "lfl_basis": s["basis"], "weu_pct": s["weu"], "fwd_note": note,
        "period": per, "results_new": f in (H107, E07, E08, H109), "gross_margin": round(m("gm", 0), 2), "gross_margin_bp": round((m("gm", 0) - m("gm", 1)) * 100, 1),
        "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": r["eps_pct"],
        "shares_m": r["shares_m"], "next_print": NEXT_AT.get(f) or NEXT[qn].format(y=y, n=y + 1)})
    if f in (E07, E08):
        v = VINTAGES[1 if y == 2007 else 2]
        a = actuals(y)
        a["prev_fy_op_margin"] = round(m("op", 0), 2)
        PRINTS[-1]["fy_actual"] = {"fy": y, "fy_label": v["fy_label"], "eps_normalized": r["eps"][0], "revenue_eur_b": r["sales"][0] / 1000, "shares_m": round(r["shares_m"], 3), **a,
                                   "normalization_note": f"{v['fy_label']} from the annual results release (€{r['eps'][0]:.2f} before non-recurrent items)"}

# ══════════════════════════════════════════════════════════════════
# 6. Objectives (a like-for-like sales range or figure for the year fills the field; EPS objectives are words or at constant rates), dividends, notes
# ══════════════════════════════════════════════════════════════════
GUIDES = []


def guide(fy, f, what, fr, en, sales=None, eps=None):
    quote(f, fr)
    if eps:
        quote(f, eps[0])
    GUIDES.append({"fy": fy, "published": PUB(f), "source": SID[f], "doc": what, "words": fr, "translation": en, **({"sales_lfl_pct": sales} if sales else {}),
                   **({"eps_words": eps[0], "eps_translation": eps[1]} if eps else {})})


guide(2007, H107, "half-year report 2007", "relever notre objectif de chiffre d’affaires à données comparables dans une fourchette de + 7 % à + 8 %",
      "raise our like-for-like sales objective to a range of +7% to +8%", [7.0, 8.0],
      ("une nouvelle année de progression à deux chiffres du bénéfice net par action en 2007", "another year of double-digit growth in net earnings per share in 2007"))
guide(2007, S407, "annual sales release 2007", "nous confirmons notre objectif de croissance à deux chiffres du bénéfice net par action",
      "we confirm our objective of double-digit growth in net earnings per share")
guide(2008, E07, "annual results release 2007", "une croissance du chiffre d'affaires dans la fourchette de nos objectifs de +6 à +8% à données comparables",
      "sales growth within our target range of +6% to +8% like-for-like", [6.0, 8.0])
guide(2008, S108, "first-quarter 2008 sales release", "confirmer notre objectif annuel de croissance dans la fourchette de +6 à +8 % à données comparables",
      "confirm our annual growth objective in the range of +6% to +8% like-for-like", [6.0, 8.0])
guide(2008, S208, "first-half 2008 sales release", "viser une croissance du chiffre d'affaires comparable de +6%", "aim for like-for-like sales growth of +6%", [6.0, 6.0])
quote(S208, "très proches de cet objectif")
guide(2008, S308, "nine-month 2008 sales release", "une croissance du chiffre d’affaires à données comparables proche du niveau atteint à 9 mois, c'est-à-dire de l’ordre de +4%",
      "like-for-like sales growth close to the level reached at nine months, that is of about +4%", [4.0, 4.0],
      ("BNPA(1) en croissance de l’ordre de +7% à +8% à taux de change constants", "net earnings per share growing by about +7% to +8% at constant exchange rates"))
guide(2009, E08, "annual results release 2008", "Nous abordons l’année 2009 avec réalisme, confiance et volontarisme", "we approach 2009 with realism, confidence and determination")
guide(2009, S109, "first-quarter 2009 sales release", "devrait améliorer graduellement ses performances au cours de l’année 2009", "should gradually improve its performance during 2009")
guide(2009, S209, "first-half 2009 sales release", "Nous confirmons notre confiance dans l'amélioration graduelle de la performance au cours de l'année 2009",
      "we confirm our confidence in the gradual improvement of performance during 2009")
guide(2009, H109, "half-year results release 2009", "Avec des perspectives d’amélioration graduelle du chiffre d’affaires et malgré un contexte de marché qui demeure incertain, nous abordons le second semestre avec confiance",
      "with prospects of a gradual improvement in sales, and despite a market that remains uncertain, we approach the second half with confidence")
guide(2009, S309, "nine-month 2009 sales release", "nous rendent confiants dans la poursuite de l’amélioration des ventes", "make us confident that sales will go on improving")
DIVS = [{"published": PUB(f), "source": SID[f], "annual": DV[y], "note": f"the dividend for {y} the board proposed"} for y, f in ((2007, E07), (2008, E08))]
NOTES = []


def note(kind, f, en, *fr):
    for s in fr:
        quote(f, s)
    NOTES.append({"kind": kind, "published": PUB(f), "source": SID[f], "text": en})


note("sanofi", H107, "Sanofi-Aventis: the dividend on L'Oréal's stake (€250M in H1 2007) is part of the EPS used here", "Dividendes Sanofi-Aventis 250,4 217,4")
note("sanofi", E07, "Sanofi-Aventis: its €250M dividend is 9% of FY07 pre-tax profit before non-recurrent items (€2,896M) and part of the EPS used here; the gain on the "
     "shares sold on 14 November 2007 is not", "Dividendes Sanofi-Aventis 218 250", "principalement la plus-value de cession de titres Sanofi-Aventis intervenue le 14 novembre 2007")
note("sanofi", E08, "Sanofi-Aventis: its €245M dividend is 9% of FY08 pre-tax profit before non-recurrent items (€2,788M) and part of the EPS used here", "244,7")
note("sanofi", H109, "Sanofi-Aventis: its €260M dividend, received in the first half, is 16% of H1 2009 pre-tax profit before non-recurrent items (€1,582M) and part of the EPS "
     "used here", "Dividendes Sanofi-Aventis 244,8 244,7 260,1", "Résultat avant impôt hors éléments non récurrents 1 672,6 2 787,9 1 581,5")
note("ysl", S208, "YSL Beauté is consolidated from 30 June 2008: like-for-like growth leaves it out, reported growth holds it in its first four quarters", "YSL Beauté est consolidée depuis le 30 juin 2008")

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
hl = lambda y: [max(v[0] for d, v in PX.items() if d[:4] == str(y)), min(v[1] for d, v in PX.items() if d[:4] == str(y)), PX[max(d for d in DAYS if d[:4] == str(y))][2]]
PB = {}
for y, f in ((2006, R06), (2007, R07), (2008, R08)):
    v = [grab(f, r"Cours le plus haut # euros"), grab(f, r"Cours le plus bas # euros"), grab(f, rf"Cours au 31 décembre {y} # euros")]
    assert all(abs(a - b) < 0.011 for a, b in zip(v, hl(y))), (y, v, hl(y), "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v}
ye = grab(R06, r"65,00 # # # 79,65")
CL = {"2003": 65.0, "2002": ye[0], "2001": ye[1], "2000": ye[2], "2004": 55.85, "2005": 62.8}
quote(R06, "Cours de l’action en fin d’année(3) 75,90 62,80 55,85 55,85")
assert all(abs(hl(int(y))[2] - v) < 0.011 for y, v in CL.items()), {y: hl(int(y))[2] for y in CL}
PRICE = {"yahoo_symbol": "OR.PA", "years": PB, "year_end_close": {"source": SID[R06], "values": CL},
         "note": "each year's high, low and last price on Euronext Paris as the documents de référence print them; Yahoo's prices match to the cent"}

FACTS = {"_doc": ("L'Oréal S.A. (Euronext Paris: OR) 2008-2009, generated by retro/generators/or/gen_or.py from the French registers of regulated information and "
                  "reprinted releases (retro/README.md, 'OR'). Method r2. Do not edit by hand."),
         "ticker": "OR", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVS, "notes": NOTES,
         "events": [], "company_names": [], "splits": [], "distributions": [], "rule_t": RULE_T, "price_basis": PRICE,
         "record": {"published": PUB(H109), "source": SID[H109], "h1_2008": {k: RES["H1 2009"][k][1] for k in ("sales", "gm", "op", "eps")},
                    "note": "the first half of 2008 as the release of 2009-08-27 prints it: its own release was not reached; for the sensitivity run only, in no model"}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_or.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
