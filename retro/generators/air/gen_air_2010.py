#!/usr/bin/env python3
"""
Extend retro/facts/AIR.json (EADS N.V., Euronext Paris: EAD) with 2010-2013: the facts public from 2010-01-01 to 2013-12-31, from the
releases on the CNMV's register and the company's own documents.

    python3 retro/generators/air/fetch_air.py DIR
    python3 -I retro/generators/air/gen_air_2010.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_air_2010.json

Every earlier source, vintage, print, outlook, dividend, note and record is asserted unchanged (BASE_SHA is the committed 2008-2009
sheet): this script only appends. Every figure is read from its own document by a pattern around its label, every rate is computed, every
quotation is asserted in its document. A release counts from its own day when the register shows it before the 17:30 close, else from the
next trading day; a registration document from the trading day after its approval. A year-ago figure is the one the same release prints,
so the restated quarters of 2012 (IAS 19) enter only with the releases of 2013. --check compares the output with the committed sheet
(cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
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
FIRST, CUT = "2010-01-01", "2013-12-31"
BASE_SHA = "bcbacd20195654a4b906def19af30a2076c4135210bb9adbdf6d56af91d80d31"
CHECKLIST, _TXT = {}, {}
_c = retro_tool.chart("AIR.PA")
_q = _c["indicators"]["quote"][0]
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None})
nxt = lambda day: next(d for d in DAYS if d > day)
norm = lambda s: re.sub(r"\s+", " ", s)
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the base: the 2008-2009 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions")
NEW_KEYS = ("_doc_2010_2013", "theme_reads", "price_points_2010_2013", "record_2010_2013")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < FIRST}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2009 facts differ from the committed sheet"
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
    o = original or n
    day, t = CNMV[o][0].split(" ")
    late = t >= "17:30"                                    # Madrid and Paris keep the same time
    again = f"; read in no. {n}, registered {CNMV[n][0].replace(' ', ' at ')}" if o != n else ""
    F["sources"][sid] = {"published": nxt(day) if late else day,
                         "filed": f"registered with the CNMV (Spain) as no. {o} on {day} at {t}, " + ("after the Paris close, so used from the next trading day" if late else "before the Paris close") + again,
                         "title": title, "url": "https://www.cnmv.es/", "supports": supports, "file": f"R{n}.txt", "document_url": URLS[f"R{n}"], "original_url": URLS[f"R{o}"], "language": spoken}
    return f"R{n}"


def approved(sid, f, title, supports, day):
    F["sources"][sid] = {"published": nxt(day), "filed": f"approved by the Dutch AFM on {day}, no hour given, so used from the next trading day", "title": title,
                         "url": "https://www.eads.com/", "supports": supports, "file": f + ".txt", "document_url": URLS[f], "language": "English"}
    return f


A3 = cnmv("ES17", "122088", "EADS release on the agreement in principle on the A400M", "A400M: contract price, provision for 2009")
C409 = cnmv("ES18", "122089", "EADS full-year 2009 results release", "Q4 and FY2009 figures by division, no dividend, 2010 outlook")
C110 = cnmv("ES19", "125309", "EADS first-quarter 2010 results release", "Q1 2010 figures, 2010 outlook")
C210 = cnmv("ES20", "128818", "EADS first-half 2010 results release", "Q2 2010 and first-half figures, 2010 outlook", original="128778")
A11 = cnmv("ES21", "132784", "EADS and Airbus release on the A400M agreement with the customer nations", "A400M: end of the negotiations")
C310 = cnmv("ES22", "132948", "EADS nine-month 2010 results release", "Q3 2010 and nine-month figures, 2010 outlook")
C410 = cnmv("ES23", "139870", "EADS full-year 2010 results release", "Q4 and FY2010 figures by division, dividend, 2011 outlook")
VEC = cnmv("ES24", "141113", "Eurocopter release on the offer for Vector Aerospace", "price of Vector Aerospace")
A47 = cnmv("ES25", "141896", "EADS release on the signed A400M contract amendment", "A400M: contract amendment signed")
C111 = cnmv("ES26", "143897", "EADS first-quarter 2011 results release", "Q1 2011 figures, 2011 outlook")
AGM = cnmv("ES27", "144218", "EADS documentation for the annual general meeting of 2011", "share prices of 2010, market cycle")
SAT = cnmv("ES28", "148344", "Airbus release on the planned offer for Satair", "price of Satair")
C211 = cnmv("ES29", "148617", "EADS first-half 2011 results release", "Q2 2011 and first-half figures, 2011 outlook")
VIZ = cnmv("ES30", "148725", "EADS release on the acquisition of Vizada", "price of Vizada")
C311 = cnmv("ES31", "153071", "EADS nine-month 2011 results release", "Q3 2011 and nine-month figures, EPS before one-offs of 2010, 2011 outlook")
C411 = cnmv("ES32", "159897", "EADS full-year 2011 results release", "Q4 and FY2011 figures by division, EPS* before one-offs, dividend, 2012 outlook")
C112 = cnmv("ES33", "164139", "EADS first-quarter 2012 results release", "Q1 2012 figures, 2012 outlook")
C212 = cnmv("ES34", "171141", "EADS first-half 2012 results release", "Q2 2012 and first-half figures, 2012 outlook")
B12 = cnmv("ES35", "173502", "EADS release on a possible combination with BAE Systems", "talks with BAE Systems")
B10 = cnmv("ES36", "174685", "BAE Systems and EADS announcement on the end of their talks", "end of the talks", "English")
C312 = cnmv("ES37", "176449", "EADS nine-month 2012 results release", "Q3 2012 and nine-month figures, 2012 outlook")
GOV = cnmv("ES38", "178394", "EADS release on its governance and shareholding structure", "new governance, planned share buyback")
C412 = cnmv("ES39", "182822", "EADS full-year 2012 results release", "Q4 and FY2012 figures by division, EPS* before one-offs, dividend, 2013 outlook", original="182818")
EGM = cnmv("ES40", "184572", "EADS release on the extraordinary general meeting of 2013", "governance and buyback approved")
BUY = cnmv("ES41", "184704", "EADS release on the new board and the share buyback programme", "buyback of up to €3.75 billion")
BUF = cnmv("ES42", "185277", "EADS release on share purchases under the buyback programme", "shares bought from the French state and in Daimler's placing")
C113 = cnmv("ES43", "187208", "EADS first-quarter 2013 results release", "Q1 2013 figures, 2013 outlook")
CA1 = cnmv("ES44", "190099", "EADS notice on the first cancellation of repurchased shares", "47,648,691 shares cancelled")
C213 = cnmv("ES45", "191392", "EADS first-half 2013 results release", "Q2 2013 and first-half figures, 2013 outlook, strategy review")
CA2 = cnmv("ES46", "193476", "EADS notice on the second cancellation of repurchased shares", "5,548,541 shares cancelled")
C313 = cnmv("ES47", "195180", "EADS nine-month 2013 results release", "Q3 2013 and nine-month figures, 2013 outlook")
RES = cnmv("ES48", "196634", "EADS release on the restructuring of defence and space", "5,800 jobs to go by the end of 2016")
GIF = cnmv("ES49", "196708", "EADS release on its Global Investor Forum 2013", "dividend policy, new name and symbol from January 2014")
V09 = approved("EA12", "eads-registration-document-2009", "EADS Registration Document 2009", "market cycle, average share count 2009", "2010-04-21")
V10 = approved("EA13", "financial-statements-2010", "EADS Financial Statements 2010 (Registration Document, part 2)", "FY2010 income statement and share count", "2011-04-19")
V11 = approved("EA14", "eads-registration-document-2011_0", "EADS Registration Document 2011", "market cycle, average share count and tax 2011", "2012-04-12")
V12 = approved("EA15", "eads-registration-document-2012", "EADS Registration Document 2012", "market cycle, average share count and tax 2012", "2013-04-03")
quote(V09, "Autoriteit Financiële Markten (the “AFM”) on 21 April 2010")
quote(V12, "Autoriteit Financiële Markten (the “AFM”) on 3 April 2013")
for d in ("19 April 2011", "12 April 2012"):               # the approval days of the 2010 and 2011 documents, stated in the 2012 one
    quote(V12, d)
SID = {s["file"][:-4]: k for k, s in F["sources"].items()}
PUB = {f: F["sources"][k]["published"] for f, k in SID.items()}

# ══════════════════════════════════════════════════════════════════
# 2. The annual history
# ══════════════════════════════════════════════════════════════════
B = BASE["history_vintages"][-1]
REV = {y: v * 1000 for y, v in B["revenue_eur_b"].items()}
for y, f, p in (("2009", C409, r"Ingresos, en millones (42\.822) (43\.265)"), ("2010", C410, r"Ingresos, en millones (45\.752) (42\.822)"),
                ("2011", C411, r"Ingresos, en millones (49\.128) (45\.752)"), ("2012", C412, r"Ingresos, en millones (56\.480) (49\.128)")):
    now, before = nums(f, p)
    assert round(before) == round(REV[str(int(y) - 1)]), y
    REV[y] = now
SHARES = dict(B["shares_m"])
for y, f, p in (("2009", V09, r"(809,698,631) shares, reflecting the weighted average number of shares"), ("2010", V10, r"Weighted average number of ordinary shares (810,693,339) 809,698,631"),
                ("2011", V11, r"used to calculate earnings per share was (812,507,288) shares"), ("2012", V12, r"calculate earnings per share was (819,378,264) shares")):
    SHARES[y] = round(int(rex(f, p)[0].replace(",", "")) / 1e6, 3)
rep = {"2009": nums(C409, r"Beneficio por Acción \(BPA\)\(3\) (-0,94) (1,95)")[0], "2010": nums(C410, r"Beneficio por Acción \(BPA\) \(3\) (0,68) (-0,94)")[0],
       "2011": nums(C411, r"Beneficio por Acción \(BPA\) (1,27) (0,68)")[0], "2012": nums(C412, r"Beneficio por Acción \(BPA\) (1,50) (1,27)")[0]}
REPORTED = {**B["eps_reported"], **rep}
# before one-offs, as the company prints it: 2010 in the nine-month 2011 release, 2011 and 2012 in their own full-year releases
eps10 = nums(C311, r"por encima del nivel de 2010 \((0,86) euros\)")[0]
eps11 = nums(C411, r"debería ser superior a 1,65 euros \(ejercicio 2011: (1,39) euros\), sobre la base del Beneficio Neto\* antes de partidas no recurrentes")[0]
eps12 = nums(C412, r"aproximadamente 2,50 euros \(ejercicio 2012: (2,24) €\)")[0]
ni11, ni12 = 1132, 1838
assert nums(C412, r"elevó a (1\.838) millones de euros \(ejercicio 2011: (1\.132) millones €\)") == [ni12, ni11]
assert round(ni11 / SHARES["2011"], 2) == eps11 and round(ni12 / SHARES["2012"], 2) == eps12
assert (rep["2009"], rep["2010"], eps10, eps11, eps12) == (-0.94, 0.68, 0.86, 1.39, 2.24)
# 2009: the loss as reported; its exceptionals are the difference between EBIT* and EBIT (the profit before finance costs and tax)
ebit09, _ = nums(C409, r"EBIT\(2\), en millones (-322) (2\.830)")
pbit09 = nums(V10, r"Profit \(loss\) before finance costs and income taxes 6 1,187 (\(380\)) 2,772")[0]
assert (ebit09 - pbit09) / SHARES["2009"] < 0.08                                          # so the loss stays a loss before exceptionals
quote(C409, "El EBIT* antes de partidas no recurrentes asciende a 2.200 millones de euros")
quote(C409, "cargo de 1.800 millones de euros en el ejercicio")
EX09 = "a loss as the company reports it, €-0.94 a share; its figure before one-offs is an EBIT* (€2.2 billion), not a figure per share"
EXCLUDED = {**B["eps_excluded"], "2009": EX09}


def groups(f, rows, after):
    """division: (this year, the year before), EUR millions before consolidation"""
    out = []
    for name, pattern in rows:
        a, b = nums(f, pattern, after)
        out.append([name, a / 1000, pct(a, b)])
    return out


DIV_ = r"por División Ingresos EBIT"
GROUPS = {
    2009: groups(C409, [("Airbus Commercial", r"Airbus Commercial (26\.370) (26\.524)"), ("Airbus Military", r"Airbus Military (2\.235) (2\.759)"), ("Eurocopter", r"Eurocopter (4\.570) (4\.486)"),
                        ("Astrium", r"Astrium (4\.799) (4\.289)"), ("Defence & Security", r"Defensa & Seguridad (5\.363) (5\.668)"), ("Other Businesses", r"Otras Actividades\(6\) (1\.096) (1\.338)")], DIV_),
    2010: groups(C410, [("Airbus Commercial", r"Airbus Commercial (27\.673) (26\.370)"), ("Airbus Military", r"Airbus Military (2\.684) (2\.235)"), ("Eurocopter", r"Eurocopter (4\.830) (4\.570)"),
                        ("Astrium", r"Astrium (5\.003) (4\.799)"), ("Cassidian", r"Cassidian (5\.933) (5\.363)"), ("Other Businesses", r"Otras Actividades (1\.182) (1\.096)")], DIV_),
    2011: groups(C411, [("Airbus Commercial", r"Airbus Commercial (31\.159) (27\.673)"), ("Airbus Military", r"Airbus Military (2\.504) (2\.684)"), ("Eurocopter", r"Eurocopter (5\.415) (4\.830)"),
                        ("Astrium", r"Astrium (4\.964) (5\.003)"), ("Cassidian", r"Cassidian (5\.803) (5\.933)"), ("Other Businesses", r"Otras Actividades (1\.252) (1\.182)")], DIV_),
    2012: groups(C412, [("Airbus Commercial", r"Airbus Commercial (36\.943) (31\.159)"), ("Airbus Military", r"Airbus Military (2\.131) (2\.504)"), ("Eurocopter", r"Eurocopter (6\.264) (5\.415)"),
                        ("Astrium", r"Astrium (5\.817) (4\.964)"), ("Cassidian", r"Cassidian (5\.740) (5\.803)"), ("Other Businesses", r"Otras Actividades (1\.524) (1\.252)")], DIV_)}

# EBIT*, net cash and free cash flow before customer financing of the year
EBITS = {2009: [ebit09, 2830.0], 2010: nums(C410, r"EBIT , en millones (1\.231) (-322)"), 2011: nums(C411, r"EBIT , en millones (1\.696) (1\.231)"), 2012: nums(C412, r"EBIT , en millones (2\.186) (1\.696)")}
CASH = {2009: nums(C409, r"Posición de Tesorería neta, en millones (9\.797) 9\.193")[0], 2010: nums(C410, r"(11\.918) 9\.797")[0], 2011: nums(C411, r"(11\.681) 11\.918")[0],
        2012: nums(C412, r"(12\.292) 11\.681")[0]}
FCFY = {2009: nums(C409, r"antes de financiación a clientes, en (991) (2\.886)"), 2010: nums(C410, r"antes de Financiación a Clientes, en (2\.644) (991)"),
        2011: nums(C411, r"Cash Flow Libre antes de (823) (2\.644) -69% Financiación a Clientes"), 2012: nums(C412, r"antes de Financiación a Clientes, en (1\.394) (823)")}
tax10, pbt10 = nums(V10, r"Income taxes 13 (\(244\)) 220")[0], nums(V10, r"income taxes 6 (1,187) \(380\)")[0] + nums(V10, r"Total finance costs 12 (\(371\)) \(592\)")[0]
tax11, tax12 = nums(V12, r"Income taxes (\(449\)) (\(356\))")[::-1]
pb12, pb11 = nums(V12, r"Profit before finance costs and income taxes (2,131) (1,613) 1,187")
in12, in11 = nums(V12, r"Interest result (\(285\)) (13) \(99\)")
quote(V11, "(€ 1,393 million)")
quote(V11, "€ -356 million")
ot12 = nums(C412, r"asciende a (-168) millones de euros")[0]
pbt11, pbt12 = 1393.0, pb12 + in12 + ot12
assert pbt10 == 816 and pbt12 == 1678 and tax11 == -356
TAX = {2009: (B["tax_rate"], B["tax_note"] + ", the last year without a loss or a tax credit"), 2010: (round(-tax10 / pbt10, 4), "FY10 income tax €244M / profit before tax €816M"),
       2011: (round(-tax11 / pbt11, 4), "FY11 income tax €356M / profit before tax €1,393M"), 2012: (round(-tax12 / pbt12, 4), "FY12 income tax €449M / profit before tax €1,678M")}
NIM = {2009: (B["check_net_margin"], B["check_net_margin_note"]), 2010: (round(553 / REV["2010"] * 100, 2), "FY10 net income €553M / revenues"),
       2011: (round(ni11 / REV["2011"] * 100, 2), "FY11 net income* before one-offs €1,132M / revenues"), 2012: (round(ni12 / REV["2012"] * 100, 2), "FY12 net income* before one-offs €1,838M / revenues")}
quote(C410, "Beneficio neto: 553 millones de euros (BPA 0,68 € por acción)")
quote(C312, "Beneficio Neto* antes")


def year_facts(fy, tax_fy):
    """tax_fy: the year whose tax rate is public (a results release prints none, so its year's enters with the registration document)"""
    l, e, s = f"FY{fy % 100:02d}", EBITS[fy], (REV[str(fy)], REV[str(fy - 1)])
    return {"prev_fy_ebit_margin": round(e[0] / s[0] * 100, 2), "prev_fy_ebit_margin_note": f"{l} EBIT* €{e[0]:,.0f}M / revenues €{s[0]:,.0f}M", "prev_fy_sales_growth": pct(*s),
            "prev_fy_ebit_m": e[0], "prev_fy_ebit_prior_m": e[1], "check_net_margin": NIM[fy][0], "check_net_margin_note": NIM[fy][1], "tax_rate": TAX[tax_fy][0], "tax_note": TAX[tax_fy][1],
            "cash_label": l, "net_cash_b": CASH[fy] / 1000, "fcf_b": FCFY[fy][0] / 1000, "groups": GROUPS[fy], "groups_basis": f"{l} revenues by division before consolidation"}


BASIS = B["normalization"].split("; FY")[0]
NOTE08 = "FY08 as reported, no figure before exceptionals reached"
NOTE10, NOTE10B = "FY10 as reported, no figure before one-offs published yet", "FY10 before one-offs, first printed in the nine-month 2011 release"
NOTE1 = {2011: "FY11 the company's EPS* before one-offs (€1.27 as reported)", 2012: "FY12 the company's EPS* before one-offs (€1.50 as reported)"}
EPS = {"2009": {**B["eps_normalized"]}}
EPS["2010"] = {**EPS["2009"], "2010": rep["2010"]}
EPS["2011"] = {**EPS["2009"], "2010": eps10, "2011": eps11}
EPS["2012"] = {**EPS["2011"], "2012": eps12}
EPS_SOURCES = [("2001", "EA2"), ("2002", "EA2"), ("2003", "EA4"), ("2004", "EA5"), ("2005", "EA6"), ("2007", "EA8"), ("2008", "EA10"), ("2008", "ES10"), ("2009", "ES18"), ("2010", "ES23")]
WHY = {2009: (V09, "Historically, the market for commercial aircraft has shown cyclical trends", "Registration Document 2009"), 2010: (V09, "Historically, the market for commercial aircraft has shown cyclical trends", "Registration Document 2009"),
       2011: (V11, "Historically, the market for commercial aircraft has shown cyclical trends", "Registration Document 2011"), 2012: (V12, "Historically, the market for commercial aircraft has shown cyclical trends", "Registration Document 2012")}
DIV = {2009: (0.0, "no dividend for 2009, a year of loss (2010-03-09)"), 2010: (0.22, "the dividend for 2010, proposed 2011-03-09"), 2011: (0.45, "the dividend for 2011, proposed 2012-03-08"),
       2012: (0.60, "the dividend for 2012, proposed 2013-02-27")}
quote(C409, "recomienda que no se pague dividendo este año")
quote(C410, "dividendo de 0,22 euros por acción")
quote(C411, "pago de un dividendo de 0,45 euros por acción")
quote(C412, "dividendo de 0,60 euros por acción")
quote(AGM, "Tradicionalmente, el mercado de aviones comerciales ha mostrado tendencias cíclicas")
for fy, f in ((2009, V09), (2010, V10), (2011, V11), (2012, V12)):
    ys = [str(y) for y in range(fy - 9, fy + 1)]           # the ten fiscal years to the latest one
    ex = {y: EXCLUDED[y] for y in ys if y in EXCLUDED}
    basis = BASIS + "".join(f"; FY{y[2:]} is excluded: {t}" for y, t in ex.items()) + f"; {NOTE08}" + (f"; {NOTE10}" if fy == 2010 else f"; {NOTE10B}" if fy > 2010 else "")
    basis += "".join(f"; {NOTE1[y]}" for y in NOTE1 if y <= fy)
    srcs = [SID[f]] + ([SID[V09]] if fy == 2010 else []) + ([ "EA1"] if fy <= 2010 else []) + list(dict.fromkeys(s for y, s in EPS_SOURCES if y in ys and int(y) <= fy))
    srcs += [SID[x] for x, y in ((C311, 2011), (C411, 2011), (C412, 2012)) if y <= fy]
    # the document's own words, read in reading order (two columns)
    w = WHY[fy]
    quote(w[0] + ".raw", w[1])
    F["history_vintages"].append({
        "published": PUB[f], "sources": srcs, "company": B["company"], "exchange": B["exchange"], "listed_symbol": B["listed_symbol"], "fy_label": f"FY{fy % 100:02d}", "business_line": B["business_line"],
        "eps_normalized": {y: v for y, v in EPS[str(fy)].items() if y in ys}, "eps_excluded": ex, "eps_reported": {y: v for y, v in REPORTED.items() if y in ys},
        "revenue_eur_b": {y: REV[y] / 1000 for y in ys}, "revenue_label": "revenues (2000 pro forma)" if "2000" in ys else "revenues", "shares_m": {y: SHARES[y] for y in ys if y in SHARES},
        "pe_window_start": B["pe_window_start"], "normalization": basis, "kind": "CYCLICAL", "why": f"its own {w[2]} says: '{w[1]}'", "dividend_annual": DIV[fy][0], "dividend_note": DIV[fy][1], **year_facts(fy, fy)})

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
BOOK = dict(BASE["record"]["order_books_m"])
for d, f, p in (("2009-12-31", C409, r"Cartera de Pedidos\(4\), en millones (389\.067) 400\.248"), ("2010-03-31", C110, r"Cartera de Pedidos\(4\), en millones (415\.792) 389\.067"),
                ("2010-06-30", C210, r"Cartera de Pedidos \(4\), en millones (454\.498) 389\.067"), ("2010-09-30", C310, r"Cartera de Pedidos \(4\), en millones (426\.350) 389\.067"),
                ("2010-12-31", C410, r"Cartera de Pedidos \(4\), en millones (448\.493) 389\.067"), ("2011-03-31", C111, r"Cartera de Pedidos \(4\), en millones (422\.362) 448\.493"),
                ("2011-06-30", C211, r"Cartera de Pedidos \(4\), en millones (453\.834) 448\.493"), ("2011-09-30", C311, r"Cartera de Pedidos \(5\), en millones (502\.971) 448\.493"),
                ("2011-12-31", C411, r"Cartera de Pedidos \(5\), en millones (540\.978) 448\.493"), ("2012-03-31", C112, r"Cartera de Pedidos \(5\), en millones (526\.178) 540\.978"),
                ("2012-06-30", C212, r"Cartera de Pedidos \(5\), en millones (551\.711) 540\.978"), ("2012-09-30", C312, r"Cartera de Pedidos \(5\), en millones de (547\.476) 540\.978"),
                ("2012-12-31", C412, r"Cartera de pedidos \(5\), en millones (566\.493) 540\.978"), ("2013-03-31", C113, r"Cartera de pedidos \(5\), en millones (614\.291) 566\.493"),
                ("2013-06-30", C213, r"Cartera de pedidos \(4\), en millones (634\.837) 566\.493"), ("2013-09-30", C313, r"Cartera de pedidos \(4\), en millones (642\.463) 566\.493")):
    BOOK[d] = nums(f, p)[0]
# Airbus deliveries, cumulative from January, aircraft physically delivered
CUM = {tuple(int(x) for x in re.findall(r"\d+", k)): v for k, v in BASE["record"]["deliveries_cumulative"].items()}
CUM[2009, 4], _ = nums(C409, r"\((498) unidades frente a (483) en 2008\)")
for yq, f, p in (((2010, 1), C110, r"han aumentado a (122) aviones comerciales \(primer trimestre de 2009: 116 aviones\)"), ((2010, 2), C210, r"en (250) aviones comerciales \(primer semestre de 2009: 254 aviones\)"),
                 ((2010, 3), C310, r"han aumentado a (380) aviones comerciales, de los que 376"), ((2010, 4), C410, r"aumentaron a (510) aviones comerciales, de los que 508"),
                 ((2011, 1), C111, r"entregas de (119) aviones comerciales \(primer trimestre de 2010: 122 aviones"), ((2011, 2), C211, r"de (258) aviones comerciales \(primer semestre de 2010: 250 aviones"),
                 ((2011, 3), C311, r"había entregado (374) aviones comerciales"), ((2011, 4), C411, r"récord de (534) entregas físicas de aviones comerciales"),
                 ((2012, 1), C112, r"con (131) aviones en Airbus Commercial"), ((2012, 2), C212, r"con (279) aviones en Airbus Commercial"), ((2012, 3), C312, r"con (405) aviones en Airbus Commercial"),
                 ((2012, 4), C412, r"récord de (588) aviones para Airbus Commercial"), ((2013, 1), C113, r"a (144) aviones \(1T 2012: 131 aviones\)"),
                 ((2013, 2), C213, r"a (295) aviones \(1S 2012: 279 aviones\)"), ((2013, 3), C313, r"hasta (445) unidades \(9m 2012: 403 aviones con reconocimiento de ingresos\)")):
    CUM[yq] = nums(f, p)[0]
in_quarter = lambda y, q: int(CUM[y, q] - (CUM[y, q - 1] if q > 1 else 0))

# quarter: document, anchor of its quarter table, then revenue, EBIT*, net income and EPS (this quarter, the year-ago one, as printed)
QTR = {
    (2009, 4): (C409, r"4T 2009 4T 2008", r"Ingresos, en millones (13\.099) (13\.825)", r"EBIT , en millones (-1\.411) (812)", r"Beneficio Neto , en millones (-1\.054) (490)", r"\(BPA\) (-1,30) (0,61)"),
    (2010, 1): (C110, r"1T 2010 IT 2009", r"Ingresos, en millones (8\.950) (8\.467)", r"EBIT\(2\), en millones (83) (232)", r"Beneficio Neto\(3\), en millones (103) (170)", r"\(BPA\)\(3\) (0\.13) (0\.21)"),
    (2010, 2): (C210, r"2T 2010 2T 2009", r"Ingresos, en millones (11\.358) (11\.728)", r"EBIT , en millones (323) (656)", r"Beneficio Neto , en millones (82) (208)", r"\(BPA\) (0,10) (0,26)"),
    (2010, 3): (C310, r"3T 2010 3T 2009", r"Ingresos, en millones (11\.246) (9\.528)", r"EBIT , en millones (378) (201)", r"Beneficio Neto , en millones (13) (-87)", r"\(BPA\) (0,02) (-0,11)"),
    (2010, 4): (C410, r"4T 2010 4T 2009", r"Ingresos, en millones (14\.198) (13\.099)", r"EBIT , en millones (447) (-1\.411)", r"(355) (-1\.054)", r"\(BPA\) \(3\) (0,44) (-1,30)"),
    (2011, 1): (C111, r"1T 2011 1T 2010", r"Ingresos, en millones (9\.854) (8\.950)", r"EBIT , en millones \(2\) (192) (83)", r"en millones (-12) (103)", r"\(BPA\) (-0,01) (0,13)"),
    (2011, 2): (C211, r"2T 2011 2T 2010", r"Ingresos, en millones (12\.082) (11\.358)", r"EBIT , en millones (371) (323)", r"Beneficio Neto , en millones (121) (82)", r"\(BPA\) (0,15) (0,10)"),
    (2011, 3): (C311, r"3T 2011 3T 2010", r"Ingresos, en millones (10\.751) (11\.246)", r"EBIT , en millones (322) (378)", r"Beneficio Neto , en millones (312) (13)", r"\(BPA\) (0,38) (0,02)"),
    (2011, 4): (C411, r"4T 2011 4T 2010", r"Ingresos, en millones (16\.441) (14\.198)", r"EBIT , en millones (811) (447)", r"Beneficio Neto , en millones (612) (355)", r"\(BPA\) (0,75) (0,44)"),
    (2012, 1): (C112, r"1T 2012 1T 2011", r"Ingresos, en millones (11\.404) (9\.854)", r"EBIT , en millones (343) (192)", r"Beneficio Neto \(3\), en millones (133) (-12)", r"\(BPA\) (0,16) (-0,01)"),
    (2012, 2): (C212, r"2T 2012 2T 2011", r"Ingresos, en millones (13\.530) (12\.082)", r"EBIT , en millones (735) (371)", r"Beneficio Neto , en millones (461) (121)", r"\(BPA\) (0,56) (0,15)"),
    (2012, 3): (C312, r"3T 2012 3T 2011", r"Ingresos, en millones de euros (12\.324) (10\.751)", r"EBIT , en millones de euros (537) (322)", r"Beneficio Neto \(3\), en millones de (309) (312)", r"\(BPA\) \(3\) (0,38) (0,38)"),
    (2012, 4): (C412, r"4T 2012 4T 2011", r"Ingresos, en millones (19\.222) (16\.441)", r"EBIT , en millones (571) (811)", r"Beneficio Neto \(3\), en millones (325) (612)", r"\(BPA\) (0,40) (0,75)"),
    (2013, 1): (C113, r"1T 2013 1T 2012", r"Ingresos, en millones (12\.387) (11\.404)", r"EBIT , en millones (596) (333)", r"Beneficio Neto \(3\), en millones (241) (126)", r"\(BPA\) (0,29) (0,15)"),
    (2013, 2): (C213, r"2T 2013 2T 2012", r"Ingresos, en millones (13\.945) (13\.530)", r"EBIT , en millones (887) (724)", r"Beneficio Neto , en millones (518) (453)", r"\(BPA\) (0,64) (0,55)"),
    (2013, 3): (C313, r"3T 2013 3T 2012", r"Ingresos, en millones (13\.634) (12\.324)", r"EBIT , en millones (663) (526)", r"Beneficio Neto \(3\), en millones (436) (301)", r"\(BPA\) (0,55) (0,37)"),
}
# January to the quarter's end: revenue, and free cash flow before customer financing (this year, the year before)
YTD = {
    (2009, 4): (r"Ingresos, en millones (42\.822) (43\.265)", r"antes de financiación a clientes, en (991) (2\.886)"),
    (2010, 1): (r"Ingresos, en millones (8\.950) (8\.467)", r"Cash Flow Libre antes de (-972) (-600) – Financiación a Clientes"),
    (2010, 2): (r"Ingresos, en millones (20\.308) (20\.195)", r"antes de Financiación a Clientes, en (-470) (-948)"),
    (2010, 3): (r"Ingresos, en millones (31\.554) (29\.723)", r"antes de Financiación a Clientes, en (882) (-892)"),
    (2010, 4): (r"Ingresos, en millones (45\.752) (42\.822)", r"antes de Financiación a Clientes, en (2\.644) (991)"),
    (2011, 1): (r"Ingresos, en millones (9\.854) (8\.950)", r"antes de Financiación a Clientes, en (208) (-972)"),
    (2011, 2): (r"Ingresos, en millones (21\.936) (20\.308)", r"antes de Financiación a Clientes, en (-286) (-470)"),
    (2011, 3): (r"Ingresos, en millones (32\.687) (31\.554)", r"Cash Flow Libre antes de (-27) (882) - Financiación a Clientes"),
    (2011, 4): (r"Ingresos, en millones (49\.128) (45\.752)", r"Cash Flow Libre antes de (823) (2\.644) -69% Financiación a Clientes"),
    (2012, 1): (r"Ingresos, en millones (11\.404) (9\.854)", r"Cash Flow Libre antes de (-1\.303) (208) - Financiación a Clientes"),
    (2012, 2): (r"Ingresos, en millones (24\.934) (21\.936)", r"Cash Flow Libre antes de (-1\.671) (-286) - Financiación a Clientes"),
    (2012, 3): (r"Ingresos, en millones de euros (37\.258) (32\.687)", r"antes de financiación a clientes, en (-3\.279) (-27)"),
    (2012, 4): (r"Ingresos, en millones (56\.480) (49\.128)", r"antes de Financiación a Clientes, en (1\.394) (823)"),
    (2013, 1): (r"Ingresos, en millones (12\.387) (11\.404)", r"antes de Financiación a Clientes, en (- 3\.122) (- 1\.303)"),
    (2013, 2): (r"Ingresos, en millones (26\.332) (24\.934)", r"antes de financiación a clientes, en (- 4\.103) (- 1\.671)"),
    (2013, 3): (r"Ingresos, en millones (39\.966) (37\.258)", r"antes de Financiación a Clientes, en (-4\.412) (-3\.279)"),
}
YE = {y: 0.0 for y in range(2009, 2014)}
span = {1: "Q1", 2: "first half", 3: "nine months", 4: "full year"}
IAS19 = "the year-ago quarter is restated for the revised IAS 19"
for f in (C113, C213, C313):
    assert re.search(r"NIC 19", text(f)), f
for (y, q), (f, anchor, *pat) in QTR.items():
    rev, ebit, ni, eps = [nums(f, p, anchor) for p in pat]
    ry, fy_ = nums(f, YTD[y, q][0]), nums(f, YTD[y, q][1])
    YE[y] += rev[0] if (y, q) != (2009, 4) else ry[0]
    assert abs(YE[y] - ry[0]) <= 1, (y, q, "the quarters do not add up to the release's year to date", YE[y], ry[0])
    bn, bp, dn, dp = BOOK[f"{y}-{END[q]}"], BOOK[f"{y - 1}-{END[q]}"], in_quarter(y, q), in_quarter(y - 1, q)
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
        "next_print": f"Q{q % 4 + 1} {y + (q == 4)} print", "ebit_note": IAS19 if y == 2013 else ""})
ACT = {2009: dict(eps_normalized=None, excluded_note=EX09, normalization_note=f"FY09 is excluded: {EX09}"), 2010: dict(eps_normalized=rep["2010"], normalization_note=NOTE10),
       2011: dict(eps_normalized=eps11, normalization_note=NOTE1[2011]), 2012: dict(eps_normalized=eps12, normalization_note=NOTE1[2012])}
for p in F["prints"]:
    if p["q"] == 4 and p["fy"] >= 2009:                     # no average share count or tax in the release: both enter with the registration document
        fy = p["fy"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", **ACT[fy], "eps_source": p["source"], "revenue_eur_b": REV[str(fy)] / 1000, **year_facts(fy, max(fy - 1, 2009))}
    if p["quarter"] == "Q3 2011":                           # the company's first figure for 2010 without its one-offs: the year takes it from this day
        p["eps_restated"] = {"fy": 2010, "eps": eps10, "replaces": NOTE10, "note": NOTE10B}

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks: EPS and revenue figures are fields, floors and words are not
# ══════════════════════════════════════════════════════════════════
def G(fy, f, doc, words, translation, **figures):
    parts = [words] if isinstance(words, str) else words
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": " (...) ".join(quote(f, w) for w in parts), "translation": translation, **figures})


R10 = "los ingresos de EADS en 2010 deberían permanecer prácticamente estables"
G(2010, C409, "full-year 2009 release", [R10 + ". El EBIT* de EADS en 2010 ascenderá a unos 1.000 millones de euros."],
  "2010 revenues should stay practically stable at 1 EUR = 1.40 USD; 2010 EBIT* is expected at about €1.0 billion")
G(2010, C110, "first-quarter 2010 release", [R10, "El EBIT* de EADS en 2010 ascenderá a unos 1.000 millones de euros."], "2010 revenues should stay practically stable; 2010 EBIT* is expected at about €1.0 billion")
G(2010, C210, "first-half 2010 release", ["los ingresos de EADS deberían elevarse a más de 44.000 millones de euros.", "el EBIT* de EADS antes de partidas no recurrentes debería alcanzar unos 1.200 millones de euros en 2010."],
  "2010 revenues should rise above €44 billion; EBIT* before one-offs should reach about €1.2 billion")
G(2010, C310, "nine-month 2010 release", ["Los ingresos de EADS deberían superar los 44.000 millones de euros.", "previsión de EBIT* a un mínimo de 1.100 millones de euros."],
  "2010 revenues should exceed €44 billion; EBIT* before one-offs of about €1.2 billion is confirmed and EBIT* is raised to at least €1.1 billion")
S11, E11 = "Los ingresos de EADS en 2011 deberían ser superiores a los de 2010.", "EADS prevé que el BPA de 2011 supere el nivel de 0,68 euros de 2010"
B11 = "above 2010's €0.68"
for f, doc, more in ((C410, "full-year 2010 release", ""), (C111, "first-quarter 2011 release", ""), (C211, "first-half 2011 release", "; at 1 EUR = 1.45 USD it can be below")):
    G(2011, f, doc, [S11, E11], f"2011 revenues should be above 2010's; EBIT* before one-offs should stay practically stable at about €1.3 billion; at 1 EUR = 1.35 USD, EPS should exceed 2010's €0.68{more}", eps_bound=B11)
    quote(f, "permanezca prácticamente estable en comparación con el nivel de 2010, en unos 1.300 millones de euros")
quote(C211, "1 EUR = 1,45 USD, puede ser inferior al nivel de 2010")
num_ = lambda f, p: nums(f, p)[0]
eps_11 = num_(C311, r"se sitúe en aproximadamente (0,9) euros, por encima del nivel de 2010 \(0,86 euros\)")
G(2011, C311, "nine-month 2011 release", ["EADS prevé que el Beneficio por Acción (BPA) de 2011 antes de partidas no recurrentes se sitúe en aproximadamente 0,9 euros, por encima del nivel de 2010 (0,86 euros)."],
  "2011 EPS before one-offs is expected at about €0.90, above 2010's €0.86; revenues should rise by more than 4%; EBIT* before one-offs should be around €1.45 billion", eps=eps_11)
quote(C311, "experimentar un aumento superior al 4%")
quote(C311, "situándose en torno a 1.450 millones de euros")
G(2012, C411, "full-year 2011 release", ["Los ingresos de EADS en 2012 deberían seguir creciendo por encima del 6%.", "debería ser superior a 1,65 euros (ejercicio 2011: 1,39 euros)"],
  "2012 revenues should keep growing by more than 6%; EPS* before one-offs should be above €1.65 (2011: €1.39); EBIT* before one-offs should exceed €2.5 billion", eps_bound="above €1.65 before one-offs")
quote(C411, "sea superior a 2.500 millones de euros")
G(2012, C112, "first-quarter 2012 release", ["Los ingresos de EADS en 2012 deberían seguir creciendo por encima del 6%.", "debería ser superior a 1,85 euros (ejercicio 2011: 1,39 €)"],
  "2012 revenues should keep growing by more than 6%; EPS* before one-offs should be above €1.85 (2011: €1.39); EBIT* before one-offs should exceed €2.5 billion", eps_bound="above €1.85 before one-offs")
quote(C112, "sea superior a 2.500 millones de euros")
E12 = r"debería ser de aproximadamente (1,95) euros \(ejercicio 2011: 1,39 €\)"
G(2012, C212, "first-half 2012 release", ["los ingresos de EADS en 2012 deberían seguir creciendo en torno al 10%.", "debería ser de aproximadamente 1,95 euros (ejercicio 2011: 1,39 €)"],
  "2012 revenues should keep growing by around 10%; EPS* before one-offs should be about €1.95 (2011: €1.39); EBIT* before one-offs should be around €2.7 billion",
  eps=num_(C212, E12), rev_growth=num_(C212, r"seguir creciendo en torno al (10)%"))
quote(C212, "en torno a 2.700 millones de euros")
G(2012, C312, "nine-month 2012 release", ["los ingresos de EADS en 2012 deberían crecer más de un 10%.", "debería ser de aproximadamente 1,95 euros (ejercicio 2011: 1,39 €)"],
  "2012 revenues should grow by more than 10%; EPS* before one-offs should be about €1.95 (2011: €1.39); EBIT* before one-offs should be around €2.7 billion", eps=num_(C312, E12))
quote(C312, "en torno a 2.700 millones de euros")
S13 = "los ingresos de EADS deberían experimentar un crecimiento moderado en 2013."
T13 = "2013 revenues should grow moderately; EPS* before one-offs is targeted at about €2.50 (2012: €2.24), before the share buyback; EBIT* before one-offs is targeted at €3.5 billion"
for f, doc, e in ((C412, "full-year 2012 release", "un BPA antes de partidas no recurrentes de aproximadamente 2,50 euros (ejercicio 2012: 2,24 €)"),
                  (C113, "first-quarter 2013 release", "un BPA* antes de partidas no recurrentes de unos 2,50 euros (ejercicio 2012: 2,24 €)"),
                  (C213, "first-half 2013 release", "un BPA* antes de partidas no recurrentes de unos 2,50 euros (ejercicio 2012: 2,24 €)"),
                  (C313, "nine-month 2013 release", "un BPA* antes de partidas no recurrentes de aproximadamente 2,50 euros (ejercicio 2012: 2,24 €)")):
    G(2013, f, doc, [S13, e], T13, eps=num_(f, r"no recurrentes de (?:aproximadamente|unos) (2,50) euros"))
    quote(f, "EBIT* antes de partidas no recurrentes de 3.500 millones de euros")
for fy, f in ((2009, C409), (2010, C410), (2011, C411), (2012, C412)):
    F["dividends"].append({"published": PUB[f], "source": SID[f], "annual": DIV[fy][0], "note": DIV[fy][1]})

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (display only) and the reading of CLOUD
# ══════════════════════════════════════════════════════════════════
def note(kind, f, t, *quotes, **more):
    for q_ in quotes:
        quote(f, q_)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": t, **more})


note("a400m", C409, "A400M: the provision grows by €1.8 billion in 2009; the customer nations agreed in principle on a contract price €2 billion higher and give up damages for the delays so far (releases registered 2010-03-09).",
     "la provisión de 1.800 millones de euros")
quote(A3, "Aumentar el precio del contrato en 2.000 millones de euros.")
quote(A3, "Renunciar a la liquidación de daños y perjuicios relativos a los retrasos actuales.")
note("a380", C409, "A380: a provision of €240 million in 2009; the programme is expected to weigh on EBIT* before one-offs in 2010 as in 2009 (full-year 2009 release).", "provisión para el A380 (240 millones de")
quote(C409, "seguirá influyendo considerablemente en el EBIT* antes de partidas no recurrentes, al igual que en 2009")
note("a400m", A11, "A400M: the talks with OCCAR and the seven customer nations ended on 2010-11-05 on the economic terms of March 2010; the governments will pay later than expected (release registered 2010-11-08).",
     "los aspectos económicos del acuerdo de marzo de 2010 no han cambiado", "se efectuarán ahora más tarde de lo esperado")
note("a380", C310, "A380: production is visibly progressing, but the programme still weighs considerably on the underlying result (nine-month 2010 release).", "la producción del A380 está progresando visiblemente",
     "el A380 sigue teniendo un peso considerable en el comportamiento subyacente")
note("deals", VEC, "Acquisitions: Eurocopter offers CAD 13 a share for Vector Aerospace, about CAD 625 million (release of 2011-03-28, registered 2011-03-29).", "aproximadamente 625 millones de dólares canadienses")
note("a400m", A47, "A400M: the contract amendment with OCCAR and the seven customer nations is signed (release of 2011-04-07).", "La enmienda al contrato fue firmada hoy en Sevilla")
note("deals", SAT, "Acquisitions: Airbus plans to offer DKK 2,595 million (504 million dollars) for Satair, after Eurocopter's offer for Vector Aerospace (release of 2011-07-27).",
     "una suma total de 2.595 millones de coronas danesas (504 millones de dólares)")
note("deals", VIZ, "Acquisitions: Astrium buys Vizada for €673 million (960 million dollars), after the offers for Vector Aerospace and Satair (release of 2011-08-01, registered 2011-08-02).", "La operación asciende a 673 millones de euros")
note("a350", C311, "A350 XWB: entry into service is now planned for the first half of 2014; €200 million charged in Q3 2011 (nine-month 2011 release).",
     "Con la entrada en servicio del A350 XWB prevista ahora en el primer semestre de 2014, Airbus Commercial contabilizó un cargo de 200 millones de euros")
note("a380", C112, "A380: €158 million charged in Q1 2012 to repair the wing brackets of the 71 aircraft delivered (first-quarter 2012 release).", "cargo no recurrente en el primer trimestre de 158 millones de euros", "71 aviones entregados")
note("a350", C212, "A350 XWB: entry into service moves to the second half of 2014; €124 million charged for a delay of about three months (first-half 2012 release).",
     "La entrada en servicio del A350 XWB se aplaza al segundo semestre de 2014; se contabiliza un cargo de 124 millones de euros")
note("a380", C212, "A380: €181 million charged in the first half of 2012 for the wing brackets of aircraft already delivered; 30 deliveries planned in 2012 (first-half 2012 release).", "ascendieron a 181 millones de euros", "los 30 aviones A380 previstos")
note("bae", B12, "BAE Systems: EADS confirms talks on a possible combination of the two businesses; its board has yet to agree (release of 2012-09-12, after the close).", "se encuentra en deliberaciones sobre una posible combinación")
note("bae", B10, "BAE Systems: the talks on a merger ended on 2012-10-10 without an agreement (announcement of that day).", "they have decided to terminate their discussions")
note("a380", C312, "A380: the wing brackets are expected to cost about €260 million in 2012, on 30 deliveries (nine-month 2012 release).", "alcanzará en torno a 260 millones de euros en el ejercicio")
note("governance", GOV, "Governance: the shareholder pact of 2000 is to be replaced; France and Germany plan to hold about 12% each and Spain about 4%, while Daimler and Lagardère sell down; an extraordinary meeting is to vote in the first half of 2013 (release of 2012-12-05, after the close).",
     "posean en última instancia un 12% cada uno, y España en torno a un 4%", "durante el primer semestre de 2013 se celebrará una junta general extraordinaria")
note("buyback", GOV, "Share buyback: EADS intends to propose buying back up to 15% of its shares, subject to the market and to shareholders' approval (release of 2012-12-05, after the close).",
     "EADS tiene intención de proponer una recompra de acciones de hasta un 15%", capital="a buyback of up to 15% of the shares to be proposed")
note("a380", C412, "A380: €251 million charged in 2012 for the wing brackets, about €85 million more expected in 2013 on 25 deliveries (full-year 2012 release).", "251 millones de euros para el A380", "de unos 85 millones de euros sobre la base de 25 entregas")
note("a350", C412, "A350 XWB: the €124 million charge is unchanged, the programme is still a challenge and the schedule has no margin left (full-year 2012 release).", "no queda margen de maniobra en el calendario")
note("a400m", C412, "A400M: the first delivery is planned for the second quarter of 2013, three more in the course of 2013 (full-year 2012 release, as corrected the same morning).", "segundo trimestre de 2013")
note("governance", EGM, "Governance: the extraordinary meeting of 2013-03-27 approved the new structure and board; it is to take effect on 2 April 2013 (release of that day, after the close).", "Se prevé que la Ultimación se produzca el 2 de abril de 2013")
note("buyback", EGM, "Share buyback: shareholders authorised the purchase and cancellation of up to 15% of the shares at no more than €50 each (release of 2013-03-27, after the close).", "a un precio máximo de 50 euros por acción",
     capital="a buyback of up to 15% of the shares authorised")
note("governance", BUY, "Governance: the new structure took effect on 2013-04-02 with a new board (release registered 2013-04-03).", "tras la ultimación hoy de los cambios en el sistema de gobierno corporativo")
note("buyback", BUY, "Share buyback: the board approved purchases of up to €3.75 billion over 18 months; the shares are to be cancelled (release of 2013-04-02, registered 2013-04-03).",
     "programa de recompra de acciones de hasta 3.750 millones de euros, con validez durante 18 meses", capital="a buyback of up to €3.75 billion over 18 months")
note("buyback", BUF, "Share buyback: of up to €3.75 billion, 1.56% of the shares bought from the French state for €482.7 million and 1.95% in Daimler's placing for €600 million (release of 2013-04-17).",
     "una participación del 1,56% en EADS por un precio de 482,7 millones de euros", "EADS adquirió un 1,95% de sus propias acciones por un importe de 600 millones de euros", capital="a buyback of up to €3.75 billion over 18 months")
note("buyback", CA1, "Share buyback: of up to €3.75 billion; a first 47,648,691 repurchased shares were cancelled on 2013-06-20 (notice registered 2013-07-04).", "47.648.691 acciones", capital="a buyback of up to €3.75 billion over 18 months")
note("name", C213, "New name: the group plans to take the Airbus name, with three divisions (Airbus, Airbus Defence & Space, Airbus Helicopters) phased in from 1 January 2014 (first-half 2013 release).",
     "realzará la integración y la cohesión con un cambio de su denominación", "comience paso a paso el 1 de enero de 2014")
note("a350", C213, "A350 XWB: the programme enters its most critical phase; a change of schedule could weigh more and more on provisions (first-half 2013 release).", "Airbus está entrando ahora en la fase más crítica del programa A350",
     "podría tener una repercusión cada vez mayor en las provisiones")
note("buyback", CA2, "Share buyback: of up to €3.75 billion; a second 5,548,541 repurchased shares were cancelled on 2013-09-27, after 47,648,691 in June (notice registered 2013-10-04).", "5.548.541 acciones",
     capital="a buyback of up to €3.75 billion over 18 months")
note("a400m", C313, "A400M: the first two aircraft are delivered to the French air force (nine-month 2013 release).", "Ya se han entregado dos A400M a las Fuerzas Aéreas francesas")
note("a350", C313, "A350 XWB: the programme runs to plan and the second test aircraft first flew in October 2013 (nine-month 2013 release).", "El programa A350 XWB avanza según lo previsto, y el segundo avión de pruebas realizó su primer vuelo en octubre")
note("restructuring", RES, "Restructuring: 5,800 jobs are to go in defence, space and corporate functions by the end of 2016; the one-off charge is still being assessed (release of 2013-12-09, registered 2013-12-10).",
     "reducir 5.800 puestos de trabajo", "Se está evaluando el calendario y la dimensión de un cargo no recurrente")
note("name", GIF, "New name: the listed company is to become AIRBUS GROUP with the symbol AIR from 2 January 2014; the change of the legal name waits for the annual meeting at the end of May 2014 (release of 2013-12-11, after the close).",
     "a partir del 2 de enero de 2014", "Nuevo símbolo: [AIR]", "supeditado a la aprobación de la junta general anual que se celebrará al final de mayo de 2014")
note("policy", GIF, "Dividend policy: a payout of 30% to 40%; the company confirms a target of 10% return on sales in 2015 for EBIT* before one-offs, without the A350 XWB and at 1.30 dollars a euro (release of 2013-12-11, after the close).",
     "un ratio de distribución de entre 30% y 40%", "una rentabilidad sobre ventas del 10% en 2015")
F["notes"] = BASE["notes"] + sorted((n for n in F["notes"] if n["published"] >= FIRST), key=lambda n: n["published"])      # the builder takes the last of each kind

READS = []
for f, doc, q_ in ((V11, "Registration Document 2011", "a joint European-Japanese cloud and aerosol mission"), (V12, "Registration Document 2012", "a joint European-Japanese cloud and aerosol mission")):
    quote(f + ".raw", q_)
    hits = [m.start() for m in re.finditer(r"cloud", text(f), re.I)]
    assert len(hits) == len(re.findall(r"cloud and aerosol mission", text(f))), (f, "another use of the word", len(hits))
    READS.append({"theme": "CLOUD", "published": PUB[f], "source": SID[f], "applies": False,
                  "text": f"CLOUD to on-premise hardware, storage and databases, and the only cloud in its {doc} is in the sky ('{q_}')"})

# ══════════════════════════════════════════════════════════════════
# 6. The price basis: closes the company's own reports print
# ══════════════════════════════════════════════════════════════════
quote(AGM + ".raw", "a 15,96 euros, el 5 de marzo de 2010")
GL11, GL12 = "eads-at-a-glance-2011", "eads-annual-review-2012-at-a-glance_0"
quote(GL11 + ".raw", "On 30 December 2011, the EADS share price closed at € 24.15.")
quote(GL11 + ".raw", "ow in 2011 on Paris Stock Market: on 3 January € 17.79")
quote(GL11 + ".raw", "€ 25.04")
quote(GL12 + ".raw", "High in 2012 on the Paris Stock Market: on 3 August € 31.20")
POINTS = [{"day": "2010-03-05", "field": "close", "value": 15.96, "published": PUB[AGM]}] + [
    {"day": d, "field": "close", "value": v, "published": "2012-05-04"} for d, v in (("2011-01-03", 17.79), ("2011-07-25", 25.04), ("2011-12-30", 24.15))] + [
    {"day": "2012-08-03", "field": "close", "value": 31.20, "published": "2013-05-03"}]

for k in LISTS:
    assert [x for x in F[k] if x["published"] < FIRST] == BASE[k], (k, "an earlier fact changed")
    assert all(x["published"] <= CUT for x in F[k]), k
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
F["theme_reads"] = READS
F["price_points_2010_2013"] = POINTS
F["record_2010_2013"] = {"order_books_m": {k: v for k, v in BOOK.items() if k > "2009-09-30"}, "deliveries_cumulative": {f"{y}-Q{q}": int(v) for (y, q), v in sorted(CUM.items()) if (y, q) > (2009, 3)}}
F["_doc_2010_2013"] = "2010-2013 appended by retro/generators/air/gen_air_2010.py (retro/README.md, 'AIR 2010-2013'). Do not edit by hand."
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same_ = SHEET == out
    print("identical" if same_ else "DIFFERS", n, "strings")
    sys.exit(0 if same_ else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_air_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["guides"]), "outlooks", len(F["notes"]), "notes", n, "strings")
