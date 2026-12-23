#!/usr/bin/env python3
"""
Extend retro/facts/SGO.json (Compagnie de Saint-Gobain, Euronext Paris: SGO) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from the company's releases, share-count notices and documents de référence.

    python3 retro/generators/sgo/fetch_sgo.py DIR
    python3 -I retro/generators/sgo/gen_sgo.py DIR                 # the 2008-2009 sheet
    python3 -I retro/generators/sgo/gen_sgo_2010.py DIR            # 2010-2013, the base here (byte for byte)
    python3 -I retro/generators/sgo/gen_sgo_2014.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_sgo_2014.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2013 sheet): this script only appends. Every figure is read from
its own labelled row, every rate is computed, every quoted French sentence is asserted in its own document with an English rendering beside
it (marked as a translation). A release keeps its day and is used from the next trading day when it came after the 17:30 close; a document
de référence counts from the company's notice that it is available. A year-ago figure is the one the same release prints, so a restated one
enters only with the release that restates it. EPS stays on the shares in issue at year-end: the 2013 document is the last to print it, so
from the 2013 results it is recurring net income over the count in the company's notice of capital and voting rights at 31 December.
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
FIRST, CUT, BASE_SOURCES = "2014-01-01", "2017-12-31", 45
BASE_SHA = "332ac2003b3a54f09371f08a13b3ce3a55fe31a07cfc6b128c09552865635fb8"
CHECKLIST = {}
_c = retro_tool.chart("SGO.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)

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
INFO, AMF, WENDEL = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/", "https://www.wendelgroup.com/"
SID, PUB, USED = {}, {}, {}
SG = iter(range(BASE_SOURCES + 1, 200))


def add(f, pub, used, filed, title, url, supports):
    sid = f"SG{next(SG)}"
    F["sources"][sid] = {"published": pub, "filed": filed, "title": title, "url": url, "supports": supports, "file": f + ".txt",
                         "document_url": URLS[f]}
    SID[f], PUB[f], USED[f] = sid, pub, used
    return f


def source(f, title, supports, utc, doc=False):
    """utc: the register's own time stamp of the release (or of the notice that a document de référence is available)"""
    t = dt.datetime.fromisoformat(utc + "+00:00").astimezone(PARIS)
    day, hm = t.date().isoformat(), t.strftime("%H:%M")
    late = hm >= "17:30" or day not in PX
    nxt = next(d for d in DAYS if d > day)
    when = ("after the close, so used from the next trading day" if late and day in PX else
            "not a trading day, so used from the next one" if late else "before the open" if hm < "09:00" else "during the session")
    if doc:
        return add(f, nxt if late else day, nxt if late else day, f"announced available {day} {hm} Paris time, {when}", title, AMF, supports)
    return add(f, day, nxt if late else day, f"released {day} {hm} Paris time, {when}", title, INFO, supports)


def copy_of(f, title, supports, day, dateline, prev, words):
    """A release that no register holds: the company's own PDF on the site of its shareholder Wendel. It counts from its dateline, a day the
    release before it announced as 'après bourse' (after the close), so it is used from the next trading day."""
    quote(f, dateline)
    quote(prev, words)
    return add(f, day, next(d for d in DAYS if d > day), f"dated {day}, announced beforehand for after the close, so used from the next trading day "
               "(on no French register; the company's PDF as its shareholder Wendel hosts it)", title, WENDEL, supports)


def count(f, at, n, utc):
    """The notice of capital and voting rights: the shares in issue at a month's end."""
    source(f, f"Saint-Gobain notice of capital and voting rights at {at}", f"{n:,.0f} shares in issue", utc)
    quote(f, f"{n:,.0f}".replace(",", " "))
    COUNTS[f] = n
    return f


COUNTS = {}
# ══════════════════════════════════════════════════════════════════
# 1. Sources in order of date ('file' and 'document_url' stay in the sheet; the time stamps are the register's, UTC)
# ══════════════════════════════════════════════════════════════════
N13 = count("FCECO032228_20140110", "31 December 2013", 555176790, "2014-01-10T17:12")
E13 = source("FCECO032562_20140219", "Saint-Gobain 2013 results release", "2013 figures, 2012 restated for IAS 19, sales by division, dividend, 2014 objectives", "2014-02-19T16:56")
FINE14 = source("FCECO032943_20140327", "Saint-Gobain release on the EU General Court's car-glass ruling", "the fine cut from €880M to €715M", "2014-03-27T08:50")
R13 = source("2014-022400", "Saint-Gobain document de référence 2013 (AMF D.14-0224)", "ten-year table of consolidated data, share prices, car-glass provision", "2014-03-31T14:13", True)
C0314 = count("FCECO033102_20140408", "31 March 2014", 556528132, "2014-04-08T18:43")
VNA14 = source("FCECO033143_20140411", "Saint-Gobain release on the completed sale of Verallia North America", "the sale to Ardagh", "2014-04-11T16:42")
S114 = source("FCECO033341_20140429", "Saint-Gobain first-quarter 2014 sales release", "Q1 2014 sales, 2014 objectives", "2014-04-29T16:37")
DIV14 = source("FCECO033991_20140702", "Saint-Gobain release on the 2013 dividend paid in shares", "567.8 million shares in issue", "2014-07-02T16:50")
H114 = source("FCECO034290_20140730", "Saint-Gobain first-half 2014 results release", "H1 2014 figures, H1 2013 restated, sales by quarter, 2014 objectives", "2014-07-30T16:51")
C0914 = count("FCECO034823_20141008", "30 September 2014", 567980904, "2014-10-08T13:44")
S914 = source("FCECO034925_20141023", "Saint-Gobain nine-month 2014 sales release", "nine-month and Q3 2014 sales, a range for the 2014 operating result", "2014-10-23T16:36")
CAN14 = source("FCECO035287_20141127", "Saint-Gobain release on the cancellation of 6.1 million shares", "561,734,621 shares in issue", "2014-11-27T17:06")
SK14 = source("FCECO035355_20141208", "Saint-Gobain release on the planned acquisition of control of Sika and sale of Verallia", "terms of the Sika project, the sale process of Verallia", "2014-12-08T05:54")
N14 = count("FCECO035636_20150112", "31 December 2014", 561895566, "2015-01-12T17:47")
E14 = source("FCECO036011_20150225", "Saint-Gobain 2014 results release", "2014 figures, 2013 restated for IFRS 10 and 11, sales by division, dividend, 2015 objectives", "2015-02-25T16:50")
C0315 = count("FCECO036400_20150403", "31 March 2015", 562171222, "2015-04-03T16:01")
SK15 = source("FCECO036536_20150414", "Saint-Gobain release on the Sika shareholders' meeting", "voting rights of the holding company cut, contract extended", "2015-04-14T20:23")
R14 = source("2015-038900", "Saint-Gobain document de référence 2014 (AMF D.15-0389)", "2014 and restated 2013 figures, share prices, end of the car-glass case, online trade", "2015-04-23T15:54", True)
S115 = source("FCECO036696_20150428", "Saint-Gobain first-quarter 2015 sales release", "Q1 2015 sales, 2015 objectives", "2015-04-28T16:48")
VER15 = source("FCECO037229_20150608", "Saint-Gobain release on exclusive talks with Apollo over Verallia", "a firm offer of €2,945M", "2015-06-08T06:59")
C0615 = count("FCECO037504_20150707", "30 June 2015", 566891611, "2015-07-07T17:23")
EC15 = source("FCECO037633_20150723", "Saint-Gobain release on the European Commission's clearance of the Sika project", "clearance without conditions", "2015-07-23T11:50")
H115 = source("FCECO037712_20150729", "Saint-Gobain first-half 2015 results release", "H1 2015 figures and H1 2014 restated without packaging, sales by quarter, 2015 objectives", "2015-07-29T16:42")
CAN15 = source("FCECO038243_20151005", "Saint-Gobain release on the cancellation of 9 million shares", "564.9 million shares in issue", "2015-10-05T16:41")
C0915 = count("FCECO038274_20151007", "30 September 2015", 573882456, "2015-10-07T18:40")
S915 = source("FCECO038435_20151028", "Saint-Gobain nine-month 2015 sales release", "nine-month and Q3 2015 sales, 2015 objectives", "2015-10-28T16:59")
VER15B = source("FCECO038448_20151029", "Saint-Gobain release on the completed sale of Verallia", "the sale to Apollo and BPI France", "2015-10-29T16:49")
CAN15B = source("FCECO038664_20151126", "Saint-Gobain release on the cancellation of 4 million shares", "560.9 million shares in issue", "2015-11-26T17:56")
N15 = count("FCECO038985_20160108", "31 December 2015", 560943439, "2016-01-08T11:06")
E15 = source("FCECO039381_20160225", "Saint-Gobain 2015 results release", "2015 figures and 2014 restated without packaging, sales by division, dividend, 2016 objectives", "2016-02-25T16:48")
SK16 = source("FCECO039521_20160312", "Saint-Gobain release extending the Sika contract to June 2017", "the contract extended", "2016-03-12T11:03")
R15 = source("2016-026500", "Saint-Gobain document de référence 2015 (AMF D.16-0265)", "2015 and restated 2014 figures, share prices, online trade", "2016-04-04T16:51", True)
C0316 = count("FCECO039743_20160406", "31 March 2016", 561148047, "2016-04-06T11:18")
S116 = source("FCECO039980_20160427", "Saint-Gobain first-quarter 2016 sales release", "Q1 2016 sales, 2016 objectives", "2016-04-27T16:49")
CAN16 = source("FCECO040342_20160525", "Saint-Gobain release on the cancellation of 11 million shares", "554.9 million shares in issue", "2016-05-25T16:50")
C0616 = count("FCECO040684_20160706", "30 June 2016", 554898752, "2016-07-06T16:13")
H116 = source("FCECO040893_20160728", "Saint-Gobain first-half 2016 results release", "H1 2016 figures, sales by quarter, 2016 objectives", "2016-07-28T16:46")
C0916 = count("FCECO041434_20161006", "30 September 2016", 554962779, "2016-10-06T16:59")
S916 = copy_of("cp_ca_9mois_2016_vf", "Saint-Gobain nine-month 2016 sales release", "nine-month and Q3 2016 sales, 2016 objectives", "2016-10-27",
               "Paris, le 27 octobre 2016", H116, "Chiffre d’affaires des neuf mois 2016 : 27 octobre 2016, après bourse")
SK16B = source("FCECO041603_20161028", "Saint-Gobain release on the ruling of the cantonal court of Zug", "the ruling in the Sika case", "2016-10-28T19:28")
N16 = count("FCECO042088_20170105", "31 December 2016", 555280358, "2017-01-05T13:22")
E16 = copy_of("sgo_cp_resultats_2016_vf", "Saint-Gobain 2016 results release", "2016 figures, sales by division, dividend, 2017 objectives", "2017-02-23",
              "Paris, le 23 février 2017", S916, "Résultats 2016 : 23 février 2017, après bourse")
R16 = source("2017-017100", "Saint-Gobain document de référence 2016 (AMF D.17-0171)", "2016 and 2015 figures, share prices, online trade", "2017-03-15T17:21", True)
C0317 = count("FCECO042886_20170405", "31 March 2017", 555489431, "2017-04-05T14:15")
SK17 = source("FCECO042901_20170406", "Saint-Gobain release extending the Sika contract to December 2017", "the contract extended", "2017-04-06T06:16")
S117 = source("FCECO043139_20170426", "Saint-Gobain first-quarter 2017 sales release", "Q1 2017 sales, 2017 objectives", "2017-04-26T16:30")
CY17 = source("FCECO043870_20170703", "Saint-Gobain release on the cyber-attack of 27 June 2017", "systems cut off, recovery under way", "2017-07-03T17:26")
C0617 = count("FCECO043931_20170706", "30 June 2017", 560297573, "2017-07-06T14:06")
H117 = copy_of("resultats_du_1er_semestre_2017", "Saint-Gobain first-half 2017 results release", "H1 2017 figures, sales by quarter, cost of the cyber-attack, 2017 objectives",
               "2017-07-27", "Paris, le 27 juillet 2017", S117, "Résultats du premier semestre 2017 : 27 juillet 2017, après bourse")
CAN17 = source("FCECO044710_20170929", "Saint-Gobain release on the cancellation of 5 million shares", "555.4 million shares in issue", "2017-09-29T15:41")
C0917 = count("FCECO044746_20171004", "30 September 2017", 555414943, "2017-10-04T15:31")
S917 = copy_of("chiffre_daffaires_des_9_premiers_mois_2017", "Saint-Gobain nine-month 2017 sales release", "nine-month and Q3 2017 sales, 2017 objectives", "2017-10-26",
               "Paris, le 26 octobre 2017", H117, "Chiffre d’affaires des neuf mois 2017 : 26 octobre 2017, après bourse")
CAN17B = source("FCECO045229_20171130", "Saint-Gobain release on the cancellation of 2 million shares", "553.5 million shares in issue", "2017-11-30T16:47")
assert [v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF] == sorted(
    v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF)
quote("FCECO032983_20140331", "le 27 mars 2014 (n° de dépôt D.14-0224)")
quote("FCECO036631_20150423", "le 22 avril 2015 sous le numéro D. 15-0389")
quote("FCECO039716_20160404", "le 4 avril 2016 sous le numéro D. 16-0265")
quote("FCECO042703_20170315", "le 15 mars 2017 sous le numéro D.17-0171")
quote("FCECO044191_20170727", "1 260 1 407 11,7%")              # the register's half-year report repeats the copied release's tables

# ══════════════════════════════════════════════════════════════════
# 2. Annual figures of the results releases (prior year as restated, year), with the share counts at year-end
# ══════════════════════════════════════════════════════════════════
A = "['’]"
SALES = rf"Chiffre d{A}affaires et produits accessoires"
CONT = r"(?: des activités poursuivies)?"


def year(f, last):
    g = lambda rx: row(f, rx, 0, r"^\s*" + SALES)[:2]
    o = {"sales": g(SALES), "op": g(rf"Résultat d{A}exploitation \(RE\)"), "operating": g(r"Résultat opérationnel"), "fin": g(r"Résultat financier"),
         "tax": g(r"Impôts sur les résultats"), "cf": g(rf"Autofinancement ?3?{CONT}"), "capex": g(rf"Investissements industriels{CONT}"),
         "net_debt": g(rf"Endettement net(?: de l{A}ensemble consolidé)?{CONT}"),
         "ni": g(rf"Résultat net (?:\(part du Groupe\)|de l{A}ensemble consolidé part du Groupe)"),
         "rec": g(rf"Résultat net courant ?1?{CONT}1?")}
    return {yy: {k: v[i] for k, v in o.items()} for i, yy in enumerate((last - 1, last))}


REL = {2013: E13, 2014: E14, 2015: E15, 2016: E16}
DOCS = {2013: R13, 2014: R14, 2015: R15, 2016: R16}
YE = {2013: N13, 2014: N14, 2015: N15, 2016: N16}
Y = {fy: year(f, fy) for fy, f in REL.items()}
assert Y[2013][2012]["rec"] == 1053 and Y[2014][2013]["rec"] == Y[2013][2013]["rec"] == 1027
assert Y[2015][2014]["rec"] == 973 and Y[2014][2014]["rec"] == 1103 and Y[2016][2015] == Y[2015][2015]
COUNT = {y: COUNTS[f] / 1e6 for y, f in YE.items()}
eps = lambda m, y: round(m / COUNT[y] + 1e-9, 2)                    # to the cent, as the company's own table prints it


# the 2013 document's ten-year table, the last one printed (years 2005 to 2012 of the later histories come from it)
def table13():
    ls = text(R13).split("\n")
    i0 = next(i for i, l in enumerate(ls) if re.match(r"\s*Bénéfice net courant\b", l) and len(re.findall(r"\d+,\d\d", " ".join(ls[i:i + 2]))) >= 9)
    keys = ["2013", "2012", "2012P"] + [str(y) for y in range(2011, 2003, -1)]
    tok = re.compile(r"\d+,\d+|\d{1,3} \d{3}(?!\d)|\d{3,4}(?![\d%])")

    def g(rx, nth=0):
        k = [i for i in range(i0 - 10, i0 + 14) if re.match(r"\s*" + rx, ls[i])][nth]
        for i in (k, k + 1):
            body = re.sub(r"^\s*" + rx, "", ls[i]) if i == k else ls[i]
            v = [num(x) for x in tok.findall(re.sub(r"\(\d\)", " ", body))]
            if len(v) == len(keys):
                quote(R13, ls[i].strip())
                return v
        raise AssertionError((rx, ls[k], ls[k + 1]))

    r = {"sales": g(rf"Chiffre d{A}affaires"), "op": g(rf"Résultat d{A}exploitation"), "rec": g(r"Résultat net courant"), "eps": g(r"Bénéfice net courant"),
         "ni": g(r"Résultat net \(part du Groupe\)"), "eps_rep": g(r"Bénéfice net(?! courant)")}
    quote(R13, "Le bénéfice net par action est calculé sur la base des actions composant le capital au 31 décembre")
    return {y: {k: v[i] for k, v in r.items()} for i, y in enumerate(keys)}


T13 = table13()
V12 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY12")
for y in range(2004, 2013):                                         # 2012 as first published, and no other year restated
    t = T13["2012P" if y == 2012 else str(y)]
    assert (t["eps"], t["sales"] / 1000, t["eps_rep"]) == (V12["eps_normalized"][str(y)], V12["revenue_eur_b"][str(y)], V12["eps_reported"][str(y)]), (y, t)
assert (T13["2012"]["rec"], T13["2012"]["eps"], T13["2012P"]["eps"]) == (1053, 1.98, 2.12)
assert T13["2013"]["eps"] == eps(1027, 2013) == 1.85 and T13["2013"]["eps_rep"] == eps(595, 2013) == 1.07    # the count's division is the table's
assert T13["2013"]["sales"] == Y[2013][2013]["sales"] == 42025

# HIST[y]: the years as the latest document reports them, by vintage
yr = lambda y, r: {"sales": r["sales"], "eps": eps(r["rec"], y), "eps_rep": eps(r["ni"], y), "shares": round(COUNT[y], 1)}
sh12 = {y: (V12["shares_m"][str(y)] if y != 2012 else V12["shares_m"]["2012"]) for y in range(2004, 2013)}
H = {2013: {**{y: {"sales": T13[str(y)]["sales"], "eps": T13[str(y)]["eps"], "eps_rep": T13[str(y)]["eps_rep"], "shares": sh12[y]} for y in range(2004, 2013)},
            2013: yr(2013, Y[2013][2013])}}
for y in (2014, 2015, 2016):
    H[y] = {**{k: v for k, v in H[y - 1].items() if k > y - 10}, y - 1: yr(y - 1, Y[y][y - 1]), y: yr(y, Y[y][y])}
assert [H[2016][y]["eps"] for y in (2012, 2013, 2014, 2015, 2016)] == [1.98, 1.85, 1.73, 2.08, 2.52] and H[2014][2014]["eps"] == 1.96
for f, s in ((R14, "41 761 41 054 -1,7 %"), (R14, "1 027 1 103 +7,4 %"), (R15, "38 349 39 623 +3,3 %"), (R15, "973 1 165 +19,7 %"),
             (R16, "39 093 39 623"), (R16, "1 165 1 398 + 20,0 %"), (R13, "555 176 790"), (R14, "561 895 566"), (R15, "560 943 439"), (R16, "555 280 358")):
    quote(f, s)                                                     # each document repeats its release and the year-end count

TESTS = {str(y): {"published": PUB[f], "source": SID[f], "eps_recurring": eps(Y[y][y]["rec"], y), "eps_reported": eps(Y[y][y]["ni"], y),
                  "reported_under_half": Y[y][y]["ni"] < Y[y][y]["rec"] / 2, "reported_over_double": Y[y][y]["ni"] > 2 * Y[y][y]["rec"]}
         for y, f in REL.items()}
assert not any(t["reported_under_half"] or t["reported_over_double"] for t in TESTS.values())

POLES = [("Innovative Materials", r"Pôle Matériaux Innovants ?(?:\(1\)|1)?"), ("Construction Products", r"Pôle Produits pour la Construction ?(?:\(1\)|1)?"),
         ("Building Distribution", "Pôle Distribution Bâtiment"), ("Packaging", r"Pôle Conditionnement \(Verallia\)")]
GROUPS = {}
for fy, f in REL.items():
    a = rf"^\s*I\. CHIFFRE D{A}AFFAIRES"
    v = [[en, row(f, rx, 0, a)[1] / 1000, lfl(f, rx, 0, a)] for en, rx in POLES[:4 if fy < 2015 else 3]]      # packaging is left out from 2015
    elim = row(f, "Ventes internes et divers", 0, a)[1]
    assert abs(Y[fy][fy]["sales"] - sum(x[1] for x in v) * 1000 - elim) <= 1.5, (fy, "divisions", v, elim)
    GROUPS[fy] = v

READS = []
CLOUD = {2013: "the document de référence 2013 nowhere names cloud computing",
         2014: "the document de référence 2014 names the cloud only as a tool of the Group's own information systems",
         2015: "the document de référence 2015 names the cloud only as a tool of the Group's own information systems",
         2016: "the document de référence 2016 names the cloud only as a tool of the Group's own information systems"}
BARRIER = {2014: "sement nécessaire au lancement d’une plateforme de commerce en ligne a réduit les barrières à l’entrée",
           2015: "saire au lancement d’une plateforme de commerce en ligne a réduit",
           2016: "au lancement d’une plateforme de commerce en ligne a"}
for y, f in DOCS.items():
    t = norm(text(f))
    m = re.search(r"La plupart des marchés sur lesquels le Groupe est présent.{0,190}? (?:cycliques\.|sont cycli-)", t)
    assert m, (f, "read the risk wording first")
    quote(f, "La plupart des marchés sur lesquels le Groupe est présent")
    hits = [t[max(0, m.start() - 40):m.end()] for m in re.finditer(r"(?i)\bcloud|informatique en nuage|infonuagique|\bnuages?\b", t)]
    hits = [h for h in hits if not h.lower().endswith(("nuage", "nuages"))]
    assert (not hits) if y == 2013 else hits and all(re.search(r"Note sur le Cloud|solutions sur le Cloud", h) for h in hits), (f, hits)
    p = {"published": PUB[f], "source": SID[f]}
    READS.append({"theme": "CLOUD", **p, "applies": False, "text": CLOUD[y], "searched": "cloud, informatique en nuage, infonuagique, nuage"})
    e = {"theme": "ECOMMERCE", **p, "applies": y > 2013,
         "searched": "e-commerce, commerce en ligne, vente en ligne, commerce électronique, barrières à l’entrée"}
    if y == 2013:
        assert not re.search(r"(?i)commerce en ligne|commerce électronique|barrières à l.entrée", t)
        quote(f, "E-commerce et présence digitale")
        e["text"] = "the document de référence 2013 names e-commerce only as a sales channel that the distribution brands develop themselves"
    else:
        quote(f, BARRIER[y])
        quote(f, "les barrières à l’entrée tandis que l’asymétrie")
        assert re.search(r"d.e-commerce", t)
        e.update(text=f"the document de référence {y} says that online trade has lowered the barriers to entry", doc=f"document de référence {y}",
                 quote="a réduit les barrières à l’entrée", translation="[the low investment needed to launch an online trading platform] has lowered the barriers to entry",
                 offering="the distribution brands develop e-commerce services of their own")
        m = re.search(r"plateforme de commerce en ligne a(?: réduit)?.{0,140}?les barrières à l’entrée", t)
        assert m, f
    READS.append(e)
    if y > 2013:
        assert not re.search(r"(?i)streaming|télévision par câble|chaînes de télévision", t), f
        READS.append({"theme": "STREAMING", **p, "applies": False, "text": "STREAMING is scoped to television networks and pay-TV",
                      "searched": "streaming, télévision par câble, chaînes de télévision"})
        assert not re.search(r"(?i)réserves (?:prouvées|de pétrole|de gaz|de charbon)|raffinage de pétrole|mines? de charbon", t), f
        READS.append({"theme": "ENERGY_TRANSITION", **p, "applies": False, "text": "ENERGY_TRANSITION is scoped to oil, gas and coal reserves and refining",
                      "searched": "réserves prouvées, de pétrole, de gaz, de charbon, raffinage, mines de charbon"})
F["theme_reads"] += READS

DIV = {2013: (1.24, "de distribuer un dividende de 1,24 euro par action, avec versement de 50% en espèces", "half in cash, half in cash or in shares at the shareholder's choice"),
       2014: (1.24, "de distribuer un dividende de 1,24 euro par action, avec versement de 50% en espèces", "half in cash, half in cash or in shares at the shareholder's choice"),
       2015: (1.24, "intégralement en espèces avec un dividende stable à 1,24 euro par action", "in cash"),
       2016: (1.26, "de distribuer en espèces un dividende en hausse à 1,26 euro par action", "in cash")}
RESTATED = {2013: "2012 restated for IAS 19", 2014: "2012 restated for IAS 19, 2013 for IFRS 10 and 11",
            2015: "2012 restated for IAS 19, 2013 for IFRS 10 and 11, 2014 and 2015 without the packaging division sold in October 2015",
            2016: "2012 restated for IAS 19, 2013 for IFRS 10 and 11, the years from 2014 without the packaging division sold in October 2015"}
for y, f in DOCS.items():
    e, r, b, h = REL[y], Y[y][y], Y[y][y - 1], H[y]
    ys, l = [str(x) for x in range(y - 9, y + 1)], f"FY{y % 100:02d}"
    assert [int(x) for x in ys] == sorted(h)
    F["history_vintages"].append({
        "published": PUB[f], "sources": [SID[f], SID[e]] + ([] if y == 2013 else [SID[R13]]) + [SID[YE[k]] for k in range(2013, y + 1)],
        "company": "Compagnie de Saint-Gobain", "exchange": "Euronext Paris", "listed_symbol": "SGO", "fy_label": l,
        "business_line": "glass, high-performance materials, construction products, building distribution and packaging" if y < 2015 else "glass, high-performance materials, construction products and building distribution",
        "eps_normalized": {k: h[int(k)]["eps"] for k in ys}, "eps_reported": {k: h[int(k)]["eps_rep"] for k in ys},
        "revenue_eur_b": {k: h[int(k)]["sales"] / 1000 for k in ys}, "revenue_label": "sales (chiffre d'affaires et produits accessoires)",
        "shares_m": {k: h[int(k)]["shares"] for k in ys}, "shares_note": "to 2012 recurring net income / recurring EPS, from 2013 the company's own count", "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(r["op"] / r["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating result €{r['op']:,.0f}M / sales €{r['sales']:,.0f}M",
        "prev_fy_rec_margin": round(r["rec"] / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], b["sales"]),
        "prev_fy_op_growth": pct(r["op"], b["op"]), "prev_fy_rec_growth": pct(r["rec"], b["rec"]),
        "tax_rate": round(-r["tax"] / (r["operating"] + r["fin"]), 4),
        "tax_note": f"{l} income tax €{-r['tax']:,.0f}M / (operating income €{r['operating']:,.0f}M less net financial expense €{-r['fin']:,.0f}M)",
        "fcf_label": l, "cf_b": r["cf"] / 1000, "fcf_b": round((r["cf"] - r["capex"]) / 1000, 3), "net_debt_b": r["net_debt"] / 1000,
        "dividend_annual": DIV[y][0], "dividend_note": f"the dividend for {y} ({y} results release)",
        "groups": GROUPS[y], "groups_basis": f"{l} sales by division before internal sales, growth at comparable structure and exchange rates",
        "kind": "CYCLICAL",
        "why": ("'La plupart des marchés sur lesquels le Groupe est présent sont cycliques' (translation: most of the markets in which the Group "
                f"is present are cyclical; document de référence {y}, risk factors)"),
        "pe_window_start": f"{y - 9}-01-01",
        "normalization": ("the company's recurring net income over the shares in issue at year-end, excluding only results on disposals, asset "
                          "write-downs and significant non-recurring provisions (the glass-cartel fines among them); restructuring and asbestos "
                          "costs stay in; "
                          + ("as the ten-year table of the document de référence 2013 prints it" if y == 2013 else
                             "to 2012 as the ten-year table of the document de référence 2013 prints it, from 2013 computed on the company's share counts")
                          + "; IFRS throughout; " + RESTATED[y] + "; 2009 and later on the shares after the capital increase of early 2009, earlier years on those before it")})

# ══════════════════════════════════════════════════════════════════
# 3. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════
HALF = {p["half"]: p["raw"]["half"] for p in BASE["prints"]}
HREL = {2014: H114, 2015: H115, 2016: H116, 2017: H117}
for y, f in HREL.items():
    g = lambda rx: row(f, rx, 0, r"^\s*" + SALES)[1::-1]
    h = {"sales": g(SALES), "op": g(rf"Résultat d{A}exploitation \(RE\)"), "rec": g(rf"Résultat net courant ?1?{CONT}1?"), "cf": g(rf"Autofinancement ?3?{CONT}")}
    HALF[f"H1 {y}"] = h
    b = HALF[f"H1 {y - 1}"]
    assert all((h[k][1] == b[k][0]) == (y > 2015) for k in h), (y, h, b)      # restated in 2014 (IFRS 10 and 11, IFRIC 21) and 2015 (packaging)
quote(H114, "Comptes 2013 retraités pour tenir compte des normes IFRS 10 et 11 et de l’interprétation IFRIC 21")
quote(H115, "Comptes 2014 retraités pour tenir compte des impacts de la norme IFRS 5")
for y in REL:                                      # the second half is the year less its first half, both columns on the release's own basis
    h = HALF[f"H1 {y}"]
    HALF[f"H2 {y}"] = {k: [Y[y][y][k] - h[k][0], Y[y][y - 1][k] - h[k][1]] for k in h}
assert HALF["H2 2015"]["cf"] == [1367, 1180]       # the release's own row for the second half of 2014 prints 1,162: the printed row stands
HALF["H2 2015"]["cf"][1] = 1162.0
for f, h, s in ((E13, "H2 2013", "1 369 1 504 +9,9%"), (E14, "H2 2014", "1 530 1 467 -4,1%"), (E15, "H2 2015", "1 339 1 361 +1,6%"),
                (E16, "H2 2016", "1 361 1 450 +6,5%"), (E13, "H2 2013", "1 299 1 391 +7,1%"), (E14, "H2 2014", "1 402 1 312 -6,4%"),
                (E15, "H2 2015", "1 162 1 367 +17,6%"), (E16, "H2 2016", "1 367 1 489 +8,9%")):       # the release prints both for the half
    quote(f, "Total Groupe " + s)
    a, b = re.match(r"(\d \d{3}) (\d \d{3})", s).groups()
    assert [num(b), num(a)] in (HALF[h]["op"], HALF[h]["cf"]), (h, HALF[h])

# the quarter's own row: the group total, reported and like-for-like growth
QROW = {"Q4 2013": (E13, "Total Groupe 10 657 10 452 -1,9% -1,8% +2,1%"), "Q1 2014": (S114, "GROUPE 9 622 9 874 2,6% 3,1% 6,8%"),
        "Q2 2014": (H114, "Total Groupe 11 029 10 572 -4,1% -1,1% +1,6%"), "Q3 2014": (S914, "GROUPE 10 728 10 370 -3,3% -0,3% 0,0%"),
        "Q4 2014": (E14, "Total Groupe 10 382 10 238 -1,4% +1,3% +0,5%"), "Q1 2015": (S115, "GROUPE 9 874 9 859 -0,2% 3,0% -1,2%"),
        "Q2 2015": (H115, "Total Groupe 9 894 10 551 +6,6% +6,9% +2,1%"), "Q3 2015": (S915, "GROUPE 9 755 9 966 2,2% 2,0% 0,2%"),
        "Q4 2015": (E15, "Total Groupe 9 649 9 797 +1,5% +1,4% +0,4%"), "Q1 2016": (S116, "GROUPE 9 309 9 136 -1,9% -1,2% 1,8%"),
        "Q2 2016": (H116, "Total Groupe 10 551 10 413 -1,3% -0,1% +3,8%"), "Q3 2016": (S916, "GROUPE 9 966 9 757 -2,1% -0,5% 2,1%"),
        "Q4 2016": (E16, "Total Groupe 9 797 9 787 -0,1% +0,6% +2,6%"), "Q1 2017": (S117, "Total Groupe 9 136 9 937 8,8% 8,0% 7,6%"),
        "Q2 2017": (H117, "Total Groupe 10 413 10 472 +0,6% -0,3% -0,1%"), "Q3 2017": (S917, "Total Groupe 9 757 10 161 4,1% 3,4% 5,6%")}
Q, ROWV, DOC = {}, {}, {q: f for q, (f, _) in QROW.items()}
for q, (f, s) in QROW.items():
    quote(f, s)
    m = re.match(r"\D+(\d{1,2} \d{3}) (\d{1,2} \d{3}) ([+\-]?[\d,]+)% [+\-]?[\d,]+% ([+\-]?[\d,]+)%", s)
    Q[q] = [num(m.group(2)), num(m.group(1))]
    ROWV[q] = [num(m.group(3)), num(m.group(4))]
for y in (2014, 2015, 2016, 2017):                 # the quarters add up to the half and the year (Q1 2015 still counts packaging)
    if y != 2015:
        assert [Q[f"Q1 {y}"][i] + Q[f"Q2 {y}"][i] for i in (0, 1)] == HALF[f"H1 {y}"]["sales"], y
    if y < 2017:
        assert all(abs(HALF[f"H1 {y}"]["sales"][i] + Q[f"Q3 {y}"][i] + Q[f"Q4 {y}"][i] - Y[y][y - i]["sales"]) <= 1 for i in (0, 1)), y      # rounding
ROWEN = "(table row) group total: {0:+.1f}% as reported, {1:+.1f}% at comparable structure and exchange rates"
LFL = {
    "Q4 2013": (None, None, None),
    "Q1 2014": ("Croissance interne de +6,8%, en partie tirée par une météo favorable en Europe", "like-for-like growth of +6.8%, partly driven by favourable weather in Europe", "prices +1.2%"),
    "Q2 2014": ("un deuxième trimestre à +1,6%, dont +0,5% en volumes (incluant -0,9% d’effet jours ouvrés) et +1,1% en prix",
                "a second quarter at +1.6%, of which +0.5% volumes (including a working-day effect of -0.9%) and +1.1% prices", "prices +1.1%, volumes +0.5%"),
    "Q3 2014": ("Croissance interne de +2,7% avec un 3ème trimestre stable", "like-for-like growth of +2.7% [over nine months] with a stable third quarter", "prices +0.5%, volumes -0.5%"),
    "Q4 2014": (None, None, None),
    "Q1 2015": ("Croissance interne à -1,2% sur une base de comparaison élevée en volume, effet prix de +0,3%", "like-for-like growth of -1.2% against a high volume base, price effect of +0.3%", "prices +0.3%"),
    "Q2 2015": (None, None, "volumes +1.5%"),
    "Q3 2015": ("le trimestre affiche une croissance interne de +0,2% avec des volumes à -0,3%", "the quarter shows like-for-like growth of +0.2% with volumes at -0.3%", "volumes -0.3%"),
    "Q4 2015": (None, None, None),
    "Q1 2016": ("croissance interne de +1,8%", "like-for-like growth of +1.8%", "prices -0.5%, volumes +2.3%"),
    "Q2 2016": (None, None, None),
    "Q3 2016": (None, None, "prices +0.5%, volumes +1.6%"),
    "Q4 2016": (None, None, None),
    "Q1 2017": ("Croissance interne soutenue de +7,6%", "sustained like-for-like growth of +7.6%", "prices +1.6%, volumes +6.0%, helped by about 3 points of extra working days"),
    "Q2 2017": (None, None, None),
    "Q3 2017": (None, None, "prices +2.0%, volumes +3.6%")}
for f, s in ((S114, "Maintien d’un bon niveau des prix de vente : +1,2%"), (S914, "en léger retrait de -0,5% au T3"), (S914, "effet prix plus modéré au T3 (+0,5%)"),
             (H115, "progressent de +1,5% sur le seul deuxième trimestre"), (S116, "Volumes +2,3%, en amélioration"), (S116, "Effet prix -0,5%"),
             (S916, "Une nouvelle progression des volumes au T3 (+1,6%)"), (S916, "Un effet prix en amélioration au T3 (+0,5%)"),
             (S117, "Volumes +6,0% en nette amélioration"), (S117, "effet jours ouvrés favorable d’environ +3%"), (S117, "Effet prix +1,6%"),
             (S917, "Une nouvelle progression des volumes au T3 (+3,6%)"), (S917, "Un effet prix en hausse de +2,0% au T3")):
    quote(f, s)
BASIS = {"Q4 2013": "H2 2012 restated for IAS 19", "Q1 2014": "Q1 2013 restated for IFRS 11", "Q2 2014": "H1 2013 restated for IFRS 10 and 11 and IFRIC 21",
         "Q3 2014": "Q3 2013 restated for IFRS 11", "Q4 2014": "H2 2013 restated for IFRS 10 and 11 and IFRIC 21",
         "Q2 2015": "2014 restated: the packaging division left out of both years", "Q3 2015": "packaging left out of both years",
         "Q4 2015": "packaging left out of both years"}
SHARES = {"Q4 2013": N13, "Q1 2014": C0314, "Q2 2014": DIV14, "Q3 2014": C0914, "Q4 2014": N14, "Q1 2015": C0315, "Q2 2015": C0615, "Q3 2015": C0915,
          "Q4 2015": N15, "Q1 2016": C0316, "Q2 2016": C0616, "Q3 2016": C0916, "Q4 2016": N16, "Q1 2017": C0317, "Q2 2017": C0617, "Q3 2017": C0917}
quote(DIV14, "divisé en 567,8 millions d’actions")
COUNTS[DIV14] = 567800000                          # with the dividend shares of 4 July 2014, which the notice at 30 June leaves out
WHAT = {1: "first-quarter sales", 2: "half-year results", 3: "nine-month sales", 4: "annual results"}
CAL = {"Q4 2013": ("Chiffre d’affaires du premier trimestre 2014 : 29 avril 2014, après bourse", "29 April"),
       "Q1 2014": ("Résultats du premier semestre 2014 : 30 juillet 2014, après bourse", "30 July"),
       "Q2 2014": ("Chiffre d’affaires des neuf mois 2014 : 23 octobre 2014, après bourse", "23 October"),
       "Q3 2014": ("Résultats 2014 : 25 février 2015, après bourse", "25 February"),
       "Q4 2014": ("Chiffre d’affaires du premier trimestre 2015 : 28 avril 2015, après bourse", "28 April"),
       "Q1 2015": ("Résultats du premier semestre 2015 : 29 juillet 2015, après bourse", "29 July"),
       "Q2 2015": ("Chiffre d’affaires des neuf mois 2015 : 28 octobre 2015, après bourse", "28 October"),
       "Q3 2015": ("Résultats 2015 : 25 février 2016, après bourse", "25 February"),
       "Q4 2015": ("Chiffre d’affaires du premier trimestre 2016 : 27 avril 2016, après bourse", "27 April"),
       "Q1 2016": ("Résultats du premier semestre 2016 : 28 juillet 2016, après bourse", "28 July"),
       "Q2 2016": ("Chiffre d’affaires des neuf mois 2016 : 27 octobre 2016, après bourse", "27 October"),
       "Q3 2016": ("Résultats 2016 : 23 février 2017, après bourse", "23 February"),
       "Q4 2016": ("Chiffre d’affaires du premier trimestre 2017 : 26 avril 2017, après bourse", "26 April"),
       "Q1 2017": ("Résultats du premier semestre 2017 : 27 juillet 2017, après bourse", "27 July"),
       "Q2 2017": ("Chiffre d’affaires des neuf mois 2017 : 26 octobre 2017, après bourse", "26 October"),
       "Q3 2017": ("Résultats 2017 : 22 février 2018, après bourse", "22 February")}
NEXT = {1: "half-year results", 2: "nine-month sales", 3: "full-year results", 4: "first-quarter sales"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PRINTS = []
for q, (f, s) in QROW.items():
    qn, y, day = int(q[1]), int(q[3:]), PUB[f]
    half = f"H1 {y}" if qn in (2, 3) else f"H2 {y}" if qn == 4 else f"H2 {y - 1}"      # the latest half whose results are out
    h, (cur, old), (rep, lf) = HALF[half], Q[q], ROWV[q]
    assert abs(rep - (cur / old - 1) * 100) < 0.0555, (q, rep)
    fr, en, split = LFL[q]
    fr, en = quote(f, fr or s), en or ROWEN.format(rep, lf)
    quote(f, CAL[q][0])
    m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    n = SHARES[q]
    assert PUB[n] < day
    PRINTS.append({
        "quarter": q, "fy": y, "q": qn, "published": day, "source": SID[f], "released": day,
        "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[qn]}" + (f" ({BASIS[q]})" if q in BASIS else ""),
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": cur, "rev_prior_m": old, "half": h},
        "sales_b": round(cur / 1000, 3), "sales_pct": rep, "lfl_pct": lf, "lfl_quote": fr, "lfl_translation": en,
        "fwd_pct": lf, "fwd_note": (f"like-for-like sales {lf:+.1f}% as stated (comparable structure and exchange rates"
                                    + (f"; {split}" if split else "") + f"); {rep:+.1f}% as reported"),
        "half": half, "results_new": qn in (2, 4), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1),
        "op_pct": pct(*h["op"]), "rec_pct": pct(*h["rec"]), "rec_m": h["rec"][0], "rec_prior_m": h["rec"][1], "cf_pct": pct(*h["cf"]),
        "shares_m": round(COUNTS[n] / 1e6, 1), "shares_source": SID[n],
        "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print ({NEXT[qn]}, {CAL[q][1]})"})
for y, f in REL.items():
    v = next(x for x in F["history_vintages"] if x["fy_label"] == f"FY{y % 100:02d}")
    e = eps(Y[y][y]["rec"], y)
    assert e == v["eps_normalized"][str(y)]
    next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")["fy_actual"] = {
        "fy": y, "fy_label": v["fy_label"], "eps_normalized": e, "revenue_eur_b": Y[y][y]["sales"] / 1000, "shares_m": v["shares_m"][str(y)],
        **{k: v[k] for k in ("prev_fy_op_margin", "prev_fy_rec_margin", "prev_fy_sales_growth", "prev_fy_op_growth", "prev_fy_rec_growth",
                             "tax_rate", "tax_note", "fcf_label", "cf_b", "fcf_b", "net_debt_b", "groups", "groups_basis", "prev_fy_op_margin_note")},
        "normalization_note": f"{v['fy_label']} from the Q4 {y} release (recurring net income €{Y[y][y]['rec']:,.0f}M over the {COUNT[y]:.1f}M shares in issue at year-end: €{e:.2f})"
        + (", without the packaging division" if y == 2015 else "")}
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. Objectives (one of them a range, for the operating result: no field), dividends, dated notes
# ══════════════════════════════════════════════════════════════════
NEWUP = ("a further improvement in the operating result at comparable structure and exchange rates")
for q, fy, fr, en in (
        ("Q4 2013", 2014, "une nette amélioration du résultat d’exploitation à structure et taux de change comparables", "a clear improvement in the operating result at comparable structure and exchange rates"),
        ("Q1 2014", 2014, "nous confirmons notre objectif de nette amélioration du résultat d’exploitation à structure et taux de change comparables",
         "we confirm our objective of a clear improvement in the operating result at comparable structure and exchange rates"),
        ("Q2 2014", 2014, "le résultat d’exploitation devrait marquer une nette amélioration à structure et taux de change comparables",
         "the operating result should show a clear improvement at comparable structure and exchange rates"),
        ("Q3 2014", 2014, "une nette progression de son résultat d’exploitation attendue entre 5% et 10% à structure et taux de change comparables hors Verallia North America",
         "a clear rise in its operating result, expected between 5% and 10% at comparable structure and exchange rates without Verallia North America"),
        ("Q4 2014", 2015, "une nouvelle amélioration du résultat d’exploitation à structure et taux de change comparables", NEWUP),
        ("Q1 2015", 2015, "une nouvelle amélioration du résultat d’exploitation à structure et taux de change comparables", NEWUP),
        ("Q2 2015", 2015, "une nouvelle amélioration du résultat d’exploitation à structure et taux de change comparables", NEWUP),
        ("Q3 2015", 2015, "au moins le maintien de son résultat d’exploitation à structure et taux de change comparables",
         "at least an unchanged operating result at comparable structure and exchange rates"),
        ("Q4 2015", 2016, "une nouvelle amélioration du résultat d’exploitation à structure et taux de change comparables", NEWUP),
        ("Q1 2016", 2016, "une nouvelle amélioration du résultat d’exploitation à structure et taux de change comparables", NEWUP),
        ("Q2 2016", 2016, "anticipe pour le second semestre une amélioration du résultat d’exploitation à structure et taux de change comparables par rapport au second semestre 2015",
         "expects for the second half an improvement in the operating result at comparable structure and exchange rates against the second half of 2015"),
        ("Q3 2016", 2016, "attend pour le second semestre une amélioration du résultat d’exploitation à structure et taux de change comparables par rapport au second semestre 2015",
         "expects for the second half an improvement in the operating result at comparable structure and exchange rates against the second half of 2015"),
        ("Q4 2016", 2017, "une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", "a further rise in the operating result at comparable structure and exchange rates"),
        ("Q1 2017", 2017, "une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", "a further rise in the operating result at comparable structure and exchange rates"),
        ("Q2 2017", 2017, "son objectif pour l’année 2017 d’une progression du résultat d’exploitation à structure et taux de change comparables",
         "its objective for 2017 of a rise in the operating result at comparable structure and exchange rates"),
        ("Q3 2017", 2017, "anticipe pour le second semestre 2017 une progression à structure et taux de change comparables supérieure à celle enregistrée au premier semestre",
         "expects for the second half of 2017 a rise [in the operating result] at comparable structure and exchange rates above the first half's")):
    f = DOC[q]
    quote(f, fr)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": f"{q} document", "words": fr, "translation": en,
                        **({"measure": "the operating result at comparable structure", "range_pct": [5, 10]} if q == "Q3 2014" else {})})
for y, (a, fr, how) in DIV.items():
    f = REL[y]
    quote(f, fr)
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": a, "note": f"the dividend for {y} the board proposes ('{fr}'), {how}"})


def note(kind, f, en, *fr):
    """A note counts from the day its release is usable: the next trading day for one after the close."""
    for s in fr:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": USED[f], "source": SID[f], "text": en})


m = lambda n: f"{COUNTS[n] / 1e6:.1f}M"
note("basis", E13, f"2013's recurring EPS of €1.85 is the published recurring net income (€1,027M) over the {m(N13)} shares in issue at year-end, the basis of the earlier years; "
     "the release itself prints €1.86, on the shares in circulation, and restates 2012's recurring net income to €1,053M for IAS 19 (€1,126M as first published)",
     "2,00 1,86 -7,0% 2,14", "1 053 1 027 -2,5% 1 126")
note("fine", FINE14, "European Commission car-glass fine: the EU General Court has cut it from €880M to €715M; the first amount and its interest are fully provided",
     "de réduire de 880 millions d’Euros à 715 millions d’Euros", "sont totalement provisionnés dans les comptes")
note("fine", R13, "European Commission car-glass fine: €1,119M provided at the end of 2013, before the EU General Court cut the fine from €880M to €715M on 27 March 2014",
     "à 1 119 millions d’euros au 31 décembre 2013")
note("basis", R13, "2013's recurring EPS (€1.85) and 2012's (€1.98 restated for IAS 19, €2.12 as first published) are those of the ten-year table, on the shares in issue at year-end")
note("packaging", VNA14, "Packaging: Verallia North America was sold to Ardagh on 11 April 2014 for $1,694M, which cuts net debt by about €925M",
     "a cédé ce jour l’intégralité des actions de Verallia North America au groupe Ardagh", "une réduction estimée à 925 millions d’euros")
note("shares", DIV14, "71.8% of the rights to the half of the 2013 dividend payable in shares were exercised, which makes 567.8M shares in issue from 4 July 2014",
     "71,8% des droits ont été exercés")
note("shares", CAN14, "6.1M treasury shares are cancelled on 28 November 2014, which leaves 561.7M in issue", "l’annulation de 6,1 millions d’actions", "561 734 621 actions")
note("sika", SK14, "Sika: Saint-Gobain plans to buy, for CHF 2.75B (about €2.3B), the holding company with 16.1% of Sika's capital and 52.4% of its votes; Sika's sales were CHF 5,142M in 2013",
     "2,75 milliards de francs suisses (~2,3 milliards d’euros)", "16,1% du capital et 52,4% des droits de vote de Sika", "5 142 millions de francs suisses")
note("packaging", SK14, "Packaging: a competitive sale process for the rest of the division, Verallia, was announced on 8 December 2014",
     "lancement d’un processus concurrentiel de mise en vente de Verallia")
note("basis", E14, f"2014's recurring EPS of €1.96 is the published recurring net income (€1,103M) over the {m(N14)} shares in issue at year-end, the basis of the earlier years; "
     "the release itself prints €1.97, on the shares in circulation", "1,86 1,97 5,9% 1,86")
note("sika", SK15, "Sika: its shareholders' meeting of 14 April 2015 was held with the holding company's votes cut by Sika's board, which Saint-Gobain calls a breach of its rights; "
     "the purchase contract (CHF 2.75B) now runs to June 2016", "compte tenu de la réduction des droits de vote de Schenker-Winkler Holding", "en prolongeant jusqu’en juin 2016 la durée du contrat")
note("fine", R14, "European Commission car-glass fine: €715M and interest were paid in 2014, the rest of the provision was released, and the case is closed",
     "tant de l’amende et les intérêts y afférents ont été payés", "Ce dossier est désormais clos")
note("packaging", VER15, "Packaging: exclusive talks since 8 June 2015 with Apollo, whose firm offer values Verallia at €2,945M (2014 sales of €2,391M without North America)",
     "pour un montant de 2 945 millions d’euros (valeur d’entreprise)", "chiffre d’affaires de 2 391 millions d’euros")
note("sika", EC15, "Sika: the European Commission cleared the purchase of control without conditions on 22 July 2015; the holding company's votes stay in dispute",
     "la décision du 22 juillet 2015 de la Commission européenne qui a autorisé sans conditions")
note("basis", H115, "The packaging division is out of sales and the operating result from this release on, for 2014 and 2015 alike, as a business being sold (IFRS 5); "
     "the last full year's EPS (€1.96 for 2014) still counts it", "résultat net des activités cédées ou en cours de cession")
note("shares", CAN15, "9M treasury shares were cancelled on 5 October 2015, which leaves 564.9M in issue", "l’annulation de 9 millions d’actions", "564,9 millions d’actions")
note("packaging", VER15B, "Packaging: Verallia was sold on 29 October 2015 to funds managed by Apollo and to BPI France at a value of €2,945M, which cuts net debt by about €2.5B",
     "une réduction estimée à environ 2,5 milliards d’euros")
note("shares", CAN15B, "4M more treasury shares are cancelled on 30 November 2015, which leaves 560.9M in issue", "l’annulation de 4 millions d’actions", "560,9 millions d'actions")
note("basis", E15, f"2015's recurring EPS of €2.08 is the published recurring net income of the continuing businesses (€1,165M) over the {m(N15)} shares in issue at year-end; "
     "the release itself prints €2.09, on the shares in circulation. It leaves packaging out, and so does the release's restated 2014 (€973M); 2014's €1.96 still counts it",
     "1,74 2,09 20,1% 1,97")
note("sika", SK16, "Sika: the purchase contract was extended on 12 March 2016 to 30 June 2017, with an option to 31 December 2018; the holding company's votes stay in dispute",
     "d’étendre la validité de l’accord au 30 juin 2017", "pouvant aller jusqu’au 31 décembre 2018")
note("basis", R15, "The history leaves packaging out from 2014 on, as the company's restated accounts do: 2014's recurring EPS is €1.73 (€973M over the 561.9M shares in issue) and 2015's €2.08; "
     "2013 and earlier years still count it")
note("shares", CAN16, "11.0M treasury shares are cancelled on 30 May 2016, 10M of them bought from Wendel, which leaves 554.9M in issue", "l’annulation de 10 984 088 actions", "554,9 millions d'actions")
note("sika", SK16B, "Sika: the cantonal court of Zug ruled on 28 October 2016 against the holding company, which will appeal; the purchase contract runs to June 2017, with an option to December 2018",
     "qui rejette la demande de SWH", "ayant déclaré son intention d’exercer un recours")
note("basis", E16, f"2016's recurring EPS of €2.52 is the published recurring net income (€1,398M) over the {m(N16)} shares in issue at year-end, the basis of the earlier years; "
     "the release itself prints €2.53, on the shares in circulation", "2,09 2,53 21,1%")
note("sika", SK17, "Sika: the purchase contract was extended on 6 April 2017 to 31 December 2017, with an option to 31 December 2018; the dispute over the holding company's votes is before the Swiss courts",
     "d’étendre la validité de l’accord au 31 décembre 2017")
note("cyber", CY17, "A cyber-attack on 27 June 2017 cut off the information systems; most businesses were running normally again by 3 July",
     "a fait l’objet d’une importante cyberattaque le 27 juin 2017", "La majorité de nos activités fonctionnent d’ores et déjà normalement")
note("cyber", H117, "The cyber-attack of 27 June 2017 cost the first half about €220M of sales (1.1%)", "impact négatif de la cyberattaque du 27 juin 2017 d’environ 220 M€, soit 1,1%")
note("shares", CAN17, "5M treasury shares were cancelled on 29 September 2017, which leaves 555.4M in issue", "l’annulation de 5 millions d’actions", "555,4 millions d’actions")
note("shares", CAN17B, "2M more treasury shares were cancelled on 30 November 2017, which leaves 553.5M in issue", "l’annulation de 2 millions d’actions", "553,5 millions d’actions")
F["notes"][len(BASE["notes"]):] = sorted(F["notes"][len(BASE["notes"]):], key=lambda n: n["published"])

# ══════════════════════════════════════════════════════════════════
# 5. The closes as traded against the prices each document prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, v in ((2013, (40.325, 27.105, 39.975)), (2014, (46.395, 29.510, 35.230)), (2015, (44.840, 32.360, 39.850)), (2016, (44.255, 31.470, 44.255))):
    quote(DOCS[y], f"{y} " + " ".join(f"{x:.3f}".replace(".", ",") for x in v))
    d = [x for x in DAYS if x[:4] == str(y)]
    have = (max(PX[x][0] for x in d), min(PX[x][1] for x in d), PX[d[-1]][2])
    PB[str(y)] = list(v[:2])
    assert all(abs(a - b) < 0.006 for a, b in zip(have[:2], v)), (y, have, v)
    assert (abs(have[2] - v[2]) < 0.006) == (y != 2015) == (d[-1] != "2015-12-30"), (y, d[-1], have, v)
assert not [v for v in _c["events"]["splits"].values() if _day(v["date"]) > "2003-01-01"], "a factor with no encoding yet"

assert all(FIRST <= x["published"] <= CUT for k in LISTS for x in F[k][len(BASE[k]):]), "a fact outside the range"
for k in LISTS:
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
assert {k: v for k, v in F["sources"].items() if int(k[2:]) <= BASE_SOURCES} == BASE["sources"]
F["_doc_2014_2017"] = ("2014-2017 appended by retro/generators/sgo/gen_sgo_2014.py from the French registers and four copies on Wendel's site "
                       "(retro/README.md, 'SGO 2014-2017'). Method r2. Do not edit by hand.")
F["price_basis_2014_2017"] = {"yahoo_symbol": "SGO.PA", "yearly_high_low": PB, "sources": {str(y): SID[f] for y, f in DOCS.items()},
                              "note": "each year's high and low on Euronext Paris as the documents de référence print them; Yahoo's match to the cent, "
                                      "and its last closes too but for 2015: it has no bar for 2015-12-31, a session the 2015 document quotes (39.85)"}
F["one_off_tests_2014_2017"] = TESTS
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_sgo_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "new prints", len(F["history_vintages"]) - len(BASE["history_vintages"]), "new vintages", len(F["sources"]) - BASE_SOURCES, "sources", n, "strings")
