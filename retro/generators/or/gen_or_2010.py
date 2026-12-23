#!/usr/bin/env python3
"""
Extend retro/facts/OR.json (L'Oréal S.A., Euronext Paris: OR) with 2010-2013: the facts public from 2010-01-01 to 2013-12-31, from the
company's releases in the register of regulated information and its documents de référence in the AMF's database.

    python3 retro/generators/or/fetch_or.py DIR
    python3 -I retro/generators/or/gen_or.py DIR                   # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/or/gen_or_2010.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_or_2010.json

Every earlier source, vintage, print, objective, dividend and note is asserted unchanged (BASE_SHA is the committed 2008-2009 sheet): this
script only appends. Every figure is read by a pattern in its own document, every rate is computed, every quoted French sentence is asserted
with an English rendering beside it. A sales or results release keeps its day and is used from the next trading day (all came after the 17:30
close); a deal release deposited after the close, and every document de référence, is dated the next trading day.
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
from fetch_or import URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2010-01-01", "2013-12-31", 15
BASE_SHA = "c16a448267b4cde8b1cc9ca28d5aa5bec9060a05592edc0a7b59606481dc24ce"
CHECKLIST = {}
_c = retro_tool.chart("OR.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2009 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions")
NEW_KEYS = ("_doc_2010_2013", "price_basis_2010_2013", "theme_reads", "one_off_tests_2010_2013")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2009 facts differ from the committed sheet"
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
    F["sources"][sid] = {"published": published, "filed": filed, "title": title, "url": register, "supports": supports, "file": f + ".txt", "document_url": URLS[f]}
    return f


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def release(f, title, supports, hour, dateline=None):
    """a sales or results release: its day, used from the next trading day"""
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    y, m, d = day.split("-")
    quote(f, dateline or f"Clichy, le {int(d)} {MOIS[int(m) - 1]} {y} à {hour.replace(':', 'h')}")
    assert hour > "17:30" and day in PX
    return source(f, f"L'Oréal {title}", supports, day, f"released {day} {hour} Paris time, after the close, so used from the next trading day")


def deal(f, title, hour, dateline, late=True):
    """a deal release: dated the next trading day when it came after the close"""
    quote(f, dateline)
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    if late:
        return source(f, f"L'Oréal release: {title}", "the transaction as announced", nxt(day), f"deposited {day} {hour} Paris time, after the close, so used from the next trading day")
    assert day in PX and hour < "17:30"
    return source(f, f"L'Oréal release: {title}", "the transaction as announced", day, f"deposited {day} {hour} Paris time, before the open")


def document(f, fy, day):
    quote(f + "-fiche", f"Fiche de dépôt n° {f} du {int(day[8:])} {MOIS[int(day[5:7]) - 1]} {day[:4]}")
    return source(f, f"L'Oréal document de référence {fy} (AMF {f})", "multi-year table, consolidated accounts, share prices", nxt(day),
                  f"filed with the AMF {day}, no hour given, so used from the next trading day", AMF)


# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order they came out
# ══════════════════════════════════════════════════════════════════
X1 = deal("FCCNS024439_20100105", "L'Oréal USA acquires two salon distributors", "00:30", "Clichy, le 05 janvier 2010 à 00 h 30", late=False)
E09 = release("FCCNS025389_20100215", "2009 annual results release", "Q4 2009 sales, 2009 results, dividend", "18:00")
R09 = document("D.10-0131", 2009, "2010-03-22")
X2 = deal("FCCNS026690_20100421", "L'Oréal USA agrees to acquire Essie Cosmetics", "18:30", "Clichy, le 21 avril 2010 à 18 h 30")
S110 = release("FCCNS026739_20100422", "first-quarter 2010 sales release", "Q1 2010 sales, outlook", "18:00")
X3 = deal("FCCNS027942_20100601", "L'Oréal USA acquires C.B. Sullivan", "20:44", "Clichy, le 1er juin 2010 à 18 h 30")
S210 = release("FCCNS028794_20100712", "first-half 2010 sales release", "Q2 and H1 2010 sales, outlook", "18:00")
H110 = release("FCCNS029600_20100825", "first-half 2010 results release", "H1 2010 and H1 2009 results, outlook", "18:00")
S310 = release("FCCNS030722_20101021", "nine-month 2010 sales release", "Q3 2010 sales, outlook", "18:00")
X4 = deal("FCCNS100345_20101213", "Galderma's offer for Q-Med", "08:55", "le 13 décembre 2010 à 07h00 du matin (CET)", late=False)
X5 = deal("FCCNS100378_20101213", "L'Oréal USA acquires Peel's Salon Services", "18:55", "Clichy, le 13 décembre 2010 à 18 h 30")
E10 = release("FCCNS101337_20110210", "2010 annual results release", "Q4 2010 sales, 2010 results, dividend", "19:00")
X6 = deal("FCCNS101606_20110225", "Galderma declares its offer for Q-Med unconditional", "19:18", "le 25 février 2011 à 15h30 (CET)")
R10 = document("D.11-0143", 2010, "2011-03-17")
S111 = release("FCCNS102653_20110419", "first-quarter 2011 sales release", "Q1 2011 sales, outlook", "18:00", "Clichy, le 19 avril 20 11 à 18h00")
S211 = release("FCCNS104787_20110712", "first-half 2011 sales release", "Q2 and H1 2011 sales, outlook", "18:00")
H111 = release("FCCNS105647_20110830", "first-half 2011 results release", "H1 2011 and H1 2010 results, outlook", "18:00")
S311 = release("FCCNS106994_20111107", "nine-month 2011 sales release", "Q3 2011 sales, outlook", "18:00")
X7 = deal("FCCNS107132_20111110", "L'Oréal USA agrees to acquire Pacific Bioscience Laboratories (Clarisonic)", "08:11", "Clichy, le 10 novembre 2011 à 8h00", late=False)
X8 = deal("FCCNS107653_20111215", "the acquisition of Pacific Bioscience Laboratories is completed", "18:49", "Clichy, le 15 décembre 2011")
E11 = release("FCCNS108525_20120213", "2011 annual results release", "Q4 2011 sales, 2011 results, dividend", "18:00")
R11 = document("D.12-0155", 2011, "2012-03-14")
S112 = release("FCCNS109681_20120412", "first-quarter 2012 sales release", "Q1 2012 sales, outlook", "18:00")
X9 = deal("FCCNS110020_20120426", "L'Oréal acquires Cadum", "18:01", "Clichy, le 26 avril 2012 à 18h00")
X10 = deal("FCCNS111846_20120713", "Cadum's home-care business is sold", "17:45", "Clichy, le 13 juillet 2012")
S212 = release("FCCNS112095_20120726", "first-half 2012 sales release", "Q2 and H1 2012 sales, outlook", "18:00")
H112 = release("FCCNS112610_20120828", "first-half 2012 results release", "H1 2012 and H1 2011 results, outlook", "18:00")
X11 = deal("FCCNS113660_20121024", "L'Oréal USA agrees to acquire Emiliani Enterprises", "18:05", "Clichy, le 24 octobre 2012 à 18h00")
X12 = deal("FCCNS113821_20121031", "L'Oréal agrees to acquire Vogue in Colombia", "08:30", "Clichy, le 31 octobre 2012 à 8h30", late=False)
S312 = release("FCCNS113935_20121106", "nine-month 2012 sales release", "Q3 2012 sales, outlook", "18:00")
X13 = deal("FCCNS114299_20121126", "L'Oréal agrees to acquire Urban Decay", "08:15", "Clichy, le 26 novembre 2012", late=False)
E12 = release("FCCNS115546_20130211", "2012 annual results release", "Q4 2012 sales, 2012 results, dividend", "18:00")
R12 = document("D.13-0171", 2012, "2013-03-18")
X14 = deal("FCCNS116816_20130415", "L'Oréal acquires Interconsumer Products' beauty business in Kenya", "08:33", "Clichy, 15 avril 2013", late=False)
S113 = release("FCCNS116941_20130418", "first-quarter 2013 sales release", "Q1 2013 sales, outlook", "18:00")
S213 = release("FCCNS119077_20130716", "first-half 2013 sales release", "Q2 and H1 2013 sales, outlook", "18:00")
X15 = deal("FCCNS119868_20130815", "L'Oréal proposes to acquire Magic Holdings in China", "18:45", "Clichy, le 15 août 2013")
H113 = release("FCCNS120012_20130829", "first-half 2013 results release", "H1 2013 and H1 2012 results, outlook, the Magic Holdings offer", "18:00")
X16 = deal("FCCNS120916_20131015", "The Body Shop takes 51% of Emporio Body Store in Brazil", "18:45", "15 octobre 2013")
X17 = deal("FCCNS120977_20131017", "an offer to Shiseido for Decléor and Carita", "18:45", "Clichy 17 Octobre 2013")
S313 = release("FCCNS121212_20131030", "nine-month 2013 sales release", "Q3 2013 sales, outlook", "18:00")
X18 = deal("FCCNS121744_20131119", "the mail-order business Beauté Créateurs is to close", "18:30", "Clichy 19 Novembre 2013")
X20 = deal("FCCNS121905_20131129", "a share buyback of up to €500M", "17:45", "Clichy, le 29 novembre 2013 à 17h45")
X19 = deal("FCCNS122179_20131213", "The Body Shop completes the purchase of 51% of Emporio Body Store", "08:30", "13 décembre 2013", late=False)

# ══════════════════════════════════════════════════════════════════
# 2. Annual accounts: each year's own release and document; every later document must repeat the older years
# ══════════════════════════════════════════════════════════════════
YEAR = {2009: (E09, R09), 2010: (E10, R10), 2011: (E11, R11), 2012: (E12, R12)}
A = {}
OLD = F["history_vintages"][-1]
for y in (2008, 2007):
    A[y] = {"sales": OLD["revenue_eur_b"][str(y)] * 1000, "eps": OLD["eps_normalized"][str(y)], "eps_rep": OLD["eps_reported"][str(y)]}
CH = "Chiffre d['’]affaires "
for y, (e, r) in YEAR.items():
    at = "Annexe 2 : Comptes de résultat consolidés comparés"
    g = {"sales": grab(e, CH + "# # #", 0, at), "gm": grab(e, "Marge brute # # #", 0, at), "op": grab(e, "Résultat d['’]exploitation # # #", 0, at),
         "eps_rep": grab(e, r"Résultat net dilué par action part du groupe \(euros\) # # #", 0, at),
         "eps": grab(e, r"Résultat net dilué par action hors éléments non récurrents part du (?:groupe \(euros\) )?# # #", 0, at)}
    for i in (1, 2):                               # the release repeats the two years before
        for k in ("sales", "eps", "eps_rep", *(("gm", "op") if y - i >= 2009 else ())):
            assert abs(g[k][i] - A[y - i][k]) < 1e-6, (y, y - i, k, g[k][i], A[y - i][k], "restated")
    A[y] = {k: v[0] for k, v in g.items()}
    A[y].update(gm0=g["gm"][1], op0=g["op"][1], sales0=g["sales"][1], eps0=g["eps"][1])
    # the document's own income statement prints the same figures
    fr = lambda v, nd=1: f"{v:,.{nd}f}".replace(",", " ").replace(".", ",")
    for k, lab in (("gm", "Marge brute"), ("op", "Résultat d’exploitation")):
        nb = "3 " if (y, k) == (2012, "op") else ""      # the row's note number
        quote(r, f"{lab} {nb}{fr(g[k][0])} {fr(g[k][1])} {fr(g[k][2])}")
assert [A[y]["eps"] for y in range(2007, 2013)] == [3.36, 3.49, 3.42, 4.01, 4.32, 4.91]
assert [A[y]["eps_rep"] for y in range(2007, 2013)] == [4.38, 3.3, 3.07, 3.79, 4.08, 4.74], A
# the multi-year tables repeat every per-share figure and share count
quote(R09, "1,22 1,52 1,82 2,15 2,45 2,46")
quote(R09, "2,29 2,60 2,98 3,36 3,49 3,42")
quote(R09, "10 751 12 671 13 740 14 288 14 029 14 534")
RA10 = "D.11-0143-ra"                              # the annual report half of the same filing
quote(RA10, "2,29 2,60 2,98 3,36 3,49 3,42 4,01")
quote(R11, "2,60 2,98 3,36 3,49 3,42 4,01 4,32")
quote(R12, "2,98 3,36 3,49 3,42 4,01 4,32 4,91")
S3 = r"(\d{3} \d{3} \d{3})"
for y, f, before in ((2009, R09, "590 920 078"), (2010, RA10, "583 797 566"), (2011, R11, "591 392 449"), (2012, R12, "597 633 103")):
    A[y]["shares"] = grab(f, f"615 723 220 606 012 471 590 920 078.*?{before} {S3}" if y > 2009 else f"615 723 220 606 012 471 {before} {S3}") / 1e6
    quote(YEAR[y][0], f"{A[y]['shares'] * 1e6:,.0f}".replace(",", " "))

ONEOFF = {}
for y in YEAR:                                     # the one-off tests of method r2, each year on its own release
    x = A[y]
    assert x["eps"] / 2 < x["eps_rep"] < 2 * x["eps"], (y, "one-off test")
    ONEOFF[str(y)] = {"eps_reported": x["eps_rep"], "eps_before_non_recurrent": x["eps"], "source": SID[YEAR[y][0]], "kept": True}

# ── detail: profit before non-recurrent items, tax, cash flow, investment, net debt, dividend, stated growth ──
at4 = {2009: "hors éléments non récurrents 2 789 #", 2010: "hors éléments non récurrents 2 749 #", 2011: "hors éléments non récurrents 3 305,2 #", 2012: "hors éléments non récurrents 3 563,1 #"}
PRE = {y: grab(YEAR[y][0], "Résultat avant impôt " + p) for y, p in at4.items()}
TAX = {y: grab(YEAR[y][0], "Impôt sur les résultats hors éléments non récurrents " + p) for y, p in {2009: "-722 #", 2010: "-749 #", 2011: "- 931,9 #"}.items()}
TAX[2012] = -float(re.search(r"Impôt sur les résultats hors éléments non récurrents - 977,6 - (1025,3)", text(E12)).group(1).replace(",", "."))      # printed without a blank
quote(E12, "Impôt sur les résultats hors éléments non récurrents - 977,6 - 1025,3")
assert all(0.25 < -TAX[y] / PRE[y] < 0.29 for y in PRE), TAX
REC = {2009: grab(E09, r"le résultat net part du groupe hors éléments non récurrents s’élève à # millions d’euros"),
       2010: grab(E10, r"hors éléments non récurrents(?:\(1\))? 1 997 #"), 2011: grab(E11, r"hors éléments non récurrents\* 2 370,9 #")}
quote(R12, "1 833 2 039 2 064 1 997 2 371 2 583 2 972")
REC[2012] = 2972.0
MBA = {y: grab(YEAR[y][0], f"Marge brute d['’]autofinancement # {p}") for y, p in {2009: "2 7", 2010: "2 758,2", 2011: "3 171,1", 2012: "3 226,2"}.items()}
CAPEX = {y: grab(YEAR[y][0], f"Acquisitions d['’]immobilisations corporelles et incorporelles # -{p}") for y, p in {2009: "7", 2010: "628,0", 2011: "677,9", 2012: "865,7"}.items()}
DEBT = {2009: grab(E09, r"La dette financière nette ressort à # millions d’euros"), 2010: grab(E10, r"La dette financière nette ressort à # millions d’euros"),
        2011: -grab(E11, r"un excédent de trésorerie net de # millions d’euros"), 2012: -grab(E12, r"un excédent de trésorerie net de # millions d’euros")}
quote(R11, "2 217 3 329 2 373 3 700 1 958 41 - 504")
quote(R12, "3 329 2 373 3 700 1 958 41 - 504 - 1 575")
DV = {2009: grab(E09, r"versement d’un dividende de # € par action"), 2010: grab(E10, r"versement d’un dividende de # euro par action"),
      2011: grab(E11, r"d’un dividende de # euros par action"), 2012: grab(E12, r"d’un dividende de # euros par action")}
assert DV == {2009: 1.5, 2010: 1.8, 2011: 2.0, 2012: 2.3} and DEBT == {2009: 1958, 2010: 41, 2011: -504, 2012: -1575}, (DV, DEBT)
DIVN = [("Professional Products", "Produits Professionnels"), ("Consumer Products", r"Produits Grand Public(?:\(1\))?"), None, ("Active Cosmetics", "Cosmétique Active"),
        ("The Body Shop", "The Body Shop"), ("Dermatology", r"Dermatologie ?(?:\(\d\))?")]
P = r"(?:- ?|\+ ?)?\d+,\d+ ?%"
G = {}
for y, (e, _) in YEAR.items():
    lux = ("Luxury Products", "Produits de Luxe") if y <= 2010 else ("L'Oréal Luxe", "L’Oréal Luxe")
    gs = []
    for en, frl in [x or lux for x in DIVN]:
        t = re.search(frl + rf" {N} ({P}) ({P}) {N} ({P}) ({P})", text(e))
        assert t, (y, en)
        quote(e, t.group(0))
        gs.append([en, num(t.group(4)), num(t.group(5).replace("%", ""))])
    gap = A[y]["sales"] - sum(x[1] for x in gs)
    assert abs(gap) < 0.6, (y, gap, gs)            # mail order moved into the Consumer Products division in 2009: the lines add up
    G[y] = [[n, round(v / 1000, 4), lc] for n, v, lc in gs]
quote(E09, "Après reclassement de l’activité « Vente à distance » dans la Division Produits Grand Public.")

NORM = OLD["normalization"]
WHY = {2009: ("'En 2009, le marché cosmétique mondial résiste bien' (translation: in 2009 the world cosmetics market is holding up well; document de référence 2009)", R09,
              ["En 2009, le marché cosmétique mondial résiste bien, malgré"]),
       2010: ("'Après deux années de crise, il enregistre une croissance d’environ + 4 % hors effets monétaires, très proche' de son rythme historique (translation: after "
              "two years of crisis the cosmetics market grew about 4% before currency effects, very close to its historical pace; document de référence 2010)", RA10,
              ["Après deux années de crise, il enregistre une croissance d’environ + 4 % hors effets monétaires, très proche"]),
       2011: ("the cosmetics market grows steadily, 'tout en étant très résistant dans les moments économiques les plus difficiles' (translation: while being very resilient "
              "in the hardest economic times; document de référence 2011)", R11, ["tout en étant très résistant dans les moments économiques les plus difficiles"]),
       2012: ("the cosmetics market shows 'un développement régulier, tout en étant très résistant dans les' moments économiques les plus difficiles (translation: steady "
              "growth, while being very resilient in the hardest economic times; document de référence 2012)", R12,
              ["un développement régulier, tout en étant très résistant dans les", "moments économiques les plus difficiles"])}
for f in (R09, R10, RA10, R11, R12):
    assert not re.search(r"(?i)\bcycli(que|ques|cité)\b", text(f)), (f, "read the wording first")
SG = {2009: grab(E09, r"en baisse de #%\. Chiffre d’affaires par divisions"), 2010: grab(E10, r"atteint 19,496 milliards d'euros en progression de # %"),
      2011: grab(E11, r"\* # % à données publiées"), 2012: grab(E12, r"o # % à données publiées")}
assert SG == {2009: -0.4, 2010: 11.6, 2011: 4.3, 2012: 10.4}, SG


def actuals(y):
    c, l = A[y], f"FY{y % 100:02d}"
    assert abs(SG[y] - pct(c["sales"], c["sales0"])) < 0.06
    return {"prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
            "prev_fy_rec_margin": round(REC[y] / c["sales"] * 100, 2), "prev_fy_sales_growth": SG[y], "prev_fy_op_growth": pct(c["op"], c["op0"]),
            "prev_fy_eps_growth": pct(c["eps"], c["eps0"]), "tax_rate": round(-TAX[y] / PRE[y], 4),
            "tax_note": f"{l} income tax €{-TAX[y]:,.0f}M / pre-tax profit €{PRE[y]:,.0f}M, both before non-recurrent items",
            "fcf_label": l, "cf_b": round(MBA[y] / 1000, 4), "fcf_b": round((MBA[y] + CAPEX[y]) / 1000, 4), "net_debt_b": DEBT[y] / 1000,
            "groups": G[y], "groups_basis": f"{l} sales by division, The Body Shop and dermatology, growth at comparable structure and exchange rates"}


def hist(k, y):
    """a year from the latest document that reports it: the older years are unchanged, so the base sheet's"""
    if y >= 2009:
        return A[y][k] / 1000 if k == "sales" else A[y][k]
    key = {"sales": "revenue_eur_b", "eps": "eps_normalized", "shares": "shares_m"}[k]
    return next(v[key][str(y)] for v in reversed(F["history_vintages"][:3]) if str(y) in v[key])


VN = {}
for y, (e, r) in YEAR.items():
    ys = range(y - 9, y + 1)
    v = {"published": PUB[r], "sources": [SID[r], SID[e]], "company": "L'Oréal S.A.", "exchange": "Euronext Paris", "listed_symbol": "OR", "fy_label": f"FY{y % 100:02d}",
         "business_line": OLD["business_line"], "eps_normalized": {str(x): hist("eps", x) for x in ys},
         "eps_reported": {str(x): (A[x]["eps_rep"] if x >= 2009 else OLD["eps_reported"][str(x)]) for x in ys if x >= 2004},
         "revenue_eur_b": {str(x): round(hist("sales", x), 6) for x in ys}, "revenue_label": "consolidated sales (chiffre d'affaires consolidé)",
         "shares_m": {str(x): round(hist("shares", x), 3) for x in ys}, "margin_signal_name": "Operating margin change", **actuals(y),
         "dividend_annual": DV[y], "dividend_note": f"the dividend for {y}", "kind": "DURABLE", "why": WHY[y][0], "pe_window_start": f"{y - 9}-01-01", "normalization": NORM}
    for s in WHY[y][2]:
        quote(WHY[y][1], s)
    VN[y] = v
    F["history_vintages"].append(v)

# ══════════════════════════════════════════════════════════════════
# 3. Results (a half-year or a year, each against the year before as its own release prints it) and quarterly sales
# ══════════════════════════════════════════════════════════════════
RES = {"H1 2009": None}
STATED = {"FY 2009": grab(E09, r"Le bénéfice net par action s’établit à 3,42€ en baisse de #%"), "FY 2010": grab(E10, r"Bénéfice net par action\* : #%"),
          "FY 2011": grab(E11, r"Bénéfice net par action\*\*\* : # %"), "FY 2012": grab(E12, r"Bénéfice net par action\* : # % à 4,91 euros"),
          "H1 2010": grab(H110, r"BNPA : # % à 2,39 euros"), "H1 2011": grab(H111, r"BNPA\*\* à 2,52 euros : # %"), "H1 2012": grab(H112, r"BNPA\*\* : # %, à 2,75 euros"),
          "H1 2013": grab(H113, r"BNPA\*\* : # %, à 2,94 euros")}
for y in YEAR:
    c = A[y]
    RES[f"FY {y}"] = {"sales": [c["sales"], c["sales0"]], "gm": [c["gm"], c["gm0"]], "op": [c["op"], c["op0"]], "eps": [c["eps"], c["eps0"]], "shares_m": c["shares"]}
for y, f, sh in ((2010, H110, "583 140 468 583 797 566"), (2011, H111, "589 549 689 591 392 449"), (2012, H112, "596 970 041 597 633 103"), (2013, H113, "603 384 895 605 305 458")):
    full = A[y - 1]
    tail = lambda v, nd=1: " " + f"{v:,.{nd}f}".replace(",", " ").replace(".", ",")
    row = lambda lab, k, nd=1: grab(f, lab + "# #" + re.escape(tail(full[k], nd)), 0, r"Comptes de résultat consolidés comparés")
    RES[f"H1 {y}"] = {"sales": row(CH, "sales"), "gm": row("Marge brute ", "gm"), "op": row("Résultat d['’]exploitation ", "op"),
                      "eps": row(r"Résultat net dilué par action hors éléments non récurrents (?:part du groupe \(euros\) )?", "eps", 2), "shares_m": grab(f, sh + " " + S3) / 1e6}
    if y > 2010:
        assert all(RES[f"H1 {y}"][k][1] == RES[f"H1 {y - 1}"][k][0] for k in ("sales", "gm", "op", "eps")), (y, "the half before restated")
h09 = next(p for p in BASE["prints"] if p["period"] == "H1 2009")["raw"]["results"]
assert all(RES["H1 2010"][k][1] == h09[k][0] for k in ("sales", "gm", "op", "eps")), "H1 2009 restated"
del RES["H1 2009"]
for k, r in RES.items():
    r["eps_pct"] = STATED[k]
    assert abs(r["eps_pct"] - pct(*r["eps"])) < 0.6, (k, r)      # as stated, on unrounded per-share figures

base_q = {p["quarter"]: p["raw"]["rev_m"] for p in BASE["prints"]}
Q = dict(base_q)
SALES = {}
PC = r"((?:- ?|\+ ?)?\d+,\d+) ?%"


def quarter(q, f, first=False):
    """a quarter's own columns: euros, like-for-like growth, reported growth; a first-quarter release prints both years' euros"""
    y = int(q[3:])
    out = []
    for lab in ("Total [Gg] ?roupe", "Europe de l'Ouest"):
        m = next(re.finditer(lab + (rf" {N} {N} {PC} {PC}" if first else rf" {N} {PC} {PC}"), text(f)))
        quote(f, m.group(0))
        out.append([num(x) for x in m.groups()])
    t, w = out
    euros = t[1] if first else t[0]
    prior = Q[f"{q[:2]} {y - 1}"]
    if first:
        assert abs(t[0] - prior) < 1, (q, t[0], prior)
    s = {"raw": [euros, prior], "pct": t[-1], "lfl": t[-2], "weu": w[-2]}
    assert abs(s["pct"] - (euros / prior - 1) * 100) < 0.0555, (q, s)
    Q[q] = euros
    SALES[q] = s


quote(S111, "Total g roupe 4 722 5 16 60 5,8% 9,3%")         # the release prints '5 160' twice, one over the other
quote(S111, "Europ pe de l'Ouest 1 883 1 91 10 0,5% 1,5%")
quote(S211, "Total premier trimestre 4 722 5 160")
for q, f in (("Q4 2009", E09), ("Q1 2010", S110), ("Q2 2010", S210), ("Q3 2010", S310), ("Q4 2010", E10), ("Q1 2011", S111), ("Q2 2011", S211), ("Q3 2011", S311), ("Q4 2011", E11),
             ("Q1 2012", S112), ("Q2 2012", S212), ("Q3 2012", S312), ("Q4 2012", E12), ("Q1 2013", S113), ("Q2 2013", S213), ("Q3 2013", S313)):
    if f != S111:
        quarter(q, f, first=q[:2] == "Q1")
    else:
        SALES[q] = {"raw": [5160.0, Q["Q1 2010"]], "pct": 9.3, "lfl": 5.8, "weu": 0.5}
        assert abs(9.3 - (5160 / Q["Q1 2010"] - 1) * 100) < 0.0555
        Q[q] = 5160.0
QS = [f"Q{q} {y}" for y in range(2009, 2014) for q in range(1, 5) if (y, q) >= (2009, 4) and (y, q) <= (2013, 3)]
assert [SALES[q]["lfl"] for q in QS] == [1.5, 7.4, 5.2, 5.8, 4.1, 5.8, 4.6, 4.8, 5.1, 6.4, 5.7, 4.6, 5.3, 5.5, 5.2, 4.1], [SALES[q]["lfl"] for q in QS]
assert [SALES[q]["weu"] for q in QS] == [-6.1, 2.8, 1.1, 1.5, 1.5, 0.5, 1.2, 1.1, -0.6, 1.7, -0.1, -0.6, 1.4, 1.7, 1.7, 2.6], [SALES[q]["weu"] for q in QS]
for y, f in ((2010, H110), (2011, H111), (2012, H112), (2013, H113)):      # the results release repeats the quarter's sales
    s = SALES[f"Q2 {y}"]
    v = re.search(rf"Total [Gg]roupe {N} {PC} {PC}", text(f))
    assert [num(x) for x in v.groups()][1:] == [s["lfl"], s["pct"]], (y, v.group(0))

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "Q2 {y} print (first-half sales, July)", 2: "Q3 {y} print (nine-month sales, autumn)", 3: "Q4 {y} print (annual sales and results, February)",
        4: "Q1 {n} print (first-quarter sales, spring)"}
WHAT = [("Q4 2009", E09, "annual sales and results", "FY 2009")]
for y, s1, s2, h1, s3, e in ((2010, S110, S210, H110, S310, E10), (2011, S111, S211, H111, S311, E11), (2012, S112, S212, H112, S312, E12), (2013, S113, S213, H113, S313, None)):
    WHAT += [(f"Q1 {y}", s1, "first-quarter sales", f"FY {y - 1}"), (f"Q2 {y}", s2, "first-half sales", f"FY {y - 1}"), (f"Q2 {y}", h1, "half-year results", f"H1 {y}"),
             (f"Q3 {y}", s3, "nine-month sales", f"H1 {y}")] + ([(f"Q4 {y}", e, "annual sales and results", f"FY {y}")] if e else [])
for quarter_, f, what, per in WHAT:
    qn, y, s, r = int(quarter_[1]), int(quarter_[3:]), SALES[quarter_], RES[per]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    day = PUB[f]
    p = {"quarter": quarter_, "fy": y, "q": qn, "published": day, "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
         "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": s["raw"][0], "rev_prior_m": s["raw"][1], "results": {k: r[k] for k in ("sales", "gm", "op", "eps")}},
         "sales_b": round(s["raw"][0] / 1000, 4), "sales_pct": s["pct"], "lfl_pct": s["lfl"], "lfl_basis": "quarter", "weu_pct": s["weu"],
         "fwd_note": f"like-for-like sales {s['lfl']:+.1f}% in the quarter as stated (comparable structure and exchange rates); {s['pct']:+.1f}% as reported in the quarter",
         "period": per, "results_new": f in (E09, E10, E11, E12, H110, H111, H112, H113), "gross_margin": round(m("gm", 0), 2),
         "gross_margin_bp": round((m("gm", 0) - m("gm", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
         "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": r["eps_pct"], "shares_m": r["shares_m"], "next_print": NEXT[qn].format(y=y, n=y + 1)}
    if qn == 4:
        a = actuals(y)
        l = f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": l, "eps_normalized": r["eps"][0], "revenue_eur_b": r["sales"][0] / 1000, "shares_m": round(r["shares_m"], 3), **a,
                          "normalization_note": f"{l} from the annual results release (€{r['eps'][0]:.2f} before non-recurrent items)"}
    F["prints"].append(p)

# ══════════════════════════════════════════════════════════════════
# 4. Objectives: every one of the range is in words (outperform the market, grow sales and profits), so none fills a field
# ══════════════════════════════════════════════════════════════════
def guide(fy, f, what, frw, en):
    quote(f, frw)
    assert not re.search(r"\d ?%", frw)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": what, "words": frw, "translation": en})


guide(2010, E09, "annual results release 2009", "s’est bien préparé pour repartir, dès 2010, en croissance de son chiffre d’affaires et de ses résultats",
      "is well prepared to return, from 2010, to growth in sales and profits")
guide(2010, S110, "first-quarter 2010 sales release", "Ces premiers mois nous rendent confiants pour l’ensemble de l’année 2010", "these first months make us confident for 2010 as a whole")
guide(2010, S210, "first-half 2010 sales release", "nous permettent d’aborder le second semestre avec confiance", "allow us to approach the second half with confidence")
guide(2010, H110, "half-year results release 2010", "l’ambition de continuer à renforcer sur l'ensemble de l'année nos positions mondiales et la rentabilité de nos activités",
      "the ambition of strengthening our worldwide positions and our profitability further over the year as a whole")
guide(2010, S310, "nine-month 2010 sales release", "nous confirmons notre ambition de renforcer nos positions mondiales et la rentabilité de nos activités sur l’ensemble de l’année",
      "we confirm our ambition of strengthening our worldwide positions and our profitability over the year as a whole")
guide(2011, E10, "annual results release 2010", "réaliser en 2011 une nouvelle année de croissance du chiffre d’affaires et des résultats", "make 2011 another year of growth in sales and profits")
guide(2011, S111, "first-quarter 2011 sales release", "confiants dans notre capacité à surperformer le marché en 2011, à renforcer nos positions mondiales",
      "confident in our ability to outperform the market in 2011 and to strengthen our worldwide positions")
guide(2011, S211, "first-half 2011 sales release", "notre ambition de surperformer le marché en 2011 et de réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "our ambition of outperforming the market in 2011 and achieving another year of growth in sales and profits")
guide(2011, H111, "half-year results release 2011", "Nous confirmons pour 2011 notre ambition de surperformer le marché et d’améliorer la rentabilité du groupe",
      "we confirm for 2011 our ambition of outperforming the market and improving the group's profitability")
guide(2011, S311, "nine-month 2011 sales release", "Nous confirmons notre ambition de surperformer le marché en 2011 et de réaliser une nouvelle année de",
      "we confirm our ambition of outperforming the market in 2011 and achieving another year of growth in sales and profits")
guide(2012, E11, "annual results release 2011", "réaliser en 2012 une nouvelle année de croissance du chiffre d’affaires et des résultats", "make 2012 another year of growth in sales and profits")
guide(2012, S112, "first-quarter 2012 sales release", "surperformer le marché en 2012, améliorer ses positions mondiales, et réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "outperform the market in 2012, improve its worldwide positions and achieve another year of growth in sales and profits")
guide(2012, S212, "first-half 2012 sales release", "surperformer le marché en 2012, et à réaliser une nouvelle année de croissance solide du chiffre d’affaires et des résultats",
      "outperform the market in 2012 and achieve another year of solid growth in sales and profits")
guide(2012, H112, "half-year results release 2012", "notre ambition de surperformer le marché, et de réaliser une nouvelle année de croissance du chiffre d’affaires, des résultats et de la rentabilité",
      "our ambition of outperforming the market and achieving another year of growth in sales, profits and profitability")
guide(2012, S312, "nine-month 2012 sales release", "Nous confirmons nos objectifs pour 2012, et notre ambition de réaliser une nouvelle année de croissance du chiffre d’affaires, des résultats et de la rentabilité",
      "we confirm our objectives for 2012 and our ambition of achieving another year of growth in sales, profits and profitability")
guide(2013, E12, "annual results release 2012", "surperformer le marché en 2013 et réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "outperform the market in 2013 and achieve another year of growth in sales and profits")
guide(2013, S113, "first-quarter 2013 sales release", "surperformer le marché en 2013, et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "outperform the market in 2013 and achieve another year of growth in sales and profits")
guide(2013, S213, "first-half 2013 sales release", "nous restons confiants en notre capacité à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "we remain confident in our ability to achieve another year of growth in sales and profits")
guide(2013, H113, "half-year results release 2013", "Nous confirmons nos objectifs pour 2013 et restons confiants dans la capacité du Groupe à surperformer de nouveau le marché",
      "we confirm our objectives for 2013 and remain confident in the group's ability to outperform the market again")
guide(2013, S313, "nine-month 2013 sales release", "Nous confirmons nos objectifs pour 2013 et notre ambition de réaliser une nouvelle année de croissance du chiffre d’affaires, des résultats et de la rentabilité",
      "we confirm our objectives for 2013 and our ambition of achieving another year of growth in sales, profits and profitability")
F["dividends"] += [{"published": PUB[e], "source": SID[e], "annual": DV[y], "note": f"the dividend for {y} the board proposed"} for y, (e, _) in YEAR.items()]

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (text only, the latest of each kind) and the reading of CLOUD
# ══════════════════════════════════════════════════════════════════
def note(kind, f, en, *frs):
    for s in frs:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


def sanofi(f, label, div, pre, name, *frs):
    note("sanofi", f, f"{name}: its €{div:,.0f}M dividend is {div / pre * 100:.0f}% of {label} pre-tax profit before non-recurrent items (€{pre:,.0f}M) and part of the EPS used here", *frs)


for (y, (e, _)), old in zip(YEAR.items(), ("245", "260", "283,8", "295,6")):
    sanofi(e, f"FY{y % 100:02d}", grab(e, rf"Dividendes Sanofi(?:-Aventis)? {old} #"), PRE[y], "Sanofi-Aventis" if y <= 2010 else "Sanofi")
for y, f, dp, pp in ((2010, H110, "260,1 260,1 #", "1 581,5 2 748,6 #"), (2011, H111, "284 284 #", "1 935 3 305 #"), (2012, H112, "295,6 295,6 #", "1 988,6 3 563,1 #"),
                     (2013, H113, "313,3 313,4 #", "2 205,2 3 999,7 #")):
    nm = "Sanofi-Aventis" if y == 2010 else "Sanofi"
    d_, p_ = grab(f, f"Dividendes {nm} {dp}"), grab(f, f"Résultat avant impôt hors éléments non récurrents {pp}")
    note("sanofi", f, f"{nm}: its €{d_:,.0f}M dividend, received in the first half, is {d_ / p_ * 100:.0f}% of H1 {y} pre-tax profit before non-recurrent items (€{p_:,.0f}M) and part "
         "of the EPS used here")
# 'ysl' holds what acquisitions add to a year's sales: the acquisition of 2008 first, then each year's figure for all of them
note("ysl", E09, "Acquisitions (YSL Beauté, CollaGenex Pharmaceuticals, the rest of Club des Créateurs de Beauté) added 1.9% to 2009 sales: like-for-like growth leaves them out",
     "L’effet net de changement de structure, du fait des acquisitions d’YSL Beauté, de CollaGenex Pharmaceuticals et de la consolidation à 100% de Club des Créateurs de Beauté est de +1,9%.")
for y, e, s in ((2010, E10, "L'effet net de changement de structure est de +0,4%"), (2011, E11, "L'effet net de changement de structure est de + 0,6 %"),
                (2012, E12, "L'effet net de changement de structure est de + 0,7 %")):
    note("ysl", e, f"Changes in structure (acquisitions) added {num(re.search(r'[+] ?([0-9],[0-9])', s).group(1))}% to {y} sales: like-for-like growth leaves them out", s)
note("loyalty", R09, "A dividend 10% higher is due from 2012 to holders registered for at least two years: the ordinary dividend is used here",
     "Dividende majoré de 10 % pour les actionnaires inscrits au nominatif pur ou administré, depuis au moins deux ans en continu, versé à partir de 2012.")
note("loyalty", E11, "Holders registered for more than two years receive a dividend 10% higher, for the first time in 2012: the ordinary dividend is used here",
     "2012 est la première année où les actionnaires inscrits continûment au nominatif depuis plus de 2 ans percevront un dividende majoré de + 10 %.")
note("salon", X1, "L'Oréal USA has acquired the salon distributors Maly's Midwest and Marshall Salon Services (together about $130M of 2009 sales)", "un chiffre d'affaires d’environ 130 M$ en 2009",
     "Ces deux acquisitions sont consolidées au 31 décembre 2009")
note("salon", X3, "L'Oréal USA has acquired the salon distributor C.B. Sullivan (about $50M of 2009 sales)", "un chiffre d'affaires d’environ 50 M$ en 2009")
note("salon", X5, "L'Oréal USA has acquired the salon distribution business of Peel's Salon Services (about $100M of sales)", "un chiffre d'affaires d’environ 100 M$")
note("salon", X11, "L'Oréal USA has agreed to acquire the salon distribution business of Emiliani Enterprises (New York area; no price or sales given)",
     "signe un accord en vue d’acquérir Emiliani Enterprises")
note("brand", X2, "L'Oréal USA has agreed to acquire Essie Cosmetics, nail make-up ($28M of sales in the last twelve months), subject to antitrust clearance",
     "s’est élevé à 28 millions de dollars au cours des 12 derniers mois")
note("brand", S210, "L'Oréal USA's acquisition of Essie Cosmetics, nail make-up, took effect on 25 June 2010 ($28M of sales in the last twelve months)",
     "de 28 millions de dollars au cours des 12 derniers mois. Cette acquisition est devenue effective le 25 juin 2010.")
note("brand", X7, "L'Oréal USA has agreed to acquire Pacific Bioscience Laboratories, maker of the Clarisonic skin-care devices", "la signature d’un accord de fusion entre L’Oréal USA et PBL")
note("brand", X8, "L'Oréal has completed the acquisition of Pacific Bioscience Laboratories, maker of the Clarisonic skin-care devices",
     "la finalisation de l’acquisition de Pacific Bioscience Laboratories")
note("brand", X9, "L'Oréal has acquired Cadum (€58M of 2011 sales, €49M of them in France)", "un chiffre d’affaires consolidé de 58 millions d’euros dont 49 millions d’euros en France")
note("brand", X10, "L'Oréal has sold the home-care business of Cadum (€17M of 2011 sales)", "un chiffre d’affaires de 17 millions d’euros")
note("brand", X12, "L'Oréal has agreed to acquire Vogue, a Colombian make-up brand (about €30M of 2011 sales), subject to approvals", "un chiffre d’affaires consolidé d’environ 30 millions d’euros")
note("brand", X13, "L'Oréal has agreed to acquire Urban Decay, a U.S. make-up brand ($130M of sales in the year to June 2012)", "un chiffre d’affaires de 130 millions de dollars US")
note("brand", E12, "L'Oréal has completed the acquisitions of Urban Decay (17 December 2012) and of Vogue in Colombia (31 January 2013)", "Cette acquisition a été finalisée le 17 décembre 2012.",
     "Le 31 octobre 2012, L'Oréal a acquis la marque de maquillage Vogue en Colombie. Cette acquisition a été finalisée le 31 janvier 2013.")
note("salon", E12, "L'Oréal USA has completed the acquisition of the salon distributor Emiliani Enterprises (15 December 2012)", "SalonCentric, Emiliani Enterprises. Cette acquisition a été finalisée le 15 décembre 2012.")
note("salon", S313, "L'Oréal India has announced the acquisition of Cheryl's Cosmeceuticals, professional skin care (20 September 2013; no price or sales given)",
     "L’Oréal India a annoncé l’acquisition de Cheryl’s Cosmeceuticals")
note("brand", X14, "L'Oréal acquires the beauty business of Interconsumer Products in Kenya (about €15M of 2012 sales)", "Avec un chiffre d’affaires de 15 millions d’euros environ en 2012")
note("brand", X17, "L'Oréal has made Shiseido an offer for Decléor and Carita (about €100M of 2012 sales) and has exclusive talks", "un chiffre d’affaires d’environ 100 millions d’euros",
     "Shiseido a consenti à L’Oréal une exclusivité de négociation")
note("qmed", X4, "Galderma, half owned, has launched a friendly offer for Q-Med at 75 Swedish kronor a share", "offre publique amicale d'achat sur Q-Med au prix de 75 Couronnes Suédoise par action")
note("qmed", X6, "Galderma, half owned, has declared its offer for Q-Med unconditional and buys all the shares tendered", "Galderma déclare inconditionnelle son offre pour Q-Med et acquerra toutes les actions proposées")
note("qmed", S211, "Galderma, half owned, acquired Q-Med, a Swedish maker of medical devices, in March 2011", "Q-Med, la société suédoise de dispositifs médicaux acquise en mars 2011")
note("qmed", E12, "Galderma, half owned, has agreed to acquire Spirig, a Swiss dermatology company", "Galderma Pharma S.A. a signé un accord en vue d’acquérir Spirig Pharma A.G.")
note("qmed", S113, "Galderma, half owned, completed the acquisition of Spirig, a Swiss dermatology company, on 27 February 2013", "Le 27 février, Galderma a finalisé l’acquisition de Spirig en Suisse")
note("buyback", H112, "The board has decided to buy back up to €500M of shares by 31 December 2012, to be cancelled: no share count is changed for it",
     "à des rachats d’actions L’Oréal pour un montant maximum de 500 millions")
note("buyback", E12, "The board has decided a new share buyback of €500M in the first half of 2013: no share count is changed for it", "nouveau plan de rachat d’actions de 500 millions au")
note("buyback", X20, "The board has decided to buy back up to €500M of shares by the end of the first quarter of 2014, to be cancelled: no share count is changed for it",
     "d’ici à la fin du premier trimestre 2014, à des rachats d’actions L’Oréal pour un montant maximum de 500 millions d’euros")
note("magic", X15, "L'Oréal proposes to acquire Magic Holdings in China", "L’Oréal propose d’acquérir Magic Holdings en Chine")
note("magic", H113, "L'Oréal proposes to acquire Magic Holdings (Hong Kong; about €150M of 2012 sales) at HK$6.30 a share, subject to approval by China's commerce ministry",
     "Le prix proposé est de 6,30 HK $/action.", "un chiffre d’affaires d’environ 150 millions d’euros", "l’accord préalable du Ministère du Commerce")
note("retail", X16, "The Body Shop has agreed to take 51% of Emporio Body Store in Brazil (about €7M of 2012 sales)", "l’acquisition par The Body Shop de 51 % de Emporio Body Store", "environ 7 millions d’euros")
note("retail", X19, "The Body Shop has completed the purchase of 51% of Emporio Body Store in Brazil", "The Body Shop confirme l’acquisition de 51 % d’ Emporio Body Store au Brésil")
note("mail", X18, "L'Oréal intends to close Beauté Créateurs, its mail-order business (€87M of sales in the last twelve months), in the first half of 2014", "un chiffre d’affaires de 87 millions d’euros",
     "au cours du premier semestre 2014")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

READS = []
for y, fs in ((2009, (R09,)), (2010, (R10, RA10)), (2011, (R11,)), (2012, (R12,))):
    hits = [h for f in fs for h in re.findall(r"(?i)\bcloud|informatique en nuage|infonuagique|\bnuages? informatique", text(f))]
    assert not hits, (fs, hits)
    READS.append({"theme": "CLOUD", "published": PUB[fs[0]], "source": SID[fs[0]], "applies": False, "text": f"the document de référence {y} nowhere names cloud computing",
                  "searched": "cloud, informatique en nuage, infonuagique, nuage informatique"})
F["theme_reads"] = READS

# ══════════════════════════════════════════════════════════════════
# 6. Prices as traded, against the year's high, low and last price of each document
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f in ((2009, R09), (2010, R10), (2011, R11), (2012, R12)):
    v = [grab(f, r"Cours le plus haut # euros"), grab(f, r"Cours le plus bas # euros"), grab(f, rf"Cours au 31 décembre {y} # euros")]
    dd = [d for d in DAYS if d[:4] == str(y)]
    have = [max(PX[d][0] for d in dd), min(PX[d][1] for d in dd), PX[dd[-1]][2]]
    assert all(abs(a - b) < 0.011 for a, b in zip(v[:2], have)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v}
    if y not in (2010, 2012):
        assert abs(v[2] - have[2]) < 0.011, (y, v, have)
    else:
        PB[str(y)]["series_ends"] = dd[-1]          # Yahoo's series has no 31 December session in 2010 and 2012: the last price can't be compared
assert [x.get("series_ends") for x in PB.values()] == [None, "2010-12-30", None, "2012-12-28"]
F["price_basis_2010_2013"] = {"years": PB, "note": "each year's high, low and last price on Euronext Paris as the documents de référence print them; Yahoo's series has no session on 24 and 31 December "
                              "2010 and 2012, so those two last prices are not compared"}
F["one_off_tests_2010_2013"] = ONEOFF
F["_doc_2010_2013"] = "2010-2013 appended by retro/generators/or/gen_or_2010.py (retro/README.md, 'OR 2010-2013')."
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
with open(os.path.join(D, "checklist_or_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
