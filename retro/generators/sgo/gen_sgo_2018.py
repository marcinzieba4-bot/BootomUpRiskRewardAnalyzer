#!/usr/bin/env python3
"""
Extend retro/facts/SGO.json (Compagnie de Saint-Gobain, Euronext Paris: SGO) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from the company's releases, share-count notices and annual documents.

    python3 retro/generators/sgo/fetch_sgo.py DIR
    python3 -I retro/generators/sgo/gen_sgo.py DIR                 # the 2008-2009 sheet, then 2010-2013 and 2014-2017: the base here
    python3 -I retro/generators/sgo/gen_sgo_2010.py DIR
    python3 -I retro/generators/sgo/gen_sgo_2014.py DIR
    python3 -I retro/generators/sgo/gen_sgo_2018.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_sgo_2018.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2017 sheet): this script only appends, with the encodings of
gen_sgo_2014.py. New here: from the 2019 results the company no longer prints its cash flow (autofinancement), so the cash measure is EBITDA
less net financial expense (Sika's gain and dividends left out) and income tax, all three from the release's own table, for both years.
The text of the 2018 document has a broken font map: its few quotations are matched in the font's own code (q18).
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
from fetch_sgo import PAGES, URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2018-01-01", "2021-12-31", 98
BASE_SHA = "3386d2115a95013ce25e75779a4d78abb365ebc02047d1f29a06452e303a4bd3"
CHECKLIST = {}
_c = retro_tool.chart("SGO.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)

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


def q18(s, f="2019-015300"):
    """Assert a lower-case French phrase in the 2018 document, whose body font maps each letter 68 places down; the raw line is recorded."""
    e = "".join({" ": "", "é": "h", "è": "t", "à": "H", "’": "Ě"}.get(c, chr(ord(c) - 68) if "a" <= c <= "z" else c) for c in s)
    bare = lambda x: re.sub(r"[\sƫ\x00-\x20]", "", x)
    hits = [l for l in text(f).split("\n") if bare(e) in bare(l)]
    assert hits, (f, s)
    quote(f, hits[0].strip())
    return s


PARIS = ZoneInfo("Europe/Paris")
INFO, AMF, WENDEL = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/", "https://www.wendelgroup.com/"
BNAINS, RNS = "https://www.bnains.org/archives/communiques/", "https://www.investegate.co.uk/"
SID, PUB, USED = {}, {}, {}
SG = iter(range(BASE_SOURCES + 1, 300))


def add(f, pub, used, filed, title, url, supports):
    sid = f"SG{next(SG)}"
    F["sources"][sid] = {"published": pub, "filed": filed, "title": title, "url": url, "supports": supports, "file": f + ".txt",
                         "document_url": URLS.get(f) or PAGES[f]}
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


def copy_of(f, title, supports, day, dateline, prev, words, url=WENDEL, host="its shareholder Wendel"):
    """A release that no register holds: the company's own PDF on another site. It counts from its dateline, a day the release before it
    announced as 'après bourse' (after the close), so it is used from the next trading day."""
    quote(f, dateline)
    quote(prev, words)
    return add(f, day, next(d for d in DAYS if d > day), f"dated {day}, announced beforehand for after the close, so used from the next trading day "
               f"(on no French register; the company's PDF as {host} hosts it)", title, url, supports)


def count(f, at, n, utc):
    """The notice of capital and voting rights: the shares in issue at a month's end."""
    source(f, f"Saint-Gobain notice of capital and voting rights at {at}", f"{n:,.0f} shares in issue", utc)
    quote(f, f"{n:,.0f}" if f in ENGLISH else f"{n:,.0f}".replace(",", " "))
    COUNTS[f] = n
    return f


ENGLISH = {"FCECO055708_20200707", "FCECO060480_20211005"}      # the French notice is on the register late (June 2020) or not at all
COUNTS = {}
# ══════════════════════════════════════════════════════════════════
# 1. Sources in order of date ('file' and 'document_url' stay in the sheet; the time stamps are the register's, UTC)
# ══════════════════════════════════════════════════════════════════
S917, H117 = "chiffre_daffaires_des_9_premiers_mois_2017", "resultats_du_1er_semestre_2017"
N17 = count("FCECO045574_20180109", "31 December 2017", 553557091, "2018-01-09T13:46")
E17 = copy_of("resultats_2017", "Saint-Gobain 2017 results release", "2017 figures, sales by division, dividend, 2018 objectives", "2018-02-22",
              "Paris, le 22 février 2018", S917, "Résultats 2017 : 22 février 2018, après bourse")
R17 = source("2018-014600", "Saint-Gobain document de référence 2017 (AMF D.18-0146)", "2017 and 2016 figures, share prices, online trade", "2018-03-19T17:19", True)
C0318 = count("FCECO046502_20180406", "31 March 2018", 553595954, "2018-04-06T13:02")
S118 = source("FCECO046742_20180426", "Saint-Gobain first-quarter 2018 sales release", "Q1 2018 sales, 2018 objectives", "2018-04-26T15:39")
SK18 = source("FCECO046945_20180511", "Saint-Gobain release on the overall agreement with Sika and the Burkard family", "end of the Sika case, a 10.75% holding", "2018-05-11T04:47")
CAN18 = source("FCECO047308_20180615", "Saint-Gobain release on the cancellation of 6 million shares", "552.6 million shares in issue", "2018-06-15T05:51")
H118 = copy_of("20180726_Communique_resultats_semestriels_2018_Saint_Gobain", "Saint-Gobain first-half 2018 results release", "H1 2018 figures, sales by quarter, 2018 objectives",
               "2018-07-26", "Paris, le 26 juillet 2018", S118, "Résultats du premier semestre 2018 : 26 juillet 2018, après bourse", BNAINS, "the stock-market archive bnains.org")
S918 = copy_of("chiffre_daffaires_des_9_premiers_mois_2018", "Saint-Gobain nine-month 2018 sales release", "nine-month and Q3 2018 sales, 2018 objectives", "2018-10-25",
               "Paris, le 25 octobre 2018", H118, "Chiffre d’affaires des neuf mois 2018 : 25 octobre 2018, après bourse")
CHN18 = source("FCECO048987_20181123", "Saint-Gobain release on the sale of part of its pipe business in China", "the sale of the Xuzhou site", "2018-11-23T07:55")
TG18 = source("FCECO048994_20181126", "Saint-Gobain release on the Transform & Grow programme", "disposals of at least €3B of sales, five new units, cost savings", "2018-11-26T06:31")
CAN18B = source("FCECO049065_20181130", "Saint-Gobain release on the cancellation of 6.5 million shares", "546.6 million shares in issue", "2018-11-30T06:56")
N18 = count("FCECO049411_20190107", "31 December 2018", 546585004, "2019-01-07T20:18")
E18 = source("FCECO049938_20190221", "Saint-Gobain 2018 results release", "2018 figures, write-downs, sales by division, dividend, 2019 objectives", "2019-02-21T17:01")
R18 = source("2019-015300", "Saint-Gobain document de référence 2018 (AMF D.19-0153)", "2018 figures, cyclical markets, online trade, electric vehicles", "2019-03-15T19:13", True)
C0319 = count("FCECO050507_20190404", "31 March 2019", 546585333, "2019-04-04T17:10")
S119 = source("FCECO050787_20190425", "Saint-Gobain first-quarter 2019 sales release", "Q1 2019 sales by new segment, 2019 objectives", "2019-04-25T15:52")
DE19 = source("FCECO051123_20190520", "Saint-Gobain release on the sale of its distribution business in Germany", "the sale to the Stark group", "2019-05-20T06:41")
CAN19 = source("FCECO051441_20190614", "Saint-Gobain release on the cancellation of 6 million shares", "546.6 million shares in issue", "2019-06-14T15:46")
IF19 = source("FCECO051571_20190701", "Saint-Gobain release on the effect of IFRS 16", "2018 operating result restated, by segment", "2019-07-01T05:58")
C0619 = count("FCECO051693_20190705", "30 June 2019", 546585596, "2019-07-05T11:03")
H119 = source("FCECO051930_20190725", "Saint-Gobain first-half 2019 results release", "H1 2019 figures, H1 2018 restated for IFRS 16, sales by quarter, 2019 objectives", "2019-07-25T16:12")
C0819 = count("FCECO052267_20190906", "31 August 2019", 546585596, "2019-09-06T09:16")
quote(H119, "Chiffre d’affaires des neuf mois 2019 : 24 octobre 2019, après bourse")
quote("FCECO052841_20191024", "Paris, le 24 octobre 2019, à 17h45")
S919 = add("FCECO052841_20191024", "2019-10-24", "2019-10-25", "dated 2019-10-24 17:45 Paris time, announced beforehand for after the close, so used from the next trading day "
           "(deposited on the register the day after)", "Saint-Gobain nine-month 2019 sales release", INFO, "nine-month and Q3 2019 sales, 2019 objectives")
CBP19 = source("FCECO053031_20191112", "Saint-Gobain release on the agreement to acquire Continental Building Products", "terms of the purchase", "2019-11-12T21:15")
CAN19B = source("FCECO053150_20191129", "Saint-Gobain release on the cancellation of 2.2 million shares", "544.7 million shares in issue", "2019-11-29T07:00")
N19 = count("FCECO053504_20200107", "31 December 2019", 544683451, "2020-01-07T17:06")
DB20 = source("FCECO053669_20200123", "Saint-Gobain release on the Chapter 11 filing of DBMP LLC", "the U.S. asbestos liabilities", "2020-01-23T19:26")
CBP20 = source("FCECO053714_20200130", "Saint-Gobain release on the approvals for Continental Building Products", "closing due on 3 February 2020", "2020-01-30T06:56")
C0120 = count("FCECO053798_20200207", "31 January 2020", 544683451, "2020-02-07T16:49")
E19 = source("FCECO053989_20200227", "Saint-Gobain 2019 results release", "2019 figures, 2018 restated for IFRS 16, sales by segment, dividend, 2020 objectives", "2020-02-27T16:47")
R19 = add("2020-016100", "2020-03-24", "2020-03-24", "filed with the AMF 2020-03-23 (hour unknown; no notice on the register), so used from the next trading day; the AMF holds a "
          "corrected copy, pages 119 and 124 changed", "Saint-Gobain document d'enregistrement universel 2019 (AMF D.20-0161)", AMF,
          "2019 and restated 2018 figures, share prices, the 2020 outlook called into question, online trade, electric vehicles")
S120 = source("FCECO054849_20200423", "Saint-Gobain first-quarter 2020 sales release", "Q1 2020 sales, no dividend, no outlook for 2020", "2020-04-23T15:45")
quote("rns_sika_20200527", "PRESS RELEASE May 27, 2020, at 8:00 am")
SK20 = add("rns_sika_20200527", "2020-05-27", "2020-05-27", "released 2020-05-27 08:00 Paris time, before the open (on no French register; as London's regulated news service carries it)",
           "Saint-Gobain release on the completed sale of its Sika shares", RNS, "the sale of the 10.75% holding")
C0620 = count("FCECO055708_20200707", "30 June 2020", 544683717, "2020-07-07T05:04")
H120 = source("FCECO055999_20200730", "Saint-Gobain first-half 2020 results release", "H1 2020 figures, sales by quarter, second-half outlook", "2020-07-30T16:28")
C0920 = count("FCECO056640_20201006", "30 September 2020", 544683713, "2020-10-06T15:36")
quote("FCECO056831_20201029", "Paris, le 29 octobre 2020 à 17h45")
S920 = add("FCECO056831_20201029", "2020-10-29", "2020-10-30", "dated 2020-10-29 17:45 Paris time (the register's stamp reads an hour earlier), announced beforehand for after the "
           "close, so used from the next trading day", "Saint-Gobain nine-month 2020 sales release", INFO, "nine-month and Q3 2020 sales, second-half objective raised")
CAN20 = source("FCECO056871_20201103", "Saint-Gobain release on the cancellation of 9 million shares", "535.7 million shares in issue", "2020-11-03T16:47")
POL20 = source("FCECO057094_20201126", "Saint-Gobain release on its shareholder return policy", "the intended dividend for 2020, second-half operating result", "2020-11-26T17:02")
CAN20B = source("FCECO057121_20201201", "Saint-Gobain release on the cancellation of 3 million shares", "532.7 million shares in issue", "2020-12-01T07:00")
NL21 = source("FCECO057391_20210104", "Saint-Gobain release on the planned sale of its distribution business in the Netherlands", "exclusive talks with BME", "2021-01-04T17:01")
TU21 = source("FCECO057450_20210106", "Saint-Gobain release on fourth-quarter 2020 sales and the second-half operating result", "about €10.2B of Q4 sales, over €2.0B of second-half operating result", "2021-01-06T17:01")
N20 = count("FCECO057471_20210107", "31 December 2020", 532683713, "2021-01-07T17:02")
E20 = source("FCECO057929_20210225", "Saint-Gobain 2020 results release", "2020 figures, write-downs, sales by segment, dividend, 2021 objectives", "2021-02-25T16:49")
R20 = source("2021-015200", "Saint-Gobain document d'enregistrement universel 2020 (AMF D.21-0152)", "2020 and 2019 figures, share prices, online trade, electric vehicles", "2021-03-18T17:43", True)
C0321 = count("FCECO058441_20210407", "31 March 2021", 532694623, "2021-04-07T15:52")
S121 = source("FCECO058799_20210429", "Saint-Gobain first-quarter 2021 sales release", "Q1 2021 sales, 2021 objectives", "2021-04-29T15:58")
CH21 = source("FCECO059094_20210520", "Saint-Gobain release on the agreement to acquire Chryso", "terms of the purchase", "2021-05-20T15:49")
TU21B = source("FCECO059219_20210603", "Saint-Gobain release on the first-half 2021 operating result", "a record operating result and margin expected", "2021-06-03T06:02")
CAN21 = source("FCECO059325_20210611", "Saint-Gobain release on the cancellation of 5.7 million shares", "532.6 million shares in issue", "2021-06-11T16:01")
C0621 = count("FCECO059529_20210705", "30 June 2021", 532558218, "2021-07-05T16:20")
H121 = source("FCECO059837_20210729", "Saint-Gobain first-half 2021 results release", "H1 2021 figures, sales by quarter, 2021 objectives", "2021-07-29T15:58")
CH21B = source("FCECO060381_20210929", "Saint-Gobain release on the completed purchase of Chryso", "the purchase closed", "2021-09-29T17:01")
C0921 = count("FCECO060480_20211005", "30 September 2021", 532560193, "2021-10-05T16:45")
ID21 = source("FCECO060493_20211006", "Saint-Gobain release on its investor day and the Grow & Impact plan", "2021 objectives repeated, multi-year ranges for 2021-2025", "2021-10-06T06:02")
S921 = source("FCECO060705_20211028", "Saint-Gobain nine-month 2021 sales release", "nine-month and Q3 2021 sales, 2021 objectives", "2021-10-28T15:46")
GCP21 = source("FCECO061030_20211206", "Saint-Gobain release on the agreement to acquire GCP Applied Technologies", "terms of the purchase", "2021-12-06T06:08")
UK21 = source("FCECO061136_20211213", "Saint-Gobain release on leaving specialised plumbing distribution in the United Kingdom", "four chains to be sold", "2021-12-13T17:05")
assert [v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF] == sorted(
    v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF)
quote("FCECO046262_20180319", "sous le numéro D.18-0146")
quote("FCECO050230_20190315", "sous le numéro D.19-0153")
quote("FCECO058190_20210318", "D.21-0152")
quote(R19, "a été déposé le 23 mars 2020 auprès de l’AMF")
quote(R19, "Ce document annule et remplace la version précédente mise en ligne le 23 mars 2020. Les pages modifiées sont les pages 119 et 124.")
for s in ("Paris, July 26, 2018", "Organic growth at 4.9% (including 8.0% in the second quarter)"):      # Wendel's English copy of H1 2018
    quote("saint-gobain_first-half_2018_results", s)
EN18 = norm(text("saint-gobain_first-half_2018_results")).replace(",", "")
assert all(re.search(rf"(?i){l}[^0-9]*\d? ?{a} {b}\b", EN18) for l, a, b in (
    ("Sales and ancillary revenue", 20409, 20787), ("Operating income", 1465, 1469), ("Recurring net income", 751, 802), ("Cash flow from operations", 1407, 1410)))

# ══════════════════════════════════════════════════════════════════
# 2. Annual figures of the results releases (prior year as restated, year), with the share counts at year-end
# ══════════════════════════════════════════════════════════════════
A = "['’]"
SALES = rf"Chiffre d{A}affaires et produits accessoires"
REL = {2017: E17, 2018: E18, 2019: E19, 2020: E20}
DOCS = {2017: R17, 2018: R18, 2019: R19, 2020: R20}
DOCNAME = {2017: "document de référence 2017", 2018: "document de référence 2018", 2019: "document d'enregistrement universel 2019",
           2020: "document d'enregistrement universel 2020"}
YE = {2017: N17, 2018: N18, 2019: N19, 2020: N20}
AFTER = r"^\s*" + SALES


def cash(f, k=0):
    """EBITDA less net financial expense (Sika's gain and dividends left out) and income tax, from the release's own cash table"""
    fin = r"Résultat financier hors Sika" if re.search(r"\n\s*Résultat financier hors Sika", text(f)) else "Résultat financier"
    e, i, t = (row(f, rx, 0, AFTER, k + 2)[k:k + 2] for rx in ("EBITDA", fin, "Impôts sur les résultats"))
    return [a + b + c for a, b, c in zip(e, i, t)]


def year(f, last):
    g = lambda rx: row(f, rx, 0, AFTER)[:2]
    o = {"sales": g(SALES), "op": g(rf"Résultat d{A}exploitation \(RE\)"), "operating": g(r"Résultat opérationnel"), "fin": g(r"Résultat financier"),
         "tax": g(r"Impôts sur les résultats"), "cf": g(r"Autofinancement ?3?") if last < 2019 else cash(f),
         "capex": g(r"Investissements industriels(?: 5)?") if last < 2019 else [-x for x in g(r"Investissements corporels et incorporels")],
         "net_debt": g(rf"Endettement net de l{A}ensemble consolidé"), "ni": g(rf"Résultat net de l{A}ensemble consolidé part du Groupe"),
         "rec": g(r"Résultat net courant ?1?")}
    return {yy: {k: v[i] for k, v in o.items()} for i, yy in enumerate((last - 1, last))}


Y = {fy: year(f, fy) for fy, f in REL.items()}
assert [Y[y][y]["rec"] for y in Y] == [1631, 1729, 1915, 1470] and [Y[y][y]["ni"] for y in Y] == [1566, 420, 1406, 456]
assert Y[2017][2016]["rec"] == 1398 and Y[2018][2017] == Y[2017][2017]                     # nothing restated: IFRS 9 and 15 leave 2017 as it was
assert (Y[2019][2018]["rec"], Y[2019][2018]["op"], Y[2019][2018]["ni"], Y[2019][2018]["sales"]) == (1741, 3207, 397, 41774)      # 2018 under IFRS 16
assert (Y[2020][2019]["rec"], Y[2020][2019]["op"], Y[2020][2019]["cf"]) == (1915, 3390, 3743)
COUNT = {y: COUNTS[f] / 1e6 for y, f in YE.items()}
eps = lambda m, y: round(m / COUNT[y] + 1e-9, 2)
V16 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY16")
yr = lambda y, r: {"sales": r["sales"], "eps": eps(r["rec"], y), "eps_rep": eps(r["ni"], y), "shares": round(COUNT[y], 1)}
H = {2016: {int(y): {"sales": round(V16["revenue_eur_b"][y] * 1000), "eps": V16["eps_normalized"][y], "eps_rep": V16["eps_reported"][y],
                     "shares": V16["shares_m"][y]} for y in V16["eps_normalized"]}}
for y in (2017, 2018, 2019, 2020):
    H[y] = {**{k: v for k, v in H[y - 1].items() if k > y - 10}, **({y - 1: yr(y - 1, Y[y][y - 1])} if y > 2017 else {}), y: yr(y, Y[y][y])}
assert [H[2020][y]["eps"] for y in (2016, 2017, 2018, 2019, 2020)] == [2.52, 2.95, 3.19, 3.52, 2.76] and H[2018][2018]["eps"] == 3.16
for f, s in ((R17, "1 398 1 631 +16,7 %"), (R17, "553 557 091"), (R19, "1 741 1 915 + 10,0 %"), (R19, "544 683 451"), (R19, "546 585 004"),
             (R20, "1 915 1 470 - 23,2 %"), (R20, "532 683 713")):
    quote(f, s)                                                     # each document repeats its release and the year-end count
assert re.search(r"1\D{1,3}729 M€", text(R18)) and re.search(r"41\D{1,3}774 M€", text(R18))

TESTS = {str(y): {"published": PUB[f], "source": SID[f], "eps_recurring": eps(Y[y][y]["rec"], y), "eps_reported": eps(Y[y][y]["ni"], y),
                  "reported_under_half": Y[y][y]["ni"] < Y[y][y]["rec"] / 2, "reported_over_double": Y[y][y]["ni"] > 2 * Y[y][y]["rec"]}
         for y, f in REL.items()}
assert [y for y, t in TESTS.items() if t["reported_under_half"]] == ["2018", "2020"] and not any(t["reported_over_double"] for t in TESTS.values())

POLES = [("Innovative Materials", r"Pôle Matériaux Innovants ?1?"), ("Construction Products", r"Pôle Produits pour la Construction ?1?"),
         ("Building Distribution", "Pôle Distribution Bâtiment")]
SEGMENTS = [("High Performance Solutions", "Solutions de Haute Performance"), ("Northern Europe", "Europe du Nord"),
            ("Southern Europe, Middle East and Africa", "Europe du Sud - MO & Afrique"), ("Americas", "Amériques"), ("Asia-Pacific", "Asie-Pacifique")]
GROUPS = {}
for fy, f in REL.items():
    a = rf"^\s*I\. CHIFFRE D{A}AFFAIRES"
    v = [[en, row(f, rx, 0, a)[1] / 1000, lfl(f, rx, 0, a)] for en, rx in (POLES if fy < 2019 else SEGMENTS)]
    elim = row(f, "Ventes internes et divers", 0, a)[1]
    assert abs(Y[fy][fy]["sales"] - sum(x[1] for x in v) * 1000 - elim) <= 1.5, (fy, "divisions", v, elim)
    GROUPS[fy] = v

READS = []
CLOUD = {2017: "names the cloud only as a tool of the Group's own services and information systems",
         2018: "names the cloud only as a tool of the Group's own services and information systems",
         2019: "names the cloud only as a tool of the Group's own information systems", 2020: "names the cloud only as a tool of the Group's own information systems"}
for y, f in DOCS.items():
    t, p = norm(text(f)), {"published": PUB[f], "source": SID[f]}
    if y == 2018:
        q18("sont cycliques")
        q18("service cloud")
        q18("une plateforme")
        q18("commerce en ligne a réduit les barrières")
        q18("véhicules électriques pourraient représenter plus de")
    else:
        assert re.search(r"La plupart des marchés sur lesquels le Groupe est présent.{0,190}? cycliques\. Une partie importante des activités du", t), (f, "read the risk wording first")
        quote(f, "plupart des marchés sur lesquels le Groupe est présent")
        assert not re.search(r"(?i)informatique en nuage|infonuagique", t) and re.search(r"(?i)note sur le cloud", t), f
        assert not re.search(r"(?i)streaming|télévision par câble|chaînes de télévision", t), f
        assert not re.search(r"(?i)réserves (?:prouvées|de pétrole|de gaz|de charbon)|raffinage de pétrole|mines? de charbon", t), f
        assert not re.search(r"(?i)crypto|blockchain|chaîne de blocs|bitcoin", t), f
    READS.append({"theme": "CLOUD", **p, "applies": False, "text": f"the {DOCNAME[y]} {CLOUD[y]}", "searched": "cloud, informatique en nuage, infonuagique, nuage"})
    e = {"theme": "ECOMMERCE", **p, "applies": True, "searched": "e-commerce, commerce en ligne, commerce électronique, barrières à l’entrée, intermédiations",
         "doc": DOCNAME[y], "offering": "the distribution brands develop e-commerce services of their own"}
    if y < 2020:
        if y != 2018:
            quote(f, "réduit les barrières à l’entrée tand")
        e.update(text=f"the {DOCNAME[y]} says that online trade has lowered the barriers to entry", quote="a réduit les barrières à l’entrée",
                 translation="[the low investment needed to launch an online trading platform] has lowered the barriers to entry")
    else:
        assert not re.search(r"barrières à l.entrée", t)
        quote(f, "pour éviter de nouvelles intermédiations devient")
        assert "Le digital redessine ainsi de manière globale les équilibres" in t
        e.update(text=f"the {DOCNAME[y]} says that digital trade is redrawing the balance of competition", quote="redessine ainsi de manière globale les équilibres concurrentiels",
                 translation="[digital technology] is thus redrawing the balance of competition as a whole; the same passage calls it imperative to avoid new intermediaries",
                 factor="new intermediaries between the group and its customers")
    READS.append(e)
    READS.append({"theme": "STREAMING", **p, "applies": False, "text": "STREAMING is scoped to television networks and pay-TV",
                  "searched": "streaming, télévision par câble, chaînes de télévision"})
    READS.append({"theme": "ENERGY_TRANSITION", **p, "applies": False, "text": "ENERGY_TRANSITION is scoped to oil, gas and coal reserves and refining",
                  "searched": "réserves prouvées, de pétrole, de gaz, de charbon, raffinage, mines de charbon"})
    if y >= 2018:
        if y == 2019:
            quote(f, "propose des produits qui répondent à ces nouvelles")
        elif y == 2020:
            quote(f, "opportunités telles que l’optimisation des contrats et le véhicules électriques")
        READS.append({"theme": "EV", **p, "applies": False,
                      "text": f"EV is scoped to combustion powertrains, their parts suppliers and fuel retail, and the {DOCNAME[y]} names electric vehicles only as customers for the Group's glazing and materials",
                      "searched": "véhicule électrique, voiture électrique, électromobilité, mobilité électrique"})
    if y >= 2019:
        READS.append({"theme": "CRYPTO", **p, "applies": False, "text": "CRYPTO is scoped to payments, banks and exchanges", "searched": "crypto, blockchain, chaîne de blocs, bitcoin"})
F["theme_reads"] += READS

DIV = {2017: (1.30, "de distribuer en espèces un dividende en hausse à 1,30 euro par action"), 2018: (1.33, "de distribuer en espèces un dividende en hausse à 1,33 euro par action"),
       2019: (1.38, "de distribuer en espèces un dividende en hausse à 1,38 euro par action"), 2020: (1.33, "de distribuer en espèces un dividende de 1,33 euro par action")}
PACK = "2013 for IFRS 10 and 11, the years from 2014 without the packaging division sold in October 2015"
RESTATED = {2017: "2012 restated for IAS 19, " + PACK, 2018: "2012 restated for IAS 19, " + PACK, 2019: "2012 restated for IAS 19, " + PACK + ", 2018 and 2019 under IFRS 16",
            2020: "2012 restated for IAS 19, " + PACK + ", the years from 2018 under IFRS 16"}
for y, f in DOCS.items():
    e, r, b, h = REL[y], Y[y][y], Y[y][y - 1], H[y]
    ys, l = [str(x) for x in range(y - 9, y + 1)], f"FY{y % 100:02d}"
    assert [int(x) for x in ys] == sorted(h)
    F["history_vintages"].append({
        "published": PUB[f], "sources": [SID[f], SID[e]] + V16["sources"][2:] + [SID[YE[k]] for k in range(2017, y + 1)],
        "company": "Compagnie de Saint-Gobain", "exchange": "Euronext Paris", "listed_symbol": "SGO", "fy_label": l, "business_line": V16["business_line"],
        "eps_normalized": {k: h[int(k)]["eps"] for k in ys}, "eps_reported": {k: h[int(k)]["eps_rep"] for k in ys},
        "revenue_eur_b": {k: h[int(k)]["sales"] / 1000 for k in ys}, "revenue_label": "sales (chiffre d'affaires et produits accessoires)",
        "shares_m": {k: h[int(k)]["shares"] for k in ys}, "shares_note": V16["shares_note"], "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(r["op"] / r["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating result €{r['op']:,.0f}M / sales €{r['sales']:,.0f}M",
        "prev_fy_rec_margin": round(r["rec"] / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], b["sales"]),
        "prev_fy_op_growth": pct(r["op"], b["op"]), "prev_fy_rec_growth": pct(r["rec"], b["rec"]),
        "tax_rate": round(-r["tax"] / (r["operating"] + r["fin"]), 4),
        "tax_note": f"{l} income tax €{-r['tax']:,.0f}M / (operating income €{r['operating']:,.0f}M " + (
            f"less net financial expense €{-r['fin']:,.0f}M)" if r["fin"] < 0 else f"plus net financial income €{r['fin']:,.0f}M, Sika's gain included)"),
        "fcf_label": l, "cf_b": r["cf"] / 1000, "fcf_b": round((r["cf"] - r["capex"]) / 1000, 3), "net_debt_b": r["net_debt"] / 1000,
        "dividend_annual": DIV[y][0], "dividend_note": f"the dividend for {y} ({y} results release)",
        "groups": GROUPS[y], "groups_basis": f"{l} sales by {'division' if y < 2019 else 'segment'} before internal sales, growth at comparable structure and exchange rates",
        "kind": "CYCLICAL",
        "why": ("'La plupart des marchés sur lesquels le Groupe est présent sont cycliques' (translation: most of the markets in which the Group "
                f"is present are cyclical; {DOCNAME[y]}, risk factors)"),
        "pe_window_start": f"{y - 9}-01-01",
        "normalization": ("the company's recurring net income over the shares in issue at year-end, excluding only results on disposals, asset "
                          "write-downs and significant non-recurring provisions" + (" (the glass-cartel fines among them)" if y < 2019 else "") + (", and from 2018 the result on Sika" if y > 2017 else "")
                          + "; restructuring and asbestos costs stay in; to 2012 as the ten-year table of the document de référence 2013 prints it, from 2013 computed on the company's share counts"
                          "; IFRS throughout; " + RESTATED[y] + ("; 2009 and later on the shares after the capital increase of early 2009, earlier years on those before it" if y < 2018 else ""))})

# ══════════════════════════════════════════════════════════════════
# 3. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════
HALF = {p["half"]: p["raw"]["half"] for p in BASE["prints"]}
HREL = {2018: H118, 2019: H119, 2020: H120, 2021: H121}
CFN = {}                                           # the half's cash measure as cash() gives it, for the second half of 2019 and after
for y, f in HREL.items():
    k = 1 if y == 2021 else 0                      # H1 2021's table prints 2019, 2020 and 2021
    g = lambda rx: row(f, rx, 0, AFTER, k + 2)[k:k + 2][::-1]
    h = {"sales": g(SALES), "op": g(rf"Résultat d{A}exploitation \(RE\)"), "rec": g(r"Résultat net courant ?1?")}
    if y > 2018:
        CFN[f"H1 {y}"] = cash(f, k)[::-1]
    h["cf"] = g(r"Autofinancement ?3?") if y < 2020 else CFN[f"H1 {y}"]
    HALF[f"H1 {y}"] = h
    b = HALF[f"H1 {y - 1}"]
    assert all((h[x][1] == b[x][0]) == (y != 2019) for x in ("op", "rec")) and h["sales"][1] == b["sales"][0], (y, h, b)      # H1 2018 restated for IFRS 16
assert HALF["H1 2018"]["cf"][1] == HALF["H1 2017"]["cf"][0] and CFN["H1 2020"][1] == CFN["H1 2019"][0] and CFN["H1 2021"][1] == CFN["H1 2020"][0]
assert (HALF["H1 2019"]["cf"], CFN["H1 2019"]) == ([1895, 1766], [1849, 1717])
quote(H119, "IFRS 16")
for y in REL:                                      # the second half is the year less its first half, both columns on the release's own basis
    h = HALF[f"H1 {y}"]
    c = h["cf"] if y < 2019 else CFN[f"H1 {y}"]
    HALF[f"H2 {y}"] = {k: [Y[y][y][k] - (c if k == "cf" else h[k])[0], Y[y][y - 1][k] - (c if k == "cf" else h[k])[1]] for k in h}
for f, h, s in ((E17, "H2 2017", "1 450 1 563 +7,8%"), (E18, "H2 2018", "1 563 1 653 +5,8%"), (E19, "H2 2019", "1 693 1 752 +3,5%"), (E20, "H2 2020", "1 752 2 028 +15,8%"),
                (E17, "H2 2017", "1 489 1 613 +8,3%"), (E18, "H2 2018", "1 613 1 613 +0,0%")):       # the release prints both for the half
    quote(f, "Total Groupe " + s)
    a, b = re.match(r"(\d \d{3}) (\d \d{3})", s).groups()
    assert [num(b), num(a)] in (HALF[h]["op"], HALF[h]["cf"]), (h, HALF[h])

# the quarter's own row: the group total, reported and like-for-like growth (from 2021 the row ends with the growth against 2019)
QROW = {"Q4 2017": (E17, "Total Groupe 9 787 10 240 +4,6% +3,4% +6,5%"), "Q1 2018": (S118, "Total Groupe 9 937 9 755 -1,8% -3,1% 1,6%"),
        "Q2 2018": (H118, "Total Groupe 10 472 11 032 +5,3% +4,0% +8,0%"), "Q3 2018": (S918, "Total Groupe 10 161 10 343 1,8% 1,2% 3,1%"),
        "Q4 2018": (E18, "Total Groupe 10 240 10 644 +3,9% +3,9% +4,8%"), "Q1 2019": (S119, "Total Groupe 9 755 10 378 +6,4% +6,3% +5,7%"),
        "Q2 2019": (H119, "Total Groupe 11 032 11 299 +2,4% +2,1% +1,5%"), "Q3 2019": (S919, "Total Groupe 10 343 10 794 +4,4% +4,1% +3,1%"),
        "Q4 2019": (E19, "Total Groupe 10 644 10 102 -5,1% -0,4% -1,0%"), "Q1 2020": (S120, "Total Groupe 10 378 9 363 -9,8% -5,4% -4,9%"),
        "Q2 2020": (H120, "Total Groupe 11 299 8 401 -25,6% -21,3% -19,2%"), "Q3 2020": (S920, "Total Groupe 10 794 10 127 -6,2% -0,5% +3,2%"),
        "Q4 2020": (E20, "Total Groupe 10 102 10 237 +1,3% +1,8% +6,4%"), "Q1 2021": (S121, "Total Groupe 9 363 10 379 +10,9% +10,5% +14,3% +9,0%"),
        "Q2 2021": (H121, "Total Groupe 11 299 8 401 11 752 +39,9% +40,8% +42,2% +14,7%"), "Q3 2021": (S921, "Total Groupe 10 127 10 802 +6,7% +10,5% +9,4% +13,3%")}
Q, ROWV, DOC, V19 = {}, {}, {q: f for q, (f, _) in QROW.items()}, {}
for q, (f, s) in QROW.items():
    quote(f, s)
    n = [num(x) for x in re.findall(r"\d{1,2} \d{3}(?= )", s)]
    g = [num(x) for x in re.findall(r"([+\-]?\d+,\d)%", s)]
    assert len(n) == (3 if q == "Q2 2021" else 2) and len(g) == (4 if q.endswith("2021") else 3), (q, n, g)
    Q[q], ROWV[q] = [n[-1], n[-2]], [g[0], g[2]]
    V19.update({q: g[3]} if len(g) == 4 else {})
for y in (2018, 2019, 2020, 2021):                 # the quarters add up to the half and the year
    assert all(abs(Q[f"Q1 {y}"][i] + Q[f"Q2 {y}"][i] - HALF[f"H1 {y}"]["sales"][i]) <= 1 for i in (0, 1)), y
    if y < 2021:
        assert all(abs(HALF[f"H1 {y}"]["sales"][i] + Q[f"Q3 {y}"][i] + Q[f"Q4 {y}"][i] - Y[y][y - i]["sales"]) <= 1 for i in (0, 1)), y      # rounding
ROWEN = "(table row) group total: {0:+.1f}% as reported, {1:+.1f}% at comparable structure and exchange rates"
SPLIT = {"Q1 2018": ("prices +2.1%, volumes -0.5%", ("Dynamique positive des prix de vente à +2,1%", "Volumes à -0,5%")),
         "Q3 2018": ("prices +3.5%, volumes -0.4%", ("Prix en accélération à +3,5% au T3", "Volumes en léger retrait au T3 à -0,4%")),
         "Q1 2019": ("prices +2.6%, volumes +3.1%", ("Total Groupe +5,7% +2,6% +3,1%",)), "Q1 2020": ("prices +0.6%, volumes -5.5%", ("Total Groupe -4,9% +0,6% -5,5%",)),
         "Q3 2020": ("prices +0.9%, volumes +2.3%", ("Total Groupe +3,2% +0,9% +2,3%",)), "Q4 2020": ("prices +1.8%, volumes +4.6%", ("Total Groupe +6,4% +1,8% +4,6%",)),
         "Q1 2021": ("prices +2.6%, volumes +11.7%", ("Total Groupe +14,3% +2,6% +11,7%",)), "Q2 2021": ("prices +5.1%, volumes +37.1%", ("Total Groupe +42,2% +5,1% +37,1% +14,7% +5,3% +9,4%",)),
         "Q3 2021": ("prices +8.7%, volumes +0.7%", ("Total Groupe +9,4% +8,7% +0,7% +13,3% +9,7% +3,6%",))}
for q, (_, qs) in SPLIT.items():
    for s in qs:
        quote(DOC[q], s)
BASIS = {q: "H1 2018 restated for IFRS 16" for q in ("Q2 2019", "Q3 2019")} | {q: "H2 2018 restated for IFRS 16" for q in ("Q4 2019", "Q1 2020")}
SHARES = {"Q4 2017": N17, "Q1 2018": C0318, "Q2 2018": CAN18, "Q3 2018": CAN18, "Q4 2018": N18, "Q1 2019": C0319, "Q2 2019": C0619, "Q3 2019": C0819,
          "Q4 2019": C0120, "Q1 2020": C0120, "Q2 2020": C0620, "Q3 2020": C0920, "Q4 2020": N20, "Q1 2021": C0321, "Q2 2021": C0621, "Q3 2021": C0921}
quote(CAN18, "552,6 millions d’actions")
COUNTS[CAN18] = 552600000                          # the notices of June to September 2018 are on no register
WHAT = {1: "first-quarter sales", 2: "half-year results", 3: "nine-month sales", 4: "annual results"}
CAL = {}
MF = {"janvier": 1, "février": 2, "avril": 4, "juillet": 7, "octobre": 10}
MEN = {2: "February", 4: "April", 7: "July", 10: "October"}
NX = {1: "Résultats du premier semestre {y}", 2: "Chiffre d’affaires des neuf mois {y}", 3: "Résultats {y}", 4: "Chiffre d’affaires du premier trimestre {n}"}
for q, f in DOC.items():                           # the release announces the next one's day
    qn, y = int(q[1]), int(q[3:])
    m = re.search(re.escape(NX[qn].format(y=y, n=y + 1)) + r" : (\d+) (\w+) (\d{4}), après bourse", norm(text(f)))
    assert m, (q, "calendar")
    quote(f, m.group(0))
    CAL[q] = f"{m.group(1)} {MEN[MF[m.group(2)]]}"
    nq = f"Q{qn % 4 + 1} {y + (qn == 4)}"
    if nq in DOC:                                  # and it came on that day
        assert PUB[DOC[nq]] == f"{m.group(3)}-{MF[m.group(2)]:02d}-{int(m.group(1)):02d}", (q, m.group(0), PUB[DOC[nq]])
NEXT = {1: "half-year results", 2: "nine-month sales", 3: "full-year results", 4: "first-quarter sales"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PRINTS = []
for q, (f, s) in QROW.items():
    qn, y, day = int(q[1]), int(q[3:]), PUB[f]
    half = f"H1 {y}" if qn in (2, 3) else f"H2 {y}" if qn == 4 else f"H2 {y - 1}"      # the latest half whose results are out
    h, (cur, old), (rep, lf) = HALF[half], Q[q], ROWV[q]
    assert abs(rep - (cur / old - 1) * 100) < 0.0555, (q, rep)
    split = "; ".join(([SPLIT[q][0]] if q in SPLIT else []) + ([f"{V19[q]:+.1f}% against the same quarter of 2019"] if q in V19 else []))
    m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    n = SHARES[q]
    assert PUB[n] < day
    PRINTS.append({
        "quarter": q, "fy": y, "q": qn, "published": day, "source": SID[f], "released": day,
        "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[qn]}" + (f" ({BASIS[q]})" if q in BASIS else ""),
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": cur, "rev_prior_m": old, "half": h},
        "sales_b": round(cur / 1000, 3), "sales_pct": rep, "lfl_pct": lf, "lfl_quote": s, "lfl_translation": ROWEN.format(rep, lf),
        "fwd_pct": lf, "fwd_note": (f"like-for-like sales {lf:+.1f}% as stated (comparable structure and exchange rates"
                                    + (f"; {split}" if split else "") + f"); {rep:+.1f}% as reported"),
        "half": half, "results_new": qn in (2, 4), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1),
        "op_pct": pct(*h["op"]), "rec_pct": pct(*h["rec"]), "rec_m": h["rec"][0], "rec_prior_m": h["rec"][1], "cf_pct": pct(*h["cf"]),
        "shares_m": round(COUNTS[n] / 1e6, 1), "shares_source": SID[n],
        "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print ({NEXT[qn]}, {CAL[q]})"})
for y, f in REL.items():
    v = next(x for x in F["history_vintages"] if x["fy_label"] == f"FY{y % 100:02d}")
    e = eps(Y[y][y]["rec"], y)
    assert e == v["eps_normalized"][str(y)]
    next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")["fy_actual"] = {
        "fy": y, "fy_label": v["fy_label"], "eps_normalized": e, "revenue_eur_b": Y[y][y]["sales"] / 1000, "shares_m": v["shares_m"][str(y)],
        **{k: v[k] for k in ("prev_fy_op_margin", "prev_fy_rec_margin", "prev_fy_sales_growth", "prev_fy_op_growth", "prev_fy_rec_growth",
                             "tax_rate", "tax_note", "fcf_label", "cf_b", "fcf_b", "net_debt_b", "groups", "groups_basis", "prev_fy_op_margin_note")},
        "normalization_note": f"{v['fy_label']} from the Q4 {y} release (recurring net income €{Y[y][y]['rec']:,.0f}M over the {COUNT[y]:.1f}M shares in issue at year-end: €{e:.2f})"
        + (", under IFRS 16" if y == 2019 else "")}
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. Objectives (words and floors: no field), dividends, dated notes
# ══════════════════════════════════════════════════════════════════
FURTHER = "a further rise in the operating result at comparable structure and exchange rates"
H2OVER = "for the second half a rise in the operating result at comparable structure and exchange rates clearly above the first half's"
G100 = ("a strong rise in the operating result at comparable structure and exchange rates, with an operating margin up by more than 100 basis points from 2018's 7.7%, "
        "if volumes return to those of 2018")
F100 = ("une forte progression du résultat d’exploitation à structure et taux de change comparables, avec une progression de la marge d’exploitation de plus de 100 points de base "
        "par rapport aux 7,7% de 2018 (dans l’hypothèse d’un retour aux volumes de 2018)")
F21 = ("une très forte progression du résultat d’exploitation à un nouveau plus haut historique sur l’ensemble de l’année avec, au second semestre 2021, un résultat d’exploitation "
       "proche du précédent record du second semestre 2020 à structure et taux de change comparables")
E21 = ("a very strong rise in the operating result to a new all-time high for the year, with a second-half operating result close to the record second half of 2020 at comparable structure and exchange rates")
for f, doc, fy, fr, en in (
        (E17, "Q4 2017 document", 2018, "le Groupe vise une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", FURTHER),
        (S118, "Q1 2018 document", 2018, "nous confirmons notre objectif d’une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", "we confirm our objective of " + FURTHER),
        (H118, "Q2 2018 document", 2018, "anticipe pour le second semestre 2018 une progression à structure et taux de change comparables clairement supérieure à celle enregistrée au premier semestre", H2OVER),
        (S918, "Q3 2018 document", 2018, "anticipe pour le second semestre 2018 une progression à structure et taux de change comparables clairement supérieure à celle enregistrée au premier semestre", H2OVER),
        (E18, "Q4 2018 document", 2019, "le Groupe vise une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", FURTHER),
        (S119, "Q1 2019 document", 2019, "nous visons en 2019 une nouvelle progression du résultat d’exploitation à structure et taux de change comparables", FURTHER),
        (H119, "Q2 2019 document", 2019, "anticipe pour le second semestre une progression du résultat d’exploitation à structure et taux de change comparables par rapport au second semestre 2018",
         "for the second half a rise in the operating result at comparable structure and exchange rates against the second half of 2018"),
        (S919, "Q3 2019 document", 2019, "anticipe pour le second semestre une progression du résultat d’exploitation à structure et taux de change comparables par rapport au second semestre 2018",
         "for the second half a rise in the operating result at comparable structure and exchange rates against the second half of 2018"),
        (E19, "Q4 2019 document", 2020, "vise une nouvelle progression du résultat d’exploitation à structure et taux de change comparables avec une incertitude sur l’impact du coronavirus",
         FURTHER + ", with an uncertainty over the impact of the coronavirus"),
        (R19, "document d'enregistrement universel 2019", 2020, "ces perspectives s’en trouvent remises en cause, sans qu'il soit possible d'en évaluer l'impact",
         "called into question by the coronavirus pandemic, with no way yet to assess the impact"),
        (S120, "Q1 2020 document", 2020, "le Groupe n’est aujourd’hui pas en mesure de donner des perspectives de résultats pour l’année 2020", "the Group is not able today to give an earnings outlook for 2020"),
        (H120, "Q2 2020 document", 2020, "laissent envisager une forte amélioration du résultat d’exploitation au second semestre 2020 par rapport au premier semestre 2020",
         "a strong improvement in the operating result in the second half of 2020 against the first half"),
        (S920, "Q3 2020 document", 2020, "le Groupe anticipe désormais au second semestre 2020 une progression du résultat d’exploitation à structure et taux de change comparables par rapport au second semestre 2019",
         "now for the second half a rise in the operating result at comparable structure and exchange rates against the second half of 2019"),
        (TU21, "release of 6 January 2021", 2020, "le résultat d’exploitation du second semestre 2020 dépassera 2 000 millions d’euros, soit une croissance de plus de 20% à données comparables",
         "the operating result of the second half of 2020 will exceed €2,000M, over 20% up on a comparable basis; fourth-quarter sales are put at about €10.2B, over 6% up like for like"),
        (E20, "Q4 2020 document", 2021, F100, G100), (S121, "Q1 2021 document", 2021, F100, G100),
        (TU21B, "release of 3 June 2021", 2021, "le résultat d’exploitation du premier semestre 2021 devrait clairement dépasser le niveau historique du second semestre 2020",
         "the operating result of the first half of 2021 should clearly exceed the record level of the second half of 2020"),
        (H121, "Q2 2021 document", 2021, F21, E21), (ID21, "release of 6 October 2021", 2021, F21, E21), (S921, "Q3 2021 document", 2021, F21, E21)):
    for part in ("perspectives s’en trouvent remises en cause, sans qu'il soit", "possible d'en évaluer l'impact") if f == R19 else (fr,):      # two columns
        quote(f, part)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": fr, "translation": en})
quote(TU21, "environ 10,2 milliards d’euros, affichant une croissance interne* supérieure à 6%")
quote(ID21, "Croissance interne du chiffre d’affaires comprise entre +3% et +5%")      # 2021-2025, an average: multi-year, no field
quote(ID21, "Marge d’exploitation comprise entre 9% et 11%")
NODIV = "de ne pas proposer la distribution de dividende à l’Assemblée générale du 4 juin 2020"
P20 = "de fixer le dividende au titre de 2020, à verser en juin 2021, à 1,33 euro par action en espèces"
for f, a, n, fr in ((E17, 1.30, "the dividend for 2017 the board proposes, in cash", DIV[2017][1]), (E18, 1.33, "the dividend for 2018 the board proposes, in cash", DIV[2018][1]),
                    (E19, 1.38, "the dividend for 2019 the board proposes, in cash", DIV[2019][1]), (S120, 0.0, "no dividend for 2019: the board decides on 23 April 2020 not to propose one", NODIV),
                    (POL20, 1.33, "the dividend for 2020 the board intends to propose, in cash", P20), (E20, 1.33, "the dividend for 2020 the board proposes, in cash", DIV[2020][1])):
    quote(f, fr)
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": a, "note": f"{n} ('{fr}')"})


def note(kind, f, en, *fr):
    """A note counts from the day its release is usable: the next trading day for one after the close."""
    for s in fr:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": USED[f], "source": SID[f], "text": en})


m = lambda n: f"{COUNTS[n] / 1e6:.1f}M"
own = lambda y, n, circ, extra="": (f"{y}'s recurring EPS of €{eps(Y[y][y]['rec'], y):.2f} is the published recurring net income (€{Y[y][y]['rec']:,.0f}M) over the {m(n)} shares in issue at "
                                    f"year-end, the basis of the earlier years; the release itself prints €{circ}, on {'the shares in circulation' if y < 2019 else 'the average shares in circulation'}{extra}")
IFRS16 = ", and restates 2018's recurring net income to €1,741M for IFRS 16 (€1,729M as first published)"
note("basis", E17, own(2017, N17, "2.96"), "2,53 2,96 17,0%")
note("sika", SK18, "Sika: the case ended on 11 May 2018. Saint-Gobain bought the holding company for CHF 3.22B, sold 6.97% of Sika's capital back to Sika for CHF 2.08B and keeps 10.75%, "
     "for at least two years; it does not take control, so Sika's sales are in no figure", "un prix d’acquisition de 3,22 milliards de francs suisses", "6,97% du capital de Sika AG (Sika) à Sika pour un montant total de 2,08 milliards de francs suisses",
     "une participation de 10,75% dans Sika pour une durée minimale de 2 ans")
note("shares", CAN18, "6M treasury shares were cancelled on 15 June 2018, which leaves 552.6M in issue", "l’annulation de 6 millions d’actions")
note("portfolio", CHN18, "Portfolio: part of the pipe business in China, the Xuzhou site, is being sold", "SAINT-GOBAIN CÈDE UNE PARTIE DE SON ACTIVITÉ CANALISATION EN CHINE")
note("portfolio", TG18, "Portfolio: the Transform & Grow programme of 26 November 2018 plans disposals of at least €3B of sales by the end of 2019, five units in place of the three divisions from 1 January 2019, and more than 100 basis points of operating margin by 2021",
     "Les cessions d’au moins 3 milliards d’euros de chiffre d’affaires avant fin 2019", "Ces cinq entités remplaceront les trois pôles d’activité", "de plus de 100 points de base d’ici 2021")
note("shares", CAN18B, "6.5M more treasury shares were cancelled on 30 November 2018, which leaves 546.6M in issue", "l’annulation de 6 461 449 actions", "546,6 millions d’actions")
note("writedown", E18, "Write-downs of €2.0B in 2018, mainly on distribution in the United Kingdom, pipes, Lapeyre and distribution in Germany, cut reported net income to €420M; the company's recurring "
     "net income (€1,729M) leaves them out, together with the €781M gain on the Sika deal", "le montant des dépréciations atteint 2,0 milliards d’euros", "une plus-value de 781 millions d’euros sur l’opération Sika")
note("basis", E18, own(2018, N18, "3.18"), "2,96 3,18 7,4%")
note("portfolio", DE19, "Portfolio: the distribution business in Germany is to be sold to the Stark group at a value of €335M, under the plan to dispose of more than €3B of sales by the end of 2019",
     "une valeur d’entreprise de 335 millions d’euros", "de plus de 3 milliards d’euros en chiffre d’affaires d’ici fin 2019")
note("shares", CAN19, "6M treasury shares were cancelled on 14 June 2019, which leaves 546.6M in issue", "l’annulation de 6 millions d’actions", "546,6 millions d’actions")
note("basis", IF19, "IFRS 16 on leases applies from 1 January 2019, with 2018 restated: 2018's operating result becomes €3,207M for €3,122M; the last full year's EPS (€3.16) stands on the figures before it",
     "Total Groupe post IFRS 16 1 514 3 207 7,3% 7,7%", "Total Groupe hors IFRS 16 1 469 3 122 7,1% 7,5%")
note("portfolio", CBP19, "Portfolio: Continental Building Products, a North American plasterboard maker with sales of about $510M, is to be bought for about $1.4B (€1.3B) in cash; it is not in any figure yet",
     "for $37.00 per share, in cash, in a transaction valued at approximately $1.4 billion (approximately €1.3 billion)", "2019 revenues of approximately $510 million")
note("shares", CAN19B, "2.2M treasury shares were cancelled on 29 November 2019, which leaves 544.7M in issue", "l’annulation de 2 211 754 actions", "544,7 millions d’actions")
note("asbestos", DB20, "Asbestos: DBMP LLC, the U.S. affiliate that holds the former CertainTeed Corporation's liabilities, filed for Chapter 11 on 23 January 2020, which suspends the claims; the company puts the length of the case at 3 to 8 years",
     "avoir déposé une requête volontaire au titre du chapitre 11", "d’une durée de 3 à 8 ans")
note("portfolio", CBP20, "Portfolio: the purchase of Continental Building Products (about $1.4B) has its approvals and is due to close on 3 February 2020",
     "La clôture de la transaction est prévue le 3 février 2020")
note("portfolio", E19, "Portfolio: Continental Building Products was bought on 3 February 2020 for €1,287M; it is not in the 2019 figures", "finalisée le 3 février 2020 pour une valeur d’entreprise totale de 1 287 millions d’euros")
note("basis", E19, own(2019, N19, "3.53", IFRS16) + "; the release no longer prints cash flow (autofinancement), so the cash measure is EBITDA less net financial expense and tax, for both years", "3,18 3,53 11,0% 3,16", "1 741 1 915 10,0% 1 729")
note("basis", R19, "The history counts 2018 and 2019 under IFRS 16, as the company's restated accounts do: 2018's recurring EPS is €3.19 (€1,741M over the 546.6M shares in issue) and 2019's €3.52; earlier years stand as published")
note("sika", SK20, "Sika: the whole 10.75% holding was sold on 27 May 2020 for CHF 2.56B; the gross gains since May 2018 come to €1.54B, outside recurring net income",
     "representing its full stake of 10.75% of Sika's share capital, for a total of CHF2.56 billion", "gross gains of €1.54 billion since May 2018")
note("shares", CAN20, "9M treasury shares were cancelled on 3 November 2020, which leaves 535.7M in issue", "l’annulation de 9 000 000 d’actions", "535,7 millions d’actions")
note("shares", CAN20B, "3M more treasury shares were cancelled on 30 November 2020, which leaves 532.7M in issue", "l’annulation de 3 000 000 d’actions", "532,7 millions d’actions")
note("portfolio", NL21, "Portfolio: exclusive talks since 4 January 2021 with BME over the sale of the distribution business in the Netherlands (2019 sales of €522M)",
     "être entré en négociations exclusives avec BME", "un chiffre d’affaires de 522 millions d’euros")
note("writedown", E20, "Write-downs and disposal losses of €1,081M in 2020, of which €571M on distribution in the United Kingdom, cut reported net income to €456M; the company's recurring net income (€1,470M) leaves them out",
     "à -1 081 millions d’euros contre -416 millions d’euros en 2019", "la dépréciation des actifs incorporels de la Distribution au Royaume-Uni (pour 571 millions d’euros)")
note("portfolio", E20, "Portfolio: businesses with €3.4B of sales had been sold by the end of 2020, above the first target of the Transform & Grow programme", "Avec 3,4 milliards d’euros de chiffre d’affaires cédé à fin 2020")
note("basis", E20, own(2020, N20, "2.74"), "3,53 2,74 -22,4%")
note("portfolio", CH21, "Portfolio: Chryso, a maker of construction chemicals with sales of about €400M, is to be bought at a value of €1,020M", "La valeur d’entreprise de 1 020 millions d’euros", "un chiffre d’affaires d’environ 400 millions d’euros")
note("shares", CAN21, "5.7M treasury shares were cancelled on 11 June 2021, which leaves 532.6M in issue", "l’annulation de 5 700 000 d’actions", "532,6 millions d’actions")
note("portfolio", CH21B, "Portfolio: the purchase of Chryso (€1,020M) closed on 29 September 2021", "avoir finalisé ce jour l’acquisition de Chryso")
note("portfolio", GCP21, "Portfolio: GCP Applied Technologies, a maker of construction chemicals with sales of about $1.0B, is to be bought for about $2.3B (€2.0B); closing is expected by the end of 2022 and it is in no figure",
     "une valeur d’entreprise d’environ 2,3 milliards de dollars (soit environ 2,0 milliards d’euros)", "elle devrait avoir lieu d’ici fin 2022", "environ 1,0 milliard de dollars de chiffre d’affaires")
quote(UK21, "SAINT-GOBAIN SORT DE LA DISTRIBUTION SPÉCIALISÉE EN PLOMBERIE, SANITAIRE ET CHAUFFAGE")
note("portfolio", UK21, "Portfolio: the last four plumbing and heating chains in the United Kingdom are being sold; GCP Applied Technologies, a maker of construction chemicals, is to be bought for about $2.3B, closing expected by the end of 2022")
F["notes"][len(BASE["notes"]):] = sorted(F["notes"][len(BASE["notes"]):], key=lambda n: n["published"])

# ══════════════════════════════════════════════════════════════════
# 5. The closes as traded against the prices the documents print (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB, PBS = {}, {2017: R17, 2018: R19, 2019: R19, 2020: R20}
for y, v in ((2017, (52.400, 43.395, 45.980)), (2018, (48.600, 27.985, 29.165)), (2019, (39.565, 28.275, 36.500)), (2020, (40.800, 16.408, 37.500))):
    quote(PBS[y], f"{y} " + " ".join(f"{x:.3f}".replace(".", ",") for x in v))
    d = [x for x in DAYS if x[:4] == str(y)]
    have = (max(PX[x][0] for x in d), min(PX[x][1] for x in d), PX[d[-1]][2])
    PB[str(y)] = list(v[:2])
    assert all(abs(a - b) < 0.006 for a, b in zip(have, v)), (y, have, v)
assert not [v for v in _c["events"]["splits"].values() if _day(v["date"]) > "2003-01-01"], "a factor with no encoding yet"

assert all(FIRST <= x["published"] <= CUT for k in LISTS for x in F[k][len(BASE[k]):]), "a fact outside the range"
for k in LISTS:
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
assert {k: v for k, v in F["sources"].items() if int(k[2:]) <= BASE_SOURCES} == BASE["sources"]
F["_doc_2018_2021"] = ("2018-2021 appended by retro/generators/sgo/gen_sgo_2018.py from the French registers, three copies of 2018 on other sites and one release "
                       "on London's news service (retro/README.md, 'SGO 2018-2021'). Method r2. Do not edit by hand.")
F["price_basis_2018_2021"] = {"yahoo_symbol": "SGO.PA", "yearly_high_low": PB, "sources": {str(y): SID[f] for y, f in PBS.items()},
                              "note": "each year's high and low on Euronext Paris as the annual documents print them; Yahoo's match to the cent, and its last closes too"}
F["one_off_tests_2018_2021"] = TESTS
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_sgo_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "new prints", len(F["history_vintages"]) - len(BASE["history_vintages"]), "new vintages", len(F["sources"]) - BASE_SOURCES, "sources", n, "strings")
