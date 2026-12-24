#!/usr/bin/env python3
"""
Extend retro/facts/AIR.json (Airbus SE; Euronext Paris: AIR) with 2018-2021: the facts public from 2018-01-01 to 2021-12-31, from the releases
and governance reports on the CNMV's register alone (the company's site is closed by its terms).

    python3 retro/generators/air/fetch_air.py DIR
    python3 -I retro/generators/air/gen_air_2018.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_air_2018.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2017 sheet): this script only appends. Every figure is read from its
own document by a pattern around its label, every rate is computed, every quotation is asserted in its document. A release counts from its own
day when the register shows it before the 17:30 close on a trading day, else from the next trading day. A year-ago figure is the one the same
release prints, so the quarters of 2017 restated for IFRS 15 enter only with the releases of 2018 and the restated year 2017 with the full-year
2018 release. From February 2020 the register keeps two lists with their own numbers (IP: inside information, OIR: other relevant information).
It holds no annual accounts, average share count, tax rate or adjusted EPS for these years. From 2018 the releases value the order book in euros
at the year's end only; a quarter without the value has none here (aircraft on order are shown). --check compares the output with the
committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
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
FIRST, CUT = "2018-01-01", "2021-12-31"
BASE_SHA = "f68930faf1fa3e9d3730edd9986c541abb9e37662c9903e00dfd70a62320f251"
CHECKLIST, _TXT = {}, {}
_c = retro_tool.chart("AIR.PA")
_q = _c["indicators"]["quote"][0]
DAYS_ALL = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): i for i, t in enumerate(_c["timestamp"])}
DAYS = sorted(d for d, i in DAYS_ALL.items() if _q["close"][i] is not None)
nxt = lambda day: next(d for d in DAYS if d > day)
norm = lambda s: re.sub(r"\s+", " ", s)
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the base: the 2008-2017 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads", "business_lines", "kind_reads")
NEW_KEYS = ("_doc_2018_2021", "price_averages_2018_2021", "record_2018_2021")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < FIRST}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2017 facts differ from the committed sheet"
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
def cnmv(sid, n, title, supports, spoken="Spanish", original=None):
    day, t = CNMV[n][0].split(" ")
    assert day in DAYS, (n, day)
    late = t >= "17:30"                                     # Madrid and Paris keep the same time
    lst = {"IP": " (inside information)", "OI": " (other relevant information)"}.get(n[:2], "")
    F["sources"][sid] = {"published": nxt(day) if late else day,
                         "filed": f"registered with the CNMV (Spain) as no. {n.lstrip('IPOR')}{lst} on {day} at {t}, " + ("after the Paris close, so used from the next trading day" if late else "before the Paris close"),
                         "title": title, "url": "https://www.cnmv.es/", "supports": supports, "file": f"R{n}.txt", "document_url": URLS[f"R{n}"], "original_url": URLS[f"R{original or n}"], "language": spoken}
    return f"R{n}"


DOI = cnmv("ES89", "261404", "Airbus release on the declaration of intent for the A400M", "A400M: declaration of intent with the customer nations")
MUN = cnmv("ES90", "261502", "Airbus release on the end of the Munich investigation", "fine in Munich over the Austrian Eurofighter sale")
C417 = cnmv("ES91", "261593", "Airbus full-year 2017 results release", "Q4 and FY2017 figures by division, adjustments, dividend, 2018 outlook")
GO17 = cnmv("ES92", "262552", "Airbus governance chapter of its 2017 report", "market cycle, average share prices of 2017, wording on cloud and e-commerce", "English")
IFR = cnmv("ES93", "263845", "Airbus release on its restated 2017 figures", "2017 revenues restated for IFRS 15, rounded", "English")
C118 = cnmv("ES94", "264797", "Airbus first-quarter 2018 results release", "Q1 2018 figures, 2018 outlook")
C218 = cnmv("ES95", "268373", "Airbus first-half 2018 results release", "Q2 2018 and first-half figures, 2018 outlook, A220")
FAU = cnmv("ES96", "270325", "Airbus release on its next chief executive", "chief executive from April 2019")
C318 = cnmv("ES97", "271078", "Airbus nine-month 2018 results release", "Q3 2018 and nine-month figures, 2018 outlook")
C418 = cnmv("ES98", "274712", "Airbus full-year 2018 results release", "Q4 and FY2018 figures by division, 2017 restated, adjustments, dividend, 2019 outlook")
EK = cnmv("ES99", "274714", "Airbus and Emirates release on the A380 fleet", "end of A380 deliveries in 2021")
GO18 = cnmv("ES100", "275718", "Airbus governance chapter of its 2018 report", "market cycle, wording on cloud and e-commerce", "English")
COM = cnmv("ES101", "277032", "Airbus release on its new executive committee", "Guillaume Faury chief executive")
C119 = cnmv("ES102", "277606", "Airbus first-quarter 2019 results release", "Q1 2019 figures, 2019 outlook")
C219 = cnmv("ES103", "280962", "Airbus first-half 2019 results release", "Q2 2019 and first-half figures, 2019 outlook, A400M")
C319 = cnmv("ES104", "283029", "Airbus nine-month 2019 results release", "Q3 2019 and nine-month figures, 2019 outlook")
SFO = cnmv("ES105", "286238", "Airbus statement on the French, U.K. and U.S. investigations", "agreement in principle with the authorities", "English")
PRI = cnmv("ES106", "286287", "Airbus release on the agreement in principle with the authorities", "size of the provision in the 2019 accounts")
FIN = cnmv("ES107", "286407", "Airbus release on its agreements with the authorities", "size of the penalties")
C419 = cnmv("ES108", "IP8", "Airbus full-year 2019 results release", "Q4 and FY2019 figures by division, adjustments, dividend, 2020 outlook")
QUE = cnmv("ES109", "IP9", "Airbus, Bombardier and Québec release on the A220", "stake in the A220 programme", "English")
GO19 = cnmv("ES110", "OIR778", "Airbus governance chapter of its 2019 report", "market cycle, wording on cloud, three-year average EPS", "English")
LIQ = cnmv("ES111", "IP107", "Airbus release on liquidity in the COVID-19 pandemic", "2020 outlook and 2019 dividend proposal withdrawn, credit line")
RAT = cnmv("ES112", "IP161", "Airbus release on its production rates in the COVID-19 pandemic", "production rates cut by about a third", "English")
C120 = cnmv("ES113", "OIR1823", "Airbus first-quarter 2020 results release", "Q1 2020 figures, no new outlook")
JOB = cnmv("ES114", "IP313", "Airbus release on job cuts in the COVID-19 pandemic", "about 15,000 jobs to go")
WTO = cnmv("ES115", "OIR3585", "Airbus release on the WTO dispute", "launch investment contracts amended", "English")
C220 = cnmv("ES116", "OIR3777", "Airbus first-half 2020 results release", "Q2 2020 and first-half figures, no new outlook", original="OIR3773")
C320 = cnmv("ES117", "OIR5347", "Airbus nine-month 2020 results release", "Q3 2020 and nine-month figures, restructuring provision, cash outlook for Q4 2020")
R21 = cnmv("ES118", "IP683", "Airbus release on its production rates of 2021", "slower rise of A320 output")
C420 = cnmv("ES119", "IP727", "Airbus full-year 2020 results release", "Q4 and FY2020 figures by division, adjustments, no dividend, 2021 outlook")
EXC = cnmv("ES120", "OIR8553", "Airbus release on changes to its executive committee", "wording on the decarbonisation of aviation", "English")
C121 = cnmv("ES121", "OIR8993", "Airbus first-quarter 2021 results release", "Q1 2021 figures, 2021 outlook")
SUP = cnmv("ES122", "OIR9670", "Airbus release on production plans for its suppliers", "planned rates of output to 2023 and beyond")
C221 = cnmv("ES123", "OIR10979", "Airbus first-half 2021 results release", "Q2 2021 and first-half figures, 2021 outlook raised, A350 freighter")
C321 = cnmv("ES124", "OIR12417", "Airbus nine-month 2021 results release", "Q3 2021 and nine-month figures, 2021 outlook raised")
SID = {s["file"][:-4]: k for k, s in F["sources"].items()}
PUB = {f: F["sources"][k]["published"] for f, k in SID.items()}
# the text layer of the 2019 governance chapter is scrambled (its fonts carry no letters): these sentences were read by eye from the page images
BY_EYE = {GO19: {"page 54": "Historically, the Company has experienced that order intake for commercial aircraft has shown cyclical trends, due in part to changes in passenger demand for air travel and the air cargo share of freight activity",
                 "page 60": "All of the above mentioned risks are heightened in the context of the Company's digital transformation, including greater use of cloud services",
                 "page 44": "The three-year Ave EPS was € 3.35 and the three-year Cum FCF was € 11,218 million, after normalisation to align them with policies in force when setting the target (notably IFRS 15 and A220 impacts)."}}
for f in BY_EYE:
    assert "order intake" not in text(f), (f, "the text layer is readable now: read it from there")

# ══════════════════════════════════════════════════════════════════
# 2. The year's facts
# ══════════════════════════════════════════════════════════════════
V = r"(-?\d[\d.]*(?:,\d+)?)(?: ?\(1\))?"                     # a figure, with or without the footnote on restated years
REVP = rf"Ingresos, en millones {V} {V}"
EBITP = rf"EBIT \(declarado\), en millones {V} {V}"
NIP = rf"(?:Beneficio [Nn]eto|Pérdida neta)(?: ?/ ?pérdida neta)?(?: ?\(\d\))? ?,? ?en(?: millones)? {V} {V}"
EPSP = r"(?:[Bb]eneficio|[Pp]érdida|[Aa]cción)[^.\d]{0,40}?(?:\(BPA\) )?(-?\d[,.]\d\d) (-?\d,\d\d) (?:[-+]|\()"
FCFP = rf"[Ff]usiones y adquisiciones(?: y financiación a(?: clientes, en)?)? {V} {V} (?:\S+ )?(?:y financiación a )?(?:clientes|millones)"
YF = {2017: C417, 2018: C418, 2019: C419, 2020: C420}
REV = {y: nums(f, REVP) for y, f in YF.items()}
EBITS = {y: nums(f, EBITP) for y, f in YF.items()}
ADJ = {y: nums(f, rf"EBIT [Aa]justado, en millones {V} {V}") for y, f in YF.items()}
NI = {y: nums(f, NIP) for y, f in YF.items()}
EPS = {2017: nums(C417, r"\(BPA\) (3,71) (1,29)"), 2018: nums(C418, r"\(BPA\) (3,94) (3,05)"), 2019: nums(C419, r"\(BPA\) (-1,75) (3,94)"), 2020: nums(C420, r"Pérdida por acción (-1,45) (-1,75)")}
FCFY = {2017: nums(C417, r"financiación a (2\.949) (1\.408) \+109% clientes"), 2018: nums(C418, r"financiación a (2\.912) (2\.949) - clientes"), 2019: nums(C419, r"financiación a (3\.509) (2\.912) \+21% clientes"),
        2020: nums(C420, r"financiación a (-6\.935) (3\.509) - clientes")}
CASH = {2017: nums(C417, r"tesorería neta, en (13\.391) 11\.113")[0], 2018: nums(C418, r"tesorería neta, en (13\.281) 13\.391")[0], 2019: nums(C419, r"tesorería neta, en (12\.534) 13\.281")[0],
        2020: nums(C420, r"tesorería neta, en millones (4\.312) 12\.534")[0]}
assert REV == {2017: [66767, 66581], 2018: [63707, 59022], 2019: [70478, 63707], 2020: [49912, 70478]}
assert EBITS == {2017: [3421, 2258], 2018: [5048, 2665], 2019: [1339, 5048], 2020: [-510, 1339]} and NI == {2017: [2873, 995], 2018: [3054, 2361], 2019: [-1362, 3054], 2020: [-1133, -1362]}


def groups(f, rows):
    """division: (this year, the year before), EUR millions before consolidation"""
    out = []
    for n, p in rows:
        a, b = nums(f, p)
        out.append([n, a / 1000, pct(a, b)])
    return out


AIRC = "Airbus (aircraft)"                                  # the division's name is Airbus from 2018
GROUPS = {2017: groups(C417, [("Commercial Aircraft", r"Commercial Aircraft (50\.958) (49\.237)"), ("Helicopters", r"Helicopters (6\.450) (6\.652)"), ("Defence and Space", r"Defence and Space (10\.804) (11\.854)")]),
          2018: groups(C418, [(AIRC, r"Airbus (47\.970) (43\.486)"), ("Airbus Helicopters", r"Airbus Helicopters (5\.934) (6\.335)"), ("Airbus Defence and Space", r"Airbus Defence and (11\.063) (10\.596)")]),
          2019: groups(C419, [(AIRC, r"Airbus (54\.775) (47\.970)"), ("Airbus Helicopters", r"Airbus Helicopters (6\.007) (5\.934)"), ("Airbus Defence and Space", r"Airbus Defence and (10\.907) (11\.063)")]),
          2020: groups(C420, [(AIRC, r"Airbus (34\.250) (54\.775)"), ("Airbus Helicopters", r"Airbus Helicopters (6\.251) (6\.007)"), ("Airbus Defence and Space", r"Airbus Defence and (10\.446) (10\.907)")])}
LAST = next(p["fy_actual"] for p in BASE["prints"] if p["quarter"] == "Q4 2016")            # its tax rate (FY10) is the last one public
nim = lambda y: (round(NI[y][0] / REV[y][0] * 100, 2), f"FY{y % 100} net income €{NI[y][0]:,.0f}M / revenues")


def year_facts(fy):
    l, e, s, n = f"FY{fy % 100:02d}", EBITS[fy], REV[fy], nim(min(fy, 2018))      # an excluded year gives no margin for the EPS check
    return {"prev_fy_ebit_margin": round(e[0] / s[0] * 100, 2), "prev_fy_ebit_margin_note": f"{l} EBIT as reported €{e[0]:,.0f}M / revenues €{s[0]:,.0f}M", "prev_fy_sales_growth": pct(*s),
            "prev_fy_ebit_m": e[0], "prev_fy_ebit_prior_m": e[1], "check_net_margin": n[0], "check_net_margin_note": n[1], "tax_rate": LAST["tax_rate"], "tax_note": LAST["tax_note"],
            "cash_label": l, "net_cash_b": CASH[fy] / 1000, "fcf_b": FCFY[fy][0] / 1000, "groups": GROUPS[fy], "groups_basis": f"{l} revenues by division before consolidation"}


# one-offs of each year on its own release (the AAPL FY2002 test and its AVGO FY2018 mirror, on the net figure as for 2014 to 2016)
net = {2017: nums(C417, r"Ajustes por un total neto de (-832) millones")[0], 2018: nums(C418, r"ajustes por un total neto de (-786) millones")[0], 2019: nums(C419, r"ajustes por un total neto de (-5\.607) millones")[0],
       2020: nums(C420, r"ajustes por un total neto de (-2\.216) millones")[0]}
for y in net:
    assert net[y] == EBITS[y][0] - ADJ[y][0], y
fin17 = nums(C417, r"incluyó asimismo unos (1\.100) millones de euros de Ajustes positivos")[0]      # currency and A380 advances, Q4 2017, below EBIT
assert abs(net[2017] + fin17) < NI[2017][0] / 2 and -net[2018] < NI[2018][0]
for f in YF.values():                                       # the adjusted EPS is named, never given a figure
    assert not re.search(r"BPA [Aa]justado (?:de|se situó en|ascendió a|consolidado de) ?-?\d", text(f)), f
    rex(f, r"La conciliación puede verse en la [Pp]resentación a los analistas")
loss = lambda y, e, adj: (f"a loss as the company reports it, €{e:.2f} a share; its figure before adjustments is an EBIT (€{adj:.1f} billion), not a figure per share")
EX = {2019: loss(2019, EPS[2019][0], ADJ[2019][0] / 1000), 2020: loss(2020, EPS[2020][0], ADJ[2020][0] / 1000)}
NOTE17, NOTE17B = "FY17 as reported, no adjusted figure in the release", "FY17 as reported and restated, with its revenues, for IFRS 15 in the full-year 2018 release (€3.71 first printed), the years before it not restated"
ACT = {2017: dict(eps_normalized=EPS[2017][0], normalization_note=NOTE17), 2018: dict(eps_normalized=EPS[2018][0], normalization_note="FY18 as reported, no adjusted figure in the release"),
       **{y: dict(eps_normalized=None, excluded_note=t, normalization_note=f"FY{y % 100} is excluded: {t}") for y, t in EX.items()}}

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
QF = {(2017, 4): C417, (2018, 1): C118, (2018, 2): C218, (2018, 3): C318, (2018, 4): C418, (2019, 1): C119, (2019, 2): C219, (2019, 3): C319, (2019, 4): C419, (2020, 1): C120, (2020, 2): C220, (2020, 3): C320, (2020, 4): C420,
      (2021, 1): C121, (2021, 2): C221, (2021, 3): C321}
# the order book in euros: at the year's end only, and at the end of 2018 without a comparison (another valuation under IFRS 15)
BOOKS = {(2017, 4): nums(C417, r"Cartera de pedidos\(1\), en millones (996\.822) (1\.060\.447)"), (2018, 4): [nums(C418, r"Cartera de pedidos\(4\), en millones (459\.525) N/A N/A")[0], None],
         (2019, 4): nums(C419, r"Cartera de pedidos, en millones (471\.488) (459\.525)"), (2020, 4): nums(C420, r"Cartera de pedidos, en millones (373\.127) (471\.488)")}
quote(C418, "La cartera de pedidos y los pedidos recibidos se cuantifican según la NIIF 15.")
UNITS = {yq: nums(f, r"Airbus, en unidades -?[\d.]+ -?[\d.]+ (?:[-+]\d+%|-) (\d\.\d{3}) (\d\.\d{3})") for yq, f in QF.items() if yq != (2017, 4)}
for (y, q), (a, b) in UNITS.items():
    assert (y - 1, q) not in UNITS or b == UNITS[y - 1, q][0], (y, q)
    if (y, q) not in BOOKS:
        assert not re.search(r"Cartera de pedidos ?(?:\(\d\))?, en millones", text(QF[y, q])), (y, q, "the release values the order book")
CUM = {tuple(int(x) for x in re.findall(r"\d+", k)): v for k, v in BASE["record_2014_2017"]["deliveries_cumulative"].items()}
for yq, p in (((2017, 4), r"un récord de entregas de (718) aviones \(2016: (688) aviones\)"), ((2018, 1), r"un total de (121) aviones comerciales \(1T 2017: (136) aviones\)"), ((2018, 2), r"un total de (303) aviones comerciales \(1S 2017: (306) aviones\)"),
              ((2018, 3), r"un total de (503) aviones comerciales \(9m 2017: (454) aviones\)"), ((2018, 4), r"un total de (800) aviones comerciales \(2017: (718) aviones\)"), ((2019, 1), r"un total de (162) aviones comerciales \(1T 2018: (121) aviones\)"),
              ((2019, 2), r"un total de (389) aviones comerciales \(1S 2018: (303) aviones\)"), ((2019, 3), r"un total de (571) aviones comerciales \(9m 2018: (503) aviones\)"), ((2019, 4), r"la cifra récord de (863) aviones comerciales \(2018: (800) aviones\)"),
              ((2020, 1), r"un total de (122) aviones comerciales \(1T 2019: (162) aviones\)"), ((2020, 2), r"un total de (196) aviones comerciales \(1S 2019: (389) aviones\)"), ((2020, 3), r"un total de (341) aviones comerciales \(9m 2019: (571) aviones\)"),
              ((2020, 4), r"un total de (566) aviones comerciales \(2019: (863) aviones\)"), ((2021, 1), r"un total de (125) aviones comerciales \(1T 2020: (122) aviones\)"), ((2021, 2), r"un total de (297) aviones comerciales \(1S 2020: (196) aviones\)"),
              ((2021, 3), r"un total de (424) aviones comerciales \(9m 2020: (341) aviones\)")):
    CUM[yq], before = nums(QF[yq], p)
    assert before == CUM[yq[0] - 1, yq[1]], (yq, before)
in_quarter = lambda y, q: int(CUM[y, q] - (CUM[y, q - 1] if q > 1 else 0))
NEWM = next(p["ebit_note"] for p in BASE["prints"] if p["quarter"] == "Q3 2017")
IFRS = "the year-ago quarter is restated for IFRS 15"
EN = {(2017, 4): NEWM, **{(2018, q): IFRS for q in (1, 2, 3, 4)}}
quote(C118, "las cifras de 2017 han sido reexpresadas para reflejar la adopción de la NIIF 15")
quote(C418, "Las cifras de 2017 son proforma, reexpresadas por el efecto de las NIIF 15")
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
END_ = {1: "31 March", 2: "30 June", 3: "30 September", 4: "31 December"}
span = {1: "Q1", 2: "first half", 3: "nine months", 4: "full year"}
YE = {2017: 42953.0}                                        # nine months of 2017
TABLE = {}
for (y, q), f in QF.items():
    t2 = lambda s: s.replace("(", r"\(").replace(")", r"\)")
    anchor = rf"{q}T {y} {q}T {y - 1}(?:\(1\))? (?:Variación|Cambio) Ingresos"
    rev, ebit, ni = [nums(f, p, anchor) for p in (REVP, EBITP, NIP)]
    eps = nums(f, EPSP, anchor)
    ry, fy_ = nums(f, REVP), nums(f, FCFP)
    YE[y] = YE.get(y, 0.0) + rev[0]
    assert abs(YE[y] - ry[0]) <= 1, (y, q, "the quarters do not add up to the release's year to date", YE[y], ry[0])
    assert abs(abs(ni[0]) / abs(eps[0]) - 778) < (778 * 0.006 / abs(eps[0])) + 8, (y, q, ni, eps)      # net income over EPS: one steady share count
    dn, dp = in_quarter(y, q), in_quarter(y - 1, q)
    bn, bp = BOOKS.get((y, q), [None, None])
    m, m0 = ebit[0] / rev[0] * 100, ebit[1] / rev[1] * 100
    fm, fm0 = fy_[0] / ry[0] * 100, fy_[1] / ry[1] * 100
    reg = re.search(r"at (\d\d:\d\d), before", F["sources"][SID[f]]["filed"])[1]
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": PUB[f], "source": SID[f], "release": f"{PUB[f]}, before the Paris close",
         "release_time": f"registered in Madrid at {reg}, so public by that day's Paris close",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "ebit_m": ebit[0], "ebit_prior_m": ebit[1], "book_m": bn, "book_prior_m": bp, "deliv": dn, "deliv_prior": dp, "ytd_rev_m": ry[0], "ytd_rev_prior_m": ry[1],
                 "ytd_fcf_m": fy_[0], "ytd_fcf_prior_m": fy_[1], "net_income_m": ni[0], "net_income_prior_m": ni[1]},
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(*rev), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1), "book_b": round(bn / 1000, 3) if bn else None, "book_pct": pct(bn, bp) if bp else None,
         "deliv_pct": pct(dn, dp), "fcf_margin": round(fm, 2), "fcf_margin_bp": round((fm - fm0) * 100, 1), "ytd": span[q], "eps_q": eps[0], "eps_q_prior": eps[1],
         "next_print": f"Q{q % 4 + 1} {y + (q == 4)} print", "ebit_note": EN.get((y, q), "")}
    if (y, q) in UNITS:
        a, b = UNITS[y, q]
        p["book_note"] = (f"{a:,.0f} aircraft on order at {END_[q]} {y} against {b:,.0f} a year before" + ("" if bp else f"; €{bn / 1000:.1f} billion, valued under IFRS 15, with no year-ago figure" if bn else "; the release gives no value in euros"))
    F["prints"].append(p)
    TABLE[p["quarter"]] = (rev, ebit, ni, eps, ry, fy_, dn, dp, p["book_pct"])
    if q == 4:                                              # no average share count or tax rate in a release, and no annual accounts on the register
        p["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100}", **ACT[y], "eps_source": SID[f], "revenue_eur_b": REV[y][0] / 1000, **year_facts(y)}
        assert fy_ == FCFY[y] and ry == REV[y]
    if (y, q) == (2018, 4):                                 # the year 2017 as this release restates it
        p["eps_restated"] = {"fy": 2017, "eps": EPS[2018][1], "replaces": NOTE17, "note": NOTE17B, "revenue_eur_b": REV[2018][1] / 1000}

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks: deliveries, adjusted EBIT and cash only; none gives an EPS or a revenue growth figure
# ══════════════════════════════════════════════════════════════════
def G(fy, f, doc, words, translation, **more):
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": " (...) ".join(quote(f, w) for w in words), "translation": translation, **more})


G(2018, C417, "full-year 2017 release", ("Airbus espera entregar en torno a 800 aviones comerciales", "Un incremento del EBIT Ajustado del 20% aproximadamente."),
  "about 800 deliveries in 2018; adjusted EBIT up by about 20% on 2017's €4,253 million, before the effect of IFRS 15 and mergers and acquisitions; free cash flow at about the 2017 level")
G(2018, C118, "first-quarter 2018 release", ("Airbus espera entregar en torno a 800 aviones comerciales", "la empresa esperar declarar un EBIT Ajustado de 5.200 millones de euros aproximadamente, calculado de acuerdo con la NIIF 15, en 2018."),
  "about 800 deliveries in 2018; adjusted EBIT of about €5.2 billion under IFRS 15, before mergers and acquisitions; free cash flow at about the 2017 level")
G(2018, C218, "first-half 2018 release", ("Airbus se propone entregar alrededor de 800 aviones comerciales, sin incluir la familia A220.", "la compañía espera que el EBIT ajustado sea de aproximadamente 5.000 millones de euros."),
  "about 800 deliveries in 2018 and 18 more of the A220; adjusted EBIT of about €5.2 billion, or about €5.0 billion with the A220")
G(2018, C318, "nine-month 2018 release", ("Airbus se propone entregar alrededor de 800 aviones comerciales en 2018. En este objetivo están incluidos unos 18 aviones A220", "un EBIT ajustado antes de fusiones y adquisiciones de aproximadamente 5.000 millones de euros en 2018."),
  "about 800 deliveries in 2018, about 18 of the A220 among them; adjusted EBIT of about €5.0 billion; free cash flow about €0.3 billion lower for the A220")
W19 = ("Airbus se propone entregar entre 880 y 890 aviones comerciales en 2019.", "Ajustado de aproximadamente +15% en comparación con 2018")
T19 = "880 to 890 deliveries in 2019; adjusted EBIT up by about 15% on 2018 and free cash flow of about €4 billion, before mergers and acquisitions"
G(2019, C418, "full-year 2018 release", W19, T19)
G(2019, C119, "first-quarter 2019 release", W19, T19)
G(2019, C219, "first-half 2019 release", (W19[0], "ajustado de aproximadamente +15% en comparación con 2018"), T19)
G(2019, C319, "nine-month 2019 release", ("Airbus tiene como objetivo entregar en torno a 860 aviones comerciales en 2019", "Airbus mantiene su incremento del EBIT ajustado previsto de aproximadamente un 15% más comparado con 2018."),
  "about 860 deliveries in 2019; adjusted EBIT still up by about 15% on 2018; free cash flow now of about €3 billion")
G(2020, C419, "full-year 2019 release", ("Airbus se propone entregar en torno a 880 aviones comerciales en 2020.", "Airbus espera conseguir un EBIT ajustado de aproximadamente 7.500 millones de euros"),
  "about 880 deliveries in 2020; adjusted EBIT of about €7.5 billion and free cash flow of about €4 billion before the penalties, assuming no major disruption, including from the coronavirus")
G(2020, LIQ, "release of 2020-03-23", ("Debido a la visibilidad limitada por la evolución de la situación relativa al COVID-19, se retiran las previsiones para 2020.",), "the 2020 outlook is withdrawn because of the limited visibility in the pandemic", withdrawn=True)
NONE20 = "no se realizan nuevas previsiones."
G(2020, C120, "first-quarter 2020 release", ("Las previsiones para 2020 también se retiraron en marzo.", NONE20), "the 2020 outlook was withdrawn in March; no new one is given")
G(2020, C220, "first-half 2020 release", ("En el mes de marzo se retiró la previsión de la compañía para el ejercicio 2020.", NONE20), "the 2020 outlook was withdrawn in March; no new one is given")
G(2020, C320, "nine-month 2020 release", ("no se publican nuevas previsiones sobre entregas de aviones comerciales o EBIT.", "al menos, el punto de equilibrio en el flujo de caja libre antes de fusiones y adquisiciones y financiación a clientes en el cuarto trimestre de 2020."),
  "no new outlook for deliveries or EBIT; free cash flow should at least break even in the fourth quarter of 2020")
W21, T21 = ("El mismo número de entregas de aviones comerciales que en 2020; ● Un EBIT ajustado de 2.000 millones de euros;",), "at least as many deliveries in 2021 as in 2020 (566), adjusted EBIT of at least €2 billion and free cash flow at least at breakeven"
G(2021, C420, "full-year 2020 release", W21, T21)
G(2021, C121, "first-quarter 2021 release", W21, T21)
G(2021, C221, "first-half 2021 release", ("la entrega de 600 aviones comerciales; ● un EBIT ajustado de 4.000 millones de euros;",), "about 600 deliveries in 2021, adjusted EBIT of about €4 billion and free cash flow of about €2 billion")
G(2021, C321, "nine-month 2021 release", ("La entrega de 600 aviones comerciales; ● Un EBIT ajustado de 4.500 millones de euros;",), "about 600 deliveries in 2021, adjusted EBIT of about €4.5 billion and free cash flow of about €2.5 billion")
for f, v, q_, t in ((C417, 1.50, "un dividendo para 2017 de 1,50 euros por acción", "the dividend for 2017, proposed {}"), (C418, 1.65, "un dividendo para 2018 de 1,65 euros por acción", "the dividend for 2018, proposed {}"),
                    (C419, 1.80, "un dividendo para 2019 de 1,80 euros por acción", "the dividend for 2019, proposed {}"), (LIQ, 0.0, "retirar la propuesta de dividendo de 2019 de 1,80 euros por acción", "no dividend for 2019: the proposal of €1.80 is withdrawn ({})"),
                    (C420, 0.0, "no se propondrá el reparto de dividendos para el ejercicio 2020", "no dividend for 2020 ({})")):
    quote(f, q_)
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": v, "note": t.format(PUB[f])})

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (display only), the cycle and the themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, t, *quotes, **more):
    for q_ in quotes:
        quote(f, q_)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": t, **more})


note("a400m", DOI, "A400M: a declaration of intent with the customer nations sets the frame for a contract amendment in 2018; the loss provision may rise by a significant amount in the 2017 accounts (release registered 2018-02-07, after the close).",
     "una declaración de intenciones", "Se está valorando un incremento, que podría ser significativo, de la provisión")
note("compliance", MUN, "Compliance: the Munich prosecutor closes the case on the Austrian Eurofighter sale of 2003 with a fine of €81.25 million (release registered 2018-02-12).", "81 millones 250 mil euros")
note("a400m", C417, "A400M: €1,299 million charged in 2017, €1,149 million of it in Q4, on the new schedule and capabilities (full-year 2017 release).", "El cargo neto total de 1.299 millones de euros relacionado con el programa A400M, incluidos los 1.149 millones de euros en el cuarto trimestre")
note("a320", C417, "A320neo: 181 aircraft delivered in 2017; a new engine problem at Pratt & Whitney is being assessed for the deliveries of 2018 (full-year 2017 release).", "Se entregaron en total 181 aviones de la familia A320neo", "Un nuevo problema ha surgido recientemente")
note("a350", C417, "A350 XWB: 78 aircraft delivered in 2017; ten a month is still the target for the end of 2018 (full-year 2017 release).", "78 A350 XWB", "10 aviones para el final de 2018")
note("accounting", C417, "Accounting: 2017's EPS holds a strong gain on revalued financial instruments and refundable A380 advances, about €1.1 billion of net income in Q4; IFRS 15 applies from 2018 (full-year 2017 release).",
     "El BPA incluyó asimismo un fuerte efecto positivo, principalmente de la revaluación de instrumentos financieros y partidas del balance", "un ajuste de la inversión inicial reembolsable del A380")
note("accounting", IFR, "Accounting: under IFRS 15, in force from 2018, the revenues of 2017 are €59 billion instead of the €67 billion reported (release of 2018-04-09).", "it generated reported revenues of € 67 billion - or € 59 billion restated for IFRS 15")
note("a400m", C218, "A400M: €98 million more provided in the first half of 2018, mainly for price rises; the contract amendment is planned for the end of the year (first-half 2018 release).", "La actualización de la provisión por valor de 98 millones de")
note("a320", C218, "A320neo: 110 aircraft delivered in the first half of 2018 (first-half 2018 release).", "Se entregaron un total de 110 aviones A320neo")
note("bombardier", C218, "A220: the former C Series joins the range; it is expected to take about €0.2 billion off 2018's adjusted EBIT and €0.3 billion off free cash flow (first-half 2018 release).",
     "Se espera que la integración del A220(3) reduzca el EBIT ajustado en una cifra estimada de 200 millones de euros")
note("management", FAU, "Management: Guillaume Faury is to follow Tom Enders as chief executive after the annual meeting of 10 April 2019 (release registered 2018-10-08, after the close).", "sucederá a Tom Enders")
note("bombardier", C318, "A220: the programme is consolidated from 1 July 2018; its effect on 2018's adjusted EBIT is smaller than first estimated (nine-month 2018 release).", "El 1 de julio de 2018 se consolidó en Airbus el programa de los aviones A220.", "menor de lo estimado en 1S")
note("a380", C418, "A380: €463 million of net charge in 2018 on the end of the programme (full-year 2018 release).", "Un cargo neto negativo por valor de -463 millones de euros en el programa A380")
note("a380", EK, "A380: Emirates cuts its order from 162 to 123 aircraft and Airbus ends deliveries in 2021; 3,000 to 3,500 jobs may be affected over three years (release of 2019-02-14).",
     "Emirates reducirá su libro de pedidos de A380 de 162 a 123 aviones", "Airbus cesará las entregas del A380 en 2021", "entre 3.000 y 3.500 puestos de trabajo")
note("a400m", C418, "A400M: €436 million more charged in 2018; the new terms are negotiated with the customers (full-year 2018 release).", "Un cargo neto adicional por valor de -436 millones de euros en el programa A400M", "El programa A400M ha negociado una nueva base con los clientes")
note("a320", C418, "A320 family: 60 aircraft a month are planned for mid-2019 and 63 for 2021; 386 of the A320neo delivered in 2018 (full-year 2018 release).", "60 aviones a mediados de 2019, con el objetivo de llegar a 63 en 2021", "Las entregas de la familia A320neo aumentaron a 386 unidades")
note("a350", C418, "A350 XWB: 93 aircraft delivered in 2018; output reached ten a month in Q4 2018 (full-year 2018 release).", "93 A350", "10 aviones en el cuarto trimestre de 2018")
note("accounting", C418, "Accounting: order books are valued under IFRS 15 from the end of 2018 (€460 billion), which can't be compared with the list-price value of €997 billion a year before (full-year 2018 release).", "era de 460.000 millones de euros")
quote(C417, "están basadas en precios brutos de catálogo")
note("management", COM, "Management: Guillaume Faury is chief executive since the annual meeting of 10 April 2019, with a new executive committee (release of 2019-04-11).", "liderado por el CEO Guillaume Faury")
note("a400m", C219, "A400M: the contract amendment with the customer nations was signed in Q2 2019; its cost was in the accounts of 2018 (first-half 2019 release).", "se firmó la modificación del contrato del A400M con la OCCAR", "se reflejó en los resultados de 2018")
note("compliance", SFO, "Compliance: an agreement in principle is reached with the French, British and U.S. authorities, subject to the courts (statement of 2020-01-28).", "it has reached agreement in principle")
note("compliance", PRI, "Compliance: if the courts approve the agreements, Airbus will book €3.6 billion for penalties in its 2019 accounts (release registered 2020-01-29).", "una provisión de 3.600 millones de euros")
note("compliance", FIN, "Compliance: final agreements with the French, British and U.S. authorities end the investigations; the penalties are €3,598 million plus interest and costs (release registered 2020-02-03).", "Airbus ha acordado pagar penalidades de 3.598 millones de euros más intereses y costes")
note("a400m", C419, "A400M: €1.2 billion charged in Q4 2019 as fewer export deliveries are expected during the launch contract (full-year 2019 release).", "ha identificado un cargo de 1.200 millones de euros en el cuarto trimestre de 2019")
note("restructuring", C419, "Restructuring: €103 million charged in 2019 for the plan at Premium AEROTEC (full-year 2019 release).", "-103 millones de euros relacionados con el plan de reestructuración de Premium AEROTEC")
note("bombardier", QUE, "A220: Bombardier leaves the programme for US$591 million; Airbus now holds 75% and Québec 25% (release of 2020-02-13).", "Bombardier will receive US$591M", "to 75 percent for Airbus and 25 percent for the Government of Québec")
note("covid", LIQ, "COVID-19: a new credit line of €15 billion lifts available liquidity to about €30 billion; the outlook and the dividend proposal are withdrawn (release of 2020-03-23).", "una nueva línea de crédito por un importe de 15.000 millones de euros", "La liquidez disponible se sitúa actualmente en aproximadamente 30.000 millones de euros")
note("a320", RAT, "A320 family: output is cut to 40 aircraft a month in the pandemic; across all types the cut is about a third (release of 2020-04-08, registered 2020-04-09).", "a reduction of the pre-coronavirus average rates of roughly one third", "A320 to rate 40 per month")
note("a330", RAT, "A330: output is cut to two aircraft a month in the pandemic (release of 2020-04-08, registered 2020-04-09).", "A330 to rate 2 per month")
note("a350", RAT, "A350 XWB: output is cut to six aircraft a month in the pandemic (release of 2020-04-08, registered 2020-04-09).", "A350 to rate 6 per month")
note("restructuring", JOB, "Restructuring: about 15,000 jobs are to go by the summer of 2021; air traffic is not expected back at its former level before 2023, or even 2025 (release of 2020-06-30, registered 2020-07-01).", "alrededor de 15.000 empleos hasta el verano de 2021", "antes del 2023 o incluso del 2025")
note("tariffs", WTO, "Trade dispute: the French and Spanish launch-investment contracts of the A350 are amended to end the WTO case behind the U.S. tariffs (release of 2020-07-24).", "this is the final step to stop the long-standing dispute")
note("covid", C220, "COVID-19: €0.9 billion of charges in adjusted EBIT in the first half of 2020 (first-half 2020 release).", "-900 millones de euros por cargos asociados por covid-19")
note("a350", C220, "A350 XWB: output goes from six to five aircraft a month for now (first-half 2020 release).", "un ligero ajuste en la cadencia del A350 de 6 a 5 aviones al mes")
note("a380", C220, "A380: €332 million charged in the first half of 2020 (first-half 2020 release).", "-332 millones de euros relacionados con el coste del programa A380")
note("covid", C320, "COVID-19: about 135 finished aircraft could not be delivered at the end of September 2020 (nine-month 2020 release).", "se había reducido a unas 135 unidades")
note("restructuring", C320, "Restructuring: €1.2 billion provided in Q3 2020 for the group-wide plan (nine-month 2020 release).", "-1.200 millones de euros contabilizados en el tercer trimestre relativos al plan de reestructuración de toda la compañía")
note("a320", R21, "A320 family: output is to rise from 40 a month to 43 in Q3 and 45 in Q4 2021, slower than planned before (release registered 2021-01-21, after the close).", "hasta 43 en el tercer trimestre y 45 en el cuarto trimestre de 2021")
note("covid", C420, "COVID-19: €1.1 billion of charges in 2020's adjusted EBIT; the commercial market is expected back at its former level between 2023 and 2025 (full-year 2020 release).", "También incluye -1.100 millones de euros de cargos relacionados con el covid-19")
quote(R21, "vuelva a los niveles anteriores al COVID-19 entre 2023 y 2025")
note("restructuring", C420, "Restructuring: €1,202 million charged in 2020 for the group-wide plan (full-year 2020 release).", "-1.202 millones de euros relativos al plan de reestructuración de la compañía")
note("a380", C420, "A380: €385 million charged in 2020 (full-year 2020 release).", "-385 millones de euros relacionados con el coste del programa A380")
note("a320", SUP, "A320 family: suppliers are asked to prepare for 64 aircraft a month by Q2 2023, with 70 and 75 studied for later (release of 2021-05-27).", "una cadencia firme de 64 para el segundo trimestre de 2023")
note("a350", C221, "A350: the board has approved a freighter version (first-half 2021 release).", "El Consejo de Administración aprueba el avión de transporte derivado del A350")
note("a380", C221, "A380: €145 million of net gain in the first half of 2021, mostly on a provision for a former plant in Toulouse (first-half 2021 release).", "+145 millones de euros relacionados con el programa A380", "la liberación de una provisión asociada a la antigua planta Lagardère del A380 en Toulouse")
note("a320", C321, "A320 family: 65 aircraft a month are planned by the summer of 2023 (nine-month 2021 release).", "una cadencia mensual de 65 aviones de aquí al verano de 2023")
note("a330", C321, "A330: output is to rise from about two to nearly three aircraft a month at the end of 2022 (nine-month 2021 release).", "de unos 2 a casi 3 aviones a finales de 2022")
F["notes"] = BASE["notes"] + sorted((n for n in F["notes"] if n["published"] >= FIRST), key=lambda n: n["published"])      # the builder takes the last of each kind

CYC = "Historically, order intake for commercial aircraft has shown cyclical trends, due in part to changes in passenger demand for air travel and the air cargo share of freight activity"
for f, y, s in ((GO17, 2017, quote(GO17, CYC)), (GO18, 2018, quote(GO18, CYC)), (GO19, 2019, BY_EYE[GO19]["page 54"])):
    F["kind_reads"].append({"published": PUB[f], "source": SID[f], "why": f"its own {y} report says: '{s}'"})
WORDS = {"CLOUD": r"\bcloud\b|\bnubes?\b", "ECOMMERCE": r"e-commerce|comercio electr|electronic commerce", "STREAMING": r"streaming|cord.cutting",
         "ENERGY_TRANSITION": r"energy transition|transición energética|decarboni|descarboni", "EV": r"electric (?:vehicle|car)|vehículos? eléctric|coches? eléctric|\bEVs?\b", "CRYPTO": r"crypto|cripto|bitcoin|blockchain"}
for th, pat in WORDS.items():
    for n, (when, _) in CNMV.items():
        if FIRST <= when[:10] <= CUT and f"R{n}" != GO19:   # every document of the range on the register, used here or not
            hit = re.search(pat, text(f"R{n}"), re.I)
            assert not hit or (th in ("CLOUD", "ECOMMERCE") and f"R{n}" in (GO17, GO18)) or (th == "ENERGY_TRANSITION" and f"R{n}" == EXC), (th, n, hit)
CLO, ECO = "CLOUD to on-premise hardware, storage and databases, and its {} report names cloud services only as a risk to its own IT systems", "ECOMMERCE to physical retail, malls and distribution, and its {} report names e-commerce only for its effect on air cargo volumes"
quote(GO17, "greater use of cloud services, integration with the extended enterprise")
quote(GO17, "the impact of e-commerce on air cargo volumes")
quote(GO18, "greater use of cloud services, increasingly capable adversaries")
quote(GO18, "or the impact of e-commerce")
quote(EXC, "the decarbonisation of the aviation sector becoming a central ambition for our industry")
for th, f, t in (("CLOUD", GO17, CLO.format(2017)), ("ECOMMERCE", GO17, ECO.format(2017)), ("CLOUD", GO18, CLO.format(2018)), ("ECOMMERCE", GO18, ECO.format(2018)),
                 ("EV", C319, "EV to makers of combustion-engine vehicles, their suppliers and fuel retail, and no results release to the nine months of 2019 speaks of electric vehicles"),
                 ("CLOUD", GO19, CLO.format(2019)), ("CRYPTO", C220, "CRYPTO to payment networks, banks and exchanges, and no results release to the first half of 2020 uses the word"),
                 ("ENERGY_TRANSITION", EXC, "ENERGY_TRANSITION to oil, gas and coal reserves and refining; its release of 2021-04-12 names the decarbonisation of aviation as an ambition of its industry, not as a loss of demand")):
    F["theme_reads"].append({"theme": th, "published": PUB[f], "source": SID[f], "applies": False, "text": t})

# ══════════════════════════════════════════════════════════════════
# 6. The price basis: 20-day averages of the Paris opening prices to the vesting dates of the share plan, as in the earlier reports
# ══════════════════════════════════════════════════════════════════
quote(GO17, "The Airbus share value is the average of the opening share price, on the Paris Stock Exchange, during the 20 trading days preceding and including the respective vesting dates.")
AVG = []
mean20 = lambda day: sum(_q["open"][DAYS_ALL[d]] for d in [d for d in DAYS if d <= day][-20:]) / 20
for day, v in (("2017-05-03", 72.12), ("2017-11-03", 81.92)):
    assert re.search(rf"€.?{v}", text(GO17)), v
    assert abs(mean20(day) - v) < 0.0051, (day, v, mean20(day))
    AVG.append({"last_day": day, "days": 20, "field": "open", "value": v, "published": PUB[GO17]})
# the values of 2018 and 2019 in the later reports are capped at 200% of the price at grant (€46.17 and €47.45): €92.34 and €94.90; €94.40 for May 2018 is neither the cap nor the average
quote(GO18, "€ 94.40")
NEAR = [{"last_day": "2018-05-03", "printed": 94.40, "series": round(mean20("2018-05-03"), 2)}]

for k in LISTS:
    assert [x for x in F[k] if x["published"] < FIRST] == BASE[k], (k, "an earlier fact changed")
    assert all(x["published"] <= CUT for x in F[k]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]) or k in ("notes", "theme_reads", "company_names"), k
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
F["price_averages_2018_2021"] = AVG
F["record_2018_2021"] = {"order_books_m": {f"{y}-12-31": b[0] for (y, q), b in BOOKS.items()}, "aircraft_on_order": {f"{y}-{END[q]}": int(u[0]) for (y, q), u in UNITS.items()},
                         "deliveries_cumulative": {f"{y}-Q{q}": int(v) for (y, q), v in sorted(CUM.items()) if (y, q) > (2017, 3)}, "read_by_eye": {SID[f]: q_ for f, q_ in BY_EYE.items()}, "price_averages_near": NEAR,
                         "eps_as_reported": {str(y): v[0] for y, v in EPS.items()}, "ebit_adjusted_m": {str(y): v[0] for y, v in ADJ.items()}, "net_adjustments_m": {str(y): v for y, v in net.items()}}
F["_doc_2018_2021"] = "2018-2021 appended by retro/generators/air/gen_air_2018.py (retro/README.md, 'AIR 2018-2021'). Do not edit by hand."
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_air_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if os.environ.get("TABLE"):
    for k, v in TABLE.items():
        print(k, *v)
print(OUT, len(F["prints"]), "prints", len(F["guides"]), "outlooks", len(F["notes"]), "notes", n, "strings")
