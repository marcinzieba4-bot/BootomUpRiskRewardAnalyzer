#!/usr/bin/env python3
"""
Extend retro/facts/SGO.json (Compagnie de Saint-Gobain, Euronext Paris: SGO) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from the company's releases, share-count notices and annual documents.

    python3 retro/generators/sgo/fetch_sgo.py DIR
    python3 -I retro/generators/sgo/gen_sgo.py DIR                 # the 2008-2009 sheet, then the three later ranges: the base here
    python3 -I retro/generators/sgo/gen_sgo_2010.py DIR
    python3 -I retro/generators/sgo/gen_sgo_2014.py DIR
    python3 -I retro/generators/sgo/gen_sgo_2018.py DIR
    python3 -I retro/generators/sgo/gen_sgo_2022.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_sgo_2022.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2021 sheet): this script only appends, with the encodings of
gen_sgo_2018.py. New here: an objective can be an operating margin range for the year (margin_pct, 2023 only: method r2's guided step); and
from the 2024 results the company also leaves the amortisation of acquired intangibles, acquisition costs and hyperinflation out of its
recurring net income, with 2023 restated and the net effect stated for both years.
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
from fetch_sgo import URLS, XHTML  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2022-01-01", "2026-12-18", 157
BASE_SHA = "8d06af024c367ee58f5f8bbbdea41e0e4a967e156f4562b3ad5325db701ac284"
CHECKLIST = {}
_c = retro_tool.chart("SGO.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)

# ── the base: the 2008-2021 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2022_2026", "price_basis_2022_2026", "one_off_tests_2022_2026")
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


def pcts(f, label, nth=0, after=None):
    """the row's percentages: reported, on comparable structure (or in local currency), like for like, then other columns"""
    return [num(x) for x in re.findall(r"[+\-]\s?\d+,\d+(?=\s?%)", line(f, label, nth, after))]


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)


PARIS = ZoneInfo("Europe/Paris")
INFO, AMF = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/"
SID, PUB, USED = {}, {}, {}
SG = iter(range(BASE_SOURCES + 1, 300))


def add(f, pub, used, filed, title, url, supports):
    sid = f"SG{next(SG)}"
    F["sources"][sid] = {"published": pub, "filed": filed, "title": title, "url": url, "supports": supports, "file": f + ".txt",
                         "document_url": URLS.get(f) or XHTML[f]}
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


def dated(f, title, supports, day, dateline, prev, words, late, url=INFO):
    """A release the register received late: it counts from its dateline, a day the release before it announced as 'après bourse' (after
    the close), so it is used from the next trading day."""
    quote(f, dateline)
    quote(prev, words)
    return add(f, day, next(d for d in DAYS if d > day), f"dated {day}, announced beforehand for after the close, so used from the next trading day ({late})",
               title, url, supports)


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
N21 = count("FCECO061485_20220106", "31 December 2021", 524017595, "2022-01-06T16:41")
E21 = source("FCECO062352_20220224", "Saint-Gobain 2021 results release", "2021 figures, sales by segment, dividend, 2022 objective", "2022-02-24T16:53")
R21 = source("2022-013200", "Saint-Gobain document d'enregistrement universel 2021 (AMF D.22-0132)", "2021 and 2020 figures, share prices, cyclical markets, online trade, electric vehicles", "2022-03-22T18:25", True)
C0322 = count("FCECO066686_20220406", "31 March 2022", 524017595, "2022-04-06T15:58")
S122 = source("FCECO067056_20220428", "Saint-Gobain first-quarter 2022 sales release", "Q1 2022 sales, 2022 objective", "2022-04-28T15:49")
KY22 = source("FCECO067422_20220531", "Saint-Gobain release on the agreement to acquire Kaycan", "terms of the purchase", "2022-05-31T16:17")
TU22 = source("FCECO067437_20220602", "Saint-Gobain release on the first-half 2022 operating result", "a record first-half operating result expected", "2022-06-02T06:01")
CAN22 = source("FCECO067535_20220610", "Saint-Gobain release on the cancellation of 8.9 million shares", "520 million shares in issue", "2022-06-10T16:02")
C0622 = count("FCECO067812_20220707", "30 June 2022", 520062038, "2022-07-07T06:05")
H122 = source("FCECO068056_20220727", "Saint-Gobain first-half 2022 results release", "H1 2022 figures, sales by quarter, 2022 objective", "2022-07-27T16:02")
KY22B = source("FCECO068161_20220801", "Saint-Gobain release on the completed purchase of Kaycan", "the purchase closed on 29 July 2022", "2022-08-01T06:03")
GCP22 = source("FCECO068569_20220922", "Saint-Gobain release on the approvals for GCP Applied Technologies", "closing due on 27 September 2022", "2022-09-22T06:26")
C0922 = count("FCECO068886_20221010", "30 September 2022", 520062038, "2022-10-10T15:55")
S922 = source("FCECO069068_20221027", "Saint-Gobain third-quarter 2022 sales release", "Q3 2022 sales, 2022 objective", "2022-10-27T15:43")
UK22 = source("FCECO069465_20221212", "Saint-Gobain release on the sale of its distribution business in the United Kingdom", "terms of the sale", "2022-12-12T07:30")
C0123 = count("FCECO070019_20230206", "31 January 2023", 515781821, "2023-02-06T22:17")
E22 = source("FCECO070208_20230223", "Saint-Gobain 2022 results release", "2022 figures, sales by segment, dividend, 2023 margin objective", "2023-02-23T17:00")
UK23 = source("FCECO070256_20230301", "Saint-Gobain release on the completed sale of its distribution business in the United Kingdom", "the sale closed", "2023-03-01T07:00")
R22 = source("2023-013500", "Saint-Gobain document d'enregistrement universel 2022 (AMF D.23-0135)", "2022 and 2021 figures, share prices, economic conditions, online trade, electric vehicles", "2023-03-22T17:42", True)
C0323 = count("FCECO070714_20230411", "31 March 2023", 515791016, "2023-04-11T16:08")
S123 = dated("FCECO070939_20230427", "Saint-Gobain first-quarter 2023 sales release", "Q1 2023 sales, 2023 margin objective", "2023-04-27", "27 avril 2023 à 17h45",
             E22, "Chiffre d’affaires du premier trimestre 2023 : jeudi 27 avril 2023, après bourse", "deposited on the register the morning after")
TU23 = source("FCECO071386_20230608", "Saint-Gobain release on the first-half 2023 operating margin", "a double-digit first-half margin expected", "2023-06-08T06:00")
BPC23 = source("FCECO071447_20230612", "Saint-Gobain release on the agreement to acquire Building Products of Canada", "terms of the purchase", "2023-06-12T16:00")
C0623 = count("FCECO071679_20230705", "30 June 2023", 513954350, "2023-07-05T21:22")
H123 = source("FCECO071930_20230726", "Saint-Gobain first-half 2023 results release", "H1 2023 figures, sales by quarter, 2023 objective raised", "2023-07-26T16:03")
BPC23B = source("FCECO072182_20230821", "Saint-Gobain release on the approval for Building Products of Canada", "closing due on 1 September 2023", "2023-08-21T06:14")
C0923 = count("FCECO072655_20231010", "30 September 2023", 513996316, "2023-10-09T22:13")
CAN23 = source("FCECO072661_20231010", "Saint-Gobain release on the cancellation of 7.6 million shares", "506 million shares in issue", "2023-10-10T16:01")
S923 = source("FCECO072833_20231026", "Saint-Gobain nine-month 2023 sales release", "nine-month and Q3 2023 sales, 2023 objective", "2023-10-26T16:07")
N23 = count("FCECO073406_20240105", "31 December 2023", 506438012, "2024-01-05T17:44")
CSR24 = source("FCECO073820_20240221", "Saint-Gobain release on its approach to CSR Limited", "an indicative offer in Australia", "2024-02-21T08:54")
CSR24B = source("FCECO073860_20240226", "Saint-Gobain release on the agreement to acquire CSR Limited", "terms of the purchase", "2024-02-26T06:02")
E23 = dated("FCECO073926_20240229", "Saint-Gobain 2023 results release", "2023 figures, sales by segment, dividend, 2024 objective", "2024-02-29", "29 février 2024 à 18h00",
            S923, "Résultats 2023 : 29 février 2024, après bourse", "the English text reached the register at 18:01 that day, the French one in July 2024")
R23 = source("2024-010000", "Saint-Gobain document d'enregistrement universel 2023 (AMF D.24-0100)", "2023 and 2022 figures, share prices, economic conditions, electric vehicles", "2024-03-12T17:52", True)
BA24 = source("FCECO074288_20240403", "Saint-Gobain release on the agreement to acquire the Bailey group", "terms of the purchase", "2024-04-03T16:01")
C0324 = count("FCECO074336_20240405", "31 March 2024", 506453012, "2024-04-05T16:12")
S124 = source("FCECO074571_20240425", "Saint-Gobain first-quarter 2024 sales release", "Q1 2024 sales, 2024 objective", "2024-04-25T15:57")
BA24B = source("FCECO074996_20240603", "Saint-Gobain release on the completed purchase of the Bailey group", "the purchase closed", "2024-06-03T16:02")
FO24 = source("FCECO075253_20240627", "Saint-Gobain release on the agreement to acquire FOSROC", "terms of the purchase", "2024-06-27T05:00")
C0624 = count("FCECO075396_20240708", "30 June 2024", 504005802, "2024-07-08T06:26")
CSR24C = source("FCECO075429_20240709", "Saint-Gobain release on the completed purchase of CSR Limited", "the purchase closed", "2024-07-09T06:00")
H124 = dated("FCECO075630_20240725", "Saint-Gobain first-half 2024 results release", "H1 2024 figures, sales by quarter, 2024 objective", "2024-07-25", "25 juillet 2024 à 18h00",
             S124, "Résultats du premier semestre 2024 : jeudi 25 juillet 2024, après bourse", "deposited on the register the morning after; the half-year report was there that evening")
OV24 = source("FCECO075836_20240815", "Saint-Gobain release on the agreement to acquire OVNIVER Group", "terms of the purchase", "2024-08-15T17:00")
C0924 = count("FCECO076265_20241004", "30 September 2024", 504005802, "2024-10-04T16:28")
S924 = source("FCECO076468_20241029", "Saint-Gobain nine-month 2024 sales release", "nine-month and Q3 2024 sales, 2024 objective", "2024-10-29T17:00")
CAN24 = source("FCECO076804_20241203", "Saint-Gobain release on the cancellation of 5 million shares", "499 million shares in issue", "2024-12-03T16:47")
N24 = count("FCECO077115_20250108", "31 December 2024", 499050774, "2025-01-08T18:06")
OV25 = source("FCECO077208_20250115", "Saint-Gobain release on the completed purchase of OVNIVER Group", "the purchase closed", "2025-01-15T17:10")
FO25 = source("FCECO077433_20250210", "Saint-Gobain release on the completed purchase of FOSROC", "the purchase closed", "2025-02-10T07:03")
E24 = source("FCECO077639_20250227", "Saint-Gobain 2024 results release", "2024 figures, 2023 recurring net income restated, sales by segment, dividend, 2025 objective", "2025-02-27T17:15")
R24 = source("2025-008700", "Saint-Gobain document d'enregistrement universel 2024 (AMF D.25-0087)", "2024 and restated 2023 figures, share prices, economic conditions, electric vehicles", "2025-03-12T15:26", True)
C0325 = count("FCECO078074_20250404", "31 March 2025", 499054076, "2025-04-04T16:14")
S125 = source("FCECO078285_20250424", "Saint-Gobain first-quarter 2025 sales release", "Q1 2025 sales, 2025 objective", "2025-04-24T15:59")
C0625 = count("FCECO079004_20250704", "30 June 2025", 499063699, "2025-07-04T15:52")
H125 = dated("FCECO079351_20250731", "Saint-Gobain first-half 2025 results release", "H1 2025 figures, H1 2024 restated, sales by quarter, 2025 objective", "2025-07-31", "31 juillet 2025 à 18h00",
             S125, "Résultats du premier semestre 2025 : jeudi 31 juillet 2025, après bourse", "deposited on the register on 5 August; the half-year report was there that evening")
quote(H125, "6 octobre 2025")
quote("FCECO079860_20251006", "6 octobre 2025 à 8h00")
LG25 = add("FCECO079860_20251006", "2025-10-06", "2025-10-06", "dated 2025-10-06 08:00 Paris time, before the open, a day announced beforehand (deposited on the register the day after)",
           "Saint-Gobain release on its investor day and the Lead & Grow plan", INFO, "2025 objective repeated, multi-year ranges for 2026-2030")
C0925 = count("FCECO079915_20251010", "30 September 2025", 499067417, "2025-10-10T15:54")
S925 = source("FCECO080081_20251030", "Saint-Gobain nine-month 2025 sales release", "nine-month and Q3 2025 sales, 2025 objective", "2025-10-30T17:00")
CAN25 = source("FCECO080426_20251208", "Saint-Gobain release on the cancellation of 4.2 million shares", "495 million shares in issue", "2025-12-08T07:29")
N25 = count("FCECO080618_20260107", "31 December 2025", 494824319, "2026-01-07T17:13")
E25 = source("FCECO081080_20260226", "Saint-Gobain 2025 results release", "2025 figures, sales by region, dividend, 2026 objective", "2026-02-26T17:01")
R25 = source("2026-007700", "Saint-Gobain document d'enregistrement universel 2025 (AMF D.26-0077)", "2025 and 2024 figures, share prices, economic conditions, electric vehicles", "2026-03-11T16:47", True)
C0326 = count("FCECO081466_20260403", "31 March 2026", 494825319, "2026-04-03T11:30")
S126 = dated("FCECO081717_20260423", "Saint-Gobain first-quarter 2026 sales release", "Q1 2026 sales, 2026 objective", "2026-04-23", "23 avril 2026 à 18h00",
             E25, "Chiffre d’affaires du premier trimestre 2026 : jeudi 23 avril 2026, après bourse", "deposited on the register on 6 May")
DA26 = source("FCECO082280_20260615", "Saint-Gobain release on the sale of its Dahl distribution business in Sweden, Norway and Denmark", "terms of the sale", "2026-06-15T06:01")
C0626 = count("FCECO082488_20260703", "30 June 2026", 494834019, "2026-07-03T16:43")
XY26 = source("FCECO082522_20260706", "Saint-Gobain release on the agreement to acquire Xypex", "terms of the purchase", "2026-07-06T16:01")
H126 = dated("FCECO082847_20260730", "Saint-Gobain first-half 2026 results release", "H1 2026 figures, sales by quarter, 2026 objective", "2026-07-30", "30 juillet 2026 à 18h00",
             S126, "Résultats du premier semestre 2026 : jeudi 30 juillet 2026, après bourse", "the English text reached the register at 18:03 that day, the French one the morning after")
C0926 = count("FCECO083372_20261006", "30 September 2026", 494834019, "2026-10-06T16:40")
S926 = source("FCECO083570_20261027", "Saint-Gobain third-quarter 2026 sales release", "nine-month and Q3 2026 sales, 2026 objective", "2026-10-27T16:01")
quote("FCECO083634_20261102", "2 novembre 2026")
DA26B = source("FCECO083634_20261102", "Saint-Gobain release on the completed sale of its Dahl distribution business", "the sale closed on 2 November 2026 (the register's day stands: the release is dated a month earlier)", "2026-12-02T21:30")
NO26 = source("FCECO083983_20261210", "Saint-Gobain release on the sale of its distribution of building materials in Norway, Sweden and the Baltic countries", "terms of the sale", "2026-12-10T07:00")
assert [v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF] == sorted(
    v["published"] for v in F["sources"].values() if v["published"] >= FIRST and v["url"] != AMF)
for f, n in (("FCECO066285_20220322", "D.22-0132"), ("FCECO070474_20230322", "D.23-0135"), ("FCECO074053_20240312", "D.24-0100"),
             ("FCECO077779_20250312", "D.25-0087"), ("FCECO081218_20260311", "D.26-0077")):
    quote(f, n)
for f, s in (("FCECO073927_20240229", "February 29, 2024 6:00pm"), ("FCECO082848_20260730", "July 30, 2026"),
             ("FCECO075636_20240725", "25 juillet 2024"), ("FCECO079360_20250731", "31 juillet 2025")):
    quote(f, s)                                    # on the register that evening
EN = {f: norm(text(f)).replace(",", "") for f in ("FCECO073927_20240229", "FCECO082848_20260730")}
assert all(re.search(rf"{a} {b}\b", EN[f]) for f, a, b in (("FCECO073927_20240229", 51197, 47944), ("FCECO073927_20240229", 5337, 5251), ("FCECO073927_20240229", 3335, 3242),
                                                          ("FCECO082848_20260730", 23852, 23595), ("FCECO082848_20260730", 1797, 1684)))

# ══════════════════════════════════════════════════════════════════
# 2. Annual figures of the results releases (prior year as restated, year), with the share counts at year-end
# ══════════════════════════════════════════════════════════════════
A = "['’]"
SALES = rf"Chiffre d{A}affaires et produits accessoires"
REL = {2021: E21, 2022: E22, 2023: E23, 2024: E24, 2025: E25}
DOCS = {2021: R21, 2022: R22, 2023: R23, 2024: R24, 2025: R25}
DOCNAME = {y: f"document d'enregistrement universel {y}" for y in DOCS}
YE = {2021: N21, 2022: C0123, 2023: N23, 2024: N24, 2025: N25}      # the notice at 31 December 2022 is on no register: January's (12,739 shares more)
AFTER = r"^\s*" + SALES
OP, REC = rf"Résultat d{A}exploitation(?: \(RE\))?", r"Résultat net courant ?[12]?"


def cash(f, k=0):
    """EBITDA less net financial expense and income tax, from the release's own cash table"""
    e, i, t = (row(f, rx, 0, AFTER, k + 2)[k:k + 2] for rx in ("EBITDA", "Résultat financier", "Impôts sur les résultats"))
    return [a + b + c for a, b, c in zip(e, i, t)]


def year(f, last):
    k = 1 if last == 2021 else 0                   # the 2021 table prints 2019, 2020 and 2021
    g = lambda rx, after=AFTER: row(f, rx, 0, after, k + 2)[k:k + 2]
    ni = r"^\s*Résultat net de l" + A + r"ensemble consolidé part du"
    o = {"sales": g(SALES), "op": g(OP), "operating": g("Résultat opérationnel"), "fin": g("Résultat financier"), "tax": g("Impôts sur les résultats"), "cf": cash(f, k),
         "capex": [-x for x in g("Investissements industriels ?3?")], "net_debt": g(rf"Endettement net de l{A}ensemble consolidé"),
         "ni": g("", ni) if last == 2021 else g(rf"Résultat net de l{A}ensemble consolidé part du Groupe"), "rec": g(REC)}
    return {yy: {k: v[i] for k, v in o.items()} for i, yy in enumerate((last - 1, last))}


Y = {fy: year(f, fy) for fy, f in REL.items()}
assert [Y[y][y]["rec"] for y in Y] == [2815, 3335, 3242, 3474, 3309] and [Y[y][y]["ni"] for y in Y] == [2521, 3003, 2669, 2844, 2883]
assert Y[2021][2020]["rec"] == 1470 and Y[2024][2023]["rec"] == 3416
for y in (2022, 2023, 2024, 2025):                 # the only figure restated is 2023's recurring net income, for the new definition
    assert {k for k in Y[y][y] if Y[y][y - 1][k] != Y[y - 1][y - 1][k]} == ({"rec"} if y == 2024 else set()), y
# the definition of recurring net income from the 2024 results, and its net effect on both years as the release states it
quote(E24, "amortissements des actifs incorporels liés aux PPA, frais d'acquisitions IFRS 3 et autres éléments non courants")
quote(E24, "l'impact ressort à -227 millions d'euros en 2024, contre -174 millions en 2023")
quote(H125, "l'impact ressort à -132 millions d'euros au S1 2025, contre -114 millions au S1 2024")
quote(R24, "RÉSULTAT NET COURANT (PART DU GROUPE) 3 474 3 242 (174) 3 416")
OLD = {2023: Y[2024][2023]["rec"] - 174, 2024: Y[2024][2024]["rec"] - 227}      # on the definition used to the first half of 2024
assert OLD[2023] == Y[2023][2023]["rec"] and OLD[2024] == 3247
COUNT = {y: COUNTS[f] / 1e6 for y, f in YE.items()}
eps = lambda m, y: round(m / COUNT[y] + 1e-9, 2)
V20 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY20")
yr = lambda y, r: {"sales": r["sales"], "eps": eps(r["rec"], y), "eps_rep": eps(r["ni"], y), "shares": round(COUNT[y], 1)}
H = {2020: {int(y): {"sales": round(V20["revenue_eur_b"][y] * 1000), "eps": V20["eps_normalized"][y], "eps_rep": V20["eps_reported"][y],
                     "shares": V20["shares_m"][y]} for y in V20["eps_normalized"]}}
for y in REL:
    H[y] = {**{k: v for k, v in H[y - 1].items() if k > y - 10}, **({y - 1: yr(y - 1, Y[y][y - 1])} if y > 2021 else {}), y: yr(y, Y[y][y])}
assert [H[y][y]["eps"] for y in H] == [2.76, 5.37, 6.47, 6.4, 6.96, 6.69] and H[2024][2023]["eps"] == 6.75
for f, s in ((R21, "524 017 595"), (R22, "515 769 082"), (R23, "506 438 012"), (R24, "499 050 774"), (R25, "494 824 319")):
    quote(f, s)                                    # each document repeats its year-end count
assert round(Y[2022][2022]["rec"] / 515.769082, 2) == 6.47
for f, s in ((R21, r"2 ?815 M€"), (R22, r"3 ?335 ?millions"), (R23, r"3 ?242 ?millions"), (R24, r"3 ?474 ?millions"), (R25, r"3 ?309 ?millions")):
    assert re.search(r"(?i)résultat net courant.{0,160}?" + s, norm(text(f))), (f, s)

TESTS = {str(y): {"published": PUB[f], "source": SID[f], "eps_recurring": eps(Y[y][y]["rec"], y), "eps_reported": eps(Y[y][y]["ni"], y),
                  "reported_under_half": Y[y][y]["ni"] < Y[y][y]["rec"] / 2, "reported_over_double": Y[y][y]["ni"] > 2 * Y[y][y]["rec"]}
         for y, f in REL.items()}
assert not any(t["reported_under_half"] or t["reported_over_double"] for t in TESTS.values())

SEGMENTS = [("High Performance Solutions", "Solutions de Haute Performance"), ("Northern Europe", "Europe du Nord"),
            ("Southern Europe, Middle East and Africa", r"Europe du Sud(?: -|,) MO & Afrique"), ("Americas", "Amériques"), ("Asia-Pacific", "Asie-Pacifique")]
GROUPS = {}
for fy, f in REL.items():                          # from the 2025 results the four regions only: the first unit is shared out among them
    a = rf"^\s*I\. CHIFFRE D{A}AFFAIRES"
    k = 2 if fy == 2021 else 1
    v = [[en, row(f, rx, 0, a, k + 1)[k] / 1000, pcts(f, rx, 0, a)[2]] for en, rx in (SEGMENTS if fy < 2025 else SEGMENTS[1:])]
    elim = row(f, "Ventes internes et divers", 0, a, k + 1)[k]
    assert abs(Y[fy][fy]["sales"] - sum(x[1] for x in v) * 1000 - elim) <= 1.5, (fy, "segments", v, elim)
    GROUPS[fy] = v

# ── the documents' own words on the themes and on the cycle ──
READS = []
OFFER = "the group's own brands sell online too"
for y, f in DOCS.items():
    t, p = norm(text(f)), {"published": PUB[f], "source": SID[f]}
    assert not re.search(r"(?i)informatique en nuage|infonuagique", t) and re.search(r"(?i)cloud", t), f
    assert not re.search(r"(?i)\bstreaming|télévision par câble|chaînes de télévision", t), f
    assert not re.search(r"(?i)réserves (?:prouvées|de pétrole|de gaz|de charbon)|raffinage de pétrole|mines? de charbon", t), f
    assert not re.search(r"(?i)crypto|blockchain|chaîne de blocs|bitcoin", t), f
    assert not re.search(r"(?i)obésité|GLP-?1|sémaglutide|agroalimentaire.{0,40}(?:médicament|recul)", t), f
    READS.append({"theme": "CLOUD", **p, "applies": False, "text": f"the {DOCNAME[y]} names the cloud only as a tool of the Group's own information systems",
                  "searched": "cloud, informatique en nuage, infonuagique, nuage"})
    e = {"theme": "ECOMMERCE", **p, "searched": "e-commerce, commerce en ligne, commerce électronique, barrières à l’entrée, intermédiations", "doc": DOCNAME[y], "offering": OFFER}
    trend = "la tendance de fond d’expansion constante du commerce électronique"
    if y < 2023:
        quote(f, "Dans la distribution, " + trend)
        quote(f, "de saint-gobain en termes de commerce électronique".replace("saint-gobain", "Saint-Gobain" if y == 2021 else "Saint‑Gobain"))
        e.update(applies=True, text=f"the {DOCNAME[y]} names the constant expansion of electronic commerce in distribution", quote=trend,
                 translation="[in distribution,] the underlying trend of constant expansion of electronic commerce; the passage adds that the pandemic sped it up",
                 factor="the constant expansion of electronic commerce")
    else:
        assert not re.search(r"(?i)tendance de fond d.expansion constante du commerce|barrières à l.entrée|équilibres concurrentiels|nouvelles intermédiations", t), f
        e.update(applies=False, text=f"the {DOCNAME[y]} no longer names online trade as a threat to building distribution")
    READS.append(e)
    READS.append({"theme": "STREAMING", **p, "applies": False, "text": "STREAMING is scoped to television networks and pay-TV", "searched": "streaming, télévision par câble, chaînes de télévision"})
    READS.append({"theme": "ENERGY_TRANSITION", **p, "applies": False, "text": "ENERGY_TRANSITION is scoped to oil, gas and coal reserves and refining",
                  "searched": "réserves prouvées, de pétrole, de gaz, de charbon, raffinage, mines de charbon"})
    quote(f, {2021: "marché des vitrages pour les véhicules électriques", 2022: "numéro 1 du marché des vitrages pour les véhicules électriques",
              2023: "du marché des vitrages pour les véhicules électriques", 2024: "Le segment des véhicules électriques, sur lequel Saint‑Gobain détient des positions de leader",
              2025: "développent des produits spécifiques aux véhicules électriques"}[y])
    READS.append({"theme": "EV", **p, "applies": False,
                  "text": f"EV is scoped to combustion powertrains, their parts suppliers and fuel retail, and the {DOCNAME[y]} names electric vehicles only as customers for the Group's glazing and materials",
                  "searched": "véhicule électrique, voiture électrique, électromobilité, mobilité électrique"})
    READS.append({"theme": "CRYPTO", **p, "applies": False, "text": "CRYPTO is scoped to payments, banks and exchanges", "searched": "crypto, blockchain, chaîne de blocs, bitcoin"})
    assert re.search(r"(?i)intelligence artificielle", t), f
    READS.append({"theme": "GENAI", **p, "applies": False,
                  "text": f"GENAI is scoped to software, IT services, information and search, and the {DOCNAME[y]} names artificial intelligence only as "
                  + ("a tool of the Group's own plants and sales teams" if y < 2025 else "a tool of the Group's own plants, research and sales teams, and data centres as buildings to supply"),
                  "searched": "intelligence artificielle, IA, IA générative, ChatGPT"})
    READS.append({"theme": "GLP1", **p, "applies": False, "text": "GLP1 is scoped to food, drinks and medical devices", "searched": "obésité, GLP-1, sémaglutide"})
F["theme_reads"] += READS
CYC = {2021: ("La plupart des marchés sur lesquels le Groupe est présent sont cycliques", "most of the markets in which the Group is present are cyclical"),
       2022: ("Les résultats du Groupe sont dès lors sensibles aux conditions macro-économiques", "the Group's results are therefore sensitive to macroeconomic conditions, the paragraph "
              "tying them to investment in construction")}
CYC |= {2023: CYC[2022], 2024: CYC[2022], 2025: (CYC[2022][0].replace("macro-é", "macroé"), CYC[2022][1])}
for y, f in DOCS.items():
    quote(f, CYC[y][0])

DIV = {2021: (1.63, "de distribuer en espèces un dividende en hausse de +23% à 1,63 euro par action"), 2022: (2.00, "de distribuer en espèces un dividende en hausse de +23% à 2,00 euros par action"),
       2023: (2.10, "la distribution en espèces d’un dividende en hausse de +5% à 2,10 euros par action"), 2024: (2.20, "la distribution en espèces d’un dividende en hausse de +5% à 2,20 euros par action"),
       2025: (2.30, "la distribution en espèces d’un dividende en hausse de +4,5% à 2,30 euros par action")}
PACK = "the years from 2014 without the packaging division sold in October 2015"
RESTATED = {2021: "2012 restated for IAS 19, 2013 for IFRS 10 and 11, " + PACK, 2022: "2013 restated for IFRS 10 and 11, " + PACK, 2023: PACK, 2024: PACK.replace("the years from 2014", "2015"), 2025: ""}
NEWDEF = ("; from 2023 also excluding the amortisation of acquired intangibles, acquisition costs and hyperinflation, the company's definition since its 2024 results")
for y, f in DOCS.items():
    e, r, b, h = REL[y], Y[y][y], Y[y][y - 1], H[y]
    ys, l = [str(x) for x in range(y - 9, y + 1)], f"FY{y % 100:02d}"
    assert [int(x) for x in ys] == sorted(h)
    F["history_vintages"].append({
        "published": PUB[f], "sources": [SID[f], SID[e]] + V20["sources"][2:] + [SID[YE[k]] for k in range(2021, y + 1)],
        "company": "Compagnie de Saint-Gobain", "exchange": "Euronext Paris", "listed_symbol": "SGO", "fy_label": l, "business_line": V20["business_line"],
        "eps_normalized": {k: h[int(k)]["eps"] for k in ys}, "eps_reported": {k: h[int(k)]["eps_rep"] for k in ys},
        "revenue_eur_b": {k: h[int(k)]["sales"] / 1000 for k in ys}, "revenue_label": "sales (chiffre d'affaires et produits accessoires)",
        "shares_m": {k: h[int(k)]["shares"] for k in ys}, "shares_note": V20["shares_note"] if y == 2021 else "the company's own count", "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(r["op"] / r["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating result €{r['op']:,.0f}M / sales €{r['sales']:,.0f}M",
        "prev_fy_rec_margin": round(r["rec"] / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], b["sales"]),
        "prev_fy_op_growth": pct(r["op"], b["op"]), "prev_fy_rec_growth": pct(r["rec"], b["rec"]),
        "tax_rate": round(-r["tax"] / (r["operating"] + r["fin"]), 4),
        "tax_note": f"{l} income tax €{-r['tax']:,.0f}M / (operating income €{r['operating']:,.0f}M less net financial expense €{-r['fin']:,.0f}M)",
        "fcf_label": l, "cf_b": r["cf"] / 1000, "fcf_b": round((r["cf"] - r["capex"]) / 1000, 3), "net_debt_b": r["net_debt"] / 1000,
        "dividend_annual": DIV[y][0], "dividend_note": f"the dividend for {y} ({y} results release)",
        "groups": GROUPS[y], "groups_basis": f"{l} sales by {'segment' if y < 2025 else 'region'} before internal sales, growth at comparable structure and exchange rates",
        "kind": "CYCLICAL", "why": f"'{CYC[y][0]}' (translation: {CYC[y][1]}; {DOCNAME[y]}, risk factors)", "pe_window_start": f"{y - 9}-01-01",
        "normalization": ("the company's recurring net income over the shares in issue at year-end, excluding only results on disposals, asset "
                          "write-downs and significant non-recurring provisions, and from 2018 the result on Sika; restructuring and asbestos costs stay in; "
                          + ("2012 as the ten-year table of the document de référence 2013 prints it, from 2013 " if y == 2021 else "") + "computed on the company's share counts; IFRS throughout"
                          + (f"; {RESTATED[y]}" if RESTATED[y] else "") + "; the years from 2018 under IFRS 16" + (NEWDEF if y > 2023 else ""))})

# ══════════════════════════════════════════════════════════════════
# 3. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════
HALF = {p["half"]: p["raw"]["half"] for p in BASE["prints"]}
HREL = {2022: H122, 2023: H123, 2024: H124, 2025: H125, 2026: H126}
for y, f in HREL.items():
    g = lambda rx: row(f, rx, 0, AFTER)[:2][::-1]
    h = HALF[f"H1 {y}"] = {"sales": g(SALES), "op": g(OP), "rec": g(REC), "cf": cash(f)[::-1]}
    b = HALF[f"H1 {y - 1}"]
    assert all((h[x][1] == b[x][0]) == ((x, y) != ("rec", 2025)) for x in h), (y, h, b)      # H1 2024's recurring net income restated in 2025
assert HALF["H1 2025"]["rec"] == [1797, 1820] and HALF["H1 2024"]["rec"] == [1706, 1821] and 1820 - 114 == 1706
for y in REL:                                      # the second half is the year less its first half, both columns on one basis
    h, full = HALF[f"H1 {y}"], {k: [Y[y][y][k], Y[y][y - 1][k]] for k in ("sales", "op", "rec", "cf")}
    if y == 2024:                                  # no release out by then gives the first half on the new definition: the second half stays on the former one
        full["rec"] = [OLD[2024], OLD[2023]]
    HALF[f"H2 {y}"] = {k: [full[k][0] - h[k][0], full[k][1] - h[k][1]] for k in h}
assert HALF["H2 2024"]["rec"] == [1541, 1421] and HALF["H2 2025"]["rec"] == [1512, 1654]
for f, h, s in ((E21, "H2 2021", "1 752 2 028 2 131"), (E22, "H2 2022", "2 131 2 546"), (E23, "H2 2023", "2 546 2 438"), (E24, "H2 2024", "2 438 2 553"), (E25, "H2 2025", "2 553 2 490")):
    quote(f, "Total Groupe " + s)                  # the release prints the half's operating result
    assert [num(x) for x in re.findall(r"\d \d{3}", s)][-2:][::-1] == HALF[h]["op"], (h, HALF[h])

# the quarter's own row: the group total, reported growth, growth on comparable structure, like-for-like growth (from the second quarter of
# 2025 reported, in local currency, like-for-like, then the effects of exchange rates and of scope)
QROW = {"Q4 2021": (E21, "Total Groupe 10 102 10 237 11 227 +9,7% +13,2% +10,8% +18,2%"), "Q1 2022": (S122, "Total Groupe 10 379 12 007 +15,7% +19,0% +16,4%"),
        "Q2 2022": (H122, "Total Groupe 11 752 13 474 +14,7% +17,7% +13,8%"), "Q3 2022": (S922, "Total Groupe 10 802 12 921 +19,6% +18,8% +13,4%"),
        "Q4 2022": (E22, "Total Groupe 11 227 12 795 +14,0% +12,2% +9,8%"), "Q1 2023": (S123, "Total Groupe 12 007 12 406 +3,3% +4,2% +4,7%"),
        "Q2 2023": (H123, "Total Groupe 13 474 12 548 -6,9% -3,4% -1,1%"), "Q3 2023": (S923, "Total Groupe 12 921 11 566 -10,5% -7,0% -3,1%"),
        "Q4 2023": (E23, "Total Groupe 12 795 11 424 -10,7% -6,1% -3,7%"), "Q1 2024": (S124, "Total Groupe 12 406 11 356 -8,5% -6,3% -5,8%"),
        "Q2 2024": (H124, "Total Groupe 12 548 12 108 -3,5% -4,1% -3,9%"), "Q3 2024": (S924, "Total Groupe 11 566 11 575 +0,1% -3,3% -2,0%"),
        "Q4 2024": (E24, "Total Groupe 11 424 11 532 +0,9% -3,6% -2,7%"), "Q1 2025": (S125, "Total Groupe 11 356 11 717 +3,2% -0,7% -0,3%"),
        "Q2 2025": (H125, "Total Groupe 12 108 12 135 +0,2% +3,0% -0,7% -2,8% +3,7%"), "Q3 2025": (S925, "Total Groupe 11 575 11 424 -1,3% +1,3% -0,2% -2,6% +1,5%"),
        "Q4 2025": (E25, "Total Groupe 11 532 11 207 -2,8% +0,6% -0,6% -3,4% +1,2%"), "Q1 2026": (S126, "Total Groupe 11 717 11 142 -4,9% -2,3% -2,3% -2,6% -0,0%"),
        "Q2 2026": (H126, "Total Groupe 12 135 12 453 +2,6% +2,5% +3,5% +0,1% -1,0%"), "Q3 2026": (S926, "Total Groupe 11 424 11 624 +1,8% +0,4% +2,5% +1,4% -2,1%")}
# the release's split of the like-for-like growth into prices and volumes (the second quarter of 2022 has none)
PV = {"Q4 2021": "+10,8% +10,3% +0,5%", "Q1 2022": "+16,4% +14,5% +1,9%", "Q3 2022": "+13,4% +15,0% -1,6%", "Q4 2022": "+9,8% +12,8% -3,0%", "Q1 2023": "+4,7% +10,2% -5,5%",
      "Q2 2023": "-1,1% +5,9% -7,0%", "Q3 2023": "-3,1% +1,9% -5,0%", "Q4 2023": "-3,7% +0,8% -4,5%", "Q1 2024": "-5,8% -1,1% -4,7%", "Q2 2024": "-3,9% -0,8% -3,1%",
      "Q3 2024": "-2,0% -0,5% -1,5%", "Q4 2024": "-2,7% -0,1% -2,6%", "Q1 2025": "-0,3% +0,8% -1,1%", "Q2 2025": "-0,7% +1,1% -1,8%", "Q3 2025": "-0,2% +0,7% -0,9%",
      "Q4 2025": "-0,6% +0,7% -1,3%", "Q1 2026": "-2,3% +0,0% -2,3%", "Q2 2026": "+3,5% +1,6% +1,9%", "Q3 2026": "+2,5% +3,2% -0,7%"}
Q, ROWV, DOC, SPLIT = {}, {}, {q: f for q, (f, _) in QROW.items()}, {}
PC = r"([+\-]?\d+,\d)%"
for q, (f, s) in QROW.items():
    quote(f, s)
    n, g = [num(x) for x in re.findall(r"\d{1,2} \d{3}(?= )", s)], [num(x) for x in re.findall(PC, s)]
    assert len(n) == (3 if q == "Q4 2021" else 2) and len(g) == (4 if q == "Q4 2021" else 3 if q < "Q2 2025" and q[3:] <= "2025" or q[3:] < "2025" else 5), (q, n, g)
    Q[q], ROWV[q] = [n[-1], n[-2]], [g[0], g[2]]
    if q in PV:
        quote(f, "Total Groupe " + PV[q])
        t, a, b = (num(x) for x in re.findall(PC, PV[q]))
        assert t == g[2] and abs(a + b - t) < 0.051, q
        SPLIT[q] = f"prices {a:+.1f}%, volumes {b:+.1f}%"
SPLIT["Q4 2021"] += "; +18.2% against the same quarter of 2019"
assert (Q["Q4 2021"][1], ROWV["Q4 2021"]) == (10237, [9.7, 10.8])
for y in range(2022, 2027):                        # the quarters add up to the half, the nine months and the year
    assert all(abs(Q[f"Q1 {y}"][i] + Q[f"Q2 {y}"][i] - HALF[f"H1 {y}"]["sales"][i]) <= 1 for i in (0, 1)), y
    if y < 2026:
        assert all(abs(HALF[f"H1 {y}"]["sales"][i] + Q[f"Q3 {y}"][i] + Q[f"Q4 {y}"][i] - Y[y][y - i]["sales"]) <= 2 for i in (0, 1)), y      # rounding
ROWEN = "(table row) group total: {0:+.1f}% as reported, {1:+.1f}% at comparable structure and exchange rates"
OLDDEF = "H2 2024 recurring net income on the definition used to mid-2024"
BASIS = {"Q4 2024": OLDDEF, "Q1 2025": OLDDEF, "Q2 2025": "H1 2024 recurring net income restated", "Q3 2025": "H1 2024 recurring net income restated"}
COUNTS[CAN23] = COUNTS[C0923] - 7577049            # the September notice less the 7,577,049 shares cancelled on 10 October 2023
quote(CAN23, "7 577 049 actions")
SHARES = {"Q4 2021": N21, "Q1 2022": C0322, "Q2 2022": C0622, "Q3 2022": C0922, "Q4 2022": C0123, "Q1 2023": C0323, "Q2 2023": C0623, "Q3 2023": CAN23, "Q4 2023": N23, "Q1 2024": C0324,
          "Q2 2024": C0624, "Q3 2024": C0924, "Q4 2024": N24, "Q1 2025": C0325, "Q2 2025": C0625, "Q3 2025": C0925, "Q4 2025": N25, "Q1 2026": C0326, "Q2 2026": C0626, "Q3 2026": C0926}
WHAT = {1: "first-quarter sales", 2: "half-year results", 3: "third-quarter sales", 4: "annual results"}
CAL = {}
MF = {"février": 2, "avril": 4, "juillet": 7, "octobre": 10}
MEN = {2: "February", 4: "April", 7: "July", 10: "October"}
NX = {1: "Résultats du premier semestre {y}", 2: "Chiffres? d’affaires du troisième trimestre {y}", 3: "Résultats {y}", 4: "Chiffre d’affaires du premier trimestre {n}"}
for q, f in DOC.items():                           # the release announces the next one's day
    qn, y = int(q[1]), int(q[3:])
    m = re.search(NX[qn].format(y=y, n=y + 1) + r" : (?:\w+ )?(\d+) (\w+) (\d{4}), après bourse", norm(text(f)))
    assert m, (q, "calendar")
    quote(f, m.group(0))
    CAL[q] = f"{m.group(1)} {MEN[MF[m.group(2)]]}"
    nq = f"Q{qn % 4 + 1} {y + (qn == 4)}"
    if nq in DOC:                                  # and it came on that day
        assert PUB[DOC[nq]] == f"{m.group(3)}-{MF[m.group(2)]:02d}-{int(m.group(1)):02d}", (q, m.group(0), PUB[DOC[nq]])
NEXT = {1: "half-year results", 2: "third-quarter sales", 3: "full-year results", 4: "first-quarter sales"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PRINTS = []
for q, (f, s) in QROW.items():
    qn, y, day = int(q[1]), int(q[3:]), PUB[f]
    half = f"H1 {y}" if qn in (2, 3) else f"H2 {y}" if qn == 4 else f"H2 {y - 1}"      # the latest half whose results are out
    h, (cur, old), (rep, lf) = HALF[half], Q[q], ROWV[q]
    assert abs(rep - (cur / old - 1) * 100) < 0.0555, (q, rep)
    m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    n = SHARES[q]
    assert PUB[n] < day
    PRINTS.append({
        "quarter": q, "fy": y, "q": qn, "published": day, "source": SID[f], "released": day,
        "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[qn]}" + (f" ({BASIS[q]})" if q in BASIS else ""),
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": cur, "rev_prior_m": old, "half": h},
        "sales_b": round(cur / 1000, 3), "sales_pct": rep, "lfl_pct": lf, "lfl_quote": s, "lfl_translation": ROWEN.format(rep, lf),
        "fwd_pct": lf, "fwd_note": (f"like-for-like sales {lf:+.1f}% as stated (comparable structure and exchange rates"
                                    + (f"; {SPLIT[q]}" if q in SPLIT else "") + f"); {rep:+.1f}% as reported"),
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
        "normalization_note": f"{v['fy_label']} from the Q4 {y} release (recurring net income €{Y[y][y]['rec']:,.0f}M over the {COUNT[y]:.1f}M shares in issue at "
        + ("the end of January 2023" if y == 2022 else "year-end") + f": €{e:.2f})"
        + (", also without the amortisation of acquired intangibles, acquisition costs and hyperinflation" if y > 2023 else "")}
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. Objectives (words, floors, and for 2023 a margin range), dividends, dated notes
# ══════════════════════════════════════════════════════════════════
O22 = "nouvelle progression du résultat d’exploitation en 2022 par rapport à 2021 à taux de change comparables"
T22 = "a further rise in the operating result in 2022 against 2021 at comparable exchange rates"
O23 = "en 2023 une marge d’exploitation comprise entre 9% et 11%"
T23 = "an operating margin of between 9% and 11% in 2023"
DD = "à deux chiffres"
O25, T25 = "en 2025 une marge d’exploitation supérieure à 11,0%", "an operating margin above 11.0% in 2025"
T26 = "an EBITDA margin of more than 15.0% in 2026"
for f, doc, fy, fr, en, margin in (
        (E21, "Q4 2021 document", 2022, O22, T22, None), (S122, "Q1 2022 document", 2022, O22, T22, None),
        (TU22, "release of 2 June 2022", 2022, "dépasse le niveau record du premier semestre", "the operating result of the first half of 2022 should exceed the record level of the first half of 2021; " + T22, None),
        (H122, "Q2 2022 document", 2022, O22, T22, None), (S922, "Q3 2022 document", 2022, O22, T22, None),
        (E22, "Q4 2022 document", 2023, "vise " + O23, T23, [9.0, 11.0]), (S123, "Q1 2023 document", 2023, "viser " + O23, T23, [9.0, 11.0]),
        (TU23, "release of 8 June 2023", 2023, "viser " + O23, T23 + ", and a double-digit margin in the first half", [9.0, 11.0]),
        (H123, "Q2 2023 document", 2023, "vise désormais, sur l’ensemble de l’année 2023, une marge d’exploitation " + DD, "now a double-digit operating margin for the whole of 2023, with 9% to 11% in the second half", None),
        (S923, "Q3 2023 document", 2023, "sur l’ensemble de l’année 2023, un nouveau record de marge d’exploitation", "a new record operating margin for the whole of 2023, in double digits", None),
        (E23, "Q4 2023 document", 2024, "vise en 2024 une marge d’exploitation " + DD, "a double-digit operating margin in 2024", None),
        (S124, "Q1 2024 document", 2024, "vise en 2024 une marge d’exploitation " + DD, "a double-digit operating margin in 2024", None),
        (H124, "Q2 2024 document", 2024, "vise une marge d’exploitation " + DD + " au second semestre et sur l’ensemble de l’année 2024", "a double-digit operating margin in the second half and in the whole of 2024", None),
        (S924, "Q3 2024 document", 2024, "vise une nouvelle progression de la marge d’exploitation en 2024", "a further rise in the operating margin in 2024", None),
        (E24, "Q4 2024 document", 2025, "vise " + O25, T25, None), (S125, "Q1 2025 document", 2025, "vise " + O25, T25, None), (H125, "Q2 2025 document", 2025, "vise " + O25, T25, None),
        (LG25, "release of 6 October 2025", 2025, "vise" + "r pour l’année 2025 une marge d’exploitation supérieure à 11,0%", T25, None), (S925, "Q3 2025 document", 2025, "vise " + O25, T25, None),
        (E25, "Q4 2025 document", 2026, "vise une marge d’EBITDA de plus de 15,0% en 2026", T26 + ", with a first half hit by extreme weather", None),
        (S126, "Q1 2026 document", 2026, "vise une marge d’EBITDA de plus de 15,0% en 2026", T26 + ", with a first half hit by extreme weather", None),
        (H126, "Q2 2026 document", 2026, "vise en 2026 une marge d’EBITDA de plus de 15,0%", T26, None), (S926, "Q3 2026 document", 2026, "vise en 2026 une marge d’EBITDA de plus de 15,0%", T26, None)):
    quote(f, fr)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": fr, "translation": en, **({"margin_pct": margin} if margin else {})})
quote(TU22, O22)
quote(H123, "Au second semestre 2023, le Groupe vise une marge d’exploitation comprise entre 9% et 11%")      # a half-year, not the year: no field
quote(E25, "une marge d’EBITDA comprise entre 15% et 18% sur la période 2026-2030")                           # multi-year: no field
for y, (a, fr) in DIV.items():
    quote(REL[y], fr)
    F["dividends"].append({"published": PUB[REL[y]], "source": SID[REL[y]], "annual": a, "note": f"the dividend for {y} the board proposes, in cash ('{fr}')"})


def note(kind, f, en, *fr):
    """A note counts from the day its release is usable: the next trading day for one after the close."""
    for s in fr:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": USED[f], "source": SID[f], "text": en})


def own(y, circ, *fr, extra=""):
    n = "31 January 2023 (the notice at year-end is on no register)" if y == 2022 else "year-end"
    note("basis", REL[y], f"{y}'s recurring EPS of €{eps(Y[y][y]['rec'], y):.2f} is the published recurring net income (€{Y[y][y]['rec']:,.0f}M) over the {COUNT[y]:.1f}M shares in issue at {n}, "
         f"the basis of the earlier years; the release itself prints €{circ}, on the average shares in circulation{extra}", *fr)


def oneoffs(y, total, down, words, *fr):
    note("writedown", REL[y], f"Disposal results, write-downs and changes in scope came to -€{total}M in {y}, of which €{down}M of write-downs{words}; reported net income was €{Y[y][y]['ni']:,.0f}M, "
         f"the company's recurring net income €{Y[y][y]['rec']:,.0f}M", f"s’inscrivent à -{total} millions d’euros", f"-{down} millions d’euros de dépréciations d’actifs", *fr)


own(2021, "5.35", "3,53 2,74 5,35")
oneoffs(2021, 332, 265, ", mainly on businesses being sold")
note("portfolio", KY22, "Portfolio: Kaycan, a maker of siding and other outside building materials in Canada and the United States, is to be bought for $928M (about €860M); GCP Applied Technologies "
     "(about $2.3B, agreed in December 2021) has not closed yet; neither is in any figure", "pour un montant de 928 millions de dollars américains", "soit environ 860 millions d’euros")
note("shares", CAN22, "8.9M treasury shares were cancelled on 10 June 2022, which leaves 520M in issue", "l’annulation de 8 871 654 actions", "s'élève à 520 millions d’actions")
note("portfolio", KY22B, "Portfolio: the purchase of Kaycan ($928M) closed on 29 July 2022; GCP Applied Technologies (about $2.3B, agreed in December 2021) has not closed yet",
     "a finalisé le 29 juillet 2022 l’acquisition")
note("portfolio", GCP22, "Portfolio: the purchase of GCP Applied Technologies, a maker of construction chemicals with 2021 sales of about $1.0B, has its approvals and is to close on 27 September 2022",
     "L’opération sera finalisée le 27 septembre 2022", "environ 1,0 milliard de dollars de chiffre d’affaires")
note("portfolio", UK22, "Portfolio: the merchanting brands in the United Kingdom, Jewson among them, with 2022 sales of about €2.7B and an operating margin of about 2%, are to be sold to the Stark group "
     "at a value of £740M (about €850M)", "au groupe Stark", "un chiffre d’affaires d’environ 2,7 milliards d’euros en 2022 et une marge d’exploitation d’environ 2%", "740 millions de livres sterling, soit environ 850 millions d’euros")
own(2022, "6.48", "5,35 6,48 21,1%")
oneoffs(2022, 493, 292, ", mainly on businesses being sold, the distribution in the United Kingdom among them")
note("portfolio", UK23, "Portfolio: the sale of the merchanting brands in the United Kingdom (2022 sales of about €2.7B) closed on 1 March 2023; the group has no distribution there any more",
     "Saint-Gobain n’a ainsi plus d’activité de distribution au Royaume-Uni")
note("portfolio", BPC23, "Portfolio: Building Products of Canada, a maker of roof shingles, is to be bought for C$1,325M (about €925M); it is in no figure yet", "1 325 millions de dollars canadiens en numéraire (soit environ 925 millions d’euros)")
note("portfolio", BPC23B, "Portfolio: the purchase of Building Products of Canada (C$1,325M) has its approval and is due to close on 1 September 2023", "L’opération devrait être finalisée le 1er septembre 2023")
note("shares", CAN23, "7.6M treasury shares were cancelled on 10 October 2023, which leaves 506M in issue", "s'élève à 506 millions d’actions")
note("portfolio", CSR24, "Portfolio: Saint-Gobain confirms an indicative, non-binding offer of A$9.00 a share for CSR Limited, an Australian maker of building materials", "à un prix de 9,00 AUD en espèces par action")
note("portfolio", CSR24B, "Portfolio: CSR Limited, an Australian maker of building materials with sales of A$2.7B, is to be bought at a value of A$4.5B (about €2.7B), of which A$1.3B or more of property that can be sold; it is in no figure yet",
     "4,5 milliards de dollars australiens (soit environ 2,7 milliards d’euros)", "un chiffre d’affaires total de 2,7 milliards de dollars australiens", "d’au moins 1,3 milliard de dollars australiens")
own(2023, "6.39", "6,48 6,39 -1,4%")
oneoffs(2023, 784, 238, ", mainly on businesses sold and sites closed")
note("portfolio", BA24, "Portfolio: the Bailey group, a Canadian maker of metal framing, is to be bought for C$880M (about €600M), and CSR Limited in Australia at a value of A$4.5B; neither is in any figure yet",
     "880 millions de dollars canadiens (soit environ 600 millions d’euros)")
note("portfolio", BA24B, "Portfolio: the purchase of the Bailey group (C$880M) closed on 3 June 2024; that of CSR Limited (A$4.5B) has not closed yet", "a finalisé aujourd’hui l’acquisition annoncée le 3 avril 2024 du groupe Bailey")
note("portfolio", FO24, "Portfolio: FOSROC, a maker of construction chemicals with expected 2024 sales of $487M, is to be bought for $1,025M (about €960M); it and CSR Limited are in no figure yet",
     "1 025 millions de dollars (soit environ 960 millions d’euros)", "un chiffre d’affaires de 487 millions de dollars")
note("portfolio", CSR24C, "Portfolio: the purchase of CSR Limited (a value of A$4.5B) closed on 9 July 2024; FOSROC ($1,025M) has not closed yet", "avoir finalisé aujourd’hui l’acquisition de CSR Limited")
note("portfolio", OV24, "Portfolio: OVNIVER Group, a maker of construction chemicals in Mexico and Central America, is to be bought for $815M (about €740M); it and FOSROC ($1,025M) are in no figure yet",
     "815 millions de dollars (soit environ 740 millions d’euros)")
note("shares", CAN24, "5M treasury shares were cancelled on 3 December 2024, which leaves 499M in issue", "l’annulation de 4 959 746 actions", "s'élève à 499 millions d’actions")
note("portfolio", OV25, "Portfolio: the purchase of OVNIVER Group ($815M) closed on 15 January 2025; FOSROC ($1,025M) has not closed yet; neither is in the 2024 figures", "avoir finalisé aujourd’hui l’acquisition annoncée le 15 août 2024")
note("portfolio", FO25, "Portfolio: the purchase of FOSROC ($1,025M) has closed, after that of OVNIVER Group in January 2025; neither is in the 2024 figures", "a finalisé l’acquisition annoncée le 27 juin 2024 de FOSROC")
own(2024, "6.95", "6,73 6,95 +3,3%", extra=f"; the company now also leaves out the amortisation of acquired intangibles, acquisition costs and hyperinflation: on the definition used until then 2024 "
    f"would be €{OLD[2024]:,.0f}M (€{eps(OLD[2024], 2024):.2f} a share), and 2023, €{Y[2023][2023]['rec']:,.0f}M as published, becomes €{Y[2024][2023]['rec']:,.0f}M")
oneoffs(2024, 691, 291, ", mainly on businesses sold and sites closed, and €233M of amortisation of acquired intangibles", "-233 millions d’euros d’amortissements incorporels")
note("basis", R24, f"The history counts 2023 and 2024 on the company's new definition of recurring net income, as its restated accounts do: 2023's recurring EPS is €{H[2024][2023]['eps']:.2f} for €{H[2023][2023]['eps']:.2f} "
     "before; the years to 2022 stand as published, with the amortisation of acquired intangibles left in", "3 416 millions d’euros en 2023")
note("portfolio", LG25, "Portfolio: the Lead & Grow plan of 6 October 2025 sets out about €12B of growth investment and acquisitions over 2026-2030", "~12 Mds€ en investissements de croissance et en acquisitions")
note("shares", CAN25, "4.2M treasury shares were cancelled on 3 December 2025, which leaves 495M in issue", "l’annulation de 4 243 098 actions", "s'élève à 495 millions d’actions")
own(2025, "6.70", "6,95 6,70 -3,6%", extra=", without the amortisation of acquired intangibles, acquisition costs and hyperinflation")
oneoffs(2025, 511, 216, ", mainly on businesses sold and sites closed, and €290M of amortisation of acquired intangibles", "-290 millions d’euros d’amortissements incorporels")
note("portfolio", DA26, "Portfolio: the specialised distribution business in Sweden, Norway and Denmark, mainly under the Dahl brand, with 2025 sales of about €2B, is to be sold to Kesko at a value of €1,518M",
     "à Kesko", "un chiffre d’affaires d’environ 2 milliards d’euros en 2025", "une valeur d’entreprise de 1 518 millions d’euros")
note("portfolio", XY26, "Portfolio: Xypex, a Canadian maker of waterproofing admixtures with expected 2026 sales of C$110M, is to be bought; the Dahl distribution business (2025 sales of about €2B) is to be sold to Kesko for €1,518M",
     "un chiffre d’affaires attendu à 110 millions de dollars canadiens en 2026")
note("portfolio", DA26B, "Portfolio: the sale of the Dahl distribution business in Sweden, Norway and Denmark (2025 sales of €2,068M) to Kesko for €1,518M closed on 2 November 2026", "avoir finalisé le 2 novembre 2026 la cession", "2 068 millions d’euros en 2025")
note("portfolio", NO26, "Portfolio: the distribution of building materials in Norway, Sweden, Estonia and Latvia, with sales of about €1.5B, is to be sold to Mestergruppen at a value of €728M; the sale of the Dahl business closed on 2 November 2026",
     "à Mestergruppen", "un chiffre d’affaires d’environ 1,5 milliard d’euros", "une valeur d’entreprise de 728 millions d’euros")
F["notes"][len(BASE["notes"]):] = sorted(F["notes"][len(BASE["notes"]):], key=lambda n: n["published"])

# ══════════════════════════════════════════════════════════════════
# 5. The closes as traded against the prices the documents print (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
PB, PBS = {}, dict(DOCS)
for y, v in ((2021, (64.930, 37.790, 61.870)), (2022, (67.120, 35.180, 45.650)), (2023, (67.550, 45.895, 66.660)), (2024, (91.140, 61.270, 85.700)), (2025, (106.650, 71.920, 86.960))):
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
F["_doc_2022_2026"] = ("2022-2026 appended by retro/generators/sgo/gen_sgo_2022.py from the French registers (retro/README.md, 'SGO 2022-2026'). Method r2. Do not edit by hand.")
F["price_basis_2022_2026"] = {"yahoo_symbol": "SGO.PA", "yearly_high_low": PB, "sources": {str(y): SID[f] for y, f in PBS.items()},
                              "note": "each year's high and low on Euronext Paris as the annual documents print them; Yahoo's match to the cent, and its last closes too"}
F["one_off_tests_2022_2026"] = TESTS
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_sgo_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "new prints", len(F["history_vintages"]) - len(BASE["history_vintages"]), "new vintages", len(F["sources"]) - BASE_SOURCES, "sources", n, "strings")
