#!/usr/bin/env python3
"""
Extend retro/facts/OR.json (L'Oréal S.A., Euronext Paris: OR) with 2018-2021: the facts public from 2018-01-01 to 2021-12-31, from the
company's releases in the register of regulated information (three of them only on the government's file server), its documents de référence
and documents d'enregistrement universel in the AMF's database, one notice in the gazette, and bnains.org's reprints of three releases (two
on no register, one whose register file is damaged).

    python3 retro/generators/or/fetch_or.py DIR
    python3 -I retro/generators/or/gen_or.py DIR; python3 -I retro/generators/or/gen_or_2010.py DIR; python3 -I retro/generators/or/gen_or_2014.py DIR
    python3 -I retro/generators/or/gen_or_2018.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_or_2018.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2017 sheet): this script only appends. Every figure is read by a
pattern in its own document, every rate is computed, every quoted French sentence is asserted with an English rendering beside it. Dates follow
the rules of 2010-2017. Nothing is restated in the range: IFRS 9, 15 and 16 change no year already reported, which the script asserts.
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
from fetch_or import URLS, balo_url  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2018-01-01", "2021-12-31", 100
BASE_SHA = "4f89e9f1343f7bf199e43863c6d0374de73a0152d3da9fe4152f60de922d8f2f"
CHECKLIST = {}
_c = retro_tool.chart("OR.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2017 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2018_2021", "price_basis_2018_2021", "one_off_tests_2018_2021")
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
INFO, AMF, GAZETTE = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/", "https://www.journal-officiel.gouv.fr/balo/"


def source(f, title, supports, published, filed, register=INFO):
    sid = f"OR{BASE_SOURCES + 1 + len(SID)}"
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    F["sources"][sid] = {"published": published, "filed": filed, "title": title, "url": register, "supports": supports, "file": f + ".txt",
                         "document_url": URLS.get(f) or balo_url(f)}
    return f


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


BN = ("bnains.org", "https://www.bnains.org/")


def release(f, title, supports, hour="18h00", reprint=None, english=None):
    """a sales or results release, after the close on its day: used from the next trading day"""
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    y, m, d = day.split("-")
    quote(f, english or f"Clichy, le {int(d)} {MOIS[int(m) - 1]} {y} à {hour}")
    assert day in PX
    name, url = reprint or ("", INFO)
    return source(f, f"L'Oréal {title}" + (f" (reprinted by {name})" if name else " (English text)" if english else ""), supports, day,
                  f"released {day} {hour.replace('h', ':')} Paris time, after the close, so used from the next trading day", url)


def deal(f, title, hour, dateline):
    """a deal release: dated the next trading day when it came after the close"""
    quote(f, dateline)
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    assert day in PX
    if hour > "17:30":
        return source(f, f"L'Oréal release: {title}", "the transaction as announced", nxt(day), f"deposited {day} {hour} Paris time, after the close, so used from the next trading day")
    return source(f, f"L'Oréal release: {title}", "the matter as announced", day, f"deposited {day} {hour} Paris time, before the open")


def document(f, fy, day):
    quote(f + "-fiche", f"Fiche de dépôt n° {f} du {int(day[8:])} {MOIS[int(day[5:7]) - 1]} {day[:4]}")
    name = "document de référence" if fy < 2019 else "document d'enregistrement universel"
    return source(f, f"L'Oréal {name} {fy} (AMF {f})", "multi-year table, consolidated accounts, share prices", nxt(day),
                  f"filed with the AMF {day}, no hour given, so used from the next trading day", AMF)


# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order they came out
# ══════════════════════════════════════════════════════════════════
E17 = release("bn_20180208", "2017 annual results release", "Q4 2017 sales, 2017 results, dividend", reprint=BN)
R17 = document("D.18-0124", 2017, "2018-03-13")
X1 = deal("FCCNS162168_20180316", "the acquisition of ModiFace", "08:30", "Clichy, le 16 mars 2018")
S118 = release("FCCNS162984_20180412", "first-quarter 2018 sales release", "Q1 2018 sales, outlook")
X2 = deal("FCCNS163097_20180417", "the general meeting and the board of 17 April 2018", "18:04", "Clichy, le mardi 17 avril 2018")
X3 = deal("FCCNS163678_20180502", "the acquisition of Stylenanda", "18:00", "Clichy, 2 mai 2018")
X4 = deal("FCCNS164335_20180525", "the acquisition of Pulp Riot", "08:30", "Clichy, 25 mai 2018")
H118 = release("bn_20180726", "first-half 2018 results release", "Q2 2018 sales, H1 2018 results, outlook", hour="18h30", reprint=BN)
S318 = release("FCCNS168375_20181030", "nine-month 2018 sales release", "Q3 2018 sales, outlook")
E18 = release("bn_20190207", "2018 annual results release", "Q4 2018 sales, 2018 results, dividend", hour="18h30", reprint=BN)
R18 = document("D.19-0151", 2018, "2019-03-14")
S119 = release("FCMKW138177_20190416", "first-quarter 2019 sales release", "Q1 2019 sales, outlook")
X5 = deal("FCMKW130347_20190702", "exclusive talks about Mugler and Azzaro", "08:30", "Clichy, 2 juillet 2019 à 8h30")
H119 = release("FCMKW114894_20190730", "first-half 2019 results release", "Q2 2019 sales, H1 2019 results, outlook", english="Clichy, 30 July 2019 at 6.00 p.m.")
X6 = deal("FCMKW133836_20190920", "an agreement with the French tax administration", "18:30", "Clichy, le 20 septembre 2019")
X7 = deal("FCMKW139039_20191021", "the contract to acquire Mugler and the Azzaro fragrances is signed", "18:03", "Clichy, 21 Octobre 2019 à 18h")
S319 = release("FCMKW130503_20191029", "nine-month 2019 sales release", "Q3 2019 sales, outlook")
X8 = deal("FCMKW136850_20200204", "exclusive talks to sell Roger & Gallet", "18:11", "Clichy, le 4 février 2020")
E19 = release("FCMKW137380_20200206", "2019 annual results release", "Q4 2019 sales, 2019 results, dividend")
R19 = document("D.20-0133", 2019, "2020-03-17")
S120 = release("FCMKW111466_20200416", "first-quarter 2020 sales release", "Q1 2020 sales, outlook", english="Clichy, 16 April 2020 at 6:00 p.m.")
G20 = "202005252001862"
quote(G20, "BALO 2020-05-25")
source(G20, "L'Oréal, notice of the general meeting of 30 June 2020 in the BALO (the official gazette)", "the dividend for 2019 after the board's decision of 12 May 2020",
       "2020-05-25", "published in the gazette of 2020-05-25, before the close", GAZETTE)
X9 = deal("FCMKW133491_20200618", "L'Oréal agrees to acquire Thayers Natural Remedies", "18:05", "Clichy, le 18 juin 2020")
X10 = deal("FCMKW135062_20200629", "the sale of Roger & Gallet is completed", "18:00", "Clichy, le 29 juin 2020")
H120 = release("FCMKW130107_20200730", "first-half 2020 results release", "Q2 2020 sales, H1 2020 results, outlook")
S320 = release("FCMKW133886_20201022", "nine-month 2020 sales release", "Q3 2020 sales, outlook")
X11 = deal("FCMKW137483_20201223", "L'Oréal agrees to acquire Takami", "08:00", "Clichy, le 23 décembre 2020")
X12 = deal("FCMKW133845_20210201", "the acquisition of Takami is completed", "18:00", "Clichy, 1er février 2021")
E20 = release("FCMKW136053_20210211", "2020 annual results release", "Q4 2020 sales, 2020 results, dividend")
R20 = document("D.21-0125", 2020, "2021-03-16")
S121 = release("FCMKW138673_20210415", "first-quarter 2021 sales release", "Q1 2021 sales, outlook")
X13 = deal("FCMKW139522_20210420", "the general meeting and the board of 20 April 2021", "18:00", "Clichy, le mardi 20 avril 2021")
H121 = release("FCMKW138946_20210729", "first-half 2021 results release", "Q2 2021 sales, H1 2021 results, outlook")
S321 = release("FCMKW133598_20211021", "nine-month 2021 sales release", "Q3 2021 sales, outlook")
X14 = deal("FCMKW132621_20211207", "a buyback of shares held by Nestlé", "22:00", "Paris, le 7 décembre 2021")
X15 = deal("FCMKW132827_20211208", "L'Oréal agrees to acquire Youth to the People", "22:18", "Clichy, le 8 décembre 2021")

# the register's own file of the 2018 annual results is damaged on some pages: every figure it still prints is in the reprint
FIG = lambda f: set(re.findall(r"\d[\d ]*,\d", text(f)))
assert len(FIG("FCMKW137254_20190207")) > 350 and FIG("FCMKW137254_20190207") <= FIG(E18), "the reprint of 7 February 2019 differs from the register"

# ══════════════════════════════════════════════════════════════════
# 2. Annual accounts: each year's own release and document
# ══════════════════════════════════════════════════════════════════
YEAR = {2017: (E17, R17), 2018: (E18, R18), 2019: (E19, R19), 2020: (E20, R20)}
OLD = F["history_vintages"][-1]
assert OLD["fy_label"] == "FY16" and OLD["published"] == "2017-07-27"
CH = "Chiffre d['’]affaires "
AT = r"(?i)Annexe 2 ?: comptes? de r[ée]sultat consolid[ée]s? compar[ée]s"
BNPA = r"Résultat net dilué par action hors éléments non récurrents part du groupe (?:des activités poursuivies )?\((?:en )?euros\) "
REPD = r"Résultat net dilué par action part du groupe \((?:en )?euros\) "
A, AR = {}, {}
# the 2017 release prints five columns (2017, 2016 and 2015 restated without The Body Shop, 2016 and 2015 as published): the first two are read here
for y, (e, r) in YEAR.items():
    g = {k: grab(e, p + "# #", 0, AT) for k, p in (("sales", CH), ("gm", "Marge brute "), ("op", "Résultat d['’]exploitation "), ("eps_rep", REPD), ("eps", BNPA))}
    A[y] = {k: v[0] for k, v in g.items()}
    A[y].update(gm0=g["gm"][1], op0=g["op"][1], sales0=g["sales"][1], eps0=g["eps"][1])
    if y > 2017:                                   # nothing restated: each release repeats the year before as first published
        assert all(g[k][1] == A[y - 1][k] for k in g), (y, "the year before restated")
assert (A[2017]["sales0"], A[2017]["eps0"], A[2017]["op0"]) == (24916.3, 6.41, 4506.1) == (round(OLD["revenue_eur_b"]["2016"] * 1000, 1), OLD["eps_normalized"]["2016"], 4506.1)
assert [A[y]["eps"] for y in YEAR] == [6.65, 7.08, 7.74, 7.3] and [A[y]["eps_rep"] for y in YEAR] == [6.36, 6.92, 6.66, 6.34], A
# 2015 without The Body Shop: the last columns of the 2017 release
R15N = {k: grab(E17, p, 0, AT) for k, p in (("sales", CH + "26 023,7 24 916,3 # 25 837,1 25 257,4"), ("op", r"Résultat d['’]exploitation 4 676,3 4 506,1 # 4 539,9 4 387,7"),
        ("gm", "Marge brute 18 664,5 17 847,7 # 18 495,4 17 980,0"), ("eps", BNPA + "6,65 6,41 # 6,46 6,18"), ("eps_rep", REPD + "6,36 5,50 # 5,50 5,84"))}
# the documents repeat each year's EPS and share count (their long table keeps 2015 and 2016 as first published)
quote(R17, "4,32 4,73 4,99 (5) 5,34 6,18 6,46 6,65")
quote(R18, "4,73 4,99 (5) 5,34 6,18 6,46 6,65 7,08")
quote(R19, "4,99 (4) 5,34 6,18 6,46 6,65 7,08 7,74")
quote(R20, "5,34 6,18 6,46 6,65 7,08 7,74 7,30")
S3 = r"(\d{3} \d{3} \d{3})"
for y, before in ((2017, "564 509 135"), (2018, "563 528 502"), (2019, "563 098 506"), (2020, "562 813 129")):
    A[y]["shares"] = grab(YEAR[y][1], f"Nombre d’actions moyen dilué (?:\\d{{3}} \\d{{3}} \\d{{3}} )?{before} {S3}") / 1e6
    quote(YEAR[y][0], f"{A[y]['shares'] * 1e6:,.0f}".replace(",", " "))

ONEOFF = {}
for y in YEAR:                                     # the one-off tests of method r2, each year on its own release
    x = A[y]
    assert x["eps"] / 2 < x["eps_rep"] < 2 * x["eps"], (y, "one-off test")
    ONEOFF[str(y)] = {"eps_reported": x["eps_rep"], "eps_before_non_recurrent": x["eps"], "source": SID[YEAR[y][0]], "kept": True}

# ── detail: profit before non-recurrent items, tax, cash flow, investment, net cash, dividend ──
PRE = {y: grab(YEAR[y][0], "Résultat avant impôt hors éléments non récurrents # #")[1] for y in YEAR}
TAX = {y: grab(YEAR[y][0], "Impôt sur les résultats hors éléments non récurrents # #")[1] for y in YEAR}
assert PRE == {2017: 5003.3, 2018: 5278.4, 2019: 5847.9, 2020: 5485.5} and all(0.24 < -TAX[y] / PRE[y] < 0.26 for y in PRE), (TAX, PRE)
REC = {2017: grab(E17, "3 647,2 #"), 2018: grab(E18, "3 748,710 #"), 2019: grab(E19, "3 987,6 #"), 2020: grab(E20, "4 356,9 #")}
REC[2017] = float(f"{REC[2017]:.1f}")
for y in YEAR:
    assert abs(REC[y] / A[y]["shares"] - A[y]["eps"]) < 0.006, (y, REC[y] / A[y]["shares"])
MBA = {y: grab(YEAR[y][0], "Marge brute d'auto-financement #") for y in YEAR}
CAPEX = {y: grab(YEAR[y][0], "Acquisitions d['’]immobilisations corporelles et incorporelles #") for y in YEAR}
DEBT = {2017: -grab(E17, "une trésorerie nette de # millions d’euros au 31 décembre 2017"), 2018: -grab(E18, "trésorerie nette de # millions d’euros au 31 décembre 2018"),
        2019: -grab(E19, "la trésorerie nette s’établit à # millions d’euros au 31 décembre 2019"), 2020: -grab(E20, "la trésorerie nette s’établit à # millions d’euros au 31 décembre 2020")}
assert DEBT == {2017: -1872, 2018: -2751, 2019: -2399, 2020: -3859}, DEBT
DV = {2017: grab(E17, "dividende de # euros, en croissance"), 2018: grab(E18, "dividende de # euros, en croissance"), 2019: grab(E19, "dividende de # euros, en croissance"),
      2020: grab(E20, "dividende de # euros, en augmentation")}
assert DV == {2017: 3.55, 2018: 3.85, 2019: 4.25, 2020: 4.0}, DV

DIVN = [("Professional Products", "Produits Professionnels"), ("Consumer Products", "Produits Grand Public"), ("L'Oréal Luxe", "L’Oréal Luxe"), ("Active Cosmetics", "Cosmétique Active")]
P = r"(?:- ?|\+ ?)?\d+,\d+ ?%"
G = {}
for y, (e, _) in YEAR.items():
    gs = []
    for en, frl in DIVN:
        t = re.search(frl + rf" {N} ({P}) ({P}) {N} ({P}) ({P})", text(e))
        assert t, (y, en)
        quote(e, t.group(0))
        gs.append([en, num(t.group(4)), num(t.group(5).replace("%", ""))])
    assert abs(A[y]["sales"] - sum(x[1] for x in gs)) < 0.6, (y, gs)
    G[y] = [[n, round(v / 1000, 4), lc] for n, v, lc in gs]

LINE = "hair care, hair colour, skin care, make-up and perfumes"
TR = "(translation: a particularly solid market, with steady growth while being very resilient in the hardest times; document"
WHY = {}
for y, r, frs, tr in ((2017, R17, ("C’est un marché particulièrement solide", "connaît un développement régulier, tout en étant très résistant"), f"{TR} de référence 2017)"),
                      (2018, R18, ("C’est un marché particulièrement solide", "connaît un développement régulier, tout en étant très résistant dans les moments économiques les plus difficiles"), f"{TR} de référence 2018)"),
                      (2019, R19, ("C’est un marché particulièrement solide", "connaît un développement régulier, tout en étant très résistant dans les moments économiques les plus difficiles"), f"{TR} d'enregistrement universel 2019)"),
                      (2020, R20, ("C’est un marché particulièrement solide", "a montré une certaine résilience pendant la crise actuelle"),
                       "(translation: a particularly solid market, which has shown a certain resilience in the present crisis; document d'enregistrement universel 2020)")):
    for s in frs:
        quote(r, s)
    assert not re.search(r"(?i)\bcycli(que|ques|cité)\b", text(r)), (r, "read the wording first")
    WHY[y] = f"the cosmetics market: '{frs[0]}', with '{frs[1]}' {tr}" if y < 2020 else f"the cosmetics market: '{frs[0]}', which '{frs[1]}' {tr}"


def actuals(y):
    """a year's figures as its own release prints them"""
    c, l = A[y], f"FY{y % 100:02d}"
    return {"prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
            "prev_fy_rec_margin": round(REC[y] / c["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], c["sales0"]), "prev_fy_op_growth": pct(c["op"], c["op0"]),
            "prev_fy_eps_growth": pct(c["eps"], c["eps0"]), "tax_rate": round(-TAX[y] / PRE[y], 4),
            "tax_note": f"{l} income tax €{-TAX[y]:,.0f}M / pre-tax profit €{PRE[y]:,.0f}M, both before non-recurrent items",
            "fcf_label": l, "cf_b": round(MBA[y] / 1000, 4), "fcf_b": round((MBA[y] + CAPEX[y]) / 1000, 4), "net_debt_b": DEBT[y] / 1000,
            "groups": G[y], "groups_basis": f"{l} sales by division, growth at comparable structure and exchange rates"}


assert {y: pct(A[y]["sales"], A[y]["sales0"]) for y in YEAR} == {2017: 4.4, 2018: 3.5, 2019: 10.9, 2020: -6.3}
quote(E18, "+ 3,5 %")
quote(E19, "+ 10,9 %")
quote(E20, "- 6,3 %")
NORM = OLD["normalization"].replace("; 2016 restated without The Body Shop, whose sale to Natura was signed in June 2017", "; from 2015 also without The Body Shop (sold to Natura in September 2017)")
assert NORM != OLD["normalization"]
LEVELS = {2015: R15N, **{y: A[y] for y in YEAR}}


def hist(k, y, o):
    return LEVELS[y][k] if y in LEVELS else OLD[o][str(y)] * (1000 if k == "sales" else 1)


def vintage(y, published, srcs):
    ys = range(y - 9, y + 1)
    return {"published": published, "sources": srcs, "company": "L'Oréal S.A.", "exchange": "Euronext Paris", "listed_symbol": "OR", "fy_label": f"FY{y % 100:02d}",
            "business_line": LINE, "eps_normalized": {str(x): hist("eps", x, "eps_normalized") for x in ys}, "eps_reported": {str(x): hist("eps_rep", x, "eps_reported") for x in ys},
            "revenue_eur_b": {str(x): round(hist("sales", x, "revenue_eur_b") / 1000, 6) for x in ys}, "revenue_label": "consolidated sales (chiffre d'affaires consolidé)",
            "shares_m": {str(x): round(A[x]["shares"], 3) if x in A else OLD["shares_m"][str(x)] for x in ys}, "margin_signal_name": "Operating margin change", **actuals(y),
            "dividend_annual": DV[y], "dividend_note": f"the dividend for {y}", "kind": "DURABLE", "why": WHY[y], "pe_window_start": f"{y - 9}-01-01", "normalization": NORM}


# the 2017 release is the first to print 2015 without The Body Shop: a vintage of its own day, whose last year is still 2016 (the release's print adds 2017)
R0 = copy.deepcopy(OLD)
R0.update(published=PUB[E17], sources=OLD["sources"] + [SID[E17]], normalization=NORM)
R0["eps_normalized"]["2015"], R0["eps_reported"]["2015"], R0["revenue_eur_b"]["2015"] = R15N["eps"], R15N["eps_rep"], round(R15N["sales"] / 1000, 6)
V = [R0] + [vintage(y, PUB[r], [SID[r], SID[e]]) for y, (e, r) in YEAR.items()]
F["history_vintages"] += V

# ══════════════════════════════════════════════════════════════════
# 3. Results (a half-year or a year, each against the year before as its own income statement prints it) and quarterly sales
# ══════════════════════════════════════════════════════════════════
RES = {}
for y in YEAR:
    c = A[y]
    RES[f"FY {y}"] = {"sales": [c["sales"], c["sales0"]], "gm": [c["gm"], c["gm0"]], "op": [c["op"], c["op0"]], "eps": [c["eps"], c["eps0"]], "shares_m": c["shares"]}
for y, f in ((2018, H118), (2020, H120), (2021, H121)):
    RES[f"H1 {y}"] = {k: grab(f, p + "# #", 0, AT) for k, p in (("sales", CH), ("gm", "Marge brute "), ("op", "Résultat d['’]exploitation "), ("eps", BNPA))}
NE = r"([-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?)"         # a figure in an English release


def egrab(f, pat, nth=0, after=None):
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    m = list(re.finditer(pat.replace("#", NE), t[lo:]))[nth]
    quote(f, m.group(0))
    return [float(x.replace(",", "")) for x in m.groups()]


ATE = "(?i)compared consolidated income statements € millions"
RES["H1 2019"] = {k: egrab(H119, p + "# #", 0, ATE) for k, p in (("sales", "Net sales "), ("gm", "Gross profit "), ("op", "Operating profit "),
                  ("eps", r"Diluted earnings per share attributable to owners of the company, excluding non-recurring items \(euros\) "))}
FR19 = "bn_20190730"                               # the French text of the same release: the same figures
assert RES["H1 2019"] == {k: grab(FR19, p + "# #", 0, AT) for k, p in (("sales", CH), ("gm", "Marge brute "), ("op", "Résultat d['’]exploitation "), ("eps", BNPA))}
RES["H1 2019"]["shares_m"] = egrab(H119, "Diluted average number of shares 563,242,060 563,098,506 #")[0] / 1e6
for y, f, b in ((2018, H118, "563 423 701 563 528 502"), (2020, H120, "563 247 153 562 813 129"), (2021, H121, "561 233 745 561 635 963")):
    RES[f"H1 {y}"]["shares_m"] = grab(f, f"Nombre d’actions moyen dilué {b} {S3}") / 1e6
for y in (2019, 2020, 2021):
    assert all(RES[f"H1 {y}"][k][1] == RES[f"H1 {y - 1}"][k][0] for k in ("sales", "gm", "op", "eps")), (y, "the half before restated")
last17 = next(p for p in BASE["prints"] if p["quarter"] == "Q2 2017")["raw"]["results"]
assert all(RES["H1 2018"][k][1] == last17[k][0] for k in ("sales", "gm", "op", "eps")), "the first half of 2017 restated"
STATED = {"FY 2017": pct(6.65, 6.41),              # against 2016 restated, the basis of the margins beside it (the release's headline: +3.0% on 6.46)
          "FY 2018": grab(E18, "6,65 7,08 # %"), "FY 2019": grab(E19, "7,08 7,74 # %"), "FY 2020": grab(E20, "7,74 7,30 # %"),
          "H1 2018": grab(H118, "Le bénéfice net par action augmente de # %"), "H1 2019": grab(FR19, "augmente de # % à 4,38 euros"), "H1 2020": grab(H120, "4,38 7,74 3,82 # %"),
          "H1 2021": grab(H121, "3,82 7,30 4,63 # %")}
quote(E17, "6,46 6,65 + 3,0 %")
for k, r in RES.items():
    r["eps_pct"] = STATED[k]
    assert abs(r["eps_pct"] - pct(*r["eps"])) < 0.6, (k, r)

Q = {p["quarter"]: p["raw"]["rev_m"] for p in BASE["prints"]}
PC = r"((?:- ?|\+ ?)?\d+,\d+) ?%"
SALES = {}
# 2017 without The Body Shop: the first quarter from the first-quarter 2018 release; 2016's fourth quarter from the 2016 release
Q["Q1 2017"] = grab(S118, "Total Groupe # 4 6 778,6")
Q["Q4 2016"] = grab("bn_20170209", r"Total Divisions cosmétiques # 5,0 %")
assert (Q["Q1 2017"], Q["Q4 2016"]) == (6847.8, 6468.1)


def quarter(q, f, total="Total Groupe", zone="Europe de l['’]Ouest8?", pc=None):
    """a quarter's own columns: euros, like-for-like growth, reported growth; a first-quarter release prints both years' euros"""
    first, y, out = q[:2] == "Q1", int(q[3:]), []
    n, pc = (NE, r"([-+]\d+\.\d+)%") if pc else (N, PC)
    val = (lambda x: float(x.replace(",", ""))) if n is NE else num
    for lab in (total, zone):
        m = next(re.finditer(lab + (rf" {n}(?: 4)? {n} {pc} {pc}" if first else rf" {n} {pc} {pc}"), text(f)), None)
        assert m, (q, f, lab)
        quote(f, m.group(0))
        out.append([val(x) for x in m.groups()])
    t, w = out
    euros, prior = (t[1] if first else t[0]), Q[f"{q[:2]} {y - 1}"]
    if first:
        assert abs(t[0] - prior) < 0.01, (q, t[0], prior)
    s = {"raw": [euros, prior], "pct": t[-1], "lfl": t[-2], "weu": w[-2]}
    assert abs(s["pct"] - (euros / prior - 1) * 100) < 0.0555, (q, s)
    Q[q] = euros
    SALES[q] = s


for q, f in (("Q4 2017", E17), ("Q1 2018", S118), ("Q2 2018", H118), ("Q3 2018", S318), ("Q4 2018", E18), ("Q1 2019", S119), ("Q2 2019", H119), ("Q3 2019", S319), ("Q4 2019", E19),
             ("Q1 2020", S120), ("Q2 2020", H120), ("Q3 2020", S320), ("Q4 2020", E20), ("Q1 2021", S121), ("Q2 2021", H121), ("Q3 2021", S321)):
    kw = {"total": r"Total Divisions cosmétiques"} if q == "Q4 2017" else {"total": "Group total", "zone": "Western Europe", "pc": 1} if f in (H119, S120) else {"zone": "Europe"} if q in ("Q2 2021", "Q3 2021") else {}
    if q in ("Q2 2021", "Q3 2021"):                # the zones redrawn: Europe, with Eastern Europe in it, takes the place of Western Europe
        assert "Europe de l'Ouest 2" not in text(f)
        kw["zone"] = "Par Zone géographique Europe"
    quarter(q, f, **kw)
LFL, WEU = [SALES[q]["lfl"] for q in SALES], [SALES[q]["weu"] for q in SALES]
assert LFL == [5.5, 6.8, 6.3, 7.5, 7.7, 7.7, 6.8, 7.8, 9.6, -4.8, -18.8, 1.6, 4.8, 10.2, 33.5, 13.1], LFL
assert abs(sum(Q[f"Q{i} 2017"] for i in (1, 2, 3, 4)) - A[2017]["sales"]) < 0.2
for y in (2018, 2019, 2020):
    assert abs(sum(Q[f"Q{i} {y}"] for i in (1, 2, 3, 4)) - A[y]["sales"]) < 0.4, y
quote(H121, "Les Zones géographiques, redéfinies autour de bassins de consommation plus homogènes")

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "Q2 {y} print (first-half sales and results, July)", 2: "Q3 {y} print (nine-month sales, autumn)", 3: "Q4 {y} print (annual sales and results, February)",
        4: "Q1 {n} print (first-quarter sales, spring)"}
WHAT = [("Q4 2017", E17, "annual sales and results", "FY 2017")]
for y, s1, h1, s3, e in ((2018, S118, H118, S318, E18), (2019, S119, H119, S319, E19), (2020, S120, H120, S320, E20), (2021, S121, H121, S321, None)):
    WHAT += [(f"Q1 {y}", s1, "first-quarter sales", f"FY {y - 1}"), (f"Q2 {y}", h1, "first-half sales and results", f"H1 {y}"),
             (f"Q3 {y}", s3, "nine-month sales", f"H1 {y}")] + ([(f"Q4 {y}", e, "annual sales and results", f"FY {y}")] if e else [])
quote(E17, "Total Groupe 6 513,8 + 5,5 % - 4,1 %")
for quarter_, f, what, per in WHAT:
    qn, y, s, r = int(quarter_[1]), int(quarter_[3:]), SALES[quarter_], RES[per]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    day = PUB[f]
    note = f"like-for-like sales {s['lfl']:+.1f}% in the quarter as stated (comparable structure and exchange rates); {s['pct']:+.1f}% as reported in the quarter"
    if quarter_ == "Q4 2017":
        note += " without The Body Shop in either year, -4.1% with it in 2016"
    p = {"quarter": quarter_, "fy": y, "q": qn, "published": day, "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
         "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": s["raw"][0], "rev_prior_m": s["raw"][1], "results": {k: r[k] for k in ("sales", "gm", "op", "eps")}},
         "sales_b": round(s["raw"][0] / 1000, 4), "sales_pct": s["pct"], "lfl_pct": s["lfl"], "lfl_basis": "quarter", "weu_pct": s["weu"], "fwd_note": note,
         "period": per, "results_new": qn in (2, 4), "gross_margin": round(m("gm", 0), 2),
         "gross_margin_bp": round((m("gm", 0) - m("gm", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
         "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": r["eps_pct"], "shares_m": r["shares_m"], "next_print": NEXT[qn].format(y=y, n=y + 1)}
    if quarter_ in ("Q2 2021", "Q3 2021"):
        p["weu_name"] = "Europe (new zone)"
    if qn == 4:
        l = f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": l, "eps_normalized": r["eps"][0], "revenue_eur_b": r["sales"][0] / 1000, "shares_m": round(r["shares_m"], 3), **actuals(y),
                          "normalization_note": f"{l} from the annual results release (€{r['eps'][0]:.2f} before non-recurrent items)"}
    F["prints"].append(p)

# ══════════════════════════════════════════════════════════════════
# 4. Objectives: every one of the range is in words, so none fills a field
# ══════════════════════════════════════════════════════════════════
def guide(fy, f, what, frw, en, english=False):
    quote(f, frw)
    assert not re.search(r"\d ?%", frw)
    frw = re.sub(r"(comparable|d’affaires) 1 ", r"\1 ", frw)      # the mark of the release's first footnote, dropped from the words shown
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": what, "words": frw, "translation": en, **({"english": True} if english else {})})


SIG = "outperform the market, achieve significant like-for-like sales growth and raise profitability"
YET = "outperform the market and achieve another year of growth in sales and profits"
guide(2018, E17, "annual results release 2017", "surperformer le marché et de réaliser une croissance comparable 1 significative de notre chiffre d’affaires ainsi qu’une progression de notre rentabilité", SIG)
guide(2018, S118, "first-quarter 2018 sales release", "surperformer le marché et de réaliser une croissance comparable significative de notre chiffre d’affaires, ainsi qu’une progression de notre rentabilité", SIG)
guide(2018, H118, "first-half results release 2018", "surperformer à nouveau le marché cosmétique en 2018 et à réaliser une croissance comparable 1 significative de notre chiffre d’affaires ainsi qu’une progression de notre rentabilité", SIG)
guide(2018, S318, "nine-month 2018 sales release", "réaliser cette année une croissance comparable significative de notre chiffre d’affaires 1 ainsi qu’une progression de notre rentabilité", "achieve significant like-for-like sales growth this year and raise profitability")
guide(2019, E18, "annual results release 2018", "surperformer le marché de la beauté en 2019 et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats", YET)
guide(2019, S119, "first-quarter 2019 sales release", "surperformer le marché en 2019 et réaliser une nouvelle année de croissance de notre chiffre d’affaires et des résultats", YET)
guide(2019, H119, "first-half results release 2019", "outperform the market in 2019 and achieve another year of growth in sales and profits", YET, english=True)
guide(2019, S319, "nine-month 2019 sales release", "réaliser une nouvelle année de croissance de notre chiffre d’affaires et de notre résultat", "achieve another year of growth in sales and profit")
guide(2020, E19, "annual results release 2019", "en considérant que cette épidémie se déroule comme les précédentes, nous sommes confiants en notre capacité à surperformer, cette année encore, le marché de la beauté et à réaliser une nouvelle année de croissance du chiffre d’affaires et des résultats",
      "if this epidemic runs like the earlier ones, outperform the beauty market again this year and achieve another year of growth in sales and profits")
guide(2020, S120, "first-quarter 2020 sales release", "We are therefore confident in our ability to traverse this period of crisis in the best possible conditions and to reaccelerate as soon as conditions permit in each geographic Zone.",
      "come through this period of crisis in the best possible conditions and reaccelerate as soon as conditions permit; no growth objective is named", english=True)
guide(2020, H120, "first-half results release 2020", "surperformer le marché, retrouver le chemin de la croissance si les conditions sanitaires le permettent, et délivrer une solide rentabilité",
      "outperform the market, return to growth if health conditions allow, and deliver solid profitability")
guide(2020, S320, "nine-month 2020 sales release", "réaliser un deuxième semestre en croissance à données comparables ainsi que de délivrer une solide rentabilité", "grow like for like in the second half and deliver solid profitability")
guide(2021, E20, "annual results release 2020", "surperformer le marché et, sous réserve de l’évolution de la crise sanitaire, à réaliser une année de croissance du chiffre d’affaires et des résultats",
      "outperform the market and, subject to the course of the health crisis, achieve a year of growth in sales and profits")
YOF = "outperform the market and achieve a year of growth in sales and profits"
guide(2021, S121, "first-quarter 2021 sales release", "surperformer le marché et à réaliser une année de croissance du chiffre d’affaires et des résultats", YOF)
guide(2021, H121, "first-half results release 2021", "surperformer le marché et à réaliser une année de croissance du chiffre d’affaires et des résultats", YOF)
guide(2021, S321, "nine-month 2021 sales release", "surperformer le marché et réaliser une année de croissance du chiffre d’affaires et des résultats", YOF)
quote(G20, "Conseil d’Administration du 12 mai 2020 a renoncé cette année à augmenter le dividende")
CUTDIV = grab(G20, "L'Assemblée fixe en conséquence le dividende ordinaire à # euros par action")
assert CUTDIV == 3.85
F["dividends"] += sorted([{"published": PUB[e], "source": SID[e], "annual": DV[y], "note": f"the dividend for {y} the board proposed"} for y, (e, _) in YEAR.items()]
                         + [{"published": PUB[G20], "source": SID[G20], "annual": CUTDIV,
                             "note": "the dividend for 2019 as the notice of the general meeting proposes it: on 12 May 2020 the board gave up the rise to €4.25"}], key=lambda x: x["published"])

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (text only, the latest of each kind) and the readings of the live themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, en, *frs):
    for s in frs:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


for y, (e, _) in YEAR.items():
    d_ = grab(e, "Dividendes Sanofi # #", 0, AT)[0]
    note("sanofi", e, f"Sanofi: its €{d_:,.0f}M dividend is {d_ / PRE[y] * 100:.0f}% of FY{y % 100:02d} pre-tax profit before non-recurrent items (€{PRE[y]:,.0f}M) and part of the EPS used here")
HP = {2018: (H118, "Résultat avant impôt et sociétés mises en équivalence, 2 870,5 5 003,3 #"), 2019: (H119, None), 2020: (H120, "Résultat avant impôt et sociétés mises en équivalence, 3 221,1 5 847,9 #"),
      2021: (H121, "Résultat avant impôt et sociétés mises en équivalence, 2 693,0 5 485,5 #")}
for y, (f, pat) in HP.items():
    p_ = grab(f, pat) if pat else egrab(f, "Profit before tax and associates 2,948.7 5,278.4 #")[0]
    d_ = grab(f, "Dividendes Sanofi # #", 0, AT)[0] if pat else egrab(f, "Sanofi dividends # #", 0, ATE)[0]
    note("sanofi", f, f"Sanofi: its €{d_:,.0f}M dividend, received in the first half, is {d_ / p_ * 100:.0f}% of H1 {y} pre-tax profit before non-recurrent items (€{p_:,.0f}M) and part of the EPS used here")
note("ysl", E17, "Acquisitions added 0.9% to 2017 sales and the sale of The Body Shop took 3.7% off them: like-for-like growth leaves both out", "+ 0,9 % du fait des acquisitions", "- 3,7 % du fait de la cession de The Body Shop")
STRUCT = "Changes in structure added {v:.1f}% to {what} sales: like-for-like growth leaves them out"
for f, what in ((S118, "first-quarter 2018"), (H118, "first-half 2018"), (S318, "nine-month 2018"), (E18, "2018"), (S119, "first-quarter 2019"), (H119, "first-half 2019"), (S319, "nine-month 2019"), (E19, "2019"),
                (S120, "first-quarter 2020"), (H120, "first-half 2020"), (S320, "nine-month 2020"), (E20, "2020"), (S121, "first-quarter 2021"), (H121, "first-half 2021"), (S321, "nine-month 2021")):
    v = egrab(f, "changes in the scope of consolidation was #%")[0] if f in (H119, S120) else grab(f, r"(?i)l['’]effet net de changement de structure est de # %")
    note("ysl", f, STRUCT.format(v=v, what=what) if v > 0 else f"Changes in structure took {-v:.1f}% off {what} sales: like-for-like growth leaves them out")
note("brand", X1, "L'Oréal acquires ModiFace, a Canadian maker of virtual make-up trials (no price or sales given)", "l’acquisition de 100% de ModiFace")
note("brand", X3, "L'Oréal acquires Nanda, owner of the Korean make-up and fashion brand Stylenanda (€127M of 2017 sales)", "l’acquisition de 100% de Nanda Co. Ltd.", "Avec un chiffre d’affaires de 127 millions d’euros en 2017")
note("brand", X4, "L'Oréal has acquired Pulp Riot, a U.S. brand of salon hair colour ($11M of 2017 sales)", "a finalisé l'acquisition de Pulp Riot", "11 millions de US dollars en 2017")
note("brand", S318, "L'Oréal has acquired Logocos, German natural cosmetics (17 October 2018), and plans to acquire the thermal baths of La Roche-Posay (no price or sales given)",
     "la société allemande Logocos Naturkosmetik AG", "Cette acquisition a été finalisée le 17 octobre.", "le projet d’acquisition de la société des Thermes de La Roche-Posay")
note("brand", X5, "L'Oréal has exclusive talks with Clarins about acquiring the perfume and fashion brands Mugler and Azzaro (no price or sales given)", "être entré en négociation exclusive avec le groupe Clarins pour l’acquisition des marques Mugler et Azzaro")
note("brand", X7, "L'Oréal has signed the contract to acquire Mugler and the Azzaro fragrances from Clarins (about €340M of 2018 sales), subject to clearance", "un chiffre d’affaires d’environ 340 millions d’euros en 2018")
note("brand", S120, "L'Oréal has completed the acquisition of the Mugler brands and Azzaro fragrances from Clarins (31 March 2020)", "L’Oréal finalised the acquisition of the Mugler brands and Azzaro fragrances from Clarins Group")
note("brand", X9, "L'Oréal has agreed to acquire Thayers Natural Remedies, a U.S. skin-care brand ($44M of 2019 sales)", "un chiffre d’affaires de 44 millions de dollars")
note("brand", X11, "L'Oréal has agreed to acquire Takami, a Japanese skin-care company (about €50M of 2019 sales)", "un chiffre d’affaires de l’ordre de 50M€ en 2019")
note("brand", X12, "L'Oréal has completed the acquisition of Takami, a Japanese skin-care company (1 February 2021)", "L’Oréal a finalisé ce jour l’acquisition de Takami Co")
note("brand", X15, "L'Oréal has agreed to acquire Youth to the People, a U.S. skin-care brand (over $50M of sales expected for 2021)", "Les ventes de la marque devraient dépasser les 50 millions USD en 2021")
note("sold", X8, "L'Oréal has exclusive talks to sell the brand Roger & Gallet to Impala (€52M of 2018 sales)", "un chiffre d’affaires de 52 millions d’euros")
note("sold", X10, "L'Oréal has sold the brand Roger & Gallet to Impala (29 June 2020)", "ont finalisé ce jour la cession de la marque Roger & Gallet")
note("tax", X6, "20 September 2019: L'Oréal settles with the French tax administration over 2014-2018 (about €65M a year, €320M in all), booked in 2019 outside the EPS used here",
     "une charge annuelle d’environ 65 millions d’euros", "47 millions d’euros, 115 millions d’euros et 158 millions d’euros", "Ces charges seront comptabilisées en éléments exceptionnels sur l’exercice 2019")
note("buyback", X2, "The board has decided to buy back up to €500M of shares in the second quarter of 2018, to be cancelled: no share count is changed for it", "rachats d’actions L’Oréal pour un montant maximum de 500 millions d’euros")
note("buyback", H118, "L'Oréal bought back 2,497,814 shares between 23 April and 29 May 2018 and cancelled them on 26 July 2018", "2 497 814 actions ont été rachetées entre le 23 avril et le 29 mai 2018", "annulées par le Conseil d’Administration le 26 juillet 2018")
note("buyback", H119, "The board has decided to buy back up to €750M and 3 million shares in the second half of 2019, to be cancelled: no share count is changed for it",
     "a share buyback programme amounting to a maximum of 750 million euros and with a maximum number of shares to be acquired of 3 million during the second half of 2019")
note("buyback", S319, "L'Oréal bought back 3,000,000 shares, to be cancelled, between 28 August and 7 October 2019", "3 000 000 actions L’Oréal ont été rachetées entre le 28 août et le 7 octobre 2019")
note("buyback", X13, "The board has decided to buy back up to €1.2B and 3 million shares, to be cancelled: no share count is changed for it", "Rachat d’actions L’Oréal pour un montant maximal de 1,2 milliard d’euros et un nombre maximal de 3 millions d’actions")
note("buyback", H121, "L'Oréal bought back 3,000,000 shares between 3 May and 18 June 2021 and has decided to cancel them", "3 000 000 d’actions ont été rachetées entre le 3 mai et le 18 juin 2021")
note("nestle", X14, "L'Oréal is to buy back 22.26M of its shares (4% of the capital) from Nestlé at €400 each (€8.9B, paid from cash and new debt) and to cancel them by 29 August 2022; the company expects over 4% more EPS in a full "
     "year: no share count is changed for it", "22,26 millions de ses propres actions, soit 4,0% de son capital1, à Nestlé", "est de 400,0 euros", "8 904 millions d’euros", "annulées au plus tard le 29 août 20222",
     "un effet relutif sur le bénéfice net par action de L’Oréal de plus de 4% en année pleine")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

# each annual document is read for the themes live, or going live, while it is in force
DOCN = {2017: "the document de référence 2017", 2018: "the document de référence 2018", 2019: "the document d'enregistrement universel 2019", 2020: "the document d'enregistrement universel 2020"}
EC = {2017: "e-commerce a progressé de + 34 %", 2018: "Le e-commerce accélère fortement", 2019: "e-commerce, avec une croissance là aussi deux fois plus", 2020: "l’essor du e-commerce nous permettront d’accéder plus facilement"}
CL = {2018: "l’utilisation des services Cloud (SaaS, IaaS, PaaS) et des objets connectés", 2019: "l’utilisation des services Cloud", 2020: "l’utilisation des services Cloud"}
EVW = {2018: "en utilisant des véhicules électriques", 2019: "l'utilisation de véhicules électriques", 2020: "vélo ou véhicules électriques"}
READS = []
for y, (_, r) in YEAR.items():
    t, doc = text(r), DOCN[y]
    n = lambda p: len(re.findall(p, t))
    row = lambda theme, txt, s: READS.append({"theme": theme, "published": PUB[r], "source": SID[r], "applies": False, "text": txt, "searched": s})
    assert bool(n(r"(?i)\bcloud\b|informatique en nuage|infonuagique")) == (y in CL)
    if y in CL:
        quote(r, "services Cloud (SaaS, IaaS,")
    row("CLOUD", f"{doc} " + ("names cloud services only as tools the company itself uses" if y in CL else "nowhere names cloud computing"), "cloud, informatique en nuage, infonuagique: every passage read")
    quote(r, EC[y])
    assert bool(n(r"(?i)\bamazon\b")) == (y >= 2019)      # among the retailers that use its virtual trials
    row("ECOMMERCE", f"{doc} names e-commerce only as a growing way to sell its brands, never as a risk to them", "e-commerce, vente en ligne, ventes en ligne, Amazon: every passage read")
    assert not n(r"(?i)\bstreaming\b")
    row("STREAMING", f"{doc} nowhere names streaming", "streaming")
    assert n(r"(?i)accords? de paris|COP ?21") and bool(n("(?i)transition énergétique")) == (y == 2020)
    row("ENERGY_TRANSITION", f"{doc} " + ("names the energy transition and the Paris agreement only for its own commitments" if y == 2020 else "names the Paris climate agreement only for its own commitments"),
        "transition énergétique, accord de Paris, COP21")
    assert bool(n(r"(?i)véhicules? électriques?|voitures? électriques?|électromobilité")) == (y in EVW)
    row("EV", f"{doc} " + ("names electric vehicles only for its own deliveries" if y in EVW else "nowhere names electric vehicles"), "véhicule électrique, voiture électrique, électromobilité")
    if y in EVW:
        quote(r, EVW[y])
    assert not n(r"(?i)crypto|bitcoin|blockchain")
    row("CRYPTO", f"{doc} nowhere names cryptocurrencies", "crypto, bitcoin, blockchain")
F["theme_reads"] += READS

# ══════════════════════════════════════════════════════════════════
# 6. Prices as traded, against the year's high, low and last price of each document
# ══════════════════════════════════════════════════════════════════
LAST = {2017: "Cours au 29 décembre 2017 # EUROS", 2018: "Cours au 31 décembre 2018 # EUROS", 2019: "Cours au 31 décembre 2019 # EUROS", 2020: "Cours au 31 décembre 2020 # EUROS"}
PB = {}
for y, pat in LAST.items():
    r = YEAR[y][1]
    v = [grab(r, "Cours le plus haut # euros"), grab(r, "Cours le plus bas # euros"), grab(r, pat)]
    dd = [d for d in DAYS if d[:4] == str(y)]
    have = [max(PX[d][0] for d in dd), min(PX[d][1] for d in dd), PX[dd[-1]][2]]
    PB[str(y)] = {"source": SID[r], "high_low_close": v}
    assert all(abs(a - b) < 0.011 for a, b in zip(v[:2], have)), (y, v, have, "the prices are not as traded")
    if abs(v[2] - have[2]) >= 0.011:
        PB[str(y)]["series_ends"] = dd[-1]
F["price_basis_2018_2021"] = {"years": PB, "note": "each year's high, low and last price on Euronext Paris as the annual documents print them; the four years match to the cent"}
F["one_off_tests_2018_2021"] = ONEOFF
F["_doc_2018_2021"] = "2018-2021 appended by retro/generators/or/gen_or_2018.py (retro/README.md, 'OR 2018-2021')."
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
with open(os.path.join(D, "checklist_or_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
