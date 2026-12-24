#!/usr/bin/env python3
"""
Extend retro/facts/SGO.json (Compagnie de Saint-Gobain, Euronext Paris: SGO) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from the company's releases and documents de référence in the French registers.

    python3 retro/generators/sgo/fetch_sgo.py DIR
    python3 -I retro/generators/sgo/gen_sgo.py DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/sgo/gen_sgo_2010.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_sgo_2010.json

Every earlier source, vintage, print, objective, dividend, note and record is asserted unchanged (BASE_SHA is the committed 2008-2009
sheet): this script only appends. Every figure is read from its own labelled row, every rate is computed, every quoted French sentence is
asserted in its own document with an English rendering beside it (marked as a translation). A release keeps its day and is used from the
next trading day when it came after the 17:30 close; a document de référence counts from the company's notice that it is available. A
year-ago half is the one the same release prints, so 2012's, restated for IAS 19, enters only with the release that restates it.
--check compares the output with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SGO.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_sgo import URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2010-01-01", "2013-12-31", 16
BASE_SHA = "2773d66f14c9e9b5e7c3891f6e552e06a57b6bd519169fa10377b206a6b56e25"
CHECKLIST = {}
_c = retro_tool.chart("SGO.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)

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
            _TXT[f] = fh.read()
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert norm(s) in norm(text(f)), (f, s[:160])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


def num(t):
    t = t.strip().replace(" ", "").replace("–", "-").replace(",", ".")
    neg = t.startswith(("(", "-"))
    v = float(t.strip("()-+"))
    return -v if neg else v


CELL = re.compile(r"[(+\-–]?\s?\d{1,3}(?: \d{3})+(?:,\d+)?\)?|[(+\-–]?\s?\d+(?:,\d+)?\)?")


def line(f, label, nth=0, after=None):
    ls = text(f).split("\n")
    lo = 0 if after is None else next(i for i, l in enumerate(ls) if re.search(after, l))
    hits = [l for l in ls[lo:] if re.match(r"\s*" + label + r"\s{2,}", l)]
    assert len(hits) > nth, (f, label, nth, len(hits))
    quote(f, hits[nth].strip())
    return hits[nth]


def row(f, label, nth=0, after=None, n=2):
    """The numbers (percentages left out) of the nth line whose label matches, after an anchor; columns are two or more blanks apart."""
    rest = re.sub(r"^\s*" + label, "", line(f, label, nth, after))
    out = [num(c) for c in (c.strip() for c in re.split(r"\s{2,}", rest.strip())) if CELL.fullmatch(c)]
    assert len(out) >= n, (f, label, out)
    return out


def lfl(f, label, nth=0, after=None):
    """the row's last percentage: the change at comparable structure and exchange rates"""
    return num(re.findall(r"[+\-]\s?\d+,\d+(?=\s?%)", line(f, label, nth, after))[-1])


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
PARIS = ZoneInfo("Europe/Paris")
INFO, AMF = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/"
SID, PUB = {}, {}


def source(sid, f, title, supports, utc, doc=False, notice=None):
    """utc: the register's own time stamp of the release (or of the notice that a document de référence is available)"""
    t = dt.datetime.fromisoformat(utc + "+00:00").astimezone(PARIS)
    day, hm = t.date().isoformat(), t.strftime("%H:%M")
    late = hm >= "17:30" or day not in PX
    if doc:
        assert late, (sid, utc)
        pub = next(d for d in DAYS if d > day)
        filed = f"{'announced available' if notice else 'filed'} {day} {hm} Paris time, " + (
            "after the close" if day in PX else "not a trading day") + ", so used from the next trading day"
    else:
        pub = day
        filed = f"released {day} {hm} Paris time, " + ("after the close, so used from the next trading day" if late else
                                                       "before the open" if hm < "09:00" else "during the session")
    F["sources"][sid] = {"published": pub, "filed": filed, "title": title, "url": AMF if doc else INFO, "supports": supports,
                         "file": f + ".txt", "document_url": URLS[f]}
    SID[f], PUB[f] = sid, pub
    return f


# ══════════════════════════════════════════════════════════════════
# 1. Sources ('file' and 'document_url' stay in the sheet, as before; the time stamps are the register's, UTC)
# ══════════════════════════════════════════════════════════════════
E09 = source("SG17", "FCECO014974_20100225", "Saint-Gobain 2009 results release", "2009 figures, sales by division, dividend, 2010 objectives", "2010-02-25T16:51")
R09 = source("SG18", "2010-019400", "Saint-Gobain document de référence 2009 (AMF D.10-0194)", "ten-year table of consolidated data, share prices, car-glass provision",
             "2010-04-01T17:35", True, "FCECO015388_20100401")
S110 = source("SG19", "FCECO015669_20100422", "Saint-Gobain first-quarter 2010 sales release", "Q1 2010 sales, 2010 objectives", "2010-04-22T15:37")
DIV10 = source("SG20", "FCECO016719_20100630", "Saint-Gobain release on the 2009 dividend paid in shares", "12.9 million new shares", "2010-06-30T15:38")
H110 = source("SG21", "FCECO017141_20100729", "Saint-Gobain first-half 2010 results release", "H1 2010 figures, sales by quarter, 2010 objectives", "2010-07-29T15:45")
PK10 = source("SG22", "FCECO018031_20101013", "Saint-Gobain release on a possible listing of the packaging division", "preparatory work for a listing", "2010-10-13T16:01")
S910 = source("SG23", "FCECO018117_20101021", "Saint-Gobain nine-month 2010 sales release", "nine-month and Q3 2010 sales, 2010 objectives", "2010-10-21T15:41")
E10 = source("SG24", "FCECO019610_20110224", "Saint-Gobain 2010 results release", "2010 figures, sales by division, dividend, 2011 objectives", "2011-02-24T16:37")
R10 = source("SG25", "2011-018900", "Saint-Gobain document de référence 2010 (AMF D.11-0189)", "ten-year table of consolidated data, share prices, car-glass provision",
             "2011-03-30T16:07", True, "FCECO020034_20110330")
S111 = source("SG26", "FCECO020529_20110428", "Saint-Gobain first-quarter 2011 sales release", "Q1 2011 sales, 2011 objectives", "2011-04-28T15:52")
PK11 = source("SG27", "FCECO021232_20110607", "Saint-Gobain release on the launch of the listing of Verallia", "terms of the offer", "2011-06-07T06:45")
PK11B = source("SG28", "FCECO021371_20110620", "Saint-Gobain release on the postponed listing of Verallia", "the offer postponed", "2011-06-20T19:07")
H111 = source("SG29", "FCECO021872_20110728", "Saint-Gobain first-half 2011 results release", "H1 2011 figures, sales by quarter, 2011 objectives", "2011-07-28T16:05")
S911 = source("SG30", "FCECO022860_20111025", "Saint-Gobain nine-month 2011 sales release", "nine-month and Q3 2011 sales, 2011 objectives", "2011-10-25T15:46")
E11 = source("SG31", "FCECO024050_20120216", "Saint-Gobain 2011 results release", "2011 figures, sales by division, dividend, 2012 objectives", "2012-02-16T16:49")
R11 = source("SG32", "2012-021200", "Saint-Gobain document de référence 2011 (AMF D.12-0212)", "ten-year table of consolidated data, share prices, car-glass provision",
             "2012-03-26T16:27", True, "FCECO024487_20120326")
S112 = source("SG33", "FCECO025105_20120503", "Saint-Gobain first-quarter 2012 sales release", "Q1 2012 sales, 2012 objectives", "2012-05-03T15:36")
CAN12 = source("SG34", "FCECO025479_20120601", "Saint-Gobain release on the cancellation of 9.5 million shares", "531,052,614 shares in issue", "2012-06-01T15:50")
H112 = source("SG35", "FCECO026766_20120726", "Saint-Gobain first-half 2012 results release", "H1 2012 figures, sales by quarter, 2012 objectives", "2012-07-26T15:41")
S912 = source("SG36", "FCECO027693_20121025", "Saint-Gobain nine-month 2012 sales release", "nine-month and Q3 2012 sales, 2012 objectives", "2012-10-25T16:10")
PK13 = source("SG37", "FCECO028439_20130114", "Saint-Gobain release on an offer for Verallia North America", "a firm offer of 1,694 million dollars", "2013-01-14T06:08")
PK13B = source("SG38", "FCECO028490_20130117", "Saint-Gobain release accepting the offer for Verallia North America", "the offer accepted", "2013-01-17T17:05")
E12 = source("SG39", "FCECO028839_20130220", "Saint-Gobain 2012 results release", "2012 figures, sales by division, dividend, 2013 objectives", "2013-02-20T17:14")
R12 = source("SG40", "2013-023500", "Saint-Gobain document de référence 2012 (AMF D.13-0235)", "ten-year table of consolidated data, share prices, car-glass provision",
             "2013-03-30T08:58", True, "FCECO029275_20130330")
S113 = source("SG41", "FCECO029636_20130425", "Saint-Gobain first-quarter 2013 sales release", "Q1 2013 sales, 2013 objectives", "2013-04-25T15:57")
PK13C = source("SG42", "FCECO030396_20130702", "Saint-Gobain release on the U.S. antitrust action against the sale of Verallia North America", "the action of 1 July 2013", "2013-07-02T07:08")
DIV13 = source("SG43", "FCECO030439_20130703", "Saint-Gobain release on the 2012 dividend paid in shares", "16.9 million new shares", "2013-07-03T15:47")
H113 = source("SG44", "FCECO030677_20130724", "Saint-Gobain first-half 2013 results release", "H1 2013 figures, H1 2012 restated for IAS 19, sales by quarter, 2013 objectives", "2013-07-24T16:40")
S913 = source("SG45", "FCECO031578_20131024", "Saint-Gobain nine-month 2013 sales release", "nine-month and Q3 2013 sales, 2013 objectives", "2013-10-24T16:40")
quote("FCECO015388_20100401", "le 31 mars 2010 (n° de dépôt D.10.0194)")
quote("FCECO020034_20110330", "le 29 mars 2011 (n° de dépôt D.11-0189)")
quote("FCECO024487_20120326", "le 23 mars 2012 (n° de dépôt D.12-0212)")
quote("FCECO029275_20130330", "le 28 mars 2013 (n° de dépôt D.13-0235)")

# ══════════════════════════════════════════════════════════════════
# 2. The ten-year table of each document de référence (years to 2002 printed on the shares before the June 2002 split)
# ══════════════════════════════════════════════════════════════════
TOK = re.compile(r"\d+,\d+|\d{1,3} \d{3}(?!\d)|\d{3,4}(?![\d%])")
TAB = {R09: 2009, R10: 2010, R11: 2011, R12: 2012}


def table(f, last):
    ls = text(f).split("\n")
    i0 = next(i for i, l in enumerate(ls) if re.match(r"\s*Bénéfice net courant\b", l) and len(re.findall(r"\d+,\d\d", " ".join(ls[i:i + 2]))) >= 9)
    lo, hi = i0 - 10, i0 + 14
    keys = [str(y) for y in range(last, 2004, -1)] + ["2004", "2004F"] + [str(y) for y in range(2003, last - 11, -1)]

    def g(rx, nth=0):
        """the values of the nth label matching rx: on the label's own line, else on the next one that holds a full row"""
        k = [i for i in range(lo, hi) if re.match(r"\s*" + rx, ls[i])][nth]
        for i in (k, k + 1):
            body = re.sub(r"^\s*" + rx, "", ls[i]) if i == k else ls[i]
            body = re.sub(r"\(\d\)", " ", body)
            v = [num(x) for x in TOK.findall(body)]
            if len(v) == len(keys):
                quote(f, ls[i].strip())
                return v
        raise AssertionError((f, rx, len(keys), ls[k], ls[k + 1]))

    r = {"sales": g(r"Chiffre d['’]affaires ?"), "op": g(r"Résultat d['’]exploitation"), "rec": g(r"Résultat net courant"),
         "eps": g(r"Bénéfice net courant"), "ni": g(r"Résultat net(?: \(part du Groupe\))?(?=\s{2,}\d)", 0),
         "eps_rep": g(r"Bénéfice net(?! courant)"), "net_debt": g(r"Endettement net")}
    out = {y: {k: v[i] for k, v in r.items()} for i, y in enumerate(keys)}
    for y, x in out.items():
        x["split"] = 4 if int(y[:4]) <= 2002 else 1
        x["eps_adj"], x["eps_rep_adj"] = round(x["eps"] / x["split"], 4), round(x["eps_rep"] / x["split"], 4)
        x["shares"] = x["rec"] / x["eps"] * x["split"]     # the shares in issue at year-end the company's own division implies
    quote(f, "Après division par quatre du nominal de l’action le 27 juin 2002")
    quote(f, "énéfice Net par Action est calculé sur la base des actions composant le capital au 31 décembre" if last == 2009 else
          "énéfice net par action est calculé sur la base des actions composant le capital au 31 décembre")
    return out


T = {y: table(f, y) for f, y in TAB.items()}
V08 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY08")
for y, (e, s) in V08["eps_printed"].items():               # the 2009 document restates no year: not for the rights issue either
    if y in T[2009]:
        t = T[2009][y]
        assert (t["eps"], t["split"], t["sales"] / 1000, t["eps_rep_adj"]) == (e, s, V08["revenue_eur_b"][y], V08["eps_reported"][y]), (y, t)
for a in (2009, 2010, 2011):
    for y in set(T[a]) & set(T[a + 1]):
        assert T[a][y] == T[a + 1][y], (a, y, "restated", T[a][y], T[a + 1][y])
ISSUED = {2009: (E09, "512 931 016 actions en 2009", 512.931016), 2010: (E10, "530 836 441 actions en 2010", 530.836441),
          2011: (E11, "535 563 723 actions en 2011", 535.563723), 2012: (E12, "531 125 642 actions en 2012", 531.125642)}
for y, (f, s, n) in ISSUED.items():
    quote(f, s)
    assert abs(T[y][str(y)]["shares"] / n - 1) < 0.004, (y, T[y][str(y)]["shares"])

# ══════════════════════════════════════════════════════════════════
# 3. Annual figures of the results releases, the one-off tests, then the history vintages
# ══════════════════════════════════════════════════════════════════
SALES = r"Chiffre d’affaires et produits accessoires"


def year(f, fy):
    g = lambda rx, nth=0: row(f, rx, nth, r"^\s*" + SALES)[:2]
    o = {"sales": g(SALES), "op": g(r"Résultat d’exploitation \(RE\)"), "operating": g(r"Résultat opérationnel"), "fin": g(r"Résultat financier"),
         "tax": g(r"Impôts sur les résultats"), "cf": g(r"Autofinancement ?[34]"), "capex": g(r"Investissements industriels"),
         "net_debt": g(r"Endettement net"), "ni": g(r"Résultat net \(part du Groupe\)"), "rec": g(r"Résultat net courant ?[12]")}
    return {yy: {k: v[i] for k, v in o.items()} for i, yy in enumerate((fy - 1, fy))}


REL = {2009: E09, 2010: E10, 2011: E11, 2012: E12}
Y = {fy: year(f, fy) for fy, f in REL.items()}
for fy in REL:
    r = Y[fy][fy]
    assert all(r[k] == T[fy][str(fy)][k] for k in ("sales", "op", "ni", "rec", "net_debt")), (fy, r, T[fy][str(fy)])
    if fy > 2009:
        assert Y[fy][fy - 1] == Y[fy - 1][fy - 1], (fy, "the prior year restated in its successor's release")
        assert r["op"] > 0
assert Y[2009][2008]["cf"] == V08["cf_b"] * 1000 and Y[2009][2008]["rec"] == 1914

# each year's own release: disposals, exceptional write-downs (and their kind) and other significant non-recurring provisions
ONE_OFF_ROW = {2009: (r"exceptionnelles d’actifs", None), 2010: (None, "Plus et moins-values de cessions, dépréciations"),
               2011: (None, "Plus et moins-values de cessions, dépréciations"), 2012: (None, "Plus et moins-values de cessions, dépréciations")}
TESTS = {}
for fy, f in REL.items():
    x = T[fy][str(fy)]
    ls = text(f).split("\n")
    i = next(k for k, l in enumerate(ls) if re.match(r"\s*Plus et moins-values de cessions", l))
    v = next((ln, [num(c) for c in re.split(r"\s{2,}", ln.strip()) if CELL.fullmatch(c)][:2]) for ln in ls[i:i + 4]
             if len([c for c in re.split(r"\s{2,}", ln.strip()) if CELL.fullmatch(c)]) >= 2)
    quote(f, v[0].strip())
    TESTS[str(fy)] = {"published": PUB[f], "source": SID[f], "eps_recurring": x["eps"], "eps_reported": x["eps_rep"],
                      "disposals_and_write_downs_m": v[1][1], "reported_under_half": x["eps_rep"] < x["eps"] / 2,
                      "reported_over_double": x["eps_rep"] > 2 * x["eps"]}
assert [y for y, t in TESTS.items() if t["reported_under_half"]] == ["2009"] and not any(t["reported_over_double"] for t in TESTS.values())
TESTS["2009"]["note"] = ("EPS as reported is under half the recurring figure, but the company publishes the figure without the one-offs, so the "
                         "year stays in the history on recurring EPS (the one-off rule excludes only a year with no such figure)")

POLES = [("Innovative Materials", r"Pôle Matériaux Innovants \(1\)"), ("Construction Products", r"Pôle Produits pour la Construction \(1\)"),
         ("Building Distribution", "Pôle Distribution Bâtiment"), ("Packaging", r"Pôle Conditionnement(?: \(Verallia\))?")]
GROUPS = {}
for fy, f in REL.items():
    a = r"^\s*I\. CHIFFRE D'AFFAIRES"
    v = [[en, row(f, rx, 0, a)[1] / 1000, lfl(f, rx, 0, a)] for en, rx in POLES]
    elim = row(f, "Ventes internes et divers", 0, a)[1]
    assert abs(T[fy][str(fy)]["sales"] - sum(x[1] for x in v) * 1000 - elim) <= 1.5, (fy, "divisions", v, elim)
    GROUPS[fy] = v

READS = []
for f, fy in TAB.items():
    t = norm(text(f))
    for s in ("La plupart des marchés sur lesquels le Groupe est présent", "sont cycliques."):
        if s in t:
            quote(f, s)
    assert re.search(r"La plupart des marchés sur lesquels le Groupe est présent.{0,160}? cycliques\.", t), (f, "read the risk wording first")
    hits = re.findall(r"(?i)\bcloud|informatique en nuage|infonuagique|\bnuages?\b", t)
    assert not hits, (f, hits)
    READS.append({"theme": "CLOUD", "published": PUB[f], "source": SID[f], "applies": False,
                  "text": f"the document de référence {fy} nowhere names cloud computing",
                  "searched": "cloud, informatique en nuage, infonuagique, nuage"})
quote(R09, "cycliques. Certains des principaux secteurs d’activité du Groupe")

DIV = {2009: (E09, 1.00, "de 1 euro par action, inchangé par rapport à l’an dernier", "in cash or in shares at the shareholder's choice"),
       2010: (E10, 1.15, "dividende par action de 1,15 euro, en augmentation de 15% sur celui de l’an dernier", "in cash"),
       2011: (E11, 1.24, "dividende par action de 1,24 euro, en augmentation de 8% sur celui de l’an dernier", "in cash"),
       2012: (E12, 1.24, "de distribuer un dividende de 1,24 euro par action, inchangé par rapport à l’an dernier", "in cash or in shares at the shareholder's choice")}
for f, y in TAB.items():
    e, t, r, b = REL[y], T[y], Y[y][y], T[y][str(y - 1)]
    ys, c, l = [str(x) for x in range(y - 9, y + 1)], t[str(y)], f"FY{y % 100:02d}"
    F["history_vintages"].append({
        "published": PUB[f], "sources": [SID[f], SID[e]], "company": "Compagnie de Saint-Gobain", "exchange": "Euronext Paris",
        "listed_symbol": "SGO", "fy_label": l, "business_line": "glass, high-performance materials, construction products, building distribution and packaging",
        "eps_normalized": {k: t[k]["eps_adj"] for k in ys}, "eps_reported": {k: t[k]["eps_rep_adj"] for k in ys},
        "eps_printed": {k: [t[k]["eps"], t[k]["split"]] for k in ys},
        "revenue_eur_b": {k: t[k]["sales"] / 1000 for k in ys}, "revenue_label": "sales (chiffre d'affaires et produits accessoires)",
        "shares_m": {k: round(t[k]["shares"], 1) for k in ys}, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2),
        "prev_fy_op_margin_note": f"{l} operating result €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
        "prev_fy_rec_margin": round(c["rec"] / c["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], b["sales"]),
        "prev_fy_op_growth": pct(c["op"], b["op"]), "prev_fy_rec_growth": pct(c["rec"], b["rec"]),
        "tax_rate": round(-r["tax"] / (r["operating"] + r["fin"]), 4),
        "tax_note": f"{l} income tax €{-r['tax']:,.0f}M / (operating income €{r['operating']:,.0f}M less net financial expense €{-r['fin']:,.0f}M)",
        "fcf_label": l, "cf_b": r["cf"] / 1000, "fcf_b": round((r["cf"] - r["capex"]) / 1000, 3), "net_debt_b": c["net_debt"] / 1000,
        "dividend_annual": DIV[y][1], "dividend_note": f"the dividend for {y} ({y} results release)",
        "groups": GROUPS[y], "groups_basis": f"{l} sales by division before internal sales, growth at comparable structure and exchange rates",
        "kind": "CYCLICAL",
        "why": ("'La plupart des marchés sur lesquels le Groupe est présent sont cycliques' (translation: most of the markets in which the Group "
                f"is present are cyclical; document de référence {y}, risk factors)"),
        "pe_window_start": f"{y - 9}-01-01",
        "normalization": ("the company's recurring EPS (bénéfice net courant par action): recurring net income over the shares in issue at "
                          "year-end, excluding only results on disposals, asset write-downs and significant non-recurring provisions (the "
                          "glass-cartel fines among them); restructuring and asbestos costs stay in; "
                          "French GAAP to 2003, IFRS from 2004"
                          + ("; years to 2002 divided by 4 for the split of June 2002" if y - 9 <= 2002 else "")
                          + ("; 2009" if y == 2009 else f"; 2009 to {y}") + " on the shares after the capital increase of early 2009, earlier years on those before it")})

# ══════════════════════════════════════════════════════════════════
# 4. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════
HALF = {p["half"]: p["raw"]["half"] for p in BASE["prints"]}
HREL = {2010: H110, 2011: H111, 2012: H112, 2013: H113}
for y, f in HREL.items():
    g = lambda rx: row(f, rx, 0, r"^\s*" + SALES)[1::-1]
    h = {"sales": g(SALES), "op": g(r"Résultat d’exploitation(?: \(RE\))?"), "rec": g(r"Résultat net courant ?1"), "cf": g(r"Autofinancement ?3")}
    HALF[f"H1 {y}"] = h
    b = HALF[f"H1 {y - 1}"]
    if y < 2013:                                   # no half is restated a year later ...
        assert all(h[k][1] == b[k][0] for k in h), (y, h, b)
    else:                                          # ... but H1 2012, for IAS 19: both columns stand in the release of July 2013
        assert h["sales"][1] == b["sales"][0] and [h[k][1] for k in ("op", "rec", "cf")] == [1494, 608, 1419], h
        assert [b[k][0] for k in ("op", "rec", "cf")] == [1512, 651, 1462]
        quote(f, "dans les états financiers a été retraité pour tenir compte de l’amendement à la norme IAS 19")
for y in REL:                                      # the second half is the year less its first half
    h = HALF[f"H1 {y}"]
    HALF[f"H2 {y}"] = {k: [Y[y][y][k] - h[k][0], Y[y][y - 1][k] - h[k][1]] for k in h}
for f, h, s in ((E09, "H2 2009", "1 644 1 286 -21,8%"), (E10, "H2 2010", "1 286 1 672 +30,0%"), (E11, "H2 2011", "1 672 1 721 +2,9%"),
                (E12, "H2 2012", "1 721 1 369 -20,5%")):      # the release prints the half's operating result
    quote(f, "Total Groupe " + s)
    a, b = re.match(r"(\d \d{3}) (\d \d{3})", s).groups()
    assert HALF[h]["op"] == [num(b), num(a)], (h, HALF[h])
quote(E09, "Résultat Net courant³ 617 (-67,8%) 210 407 +94%")
assert HALF["H2 2009"]["rec"][0] == 407

SREL = {"Q1 2010": S110, "Q1 2011": S111, "Q1 2012": S112, "Q1 2013": S113, "Q3 2010": S910, "Q3 2011": S911, "Q3 2012": S912, "Q3 2013": S913}
DOC = {**SREL, **{f"Q4 {y}": f for y, f in REL.items()}, **{f"Q2 {y}": f for y, f in HREL.items()}}
Q = {"Q3 2009": [9720, 11294], "Q1 2009": [8782, 10301], "Q2 2009": [9933, 11228]}
base_q = {p["quarter"]: p["raw"]["rev_m"] for p in BASE["prints"]}
nine09 = 8782 + 9933 + 9720
Q["Q4 2009"] = [Y[2009][2009]["sales"] - nine09, Y[2009][2008]["sales"] - 33435]
for y in HREL:
    q1, q1p = row(SREL[f"Q1 {y}"], "GROUPE")[1::-1]
    nine = row(SREL[f"Q3 {y}"], "GROUPE", 2 if y == 2013 else 0)[1::-1]
    h = HALF[f"H1 {y}"]["sales"]
    Q[f"Q1 {y}"], Q[f"Q2 {y}"] = [q1, q1p], [h[0] - q1, h[1] - q1p]
    Q[f"Q3 {y}"] = [nine[0] - h[0], nine[1] - h[1]]
    if y in REL:
        Q[f"Q4 {y}"] = [Y[y][y]["sales"] - nine[0], Y[y][y - 1]["sales"] - nine[1]]
# the quarter's own row where the document prints it: the group total, reported and like-for-like growth
QROW = {"Q4 2009": "Total Groupe 10 365 9 351 -9,8% -10,2% -8,8%", "Q1 2010": "GROUPE 8 782 8 737 -0,5% -0,9% -2,4%",
        "Q2 2010": "Total Groupe 9 934 10 792 +8,6% +8,3% +3,9%", "Q3 2010": "Total Groupe 9 720 10 478 +7,8% +7,4% +2,3%",
        "Q4 2010": "Total Groupe 9 351 10 112 +8,1% +7,7% +3,3%", "Q1 2011": "GROUPE 8 737 9 799 +12,2% +12,2% +9,6%",
        "Q2 2011": "Total Groupe 10 792 11 076 +2,6% +2,7% +4,4%", "Q3 2011": "Total Groupe 10 478 10 754 +2,6% +2,4% +4,1%",
        "Q4 2011": "Total Groupe 10 112 10 487 +3,7% +2,7% +2,8%", "Q1 2012": "GROUPE 9 799 10 162 +3,7% +1,9% +0,9%",
        "Q2 2012": "Total Groupe 11,076 11,428 +3.2% -0.2% -2.3%", "Q3 2012": "Total Groupe 10 754 10 951 +1,8% -1,0% -3,8%",
        "Q4 2012": "Total Groupe 10 487 10 657 +1,6% -0,9% -2,1%", "Q1 2013": "GROUPE 10 162 9 674 -4,8% -6,7% -5,4%",
        "Q2 2013": "Total Groupe 11 428 11 097 -2,9% -2,6% -1,2%", "Q3 2013": "GROUPE 10 951 10 802 -1,4% -1,2% +3,1%"}
ROWV = {}
for q, s in QROW.items():
    quote(DOC[q], s)
    m = re.match(r"\D+(\d{1,2}[ ,]\d{3}) (\d{1,2}[ ,]\d{3}) ([+\-][\d.,]+)% [+\-][\d.,]+% ([+\-][\d.,]+)%", s)
    a, b = (float(re.sub(r"[ ,]", "", x)) for x in m.groups()[:2])
    ROWV[q] = [float(x.replace(",", ".")) for x in m.groups()[2:]]
    assert abs(Q[q][0] - b) <= 1 and abs(Q[q][1] - a) <= 1, (q, Q[q], a, b)      # sums of rounded figures: €1M at most
    Q[q] = [b, a]
# the sentence that states it, with the split into prices and volumes where given
LFL = {
    "Q4 2009": ("Total Groupe 10 365 9 351 -9,8% -10,2% -8,8%", "(table row) group total: -9.8% as reported, -10.2% at comparable structure, -8.8% at comparable structure and exchange rates", None),
    "Q1 2010": ("Les volumes sont en retrait de -1,7%, tandis que les prix de vente, qui se comparent à un premier trimestre 2009 élevé (+2,3%), s’érodent de -0,7%",
                "volumes are down 1.7%, while selling prices, against a high first quarter of 2009 (+2.3%), slip 0.7%", "prices -0.7%, volumes -1.7%"),
    "Q2 2010": ("croissance interne de 3,9%", "like-for-like growth of 3.9%", "prices +0.8%, volumes +3.1%"),
    "Q3 2010": ("interne ressort à +2,3% (dont +0,7% en volumes et +1,6% en prix)", "like-for-like growth comes to +2.3% (+0.7% volumes, +1.6% prices)", "prices +1.6%, volumes +0.7%"),
    "Q4 2010": ("s’est accélérée entre les 3ème et 4ème trimestres, passant de +2,3% à +3,3%", "[like-for-like growth] accelerated between the third and fourth quarters, from +2.3% to +3.3%", None),
    "Q1 2011": ("(taux de change et périmètre comparables) sont donc identiques, et s’élèvent à +9,6%", "[growth at constant and at comparable exchange rates and structure] is therefore the same, at +9.6%", "prices +2.0%, volumes +7.6%"),
    "Q2 2011": ("interne de 4,4%, à laquelle ont contribué tous les pôles", "like-for-like growth of 4.4%, to which all divisions contributed", "prices +2.8%, volumes +1.6%"),
    "Q3 2011": ("Croissance interne : +5,8%, dont +4,1% au 3ème trimestre (après +4,4% au 2ème trimestre)", "like-for-like growth +5.8%, of which +4.1% in the third quarter (after +4.4% in the second)", "prices +2.9%, volumes +1.2%"),
    "Q4 2011": ("croissance interne a ralenti entre les 3ème et 4ème trimestres, passant de +4,1% à +2,8%", "like-for-like growth slowed between the third and fourth quarters, from +4.1% to +2.8%", None),
    "Q1 2012": ("A structure et taux de change comparables, le chiffre d’affaires progresse donc de +0,9%", "at comparable structure and exchange rates sales therefore grow 0.9%", "prices +2.4%, volumes -1.5%"),
    "Q2 2012": ("chiffre d’affaires a en effet baissé de 2,3% à données comparables (-4,2% en volumes et +1,9% en prix)", "sales indeed fell 2.3% like for like (-4.2% volumes, +1.9% prices)", "prices +1.9%, volumes -4.2%"),
    "Q3 2012": ("interne de -3,8% (dont -5,3% en volumes et +1,5% en prix)", "like-for-like growth of -3.8% (-5.3% volumes, +1.5% prices)", "prices +1.5%, volumes -5.3%"),
    "Q4 2012": ("Total Groupe 10 487 10 657 +1,6% -0,9% -2,1%", "(table row) group total: +1.6% as reported, -0.9% at comparable structure, -2.1% at comparable structure and exchange rates", None),
    "Q1 2013": ("recule donc de 5,4%. Les volumes sont en retrait de 6,3%, tandis que les prix de vente progressent de +0,9%", "[sales] therefore fall 5.4%; volumes are down 6.3%, while selling prices rise 0.9%", "prices +0.9%, volumes -6.3%"),
    "Q2 2013": ("(-1,2%, dont -2,2% en volumes et +1,0% en prix)", "(-1.2%: -2.2% volumes, +1.0% prices)", "prices +1.0%, volumes -2.2%"),
    "Q3 2013": ("Redressement de l’activité au 3ème trimestre avec +3,1% de croissance interne", "business recovers in the third quarter, with +3.1% like-for-like growth", "prices +0.9%, volumes +2.2%")}
quote(H110, "volumes de vente (+3,1% contre -1,7% au 1er trimestre")
quote(H110, "inflexion positive des prix (+0,8% contre -0,7% au 1er trimestre)")
quote(S111, "volumes augmentent de +7,6%, tandis que les prix de vente progressent de +2,0%")
quote(S911, "Prix de vente : +2,9% au T3 et +2,6% sur les 9 mois (après +2,8% au T2)")
quote(S911, "Volumes de vente : +1,2% au T3 et +3,2% sur les 9 mois (après +1,6% au T2)")
quote(H111, "dont +2,8% sur le seul deuxième trimestre")
quote(S112, "volumes sont en retrait de 1,5%, tandis que les prix de vente progressent de +2,4%")
quote(S913, "Maintien du bon niveau des prix de vente : +0,9% au T3 et sur 9 mois")
quote(S913, "Redressement des volumes de vente : +2,2% au T3")
LFL["Q2 2011"] = (*LFL["Q2 2011"][:2], "prices +2.8%")     # its volumes (+1.6%) are stated only by the release of October 2011
SHARES = {"Q4 2009": 512.9, "Q1 2010": 512.9, "Q2 2010": 530.8, "Q3 2010": 530.8, "Q4 2010": 530.8, "Q1 2011": 530.8, "Q2 2011": 535.3,
          "Q3 2011": 535.3, "Q4 2011": 535.6, "Q1 2012": 535.6, "Q2 2012": 531.1, "Q3 2012": 531.1, "Q4 2012": 531.1, "Q1 2013": 531.1,
          "Q2 2013": 552.8, "Q3 2013": 552.8}      # in issue, as the latest release states them (H1 2013's with the dividend shares of 5 July)
quote(H110, "530 786 373 actions en 2010")
quote(H111, "535 334 213 actions en 2011")
quote(H112, "531 052 614 actions en 2012")
quote(H113, "552 755 774 actions en 2013")
WHAT = {1: "first-quarter sales", 2: "half-year results", 3: "nine-month sales", 4: "annual results"}
NEXT = {"Q4 2009": (E09, "Chiffre d’affaires du premier trimestre 2010 : 22 avril 2010, après bourse", "Q1 2010 print (first-quarter sales, 22 April)"),
        "Q1 2010": (S110, "Résultats du premier semestre 2010 : 29 juillet 2010, après bourse", "Q2 2010 print (half-year results, 29 July)"),
        "Q2 2010": (H110, "Chiffre d’affaires des neuf premiers mois de 2010 : 21 octobre 2010, après bourse", "Q3 2010 print (nine-month sales, 21 October)"),
        "Q3 2010": (S910, "Résultats de l’année 2010 : 24 février 2011 après bourse", "Q4 2010 print (full-year results, 24 February)"),
        "Q4 2010": (E10, "Chiffre d’affaires du premier trimestre 2011 : 28 avril 2011, après bourse", "Q1 2011 print (first-quarter sales, 28 April)"),
        "Q1 2011": (S111, "Résultats du premier semestre 2011 : 28 juillet 2011, après bourse", "Q2 2011 print (half-year results, 28 July)"),
        "Q2 2011": (H111, "Chiffre d’affaires des neuf premiers mois de 2011 : 25 octobre 2011, après bourse", "Q3 2011 print (nine-month sales, 25 October)"),
        "Q3 2011": (S911, "Résultats 2011 : 16 février 2012, après bourse", "Q4 2011 print (full-year results, 16 February)"),
        "Q4 2011": (E11, "Chiffre d’affaires du premier trimestre 2012 : 3 mai 2012, après bourse", "Q1 2012 print (first-quarter sales, 3 May)"),
        "Q1 2012": (S112, "Résultats du premier semestre 2012 : 26 juillet 2012, après bourse", "Q2 2012 print (half-year results, 26 July)"),
        "Q2 2012": (H112, "Chiffre d’affaires des neuf premiers mois de 2012 : 25 octobre 2012, après bourse", "Q3 2012 print (nine-month sales, 25 October)"),
        "Q3 2012": (S912, "Résultats 2012 : 20 février 2013, après bourse", "Q4 2012 print (full-year results, 20 February)"),
        "Q4 2012": (E12, "Chiffre d’affaires du premier trimestre 2013 : 25 avril 2013, après bourse", "Q1 2013 print (first-quarter sales, 25 April)"),
        "Q1 2013": (S113, "Résultats du premier semestre 2013 : 24 juillet 2013, après bourse", "Q2 2013 print (half-year results, 24 July)"),
        "Q2 2013": (H113, "Chiffre d’affaires des neuf premiers mois de 2013 : 24 octobre 2013, après bourse", "Q3 2013 print (nine-month sales, 24 October)"),
        "Q3 2013": (S913, "Résultats 2013 : 19 février 2014, après bourse", "Q4 2013 print (full-year results, 19 February)")}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PRINTS = []
for q in QROW:
    f, qn, y = DOC[q], int(q[1]), int(q[3:])
    half = f"H1 {y}" if qn in (2, 3) else f"H2 {y}" if qn == 4 else f"H2 {y - 1}"      # the latest half whose results are out
    h, (s, s0), (rep, lf) = HALF[half], Q[q], ROWV[q]
    assert abs(rep - (s / s0 - 1) * 100) < 0.0555, (q, rep)
    fr, en, split = LFL[q]
    quote(f, fr)
    quote(NEXT[q][0], NEXT[q][1])
    m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    day = PUB[f]
    PRINTS.append({
        "quarter": q, "fy": y, "q": qn, "published": day, "source": SID[f], "released": day,
        "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[qn]}" + (" (H1 2012 restated for IAS 19)" if q == "Q2 2013" else ""),
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": s, "rev_prior_m": s0, "half": h},
        "sales_b": round(s / 1000, 3), "sales_pct": rep, "lfl_pct": lf, "lfl_quote": fr, "lfl_translation": en,
        "fwd_pct": lf, "fwd_note": (f"like-for-like sales {lf:+.1f}% as stated (comparable structure and exchange rates"
                                    + (f"; {split}" if split else "") + f"); {rep:+.1f}% as reported"),
        "half": half, "results_new": qn in (2, 4), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1),
        "op_pct": pct(*h["op"]), "rec_pct": pct(*h["rec"]), "rec_m": h["rec"][0], "rec_prior_m": h["rec"][1], "cf_pct": pct(*h["cf"]),
        "shares_m": SHARES[q], "next_print": NEXT[q][2]})
# the recurring EPS on the shares in issue: from the 2011 release on, its table counts the shares in circulation and a footnote these
EPSQ = {2009: "BNPA (Bénéfice Net Par Action)3 courant2 (en €) 5,00 1,20", 2010: "BNPA (Bénéfice Net Par Action)2 courant1 (en €) 1,20 2,51",
        2011: "le BNPA courant serait de 3,24 € (contre 2,51 € en 2010)", 2012: "le BNPA courant serait de 2,12€ (contre 3,24€ en 2011)"}
for y, f in REL.items():
    quote(f, EPSQ[y])
    e = T[y][str(y)]["eps"]
    assert f"{e:.2f}".replace(".", ",") in EPSQ[y], (y, e)
    v = next(x for x in F["history_vintages"] if x["fy_label"] == f"FY{y % 100:02d}")
    next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")["fy_actual"] = {
        "fy": y, "fy_label": v["fy_label"], "eps_normalized": e, "revenue_eur_b": Y[y][y]["sales"] / 1000, "shares_m": v["shares_m"][str(y)],
        **{k: v[k] for k in ("prev_fy_op_margin", "prev_fy_rec_margin", "prev_fy_sales_growth", "prev_fy_op_growth", "prev_fy_rec_growth",
                             "tax_rate", "tax_note", "fcf_label", "cf_b", "fcf_b", "net_debt_b", "groups", "groups_basis", "prev_fy_op_margin_note")},
        "normalization_note": f"{v['fy_label']} from the Q4 {y} release (recurring EPS €{e:.2f} on the shares in issue at year-end)"}
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 5. Objectives (all in words: no field), dividends, dated notes
# ══════════════════════════════════════════════════════════════════
for q, fy, fr, en in (
        ("Q4 2009", 2010, "une forte croissance de son résultat d’exploitation, à taux de change constants", "strong growth in its operating result, at constant exchange rates"),
        ("Q1 2010", 2010, "une forte croissance de son résultat d’exploitation, à taux de change constants", "strong growth in its operating result, at constant exchange rates"),
        ("Q2 2010", 2010, "confirme son objectif d’une forte croissance de son résultat d’exploitation, à taux de change constants (taux de change de 2009), avec un résultat d’exploitation du second semestre légèrement supérieur à celui du premier",
         "confirms its objective of strong growth in its operating result, at constant exchange rates (2009 rates), with a second-half operating result slightly above the first half's"),
        ("Q3 2010", 2010, "une forte croissance de son résultat d’exploitation, à taux de change constants (taux de change de 2009), avec un résultat d’exploitation du second semestre légèrement supérieur à celui du premier",
         "strong growth in its operating result, at constant exchange rates (2009 rates), with a second-half operating result slightly above the first half's"),
        ("Q4 2010", 2011, "une croissance à deux chiffres de son résultat d’exploitation (à taux de change constants*)", "double-digit growth in its operating result (at constant exchange rates)"),
        ("Q1 2011", 2011, "nous confirmons nos objectifs 2011 d’une croissance interne soutenue et d’une croissance à deux chiffres de notre résultat d’exploitation",
         "we confirm our 2011 objectives of sustained like-for-like growth and double-digit growth in our operating result"),
        ("Q2 2011", 2011, "une croissance à deux chiffres de son résultat d’exploitation (à taux de change constants*)", "double-digit growth in its operating result (at constant exchange rates)"),
        ("Q3 2011", 2011, "nos objectifs d’une croissance interne soutenue et d’une croissance à deux chiffres de notre résultat d’exploitation",
         "our objectives of sustained like-for-like growth and double-digit growth in our operating result"),
        ("Q4 2011", 2012, "une bonne résistance de son résultat d’exploitation et de sa rentabilité", "good resilience of its operating result and profitability"),
        ("Q1 2012", 2012, "une bonne résistance de son résultat d’exploitation et de sa rentabilité", "good resilience of its operating result and profitability"),
        ("Q2 2012", 2012, "un résultat d’exploitation du second semestre en baisse modérée par rapport à celui du 1er semestre 2012", "a second-half operating result moderately below that of the first half of 2012"),
        ("Q3 2012", 2012, "le Groupe maintient globalement ses objectifs, avec néanmoins une baisse du résultat d’exploitation du second semestre (par rapport au premier) un peu plus prononcée qu’anticipé fin juillet",
         "the Group broadly keeps its objectives, with however a fall in the second-half operating result (against the first) a little sharper than expected at the end of July"),
        ("Q4 2012", 2013, "un redressement de son résultat d’exploitation au second semestre, après un point bas atteint entre mi-2012 et mi-2013",
         "a recovery in its operating result in the second half, after a low point reached between mid-2012 and mid-2013"),
        ("Q1 2013", 2013, "un redressement de son résultat d’exploitation au second semestre, après un point bas atteint entre mi-2012 et mi-2013",
         "a recovery in its operating result in the second half, after a low point reached between mid-2012 and mid-2013"),
        ("Q2 2013", 2013, "un redressement de son résultat d’exploitation au second semestre, après un point bas atteint au premier semestre 2013",
         "a recovery in its operating result in the second half, after a low point reached in the first half of 2013"),
        ("Q3 2013", 2013, "un redressement du résultat d’exploitation au 2nd semestre après un point bas atteint au 1er semestre 2013, à un niveau qui montrera une progression par rapport au 2nd semestre 2012",
         "a recovery in the operating result in the second half after a low point in the first half of 2013, to a level that will show progress on the second half of 2012")):
    f = DOC[q]
    quote(f, fr)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": f"{q} document", "words": fr, "translation": en})
for y, (f, a, fr, how) in DIV.items():
    quote(f, fr)
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": a, "note": f"the dividend for {y} the board proposes ('{fr}'), {how}"})
quote(E09, "possibilité d’opter pour le paiement en espèces ou en actions")
quote(E12, "d’opter pour le paiement en espèces ou en actions")
quote(E10, "versé intégralement en espèces")
quote(E11, "Dividende 2011 : 1,24 €, versé en espèces")


def note(kind, f, en, *fr):
    """A note counts from the day its release is usable: the next trading day for one after the close."""
    for s in fr:
        quote(f, s)
    p = PUB[f] if "next trading day" not in F["sources"][SID[f]]["filed"] or f in TAB else next(d for d in DAYS if d > PUB[f])
    F["notes"].append({"kind": kind, "published": p, "source": SID[f], "text": en})


note("rights", E09, "Per-share figures stand as published: 2009's recurring EPS (€1.20) is on the 512.9M shares after the capital increase of early 2009 "
     "(108.0M new shares at €14), 2008's (€5.00) and earlier years' on the shares before it; prices are as traded", "512 931 016 actions en 2009 contre 382 571 985 en 2008")
note("fine", R09, "European Commission car-glass fine (€896M, under appeal, a bank guarantee standing in place of payment): €991M provided at the end of 2009",
     "Au 31 décembre 2009, la provision s’élève à 991 millions", "garantie financière couvrant le principal de l’amende")
note("shares", DIV10, "72.1% of the dividend for 2009 is paid in shares: 12.9M new shares, which makes 530.8M in issue",
     "72,1% du montant mis en distribution sera payé en actions", "12,9 millions d’actions nouvelles seront émises", "divisé en 530,8 millions d’actions")
note("packaging", PK10, "Packaging: preparatory work has begun for a possible listing of the division (€3.445B of sales in 2009)",
     "introduction en bourse", "Conditionnement a réalisé en 2009 un chiffre d’affaires de 3,445 Mds€")
note("fine", R10, "European Commission car-glass fine (€896M, under appeal, a bank guarantee standing in place of payment): €1,029M provided at the end of 2010",
     "1 029 millions d’euros au 31 décembre 2010")
note("packaging", PK11, "Packaging: the listing of Verallia, the division, is launched: 40% of its capital offered at €29.50 to €36.00 a share, €785M to €958M",
     "comprise entre 29,50 euros et 36,00", "40% du capital et des droits de vote de Verallia", "et 958 millions d’euros")
note("packaging", PK11B, "Packaging: the listing of Verallia, the division, is postponed because of very unfavourable market conditions",
     "Saint Gobain décide de reporter l’introduction en bourse de Verallia en raison de conditions de marché très défavorables")
note("fine", R11, "European Commission car-glass fine (€896M, under appeal, a bank guarantee standing in place of payment): €1,066M provided at the end of 2011",
     "1 066 millions d’euros au 31 décembre 2011")
note("shares", CAN12, "9.5M treasury shares were cancelled on 31 May 2012, which leaves 531.1M in issue", "annulation de 9,5 millions d’actions", "531 052 614 actions")
note("packaging", PK13, "Packaging: a firm offer from Ardagh for Verallia North America at $1,694M (about €1,275M, 6.5 times its 2012 EBITDA)",
     "1 694 millions de dollars (environ 1 275 millions d’euros), soit 6,5 fois", "offre ferme et irrévocable")
note("packaging", PK13B, "Packaging: Ardagh's offer for Verallia North America is accepted, $1,694M (about €1,275M), subject to the U.S. antitrust authorities",
     "a accepté l’offre d’achat d’Ardagh sur Verallia North America", "sera soumise à l’autorisation des autorités de la")
note("fine", R12, "European Commission car-glass fine (€896M, under appeal, a bank guarantee standing in place of payment): €1,098M provided at the end of 2012; "
     "the EU General Court heard the case on 11 December 2012, its ruling expected within six to twelve months",
     "s’élèvent à 1 098 millions d’euros au 31 décembre 2012", "a eu lieu le 11 décembre 2012. La décision", "est attendue dans un délai de six à douze mois")
note("packaging", PK13C, "Packaging: the U.S. Federal Trade Commission decided on 1 July 2013 to go to court to suspend the sale of Verallia North America to Ardagh "
     "($1,694M); both companies contest it", "Le 1er juillet 2013, la FTC a décidé de déposer un recours auprès de la Cour Fédérale de")
note("shares", DIV13, "72.5% of the dividend for 2012 is paid in shares: 16.9M new shares, which makes 552.7M in issue",
     "72,5% du montant mis en distribution sera payé en", "près de 16,9 millions d’actions nouvelles seront émises", "divisé en 552,7 millions d’actions")
F["notes"][len(BASE["notes"]):] = sorted(F["notes"][len(BASE["notes"]):], key=lambda n: n["published"])

# ══════════════════════════════════════════════════════════════════
# 6. The closes as traded against the prices each document prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, v in ((2009, (40.65, 16.65, 38.07)), (2010, (40.54, 27.81, 38.50)), (2011, (47.64, 26.07, 29.665)), (2012, (37.625, 23.9, 32.22))):
    quote(R09 if y == 2009 else R12, f"{y} " + " ".join(f"{x:.3f}".replace(".", ",") for x in v))
    d = [x for x in DAYS if x[:4] == str(y)]
    have = (max(PX[x][0] for x in d), min(PX[x][1] for x in d), PX[d[-1]][2])
    assert abs(have[0] - v[0]) < 0.006 and abs(have[1] - v[1]) < 0.006, (y, have, v)
    assert (abs(have[2] - v[2]) < 0.006) == (y in (2009, 2011)) and (d[-1] >= f"{y}-12-30") == (y != 2012), (y, d[-1], have, v)
    PB[str(y)] = list(v[:2])
assert not [v for v in _c["events"]["splits"].values() if _day(v["date"]) > "2003-01-01"], "a factor with no encoding yet"

assert all(FIRST <= x["published"] <= CUT for k in LISTS for x in F[k][len(BASE[k]):]), "a fact outside the range"
for k in LISTS:
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
assert {k: v for k, v in F["sources"].items() if int(k[2:]) <= BASE_SOURCES} == BASE["sources"]
F["_doc_2010_2013"] = ("2010-2013 appended by retro/generators/sgo/gen_sgo_2010.py from the French registers (retro/README.md, 'SGO 2010-2013'). "
                       "Method r2. Do not edit by hand.")
F["price_basis_2010_2013"] = {"yahoo_symbol": "SGO.PA", "yearly_high_low": PB, "sources": {"2009": "SG18", "2010": "SG40", "2011": "SG40", "2012": "SG40"},
                              "note": "each year's high and low on Euronext Paris as the documents de référence print them; Yahoo's match to the cent, "
                                      "and its last closes of 2009 and 2011 too. It has no bar for 2010-12-31 and 2012-12-31, two sessions the "
                                      "documents quote (38.50 and 32.22)"}
F["theme_reads"] = READS
F["one_off_tests_2010_2013"] = TESTS
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_sgo_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "new prints", len(F["history_vintages"]) - len(BASE["history_vintages"]), "new vintages", n, "strings")
