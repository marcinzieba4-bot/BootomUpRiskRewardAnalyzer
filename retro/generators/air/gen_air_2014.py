#!/usr/bin/env python3
"""
Extend retro/facts/AIR.json (EADS N.V., from January 2014 Airbus Group, from 2017 Airbus; Euronext Paris: AIR) with 2014-2017: the facts public
from 2014-01-01 to 2017-12-31, from the releases and governance reports on the CNMV's register alone (the company's site is closed by its terms).

    python3 retro/generators/air/fetch_air.py DIR
    python3 -I retro/generators/air/gen_air_2014.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_air_2014.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2013 sheet): this script only appends. Every figure is read from its
own document by a pattern around its label, every rate is computed, every quotation is asserted in its document. A release counts from its own
day when the register shows it before the 17:30 close on a trading day, else from the next trading day. A year-ago figure is the one the same
release prints, so the quarters of 2013 restated for IFRS 10 and 11 enter only with the releases of 2014 and the restated year 2013 with the
full-year 2014 release. The register holds no annual accounts, average share count or tax rate for these years. --check compares the output
with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, RETRO]
import retro_tool  # noqa: E402
from fetch_air import CNMV, URLS  # noqa: E402

D, CHECK = os.path.abspath(sys.argv[1]), "--check" in sys.argv
OUT = os.path.join(RETRO, "facts", "AIR.json")
FIRST, CUT = "2014-01-01", "2017-12-31"
BASE_SHA = "6b5de89a589660e0182d35043f27b5b945df53db75c742839b2de29dc4d529c4"
CHECKLIST, _TXT = {}, {}
_c = retro_tool.chart("AIR.PA")
_q = _c["indicators"]["quote"][0]
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None})
DAYS_ALL = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): i for i, t in enumerate(_c["timestamp"])}
nxt = lambda day: next(d for d in DAYS if d > day)
norm = lambda s: re.sub(r"\s+", " ", s)
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the base: the 2008-2013 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2014_2017", "kind_reads", "business_lines", "price_averages_2014_2017", "record_2014_2017")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < FIRST}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST and not x.get("effective", "") >= FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2013 facts differ from the committed sheet"
F = copy.deepcopy(BASE)


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s is in document f (white space collapsed) and record it for verbatim.py."""
    assert norm(s) in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if norm(s) not in lst:
        lst.append(norm(s))
    return s


def rex(f, pattern, after=None):
    """The groups of the first match of a pattern in document f (after an anchor); the matched text goes into the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    m = re.search(pattern, t[lo:])
    assert m, (f, pattern)
    quote(f, m[0].strip())
    return m.groups()


def num(s):
    s = s.strip().replace("–", "-").replace(" ", "")
    neg = s.startswith(("(", "-"))
    s = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", s.strip("()-+")).replace(",", ".")
    return (-1 if neg else 1) * float(s)


nums = lambda f, pattern, after=None: [num(x) for x in rex(f, pattern, after)]


# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
def cnmv(sid, n, title, supports, spoken="Spanish"):
    day, t = CNMV[n][0].split(" ")
    late, closed = t >= "17:30", day not in DAYS           # Madrid and Paris keep the same time
    F["sources"][sid] = {"published": nxt(day) if late or closed else day,
                         "filed": f"registered with the CNMV (Spain) as no. {n} on {day} at {t}, " + (
                             "a day without trading, so used from the next trading day" if closed else "after the Paris close, so used from the next trading day" if late else "before the Paris close"),
                         "title": title, "url": "https://www.cnmv.es/", "supports": supports, "file": f"R{n}.txt", "document_url": URLS[f"R{n}"], "original_url": URLS[f"R{n}"], "language": spoken}
    return f"R{n}"


NAM = cnmv("ES51", "198329", "Airbus Group release on its new name", "new name of the listed company and symbol")
C413 = cnmv("ES52", "200903", "Airbus Group full-year 2013 results release", "Q4 and FY2013 figures by division, dividend, 2014 outlook")
C114 = cnmv("ES53", "205379", "Airbus Group first-quarter 2014 results release", "Q1 2014 figures, 2014 outlook")
AG14 = cnmv("ES54", "206444", "Airbus Group release on its annual general meeting of 2014", "change of the legal name approved")
GO13 = cnmv("ES55", "207917", "Airbus Group governance chapter of its 2013 report (Spanish edition)", "read for the themes")
NEO = cnmv("ES56", "208424", "Airbus release on the launch of the A330neo", "A330neo: launch, first deliveries, effect on the margin")
C214 = cnmv("ES57", "209292", "Airbus Group first-half 2014 results release", "Q2 2014 and first-half figures, 2014 outlook")
PORT = cnmv("ES58", "210822", "Airbus Defence and Space release on its portfolio", "businesses to be sold")
C314 = cnmv("ES59", "214099", "Airbus Group nine-month 2014 results release", "Q3 2014 and nine-month figures, 2014 outlook, A400M")
DA14 = cnmv("ES60", "214726", "Airbus Group release on the sale of Dassault Aviation shares", "8% of Dassault Aviation sold")
PAT = cnmv("ES61", "215118", "Airbus Group release on the sale of its stake in Patria", "Patria sold")
GI14 = cnmv("ES62", "215281", "Airbus Group conclusions of its Global Investor Forum 2014", "outlook confirmed, effect of disposals")
C414 = cnmv("ES63", "219241", "Airbus Group full-year 2014 results release", "Q4 and FY2014 figures by division, 2013 restated, dividend, 2015 outlook")
C115 = cnmv("ES64", "222161", "Airbus Group first-quarter 2015 results release", "Q1 2015 figures, 2015 outlook")
AG15 = cnmv("ES65", "223609", "Airbus Group release on its annual general meeting of 2015", "conversion into an SE and a buyback authorised")
GO14 = cnmv("ES66", "225121", "Airbus Group governance chapter of its 2014 report (Spanish edition)", "average share prices of 2014")
C215 = cnmv("ES67", "227172", "Airbus Group first-half 2015 results release", "Q2 2015 and first-half figures, 2015 outlook, A400M")
CEO15 = cnmv("ES68", "229864", "Airbus Group SE release on the head of Airbus Defence and Space", "the legal name with SE")
C315 = cnmv("ES69", "230312", "Airbus Group nine-month 2015 results release", "Q3 2015 and nine-month figures, 2015 outlook, buyback")
C415 = cnmv("ES70", "235214", "Airbus Group full-year 2015 results release", "Q4 and FY2015 figures by division, dividend, 2016 outlook")
GO15 = cnmv("ES71", "236436", "Airbus Group governance chapter of its 2015 report", "market cycle, average share prices of 2015", "English")
KKR = cnmv("ES72", "236551", "Airbus Group release on the sale of Defence Electronics", "price of Defence Electronics")
UK16 = cnmv("ES73", "236963", "Airbus Group announcement on U.K. export credit financing", "export credit suspended", "English")
C116 = cnmv("ES74", "237912", "Airbus Group first-quarter 2016 results release", "Q1 2016 figures, 2016 outlook", "English")
DA16 = cnmv("ES75", "239594", "Airbus Group release on the completed sale of Dassault Aviation shares", "Dassault Aviation sold, exchangeable bond", "English")
C216 = cnmv("ES76", "241274", "Airbus Group first-half 2016 results release", "Q2 2016 and first-half figures, 2016 outlook, A400M and A350 charges")
INT = cnmv("ES77", "243236", "Airbus Group release on its integration", "group and commercial aircraft merged")
C316 = cnmv("ES78", "244036", "Airbus Group nine-month 2016 results release", "Q3 2016 and nine-month figures, 2016 outlook", "English")
LST = cnmv("ES79", "246041", "Airbus Group release on its listing name", "listing name from January 2017", "English")
C416 = cnmv("ES80", "248352", "Airbus full-year 2016 results release", "Q4 and FY2016 figures by division, adjustments, dividend, 2017 outlook")
GO16 = cnmv("ES81", "249314", "Airbus governance chapter of its 2016 report", "market cycle, average share prices of 2016, wording on cloud and e-commerce", "English")
PNF = cnmv("ES82", "249657", "Airbus release on the French investigation", "investigations in the United Kingdom and France", "English")
AG17 = cnmv("ES83", "250711", "Airbus release on its annual general meeting of 2017", "change of the legal name approved")
C117 = cnmv("ES84", "251213", "Airbus first-quarter 2017 results release", "Q1 2017 figures, 2017 outlook")
C217 = cnmv("ES85", "255096", "Airbus first-half 2017 results release", "Q2 2017 and first-half figures, 2017 outlook")
CSE = cnmv("ES86", "257504", "Airbus and Bombardier release on the C Series", "50.01% of the C Series programme", "English")
C317 = cnmv("ES87", "258021", "Airbus nine-month 2017 results release", "Q3 2017 and nine-month figures, 2017 outlook")
SUC = cnmv("ES88", "259558", "Airbus release on the succession in its management", "management changes")
SID = {s["file"][:-4]: k for k, s in F["sources"].items()}
PUB = {f: F["sources"][k]["published"] for f, k in SID.items()}
SCANS = {AG14: ("El cambio de nombre de European Aeronautic Defence and Space Company EADS N.V. a Airbus Group N.V. adquirirá eficacia jurídica el 2 de junio de 2014.",),      # no text layer, read by eye, page 1
         NEO: ("Los costes de desarrollo del A330neo, que se contabilizarán durante el período 2015 a 2017, tendrán un impacto de unos -70 puntos básicos sobre el objetivo de Retorno sobre las Ventas de Airbus Group de 2015.",
               "Las primeras entregas del A330neo tendrán lugar a partir del cuarto trimestre de 2017.")}
for f in SCANS:
    assert len(text(f).strip()) < 20, (f, "has a text layer now: read it from there")

# ══════════════════════════════════════════════════════════════════
# 2. The names
# ══════════════════════════════════════════════════════════════════
def name(sid_or_f, effective, name_, *quotes):
    f = sid_or_f
    for q_ in quotes:
        quote(f, q_)
    F["company_names"].append({"published": PUB[f] if f in PUB else F["sources"][f]["published"], "effective": effective, "source": SID.get(f, f), "name": name_, "listed_symbol": "AIR"})


name("ES49", "2014-01-02", "Airbus Group, legally still EADS N.V.")          # release of 2013-12-11; confirmed by ES51
quote(NAM, "Nuevo nombre: AIRBUS GROUP")
quote(NAM, "Nuevo símbolo: AIR")
name(AG14, "2014-06-02", "Airbus Group N.V.")
quote(AG15, "Airbus Group N.V. pasará a denominarse Airbus Group SE")          # no day given: used from the first release that prints it
name(CEO15, PUB[CEO15], "Airbus Group SE", "Airbus Group SE (símbolo en bolsa AIR)")
name(LST, "2017-01-02", "Airbus Group SE, listed as Airbus", "The listing name of the shares will be modified as follows from 2 January 2017", "New name: AIRBUS")
name(AG17, PUB[AG17], "Airbus SE", "La denominación social cambia de Airbus Group SE a Airbus SE")
F["business_lines"] = [{"published": PUB[C117], "source": SID[C117], "text": "Airbus aircraft, military aircraft, helicopters, space and missiles"}]
quote(C117, "La venta de Defence Electronics se produjo en el primer trimestre.")

# ══════════════════════════════════════════════════════════════════
# 3. The year's facts
# ══════════════════════════════════════════════════════════════════
R4 = {2013: (C413, r"Ingresos, en millones (59\.256) (56\.480)"), 2014: (C414, r"Ingresos, en millones (60\.713) (57\.567)"), 2015: (C415, r"Ingresos, en millones (64\.450) (60\.713)"),
      2016: (C416, r"Ingresos, en millones (66\.581) (64\.450)")}
REV = {y: nums(f, p) for y, (f, p) in R4.items()}
assert REV[2015][1] == REV[2014][0] and REV[2016][1] == REV[2015][0]
E4 = {2013: r"Beneficio por Acción \(BPA\) (1,85) (1,46)", 2014: r"Beneficio por Acción \(BPA\) \(5\) (2,99) (1,86)", 2015: r"Beneficio por Acción \(BPA\) \(4\) (3,43) (2,99)", 2016: r"Beneficio por Acción \(BPA\) (1,29) (3,43)"}
EPS = {y: nums(R4[y][0], p) for y, p in E4.items()}
N4 = {2013: r"Beneficio Neto \(3\), en millones (1\.465) (1\.197)", 2014: r"Beneficio Neto \(5\), en millones (2\.343) (1\.473)", 2015: r"Beneficio Neto \(4\), en millones (2\.696) (2\.343)", 2016: r"Beneficio Neto \(2\), en millones (995) (2\.696)"}
NI = {y: nums(R4[y][0], p) for y, p in N4.items()}
EBITS = {2013: nums(C413, r"EBIT , en millones (2\.661) (2\.144)"), 2014: nums(C414, r"EBIT \(4\), en millones (4\.040) (2\.624)"), 2015: nums(C415, r"EBIT \(3\), en millones (4\.086) (4\.040)"),
         2016: nums(C416, r"EBIT \(declarado\), en millones (2\.258) (4\.062)")}
CASH = {2013: nums(C413, r"Cash Flow neto, en millones (9\.054) 12\.292")[0], 2014: nums(C414, r"Flujo de caja neto, en millones (9\.092) 8\.454")[0], 2015: nums(C415, r"Posición de tesorería neta, en (10\.003) 9\.092")[0],
        2016: nums(C416, r"Posición de tesorería neta, en (11\.113) 10\.003")[0]}
FCFY = {2013: nums(C413, r"antes de Financiación a Clientes, en (-515) (1\.394)"), 2014: nums(C414, r"antes de financiación a clientes, en (1\.894) (-508)"), 2015: nums(C415, r"antes de financiación a clientes, en (2\.975) (1\.894)"),
        2016: nums(C416, r"Flujo de Caja Libre antes de (1\.408) (1\.325) \+6% financiación a clientes")}


def groups(f, rows, after):
    """division: (this year, the year before), EUR millions before consolidation"""
    out = []
    for n, p in rows:
        a, b = nums(f, p, after)
        out.append([n, a / 1000, pct(a, b)])
    return out


NEW3 = lambda c, h, d: [("Commercial Aircraft", r"Commercial Aircraft " + c), ("Helicopters", r"Helicopters " + h), ("Defence and Space", r"Defence and Space " + d)]
GROUPS = {2013: groups(C413, [("Airbus Commercial", r"Airbus Commercial (39\.889) (37\.624)"), ("Airbus Military", r"Airbus Military (2\.893) (2\.131)"), ("Eurocopter", r"Eurocopter (6\.297) (6\.264)"), ("Astrium", r"Astrium (5\.784) (5\.817)"),
                              ("Cassidian", r"Cassidian (5\.976) (5\.740)"), ("Other Businesses", r"Otras Actividades (409) (586)")], r"por División de EADS Ingresos EBIT"),
          2014: groups(C414, NEW3(r"(42\.280) (39\.494)", r"(6\.524) (6\.297)", r"(13\.025) (13\.121)"), r"por División Ingresos EBIT"),
          2015: groups(C415, NEW3(r"(45\.854) (42\.280)", r"(6\.786) (6\.524)", r"(13\.080) (13\.025)"), r"por División Ingresos EBIT"),
          2016: groups(C416, NEW3(r"(49\.237) (45\.854)", r"(6\.652) (6\.786)", r"(11\.854) (13\.080)"), r"por División Ingresos EBIT")}
LAST = next(p["fy_actual"] for p in BASE["prints"] if p["quarter"] == "Q4 2012")            # its tax rate (FY10) is the last one public
nim = lambda y: (round(NI[y][0] / REV[y][0] * 100, 2), f"FY{y % 100} net income €{NI[y][0]:,.0f}M / revenues")
MEASURE = {2016: "EBIT as reported, the company's measure from this release on"}


def year_facts(fy):
    l, e, s, n = f"FY{fy % 100:02d}", EBITS[fy], REV[fy], nim(fy if fy != 2016 else 2015)      # an excluded year gives no margin for the EPS check
    return {"prev_fy_ebit_margin": round(e[0] / s[0] * 100, 2), "prev_fy_ebit_margin_note": f"{l} EBIT* €{e[0]:,.0f}M / revenues €{s[0]:,.0f}M" + (f" ({MEASURE[fy]})" if fy in MEASURE else ""), "prev_fy_sales_growth": pct(*s),
            "prev_fy_ebit_m": e[0], "prev_fy_ebit_prior_m": e[1], "check_net_margin": n[0], "check_net_margin_note": n[1], "tax_rate": LAST["tax_rate"], "tax_note": LAST["tax_note"],
            "cash_label": l, "net_cash_b": CASH[fy] / 1000, "fcf_b": FCFY[fy][0] / 1000, "groups": GROUPS[fy], "groups_basis": f"{l} revenues by division before consolidation"}


# one-offs of each year on its own release (the AAPL FY2002 test: listed items larger than the year's net income)
oneoff13 = nums(C413, r"cargos no recurrentes del año, que ascendieron a un total de (913) millones")[0]
assert oneoff13 < NI[2013][0]
assert abs(nums(C414, r"partidas no recurrentes netas que representaron un total de (-26) millones")[0]) < NI[2014][0]
gain15 = nums(C415, r"plusvalía neta de (748) millones de euros obtenida en la venta de una participación del 18,75% en Dassault Aviation")[0]
adj15 = nums(C415, r"partidas no recurrentes ascendiendo a un total de (-46) millones")[0]
assert gain15 < NI[2015][0] / 2 and abs(adj15) < NI[2015][0]
adj16 = nums(C416, r"ajustes por un total neto de (-1\.697) millones de euros")[0]
items16 = [nums(C416, p)[0] for p in (r"cargo neto total de (2\.210) millones de euros relacionado con el programa A400M", r"efecto negativo de (930) millones de euros relacionado con el desajuste", r"provisión de (182) millones de euros",
                                      r"cargo neto de (33) millones de euros", r"plusvalía neta de (1\.175) millones", r"cargo de (385) millones de euros en el programa A350", r"plusvalía neta de (868) de euros")]
assert -sum(items16[:4]) + items16[4] - items16[5] + items16[6] == adj16 == EBITS[2016][0] - nums(C416, r"EBIT Ajustado, en millones (3\.955) (4\.108)")[0]
assert -adj16 > NI[2016][0]
quote(C416, "La conciliación puede verse en la presentación a los analistas, diapositiva 23.")
EX16 = ("the company's own full-year 2016 release lists net adjustments of €-1.7 billion, A400M charges of €2.2 billion among them, against €995 million of net income (€1.29 a share), "
        "and names an adjusted EPS without printing a figure for it")
assert not re.search(r"BPA Ajustado (?:de|se situó en|ascendió a) \d", text(C416))
NOTE13, NOTE13B = "FY13 as reported, no figure before one-offs in the release", "FY13 as reported and restated for IFRS 10 and 11 in the full-year 2014 release (€1.85 first printed)"
for f in (C413, C414, C415):
    assert not re.search(r"BPA\*? antes de partidas no recurrentes (?:de|se situó)", text(f)), f
ACT = {2013: dict(eps_normalized=EPS[2013][0], normalization_note=NOTE13), 2014: dict(eps_normalized=EPS[2014][0], normalization_note="FY14 as reported, no figure before one-offs in the release"),
       2015: dict(eps_normalized=EPS[2015][0], normalization_note="FY15 as reported, no figure before one-offs in the release"), 2016: dict(eps_normalized=None, excluded_note=EX16, normalization_note=f"FY16 is excluded: {EX16}")}

# ══════════════════════════════════════════════════════════════════
# 4. The prints
# ══════════════════════════════════════════════════════════════════
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
BOOK = {**BASE["record"]["order_books_m"], **BASE["record_2010_2013"]["order_books_m"]}
OLD_BOOKS = dict(BOOK)
QF = {(2013, 4): C413, (2014, 1): C114, (2014, 2): C214, (2014, 3): C314, (2014, 4): C414, (2015, 1): C115, (2015, 2): C215, (2015, 3): C315, (2015, 4): C415, (2016, 1): C116, (2016, 2): C216, (2016, 3): C316, (2016, 4): C416,
      (2017, 1): C117, (2017, 2): C217, (2017, 3): C317}
N_ = r"(-? ?[\d.,]+)"
BKP = {(2013, 4): "686.734 566.493", (2014, 1): "683.248 680.560", (2014, 2): "677.447 680.560", (2014, 3): "765.350 680.560", (2014, 4): "857.519 680.560", (2015, 1): "954.564 857.519", (2015, 2): "926.978 857.519", (2015, 3): "966.870 857.519",
       (2015, 4): "1.005.864 857.519", (2016, 1): "956,980 1,005,864", (2016, 2): "978.087 1.005.864", (2016, 3): "986,001 1,005,864", (2016, 4): "1.060.447 1.005.864", (2017, 1): "1.030.158 1.060.447", (2017, 2): "980.857 1.060.447", (2017, 3): "945.186 1.060.447"}
YEAR_END = {}                                               # the year-end order book each release compares with
for (y, q), s in BKP.items():
    a, b = nums(QF[y, q], r"(?:Cartera de [Pp]edidos|Order Book) ?\(\d\), (?:en millones|in millions) (" + re.escape(s.split()[0]) + ") (" + re.escape(s.split()[1]) + ")")
    BOOK[f"{y}-{END[q]}"], YEAR_END[y, q] = a, b
CUM = {tuple(int(x) for x in re.findall(r"\d+", k)): v for k, v in {**BASE["record"]["deliveries_cumulative"], **BASE["record_2010_2013"]["deliveries_cumulative"]}.items()}
for yq, p in (((2013, 4), r"aumentaron hasta (626) aviones \(ejercicio 2012: (588) aviones"), ((2014, 1), r"volumen de entregas de aviones comerciales, de (141) \(1T 2013: (144) aviones\)"),
              ((2014, 2), r"incremento de las entregas a (303) aviones \(1S 2013: (295) entregas"), ((2014, 3), r"y (443) aviones entregados en total \(9m 2013: (445) aviones\)"),
              ((2014, 4), r"entregas a la cifra récord de (629) aviones \(ejercicio 2013: (626) aviones\)"), ((2015, 1), r"se entregaron (134) aviones comerciales \(1T 2014: (141) unidades\)"),
              ((2015, 2), r"la entrega de (304) aviones comerciales \(1S 2014: (303) unidades\)"), ((2015, 3), r"la entrega de (446) aviones\(6\) \(9m 2014: (443) unidades\)"), ((2015, 4), r"entregas, de (635) aviones \(2014: (629) unidades\)"),
              ((2016, 1), r"lower deliveries of (125) aircraft \(Q1 2015: (134) aircraft\)"), ((2016, 2), r"entregas, de (298) aviones \(1S 2015: (304) aviones\)"), ((2016, 3), r"In all, (462) commercial aircraft were delivered \(9m 2015: (446) aircraft\)"),
              ((2016, 4), r"récord de entregas de (688) aviones \(2015: (635) aviones\)"), ((2017, 1), r"con la entrega de (136) aviones \(1T 2016: (125) aviones\)"), ((2017, 2), r"con la entrega de (306) aviones\(2\) \(1S 2016: (298) aviones\)"),
              ((2017, 3), r"con la entrega de (454) aviones\(2\) \(9m 2016: (462) aviones\)")):
    CUM[yq], before = nums(QF[yq], p)
    assert before == CUM[yq[0] - 1, yq[1]], (yq, before)
in_quarter = lambda y, q: int(CUM[y, q] - (CUM[y, q - 1] if q > 1 else 0))

# quarter: anchor of its quarter table, then revenue, EBIT*, net income and EPS (this quarter, the year-ago one, as printed)
r_ = lambda a, b: rf"(?:Ingresos, en millones|Revenues, in millions) ({re.escape(a)}) ({re.escape(b)})"
e_ = lambda a, b: rf"(?:EBIT ?(?:\(\d\) ?)?, en millones|EBIT ?(?:\(\d\) ?)?, in millions|EBIT \(declarado\), en millones) ({re.escape(a)}) ({re.escape(b)})"
n_ = lambda a, b: rf"(?:Beneficio Neto ?(?:\(\d\))? ?, en millones|Net Income ?(?:\(\d\))? ?, in millions) ({re.escape(a)}) ({re.escape(b)})"
p_ = lambda a, b: rf"(?:\(BPA\)|\(EPS\))(?: \(\d\))? ({re.escape(a)}) ({re.escape(b)})"
QTR = {
    (2013, 4): (r"4T 2013 4T 2012 Variación", r_("19.290", "19.222"), e_("515", "561"), n_("270", "317"), p_("0,34", "0,39")),
    (2014, 1): (r"1T 2014 1T 2013\(1\) Variación Ingresos", r_("12.648", "12.094"), e_("719", "589"), n_("439", "227"), p_("0,56", "0,28")),
    (2014, 2): (r"2T 2014 2T 2013\(1\) Variación Ingresos", r_("14.552", "13.576"), e_("1.120", "889"), n_("696", "531"), p_("0,89", "0,66")),
    (2014, 3): (r"3T 2014 3T 2013 \(1\) Variación Ingresos", r_("13.297", "13.277"), e_("744", "653"), n_("264", "445"), p_("0,34", "0,56")),
    (2014, 4): (r"4T 2014 4T 2013 \(1\) Variación Ingresos", r_("20.216", "18.620"), e_("1.457", "493"), n_("944", "270"), p_("1,21", "0,34")),
    (2015, 1): (r"1T 2015 1T 2014 Variación Ingresos", r_("12.078", "12.648"), e_("1.241", "719"), n_("792", "439"), p_("1,01", "0,56")),
    (2015, 2): (r"2T 2015 2T 2014 Variación Ingresos", r_("16.815", "14.552"), e_("988", "1.120"), n_("732", "696"), p_("0,93", "0,89")),
    (2015, 3): (r"3T 2015 3T 2014 Variación Ingresos", r_("14.072", "13.297"), e_("717", "744"), n_("376", "264"), p_("0,48", "0,34")),
    (2015, 4): (r"4T 2015 4T 2014 Variación Ingresos", r_("21.485", "20.216"), e_("1.140", "1.457"), n_("796", "944"), p_("1,02", "1,21")),
    (2016, 1): (r"Q1 2016 Q1 2015 Change Revenues", r_("12,183", "12,078"), e_("365", "1,241"), n_("399", "792"), p_("0.51", "1.01")),
    (2016, 2): (r"2T 2016 2T 2015 Variación Ingresos", r_("16.572", "16.815"), e_("1.491", "988"), n_("1.362", "732"), p_("1,76", "0,93")),
    (2016, 3): (r"Q3 2016 Q3 2015 Change Revenues", r_("13,950", "14,072"), e_("507", "717"), n_("50", "376"), p_("0.06", "0.48")),
    (2016, 4): (r"4T 2016 4T 2015 Variación Ingresos", r_("23.876", "21.485"), e_("-98", "1.140"), n_("-816", "796"), p_("-1,06", "1,02")),
    (2017, 1): (r"1T 2017 1T 2016 Variación Ingresos", r_("12.988", "12.183"), e_("852", "362"), n_("608", "399"), p_("0,79", "0,51")),
    (2017, 2): (r"2T 2017 2T 2016 Variación Ingresos", r_("15.721", "16.572"), e_("939", "1.489"), n_("895", "1.362"), p_("1,16", "1,76")),
    (2017, 3): (r"3T 2017 3T 2016 Variación Ingresos", r_("14.244", "13.950"), e_("521", "505"), n_("348", "50"), p_("0,45", "0,06")),
}
# January to the quarter's end: revenue, and free cash flow before customer financing (this year, the year before)
cf = lambda a, b: rf"(?:antes de [Ff]inanciación a [Cc]lientes, en|Free Cash Flow) ({a}) ({b}) -"
YTD = {
    (2013, 4): (r_("59.256", "56.480"), cf(r"-515", r"1\.394")), (2014, 1): (r_("12.648", "12.094"), cf(r"-1\.896", r"-3\.089")), (2014, 2): (r_("27.200", "25.670"), cf(r"-2\.112", r"-4\.020")),
    (2014, 3): (r_("40.497", "38.947"), cf(r"- 2\.191", r"- 4\.346")), (2014, 4): (r_("60.713", "57.567"), cf(r"1\.894", r"-508")), (2015, 1): (r_("12.078", "12.648"), cf(r"483", r"- 1\.896")),
    (2015, 2): (r_("28.893", "27.200"), cf(r"612", r"- 2\.112")), (2015, 3): (r_("42.965", "40.497"), cf(r"5", r"-2\.191")), (2015, 4): (r_("64.450", "60.713"), r"antes de financiación a clientes, en (2\.975) (1\.894)"),
    (2016, 1): (r_("12,183", "12,078"), r"Free Cash Flow (-2,876) (483) - before Customer Financing"), (2016, 2): (r_("28.755", "28.893"), cf(r"-532", r"612")),
    (2016, 3): (r_("42,705", "42,965"), r"Free Cash Flow (-2,104) (5) - before Customer Financing"), (2016, 4): (r_("66.581", "64.450"), r"Flujo de Caja Libre antes de (1\.408) (1\.325) \+6% financiación a clientes"),
    (2017, 1): (r_("12.988", "12.183"), r"Flujo de Caja Libre antes de (-1\.269) (-2\.731) - financiación a clientes"), (2017, 2): (r_("28.709", "28.755"), r"y adquisiciones y financiación a (-2\.093) (-2\.649)"),
    (2017, 3): (r_("42.953", "42.705"), r"y adquisiciones y financiación a (-3\.344) (-4\.184)")}
IFRS = "the year-ago quarter is restated for IFRS 10 and 11"
EN = {(2013, 4): "the year-ago quarter is restated for the revised IAS 19", **{(2014, q): IFRS + (", the order book a year before is not" if q < 4 else "") for q in (1, 2, 3, 4)}}
quote(C114, "Las cifras de 2013 se han reexpresado para reflejar la aplicación de las NIIF 10 y 11")
quote(C214, "Las cifras de 2013 se han actualizado para reflejar la aplicación de las NIIF 10 y 11")
quote(C314, "Las cifras de 2013 se han reexpresado para reflejar la aplicación de las NIIF 10 y 11")
quote(C414, "Las cifras de 2013 se han reexpresado para reflejar la aplicación de las NIIF 10 y 11")
quote(C413, "reflejar el cambio en la contabilización de pensiones según la NIC 19")
NEWM = "EBIT as reported, after goodwill and exceptionals; free cash flow also before mergers and acquisitions, both in this release's own comparison"
for yq in ((2016, 4), (2017, 1), (2017, 2), (2017, 3)):
    EN[yq] = NEWM
quote(C416, "Airbus ya no medirá ni comunicará su rendimiento sobre la base del \"EBIT\", sino sobre la base del \"EBIT (declarado)\"")
YE = {2013: 39966.0}                                        # nine months of 2013
span = {1: "Q1", 2: "first half", 3: "nine months", 4: "full year"}
for (y, q), f in QF.items():
    anchor, *pat = QTR[y, q]
    rev, ebit, ni, eps = [nums(f, p, anchor) for p in pat]
    ry, fy_ = nums(f, YTD[y, q][0]), nums(f, YTD[y, q][1])
    YE[y] = YE.get(y, 0.0) + rev[0]
    assert abs(YE[y] - ry[0]) <= 1, (y, q, "the quarters do not add up to the release's year to date", YE[y], ry[0])
    dn, dp = in_quarter(y, q), in_quarter(y - 1, q)
    bn, bp = BOOK[f"{y}-{END[q]}"], YEAR_END[y, q] if q == 4 else BOOK[f"{y - 1}-{END[q]}"]      # at a year's end the release's own comparison
    m, m0 = ebit[0] / rev[0] * 100, ebit[1] / rev[1] * 100
    fm, fm0 = fy_[0] / ry[0] * 100, fy_[1] / ry[1] * 100
    reg = re.search(r"at (\d\d:\d\d), before", F["sources"][SID[f]]["filed"])[1]
    F["prints"].append({
        "quarter": f"Q{q} {y}", "fy": y, "q": q, "published": PUB[f], "source": SID[f], "release": f"{PUB[f]}, before the Paris close",
        "release_time": f"registered in Madrid at {reg}, so public by that day's Paris close",
        "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "ebit_m": ebit[0], "ebit_prior_m": ebit[1], "book_m": bn, "book_prior_m": bp, "deliv": dn, "deliv_prior": dp, "ytd_rev_m": ry[0], "ytd_rev_prior_m": ry[1],
                "ytd_fcf_m": fy_[0], "ytd_fcf_prior_m": fy_[1], "net_income_m": ni[0], "net_income_prior_m": ni[1]},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(*rev), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1), "book_b": round(bn / 1000, 3), "book_pct": pct(bn, bp),
        "deliv_pct": pct(dn, dp), "fcf_margin": round(fm, 2), "fcf_margin_bp": round((fm - fm0) * 100, 1), "ytd": span[q], "eps_q": eps[0], "eps_q_prior": eps[1],
        "next_print": f"Q{q % 4 + 1} {y + (q == 4)} print", "ebit_note": EN.get((y, q), "")})
    if q == 4:                                              # no average share count or tax rate in a release, and no annual accounts on the register
        F["prints"][-1]["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100}", **ACT[y], "eps_source": SID[f], "revenue_eur_b": REV[y][0] / 1000, **year_facts(y)}
    if (y, q) == (2014, 4):                                 # the year 2013 as this release restates it
        F["prints"][-1]["eps_restated"] = {"fy": 2013, "eps": EPS[2014][1], "replaces": NOTE13, "note": NOTE13B, "revenue_eur_b": REV[2014][1] / 1000}

# ══════════════════════════════════════════════════════════════════
# 5. Outlooks: none of these years gives an EPS or a revenue growth figure
# ══════════════════════════════════════════════════════════════════
def G(fy, f, doc, words, translation, **more):
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": " (...) ".join(quote(f, w) for w in words), "translation": translation, **more})


W14 = {C413: ("los ingresos de Airbus Group deberían mantenerse estables en comparación con 2013.", "Airbus Group espera un crecimiento moderado de la rentabilidad sobre ventas"),
       C114: ("los ingresos de Airbus Group deberían mantenerse estables en comparación con 2013.", "Airbus Group espera un crecimiento moderado de la rentabilidad sobre ventas"),
       C214: ("los ingresos de Airbus Group deberían mantenerse estables en comparación con 2013(5).", "Airbus Group espera un crecimiento moderado de la rentabilidad sobre ventas en 2014(5)."),
       C314: ("los ingresos de Airbus Group deberían mantenerse estables en comparación con 2013(5).", "Airbus Group espera un crecimiento moderado de la rentabilidad sobre ventas en 2014(5).")}
T14 = "2014 revenues should stay stable on 2013 at 1 EUR = 1.35 USD; return on sales on EBIT* before one-offs should grow moderately, with 7% to 8% still the target for 2015"
for f, doc in ((C413, "full-year 2013 release"), (C114, "first-quarter 2014 release"), (C214, "first-half 2014 release"), (C314, "nine-month 2014 release")):
    G(2014, f, doc, W14[f], T14 + (", before the A330neo's development (about 0.7 points)" if f in (C214, C314) else ""))
    assert re.search(r"entre (?:el |un )?7% y (?:el |un )?8%", text(f)), f
W15 = ("En 2015, antes de fusiones y adquisiciones, Airbus Group espera un aumento de los ingresos y tiene como objetivo un ligero aumento del EBIT* antes de partidas no recurrentes.",
       "Airbus Group tiene como objetivo seguir aumentando su BPA y su dividendo por acción en 2015.")
for f, doc in ((C414, "full-year 2014 release"), (C115, "first-quarter 2015 release"), (C215, "first-half 2015 release"), (C315, "nine-month 2015 release")):
    G(2015, f, doc, W15, "2015 revenues should rise and EBIT* before one-offs should rise slightly, before mergers and acquisitions; EPS and the dividend should rise further", eps_words="a further rise in 2015")
T16 = "2016 EBIT* and EPS* before one-offs should be stable on 2015, before mergers and acquisitions and on a constant perimeter; more than 650 deliveries"
L16 = "; the changed perimeter in defence takes about €200 million off EBIT* and about 20 cents off EPS*, both before one-offs"
E16 = "stable on 2015 before one-offs, on a basis whose 2015 figure the release does not print"
G(2016, C415, "full-year 2015 release", ("Airbus Group espera un EBIT* antes de partidas no recurrentes así como un BPA* antes de partidas no recurrentes estables en comparación con 2015.",), T16, eps_words=E16)
G(2016, C116, "first-quarter 2016 release", ("In 2016, before M&A, Airbus Group expects stable EBIT* before one-off and EPS* before one-off compared to 2015.",), T16, eps_words=E16)
G(2016, C216, "first-half 2016 release", ("Airbus Group espera un EBIT* antes de partidas no recurrentes así como un BPA antes de partidas no recurrentes estables en comparación con 2015",), T16 + L16, eps_words=E16)
quote(C216, "en unos 200 millones de euros, y el PBA* antes de partidas no recurrentes en unos 20 céntimos")
G(2016, C316, "nine-month 2016 release", ("Before M&A, Airbus Group expects stable EBIT* before one-off and EPS* before one-off compared to 2015.",), T16 + L16, eps_words=E16)
T17 = "2017 adjusted EBIT and adjusted EPS should grow by a mid-single-digit percentage on 2016, before mergers and acquisitions and on a constant perimeter; more than 700 deliveries"
L17 = "; the changed perimeter in defence takes about €150 million off adjusted EBIT and about 14 cents off adjusted EPS"
E17 = "adjusted EPS up by a mid-single-digit percentage on a 2016 figure the release does not print"
W17 = "Airbus espera un crecimiento porcentual del EBIT Ajustado y el BPA Ajustado de un solo dígito medio en comparación con 2016"
for f, doc in ((C416, "full-year 2016 release"), (C117, "first-quarter 2017 release"), (C217, "first-half 2017 release"), (C317, "nine-month 2017 release")):
    G(2017, f, doc, (W17,), T17 + (L17 if f != C416 else ""), eps_words=E17)
    quote(f, "más de 700 aviones comerciales")
    if f != C416:
        assert re.search(r"BPA Ajustado en unos 14 céntimos", text(f)), f
DIV = {2013: (C413, 0.75, "el pago de un dividendo de 0,75 euros por acción"), 2014: (C414, 1.20, "1,20 euros por acción el día 3 de junio de 2015"), 2015: (C415, 1.30, "un dividendo para 2015 de 1,30 euros por acción"),
       2016: (C416, 1.35, "dividendo para 2016 de 1,35 euros por acción")}
for fy, (f, v, q_) in DIV.items():
    quote(f, q_)
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": v, "note": f"the dividend for {fy}, proposed {PUB[f]}"})

# ══════════════════════════════════════════════════════════════════
# 6. Dated notes (display only), the cycle and the themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, t, *quotes, **more):
    for q_ in quotes:
        quote(f, q_)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": t, **more})


B375 = "a buyback of up to €3.75 billion over 18 months from April 2013"
note("name", NAM, "Name: EADS has carried the name Airbus Group since the start of 2014, listed as AIRBUS GROUP with the symbol AIR; the legal name waits for the annual meeting of May 2014, a change into an SE for that of 2015 (release registered 2014-01-03, after the close).",
     "EADS Group ha sido rebautizada como \"Airbus Group\"", "la transformación de la estructura jurídica está prevista en mayo de 2015")
note("a350", C413, "A350 XWB: €434 million charged in Q4 2013 for higher costs; the first delivery is planned for the end of 2014 (full-year 2013 release).", "El cargo de 434 millones de euros", "la entrada en servicio para finales de 2014")
note("restructuring", C413, "Restructuring: €292 million provided in Q4 2013 for defence, space and headquarters (full-year 2013 release).", "provisión de 292 millones de euros relativa a la reestructuración")
note("buyback", C413, "Share buyback: €1.9 billion spent in 2013 of up to €3.75 billion (full-year 2013 release).", "1.900 millones de euros dedicados al programa de recompra", capital=B375 + ", €1.9 billion of it spent in 2013")
note("a320", C413, "A320 family: output is to rise to 46 aircraft a month in 2016 (full-year 2013 release).", "aumentar la producción de aviones de pasillo único a 46 unidades al mes en 2016")
note("a380", C114, "A380: the programme is to break even in 2015 (first-quarter 2014 release).", "el objetivo de umbral de rentabilidad en 2015")
note("name", AG14, "Name: the annual meeting of 2014-05-27 approved the legal name Airbus Group N.V., in force from 2 June 2014 (release registered 2014-05-28, after the close).")
note("a330", NEO, "A330neo: launched with first deliveries from the fourth quarter of 2017; its development costs take about 0.7 points off the 2015 target for return on sales (release of 2014-07-14).")
note("a400m", C214, "A400M: the step-by-step military upgrades are somewhat late and being negotiated with the customers (first-half 2014 release).", "se ha incurrido en algún retraso")
note("launchers", C214, "Space launchers: Airbus Group and Safran agreed in June 2014 on a 50/50 joint venture (first-half 2014 release).", "acordaron crear una joint venture 50/50")
note("dassault", C214, "Dassault Aviation: the group is studying ways to sell its stake (first-half 2014 release).", "sigue estudiando opciones de venta de su inversión en Dassault Aviation")
note("portfolio", PORT, "Portfolio: Airbus Defence and Space keeps space, military aircraft and missiles and plans to sell commercial communications and several stakes (release registered 2014-09-16, after the close).",
     "constituirán en el futuro su negocio core")
note("a400m", C314, "A400M: the costs and risks of the late upgrades are being assessed; a contractual right to cancel became exercisable on 2014-11-01, which management thinks most unlikely to be used (nine-month 2014 release).",
     "El 1 de noviembre de 2014 devino susceptible de ejercicio un derecho de cancelación contractual")
note("dassault", DA14, "Dassault Aviation: 810,072 shares sold back to Dassault for about €794 million, the stake falling from 46% to 42%; up to 10% more may be sold by the end of June 2015 (release registered 2014-11-28, after the close).",
     "un importe total de aproximadamente 794 millones de euros", "de un 46 a un 42 por ciento")
note("portfolio", PAT, "Portfolio: the 26.8% stake in Patria goes back to Patria itself (release of 2014-12-09).", "asciende a un 26,8%")
note("policy", GI14, "Outlook of the investor forum: the 2014 and 2015 outlooks are confirmed; disposals are to support EPS in 2015 and 2016 (conclusions registered 2014-12-12).", "Previsiones 2014/15 confirmadas", "Las desinversiones respaldan el crecimiento del BPA en 2015/16")
note("a400m", C414, "A400M: €551 million charged in Q4 2014 for delays; new delivery dates are being negotiated (full-year 2014 release).", "Un cargo neto de 551 millones de euros en el cuarto trimestre debido a retrasos en el programa A400M")
note("dassault", C414, "Dassault Aviation: €383 million of gains in 2014 on 8% of the company and on Patria, within the year's €4,040 million of EBIT* (full-year 2014 release).", "Un total de 383 millones de euros en plusvalías")
note("a320", C414, "A320 family: output is to rise to 50 aircraft a month from the first quarter of 2017 (full-year 2014 release).", "aumenta hasta 50 aviones al mes desde el primer trimestre de 2017")
note("a330", C414, "A330: output falls to six aircraft a month from the first quarter of 2016 (full-year 2014 release).", "disminuye a seis aviones al mes a partir del primer trimestre de 2016")
note("a350", C414, "A350 XWB: the first aircraft was delivered to Qatar Airways in Q4 2014 as planned (full-year 2014 release).", "se entregó el primer A350 XWB a Qatar Airways")
note("launchers", C414, "Space launchers: the joint venture with Safran has started; Safran is to pay €800 million for its half in the second phase (full-year 2014 release).", "Safran realizará una contraprestación económica de 800 millones de euros")
note("dassault", C115, "Dassault Aviation: €697 million of net gain in Q1 2015 on a further 17.5% (first-quarter 2015 release).", "una ganancia neta de 697 millones de euros")
note("name", AG15, "Name: the annual meeting of 2015-05-27 approved the change into a European company, Airbus Group SE (release registered 2015-05-28).", "la conversión en Sociedad Europea")
note("buyback", AG15, "Share buyback: shareholders authorised an exceptional purchase of up to 10% of the shares; the board has yet to decide on it (release registered 2015-05-28).", "un 10% del capital social emitido de la Sociedad para un programa excepcional de recompra",
     capital="an exceptional buyback of up to 10% of the shares authorised")
note("a400m", C215, "A400M: €290 million more charged in Q2 2015 after the accident of 9 May 2015, which stopped flight tests for weeks (first-half 2015 release).", "Un cargo adicional por un importe neto de 290 millones de euros en relación con el programa A400M",
     "Tras el accidente del 9 de mayo de 2015")
note("buyback", C315, "Share buyback: up to €1 billion between 2 November 2015 and 30 June 2016, the shares to be cancelled (nine-month 2015 release).", "entre el 2 de noviembre de 2015 y el 30 de junio de 2016", capital="a buyback of up to €1 billion, due to end on 30 June 2016")
note("dassault", C315, "Dassault Aviation: €748 million of net gain in the first half of 2015 on 18.75% of the company (nine-month 2015 release).", "Una plusvalía neta de 748 millones de euros")
note("a400m", C415, "A400M: €290 million charged in 2015; industrial efficiency and military capability are still a challenge, 11 aircraft delivered (full-year 2015 release).", "Un cargo neto de 290 millones de euros correspondiente al programa A400M", "11 aviones de transporte militar A400M")
note("a380", C415, "A380: the programme broke even for the first time in 2015 (full-year 2015 release).", "por primera vez el umbral de rentabilidad en el programa A380")
note("a330", C415, "A330: output is to return to seven aircraft a month in 2017 (full-year 2015 release).", "tasa de producción del A330 de nuevo a siete aviones al mes para 2017")
note("buyback", C415, "Share buyback: €264 million of up to €1 billion spent in 2015 (full-year 2015 release).", "264 millones de euros gastados en la recompra de acciones", capital="a buyback of up to €1 billion, due to end on 30 June 2016")
note("portfolio", KKR, "Portfolio: Defence Electronics is to go to KKR at an enterprise value of about €1.1 billion, with closing expected in the first quarter of 2017 (release of 2016-03-18, registered on Saturday 2016-03-19).", "KKR ha valorado el negocio de Defence Electronics en un valor empresarial de aproximadamente 1.100 millones de euros",
     "se espera que concluya en el primer trimestre del próximo año")
note("compliance", UK16, "Compliance: the group told the U.K. authorities of inaccuracies in applications for export credit, part of which is suspended (announcement of 2016-04-01, registered 2016-04-04).", "certain inaccuracies relating to applications for export credit financing")
note("a400m", C116, "A400M: gearbox trouble on the engines; the effect on the accounts can't be measured yet and could be significant (first-quarter 2016 release).", "their potential impact on the financial statements, which could be significant")
note("dassault", DA16, "Dassault Aviation: 1.33 million shares sold at €950 and a bond of €1,078 million exchangeable into the rest, €2,379 million in all (release of 2016-06-10).", "Total gross proceeds of € 2,379 million from the combined transactions")
note("a400m", C216, "A400M: €1,026 million charged in the first half of 2016 on the gearbox and on costs; the talks with the customers are open (first-half 2016 release).", "registró un cargo neto adicional de 1.026 millones de euros")
note("a350", C216, "A350 XWB: €385 million charged in Q2 2016 as unit costs fall more slowly than expected (first-half 2016 release).", "en el segundo trimestre se efectuó un cargo de 385 millones de euros")
note("a380", C216, "A380: deliveries are to fall to 12 a year from 2018 (first-half 2016 release).", "ajustada a 12 entregas al año a partir de 2018")
note("launchers", C216, "Space launchers: €1,139 million of net gain on the joint venture with Safran (first-half 2016 release).", "Una plusvalía neta de 1.139 millones de euros relacionada con la creación de la joint venture Airbus Safran Launchers")
note("dassault", C216, "Dassault Aviation: €868 million of net gain in the first half of 2016 on the shares sold and the rest at market value (first-half 2016 release).", "Una ganancia neta de capital de €868 millones")
note("restructuring", INT, "Restructuring: the group's head office merges with commercial aircraft, under one Airbus brand from 1 January 2017 (release of 2016-09-30).", "Fusión de Group y de Commercial Aircraft en una nueva entidad")
note("name", LST, "Name: the listing name becomes AIRBUS from 2 January 2017, symbol AIR unchanged; the legal name waits for the annual meeting of April 2017 (release of 2016-12-14, registered 2016-12-15).", "due to be held in April 2017")
note("a400m", C416, "A400M: €2,210 million charged in 2016, €1.2 billion of it in Q4; the board wants talks with the customers to limit what is left (full-year 2016 release).", "Un cargo neto total de 2.210 millones de euros relacionado con el programa A400M",
     "(incluyendo 1.200 millones de euros en el cuarto trimestre)")
note("restructuring", C416, "Restructuring: €182 million provided in 2016 (full-year 2016 release).", "Una provisión de 182 millones de euros")
note("a320", C416, "A320neo: 68 aircraft delivered in 2016; the ramp-up is difficult and leans on the end of 2017 (full-year 2016 release).", "se entregaron 68 aviones a 17 clientes")
note("a350", C416, "A350 XWB: 49 aircraft delivered in 2016; ten a month is the target for the end of 2018 (full-year 2016 release).", "durante 2016 se entregaron 49 aviones", "10 aviones al mes para finales de 2018")
note("buyback", C416, "Share buyback: the last part of the programme was spent in 2016 (full-year 2016 release).", "en el último tramo del programa de recompra de acciones")
note("launchers", C416, "Space launchers: €1,175 million of net gain in 2016 on the joint venture with Safran (full-year 2016 release).", "Una plusvalía neta de 1.175 millones de euros")
note("compliance", PNF, "Compliance: the U.K. Serious Fraud Office and the French Parquet National Financier investigate the use of third-party consultants and act together (release of 2017-03-16, registered 2017-03-17).",
     "had also opened a preliminary investigation into the same subject")
note("name", AG17, "Name: the annual meeting of 2017-04-12 approved the legal name Airbus SE (release registered that night).", "Los accionistas también han aprobado formalmente el cambio de denominación social")
note("portfolio", C117, "Portfolio: Defence Electronics is sold, a net gain of €560 million in Q1 2017 (first-quarter 2017 release).", "Una plusvalía neta de 560 millones de euros por la desinversión del negocio de Defence Electronics")
note("a400m", C217, "A400M: €70 million charged in the first half of 2017; talks with the customers go on (first-half 2017 release).", "Un cargo neto de 70 millones de euros del programa A400M")
note("a320", C217, "A320neo: 59 aircraft delivered in the first half of 2017; about 200 are still planned for the year, harder to reach because of engine trouble (first-half 2017 release).", "se entregaron 59 aviones", "La entrega de cerca de 200 A320neo continúa en pie para 2017")
note("a380", C217, "A380: deliveries are to be cut to eight in 2019 (first-half 2017 release).", "las entregas para 2019 se ajustarán a ocho aviones")
note("bombardier", CSE, "Bombardier: Airbus is to take 50.01% of the C Series programme, with no cash contribution at closing, subject to approvals (release of 2017-10-16, registered 2017-10-18).", "Airbus will acquire a 50.01% interest in CSALP", "no cash contribution by any of the partners")
note("a400m", C317, "A400M: €150 million charged in nine months of 2017; output is adjusted and delivery dates are still open (nine-month 2017 release).", "Un cargo de 150 millones de euros del programa A400M")
note("a320", C317, "A320neo: 90 aircraft delivered in nine months of 2017; the year is to fall slightly short of the 200 planned for want of engines (nine-month 2017 release).", "ligeramente inferiores a ese objetivo")
note("compliance", C317, "Compliance: the British and French investigations go on and penalties could be material; Airbus also told the U.S. authorities of inaccurate statements under the arms-export rules (nine-month 2017 release).",
     "ha descubierto e informado posteriormente a las autoridades estadounidenses")
note("management", SUC, "Management: Tom Enders will not seek a new term as chief executive in April 2019; Guillaume Faury follows Fabrice Brégier at the head of commercial aircraft in February 2018 (release of 2017-12-15).",
     "no se plantea renovar su mandato a partir de abril de 2019")
F["notes"] = BASE["notes"] + sorted((n for n in F["notes"] if n["published"] >= FIRST), key=lambda n: n["published"])      # the builder takes the last of each kind

CYC15 = "Historically, the market for commercial aircraft has shown cyclical trends, due in part to changes in passenger demand for air travel and cargo activity"
CYC16 = "Historically, order intake for commercial aircraft has shown cyclical trends, due in part to changes in passenger demand for air travel and the air cargo share of freight activity"
F["kind_reads"] = [{"published": PUB[GO15], "source": SID[GO15], "why": f"its own 2015 report says: '{quote(GO15, CYC15)}'"}, {"published": PUB[GO16], "source": SID[GO16], "why": f"its own 2016 report says: '{quote(GO16, CYC16)}'"}]
WORDS = {"CLOUD": r"\bcloud\b|\bnubes?\b", "ECOMMERCE": r"e-commerce|comercio electr|electronic commerce", "STREAMING": r"streaming|cord.cutting", "ENERGY_TRANSITION": r"energy transition|transición energética|decarboni|descarboni"}
READ = [f for f in PUB if PUB[f] >= FIRST and f not in SCANS]
for th, pat in WORDS.items():                               # no document of the range before the 2016 report uses any theme's words
    for f in READ:
        hit = re.search(pat, text(f), re.I)
        assert not hit or f == GO16 and th in ("CLOUD", "ECOMMERCE"), (th, f, hit)
quote(GO16, "greater use of cloud services, integration with extended enterprise")
quote(GO16, "the impact of e-commerce on air cargo volumes")
for th, f, t in (("ECOMMERCE", C314, "ECOMMERCE to physical retail, malls and distribution, and no results release to the nine months of 2014 uses the word"),
                 ("STREAMING", C215, "STREAMING to television networks and pay-TV bundles, and no results release to the first half of 2015 uses the word"),
                 ("ENERGY_TRANSITION", C315, "ENERGY_TRANSITION to oil, gas and coal reserves and refining, and no results release to the nine months of 2015 uses the term"),
                 ("CLOUD", GO16, "CLOUD to on-premise hardware, storage and databases, and its 2016 report names cloud services only as a risk to its own IT systems"),
                 ("ECOMMERCE", GO16, "ECOMMERCE to physical retail, malls and distribution, and its 2016 report names e-commerce only for its effect on air cargo volumes")):
    F["theme_reads"].append({"theme": th, "published": PUB[f], "source": SID[f], "applies": False, "text": t})

# ══════════════════════════════════════════════════════════════════
# 7. The price basis: the company's reports print the 20-day average of the Paris opening prices to each vesting date of its share plan
# ══════════════════════════════════════════════════════════════════
quote(GO16, "The Airbus share value is the average of the opening share price, on the Paris Stock Exchange, during the 20 trading days preceding and including the respective vesting dates.")
AVG, NEAR = [], {"2014-05-28": 50.38, "2014-05-16": 50.22}      # two averages that Yahoo's openings miss by one and two cents: recorded, not asserted
for f, rows in ((GO14, (("2014-05-28", "50,37 €"), ("2014-05-16", "50,24 €"), ("2014-11-19", "46,72 €"))), (GO15, (("2015-05-06", "€ 62.17"), ("2015-11-04", "€ 57.97"))), (GO16, (("2016-05-03", "€56.57"), ("2016-10-31", "€ 53.77")))):
    for day, printed in rows:
        x = {"last_day": day, "days": 20, "field": "open", "value": num(quote(f, printed).replace("€", "")), "published": PUB[f]}
        have = [_q["open"][DAYS_ALL[d]] for d in DAYS if d <= day][-20:]
        assert abs(sum(have) / 20 - NEAR.get(day, x["value"])) < 0.0051, (x, sum(have) / 20)
        if day not in NEAR:
            AVG.append(x)

for k in LISTS:
    old = [x for x in F[k] if x["published"] < FIRST and not x.get("effective", "") >= FIRST]
    assert old == BASE[k], (k, "an earlier fact changed")
    assert all(x["published"] <= CUT for x in F[k]), k
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
F["price_averages_2014_2017"] = AVG
F["record_2014_2017"] = {"order_books_m": {k: v for k, v in BOOK.items() if k not in OLD_BOOKS}, "deliveries_cumulative": {f"{y}-Q{q}": int(v) for (y, q), v in sorted(CUM.items()) if (y, q) > (2013, 3)},
                         "read_by_eye": {SID[f]: list(q_) for f, q_ in SCANS.items()}, "price_averages_near": [{"last_day": "2014-05-28", "printed": 50.37, "series": 50.38}, {"last_day": "2014-05-16", "printed": 50.24, "series": 50.22}], "eps_as_reported": {str(y): v[0] for y, v in EPS.items()}}
F["_doc_2014_2017"] = "2014-2017 appended by retro/generators/air/gen_air_2014.py (retro/README.md, 'AIR 2014-2017'). Do not edit by hand."
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_air_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["guides"]), "outlooks", len(F["notes"]), "notes", n, "strings")
