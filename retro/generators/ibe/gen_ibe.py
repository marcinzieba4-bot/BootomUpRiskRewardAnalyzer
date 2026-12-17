#!/usr/bin/env python3
"""
Generate retro/facts/IBE.json (Iberdrola, S.A., Mercado Continuo: IBE; Yahoo IBE.MC) from the filings Iberdrola registered with the
Spanish regulator, the CNMV (retro/README.md, "IBE"). Iberdrola files nothing with the SEC; www.iberdrola.com answered 403 to curl and
to the headless browser on 2026-12-17, so every fact comes from the CNMV's official register of Iberdrola's filings:

  * relevant-fact notices ('hechos relevantes', https://www.cnmv.es/portal/hr/resultadobusquedahr.aspx?division=3&nif=A-48010615),
    each with its registration date and time (Madrid): the results presentations and reports, the strategic plan, the Energy East
    notices, the IBE-WATCH investor letters, the split notice;
  * the audited annual accounts ('informes financieros anuales', https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif=A-48010615),
    scanned PDFs at https://www.cnmv.es/AUDITA/<year>/<nreg>.pdf, each with the register's publication date (no time).

DIR holds the PDFs, downloaded with a generic client name from the URLs in the sources below (curl answers 200 for the document
URLs; the register's listing pages need a browser), converted beside each PDF:

    python3 -I retro/tools/pdf2text.py DIR/<nreg>.pdf ...           # the text PDFs (presentations, reports, the plan, IBE-WATCH)
    python3 -I retro/generators/ibe/ocr_ibe.py DIR                  # the scanned accounts' pages and notices (tesseract, Spanish)
    python3 -I retro/generators/ibe/gen_ibe.py DIR                  # -> retro/facts/IBE.json, DIR/checklist.json
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own row: a 'needle' (a run of the document's own words with the figure in it) must be in the converted
text, and the figure must be in the needle; the generator re-derives every rate, checks each subtotal against the statement's own
arithmetic (revenue less procurements equals the printed gross margin; net profit over the average shares equals the printed EPS),
and checks every growth rate a document states against the figures. A figure the OCR misreads fails loudly.

Dates. A notice counts from its registration time: before the 09:00 open it may meet that day's close; during the session it is
public by the close; after the 17:30 close it counts from the next IBE.MC trading day. The annual accounts' register gives a date
only, and its 'publication' date is the date of the last substitution: each counts from the next trading day after the later of that
date and the scanned PDF's own creation date (the conservative reading, never earlier than the document).

Extending to 2010 and later: append the later relevant facts and accounts to SRC, YTD, ANNUAL and the vintages (the 2009 interim
reports on the CNMV's interim-information pages also carry XBRL); every 2008-2009 fact is then asserted unchanged.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "IBE.json")
HR_LIST = "https://www.cnmv.es/portal/hr/resultadobusquedahr.aspx?division=3&nif=A-48010615"
IFA_LIST = "https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif=A-48010615"


# ── sources: (file, CNMV registration 'YYYY-MM-DD HH:MM' or accounts (register date, PDF creation UTC)), title, url, supports ──
SRC = {
    "IB1": dict(file="9036", accounts=("2006-02-24", "2006-02-28 11:15"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2005 (audited annual accounts, CNMV register no. 9036)",
                url="https://www.cnmv.es/AUDITA/2005/9036.pdf", listed_on=IFA_LIST,
                supports="2004 and 2005 under IFRS: revenue, procurements, the gross margin, operating profit, profit before tax, net profit attributable, EPS (basic and diluted) and the average shares (note 44); rule T's 2005 change"),
    "IB2": dict(file="9638", accounts=("2007-03-01", "2007-03-01 16:38"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2006 (audited annual accounts, CNMV register no. 9638)",
                url="https://www.cnmv.es/AUDITA/2006/9638.pdf", listed_on=IFA_LIST,
                supports="the FY2006 history vintage: 2005 and 2006 revenue, gross margin, operating profit, profit before tax, tax, net profit, EPS and average shares (note 48); rule T's 2006 change"),
    "IB3": dict(file="10329", accounts=("2008-03-14", "2008-03-14 10:20"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2007 (audited annual accounts, CNMV register no. 10329)",
                url="https://www.cnmv.es/AUDITA/2007/10329.pdf", listed_on=IFA_LIST,
                supports="the FY2007 history vintage: 2006 and 2007 on the split basis (revenue, gross margin, operating profit, profit before tax, tax, net profit, EPS, average shares)"),
    "IB4": dict(file="10978", accounts=("2009-02-19", "2009-02-20 10:49"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2008 (audited annual accounts, CNMV register no. 10978)",
                url="https://www.cnmv.es/AUDITA/2008/10978.pdf", listed_on=IFA_LIST,
                supports="the FY2008 history vintage: 2007 and 2008 (revenue, gross margin, operating profit, profit before tax, tax, net profit, EPS, average shares)"),
    "IB5": dict(file="22772", reg="2007-02-21 10:04", nreg="22772", title="Iberdrola, nota de prensa: resultados del ejercicio 2006 (relevant fact 22772)",
                url=None, listed_on=HR_LIST, supports="the 2006 dividend proposal (1,04 euros a share before the split)"),
    "IB6": dict(file="23294", reg="2007-04-26 08:47", nreg="23294", title="Iberdrola, presentación de resultados primer trimestre 2007 (relevant fact 23294)",
                url=None, listed_on=HR_LIST, supports="the Q1 2007 figures (the base of the derived Q2 2007 quarter)"),
    "IB7": dict(file="23977", reg="2007-07-25 09:01", nreg="23977", title="Iberdrola, presentación de resultados primer semestre 2007 (relevant fact 23977)",
                url=None, listed_on=HR_LIST, supports="the H1 2007 figures (the Q2 2007 print, the base of the derived Q3 2007 quarter)"),
    "IB8": dict(file="84170", reg="2007-09-25 14:42", nreg="84170", title="Iberdrola, acuerdos del Consejo: ejecución de la reducción del nominal mediante desdoblamiento (relevant fact 84170)",
                url=None, listed_on=HR_LIST, supports="the four-for-one split, effective 8 October 2007"),
    "IB9": dict(file="85176", reg="2007-10-24 08:14", nreg="85176", title="Iberdrola, presentación sobre los resultados del tercer trimestre 2007 (relevant fact 85176)",
                url=None, listed_on=HR_LIST, supports="the 9M 2007 figures (the Q3 2007 print)"),
    "IB10": dict(file="85187", reg="2007-10-24 10:13", nreg="85187", title="Iberdrola, presentación Plan Estratégico 2008-2010 (relevant fact 85187)",
                 url=None, listed_on=HR_LIST, supports="the 2010 targets (multi-year, display only) and the pending Energy East acquisition"),
    "IB11": dict(file="89519", reg="2008-02-20 09:30", nreg="89519", title="Iberdrola, presentación resultados 2007 (relevant fact 89519)",
                 url=None, listed_on=HR_LIST, supports="the FY2007 figures (the Q4 2007 print, the year less the nine months); no EPS figure for 2007"),
    "IB12": dict(file="26038", reg="2008-04-10 08:16", nreg="26038", title="Iberdrola, IBE-WATCH abril 2008: balance energético del primer trimestre 2008 (relevant fact 26038)",
                 url=None, listed_on=HR_LIST, supports="the 2007 dividend: 0,115 a cuenta and 0,156 complementario"),
    "IB13": dict(file="92193", reg="2008-04-21 08:31", nreg="92193", title="Iberdrola, presentación resultados primer trimestre 2008 (relevant fact 92193)",
                 url=None, listed_on=HR_LIST, supports="the Q1 2008 figures (the Q1 2008 print)"),
    "IB14": dict(file="26860", reg="2008-07-24 09:12", nreg="26860", title="Iberdrola, informe trimestral de resultados primer semestre 2008 (relevant fact 26860)",
                 url=None, listed_on=HR_LIST, supports="the H1 2008 income statement (the Q2 2008 print)"),
    "IB15": dict(file="27216", reg="2008-09-11 17:30", nreg="27216", title="Iberdrola, operación de adquisición de la empresa norteamericana Energy East: presentation (relevant fact 27216)",
                 url=None, listed_on=HR_LIST, supports="'Confirming 2008 EPS growth: ~25%' (the FY2008 EPS guide)"),
    "IB16": dict(file="97663", reg="2008-09-17 07:45", nreg="97663", title="Iberdrola, integración de Energy East Corporation en el Grupo Iberdrola (relevant fact 97663)",
                 url=None, listed_on=HR_LIST, supports="the completion of the Energy East acquisition on 16 September 2008"),
    "IB17": dict(file="99237", reg="2008-10-23 08:54", nreg="99237", title="Iberdrola, presentación resultados tercer trimestre 2008 (relevant fact 99237)",
                 url=None, listed_on=HR_LIST, supports="the 9M 2008 figures (the Q3 2008 print); 'crecimiento de BPA 2008 por encima del 27%' (a bound)"),
    "IB18": dict(file="103814", reg="2009-02-17 08:15", nreg="103814", title="Iberdrola, resultados año 2008: informe de resultados (relevant fact 103814)",
                 url=None, listed_on=HR_LIST, supports="the FY2008 income statement (the Q4 2008 print), its EPS of 0,57 and the 2008 dividend of 0,327"),
    "IB19": dict(file="28520", reg="2009-04-22 09:03", nreg="28520", title="Iberdrola, presentación resultados primer trimestre 2009 (relevant fact 28520)",
                 url=None, listed_on=HR_LIST, supports="the Q1 2009 figures (the Q1 2009 print)"),
    "IB20": dict(file="111614", reg="2009-07-22 08:53", nreg="111614", title="Iberdrola, folleto presentación de resultados primer semestre 2009 (relevant fact 111614)",
                 url=None, listed_on=HR_LIST, supports="the H1 2009 income statement (the Q2 2009 print)"),
    "IB21": dict(file="29805", reg="2009-10-21 09:02", nreg="29805", title="Iberdrola, presentación sobre resultados tercer trimestre 2009 (relevant fact 29805)",
                 url=None, listed_on=HR_LIST, supports="the 9M 2009 figures (the Q3 2009 print); the re-sent version (29813, 14:48) changes a segment figure only"),
}
def trading_days():
    closes, _ = retro_tool.fetch_prices("IBE.MC", as_traded=True)
    return sorted(closes)


def next_day(days, d):
    return min(x for x in days if x > d)


def dated(days, s):
    """(published, release_time) of a source by the rules in the docstring."""
    if "accounts" in s:
        reg, pdf = s["accounts"]
        later = max(reg, pdf[:10])
        return next_day(days, later), (f"the CNMV register's publication date {reg} (the date of the last substitution; no time stated) "
                                       f"and the scanned PDF's creation {pdf} UTC: counted from the next IBE.MC trading day after {later}")
    d, t = s["reg"][:10], s["reg"][11:]
    if t < "09:00":
        return d, f"registered with the CNMV {d} {t} (Madrid), before the 09:00 open"
    if t < "17:30":
        return d, f"registered with the CNMV {d} {t} (Madrid), during the session: public by that day's close"
    return next_day(days, d), f"registered with the CNMV {d} {t} (Madrid), after the 17:30 close: counted from the next trading day"


# ── reading ──
norm = lambda s: re.sub(r"\s+", " ", s)
TEXT = {}
CHECK = {}


def text(dirn, f):
    if f not in TEXT:
        with open(os.path.join(dirn, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            TEXT[f] = norm(fh.read())
    return TEXT[f]


def es(x, nd=1):
    """A figure as the Spanish documents print it: 1.234,5 (thousands '.', decimal ',')."""
    s = f"{abs(x):,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def need(dirn, f, needle, *figs):
    """The needle is in the file's text and each figure is in the needle; the needle goes to the verbatim checklist."""
    assert norm(needle) in text(dirn, f), (f, needle)
    for x in figs:
        assert x in needle, (f, needle, x)
    CHECK.setdefault(f, []).append(needle)


# ── year-to-date figures of each results document (€ millions): (cur, prior), each with its needle(s) ──
# keys: rev (revenue, 'Cifra de Ventas' / 'INGRESOS'), gm (Margen Bruto), ebit, pbt (BAI), np (Beneficio Neto); 'pct' the growth
# rates the document itself states (checked against the figures)
YTD = {
    "1T07": dict(file="23294", period="Q1 2007 (three months)", label="1T 2007",
                 rev=((2716.6, 2978.4), ["Ventas se reducen un 8,8% hasta 2.716,6 MM Eur", "2.978,4 2.716,6"]),
                 gm=((1572.4, 1493.9), ["Margen Bruto 1.572,4 1.493,9 +5,3"]),
                 ebit=((794.8, 788.4), ["Beneficio Operativo (EBIT) 794,8 788,4 +0,8"]),
                 pbt=((660.6, 630.7), ["Impuestos crece 4,7%", "hasta 660,6 MM Eur", "630,7"]),
                 np=((458.2, 403.2), ["Beneficio Neto 458,2 403,2 +13,6"]),
                 pct=dict(rev=-8.8, gm=5.3, ebit=0.8, pbt=4.7, np=13.6)),
    "1S07": dict(file="23977", period="H1 2007 (six months)", label="1S 2007",
                 rev=((6718.1, 5496.6), ["Ventas Grupo se incrementan un 22,2%, hasta 6.718,1 MM Eur", "5.496,6"]),
                 gm=((3590.7, 2845.8), ["Margen Bruto 3.590,7 2.845,8 +26,2"]),
                 ebit=((1697.6, 1388.5), ["Beneficio Operativo (EBIT) 1.697,6 1.388,5 +22,3"]),
                 pbt=((1470.5, 1280.0), ["BAI crece 14,9% hasta 1.470,5 MM Eur", "1.280,0"]),
                 np=((1101.4, 817.7), ["Beneficio Neto 1.101,4 817,7 +34,7"]),
                 pct=dict(rev=22.2, gm=26.2, ebit=22.3, pbt=14.9, np=34.7)),
    "9M07": dict(file="85176", period="9M 2007 (nine months)", label="9M 2007",
                 rev=((11376.5, 8152.7), ["Ventas Grupo se incrementan un 39,5%, hasta 11.376,5 MM Eur", "8.152,7"]),
                 gm=((5726.7, 4284.6), ["Margen Bruto 5.726,7 4.284,6 +33,7"]),
                 ebit=((2522.4, 1997.0), ["Beneficio Operativo (EBIT) 2.522,4 1.997,0 +26,3"]),
                 pbt=((2163.8, 1850.1), ["BAI crece 17,0% hasta 2.163,8 MM Eur", "1.850,1"]),
                 np=((1613.0, 1236.4), ["Beneficio Neto 1.613,0 1.236,4 +30,5"]),
                 pct=dict(rev=39.5, gm=33.7, ebit=26.3, pbt=17.0, np=30.5)),
    "12M07": dict(file="89519", period="FY2007 (twelve months)", label="2007",
                  rev=((17468.0, 11017.4), ["Ventas Grupo se incrementan un 58,5%, hasta 17.468,0 MM Eur", "11.017,4"]),
                  gm=((8290.9, 5800.3), ["Margen Bruto 8.290,9 5.800,3 +42,9"]),
                  ebit=((3697.5, 2654.5), ["Beneficio Operativo (EBIT) 3.697,5 2.654,5 +39,3"]),
                  pbt=((3098.8, 2386.2), ["BAI crece un 29,9%, hasta 3.098,8 MM Eur", "2.386,2"]),
                  np=((2353.7, 1660.3), ["Beneficio Neto 2.353,7 1.660,3 +41,8"]),
                  pct=dict(rev=58.5, gm=42.9, ebit=39.3, pbt=29.9, np=41.8)),
    "1T08": dict(file="92193", period="Q1 2008 (three months)", label="1T 2008",
                 rev=((6302.7, 2716.6), ["Ventas Grupo se incrementan un 132,0%, hasta 6.302,7 MM Eur", "2.716,6"]),
                 gm=((2552.0, 1572.5), ["Margen Bruto 2.552,0 1.572,5 +62,3"]),
                 ebit=((1318.1, 794.8), ["Beneficio Operativo (EBIT) 1.318,1 794,8 +65,8"]),
                 pbt=((1648.9, 660.6), ["BAI crece un 149,6%, hasta 1.648,9 MM Eur", "660,6"]),
                 np=((1204.2, 458.2), ["Beneficio Neto 1.204,2 458,2 +162,8"]),
                 pct=dict(rev=132.0, gm=62.3, ebit=65.8, pbt=149.6, np=162.8)),
    "1S08": dict(file="26860", period="H1 2008 (six months)", label="ene-jun 2008",
                 rev=((12021.7, 6718.2), ["INGRESOS 12.021,7 6.718,2 78,9"]),
                 gm=((4915.7, 3590.7), ["MARGEN BRUTO 4.915,7 3.590,7 36,9"]),
                 ebit=((2367.0, 1697.6), ["EBIT 2.367,0 1.697,6 39,4"]),
                 pbt=((2489.0, 1470.4), ["BENEFICIO ANTES DE IMPUESTOS 2.489,0 1.470,4 69,3"]),
                 np=((1959.3, 1101.3), ["BENEFICIO NETO 1.959,3 1.101,3 77,9"]),
                 pct=dict(rev=78.9, gm=36.9, ebit=39.4, pbt=69.3, np=77.9)),
    "9M08": dict(file="99237", period="9M 2008 (nine months)", label="9M 2008",
                 rev=((17808.0, 11376.5), ["Cifra de Ventas 17.808,0 11.376,5 +56,5"]),
                 gm=((7388.1, 5726.7), ["Margen Bruto 7.388,1 5.726,7 +29,0"]),
                 ebit=((3316.7, 2522.4), ["Beneficio Operativo (EBIT) 3.316,7 2.522,4 +31,5"]),
                 pbt=((3195.3, 2163.8), ["El BAI crece 47,7% hasta 3.195,3 MM Eur", "2.163,8"]),
                 np=((2481.3, 1613.0), ["Beneficio Neto 2.481,3 1.613,0 +53,8"]),
                 pct=dict(rev=56.5, gm=29.0, ebit=31.5, pbt=47.7, np=53.8)),
    "12M08": dict(file="103814", period="FY2008 (twelve months)", label="2008",
                  rev=((25196.1, 17468.0), ["INGRESOS 25.196,1 17.468,0 44,2"]),
                  gm=((10000.5, 8290.9), ["MARGEN BRUTO 10.000,5 8.290,9 20,6"]),
                  ebit=((4261.5, 3697.5), ["EBIT 4.261,5 3.697,5 15,3"]),
                  pbt=((3864.0, 3098.8), ["BENEFICIO ANTES DE IMPUESTOS 3.864,0 3.098,8 24,7"]),
                  np=((2860.6, 2353.7), ["BENEFICIO NETO 2.860,6 2.353,7 21,5"]),
                  pct=dict(rev=44.2, gm=20.6, ebit=15.3, pbt=24.7, np=21.5)),
    "1T09": dict(file="28520", period="Q1 2009 (three months)", label="1T 2009",
                 rev=((7642.5, 6302.7), ["Cifra de Ventas 7.642,5 6.302,7 +21,3"]),
                 gm=((2953.0, 2552.0), ["Margen Bruto 2.953,0 2.552,0 +15,7"]),
                 ebit=((1424.8, 1318.1), ["Beneficio Operativo (EBIT) 1.424,8 1.318,1 +8,1"]),
                 pbt=((1144.5, 1648.9), ["Beneficio antes de Impuestos 1.144,5 1.648,9 ‐30,6%"]),
                 np=((792.9, 1204.2), ["Beneficio Neto 792,9 1.204,2 ‐34,2"]),
                 pct=dict(rev=21.3, gm=15.7, ebit=8.1, pbt=-30.6, np=-34.2)),
    "1S09": dict(file="111614", period="H1 2009 (six months)", label="ene-jun 2009",
                 rev=((13109.0, 12021.7), ["INGRESOS 13.109,0 12.021,7 9,0"]),
                 gm=((5451.3, 4915.7), ["MARGEN BRUTO 5.451,3 4.915,7 10,9"]),
                 ebit=((2337.8, 2367.0), ["EBIT 2.337,8 2.367,0 (1,2)"]),
                 pbt=((1980.8, 2489.1), ["BAI 1.980,8 2.489,1 (20,4)"]),
                 np=((1506.4, 1959.2), ["BENEFICIO NETO 1.506,4 1.959,2 (23,1)"]),
                 pct=dict(rev=9.0, gm=10.9, ebit=-1.2, pbt=-20.4, np=-23.1)),
    "9M09": dict(file="29805", period="9M 2009 (nine months)", label="9M 2009",
                 rev=((19785.7, 17808.0), ["Cifra de Ventas crece 11,1% hasta 19.785,7 MM Eur", "17.808,0"]),
                 gm=((7942.4, 7388.0), ["Margen Bruto 7.942,4 7.388,0 +7,5"]),
                 ebit=((3269.7, 3316.6), ["Beneficio Operativo (EBIT) 3.269,7 3.316,6 ‐1,4"]),
                 pbt=((2660.6, 3195.2), ["BAI cae 16,7% hasta 2.660,6 MM Eur", "3.195,2"]),
                 np=((2029.0, 2481.3), ["Beneficio Neto 2.029,0 2.481,3 ‐18,2"]),
                 pct=dict(rev=11.1, gm=7.5, ebit=-1.4, pbt=-16.7, np=-18.2)),
}
KEYS = ("rev", "gm", "ebit", "pbt", "np")
# the prints: (quarter, fy, q, this period's YTD, the previous period's YTD in the same year (None for a Q1), the source, next print)
PRINTS = [
    ("Q1 2007", 2007, 1, "1T07", None, "IB6"),
    ("Q2 2007", 2007, 2, "1S07", "1T07", "IB7"),
    ("Q3 2007", 2007, 3, "9M07", "1S07", "IB9"),
    ("Q4 2007", 2007, 4, "12M07", "9M07", "IB11"),
    ("Q1 2008", 2008, 1, "1T08", None, "IB13"),
    ("Q2 2008", 2008, 2, "1S08", "1T08", "IB14"),
    ("Q3 2008", 2008, 3, "9M08", "1S08", "IB17"),
    ("Q4 2008", 2008, 4, "12M08", "9M08", "IB18"),
    ("Q1 2009", 2009, 1, "1T09", None, "IB19"),
    ("Q2 2009", 2009, 2, "1S09", "1T09", "IB20"),
    ("Q3 2009", 2009, 3, "9M09", "1S09", "IB21"),
]
NEXT = {1: "the H1 {y} results (six months)", 2: "the 9M {y} results (nine months)", 3: "the FY{y} results (twelve months)",
        4: "the Q1 {y1} results (three months)"}

# ── the audited annual accounts (thousands of euros; EPS in euros; shares in units) ──
ANNUAL = {
    "IB1": {"years": (2005, 2004),
            "rev": ("importe neto de la cifra de negocios 26 11.738.228 8,724,713", (11738228, 8724713)),
            "proc": ("Aprovisionamientos 27 (6.791.567) (4,251,538)", (6791567, 4251538)),
            "gm": ("4.946.661 4.473.175", (4946661, 4473175)),
            "ebit": ("BENEFICIO DÉ EXPLOTACIÓN 2.262.218 1.990.078", (2262218, 1990078)),
            "pbt": ("BENEFICIO ANTES DE IMPUESTOS 1.957.810 1.728.404", (1957810, 1728404)),
            "tax": ("Impuesto sobre Sociedades 24 (553.250) (520.565)", (553250, 520565)),
            "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 1.382.049 1.195.628", (1382049, 1195628)),
            "eps": ("BENEFICIO POR ACCIÓN EN EUROS (BÁSICO Y DILUIDO) 44 1,533 1,328", (1.533, 1.328)),
            "shares": ("Número medio de acciones en circulación 900.988.052 900.120.211", (900988052, 900120211)),
            "diluted": "En consecuencia, los beneficios diluidos por acción coinciden con los beneficios básicos por acción."},
    "IB2": {"years": (2006, 2005),
            "rev": ("Importe neto de la cifra de negocios 29 11.017.408 11.738.228", (11017408, 11738228)),
            "proc": ("Aprovisionamientos 30 (5.217.048) (6.791 567)", (5217048, 6791567)),
            "gm": ("5.800.360 4.946.661", (5800360, 4946661)),
            "ebit": ("BENEFICIO DE EXPLOTACIÓN 2.654.450 2.262.218", (2654450, 2262218)),
            "pbt": ("BENEFICIO ANTES DE IMPUESTOS 2.386.176 1.957.810", (2386176, 1957810)),
            "tax": ("Impuesto sobre Sociedades 26 (695.291) (553.250)", (695291, 553250)),
            "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 1.660.256 1.382.049", (1660256, 1382049)),
            "eps": ("BENEFICIO POR ACCIÓN EN EUROS (BÁSICO Y DILUIDO) 48 1,843 1,534", (1.843, 1.534)),
            "shares": ("Número medio de acciones en circulación 901.061.975 900.988.052", (901061975, 900988052)),
            "diluted": "En consecuencia, los beneficios diluidos por acción coinciden con los beneficios básicos por acción."},
    "IB3": {"years": (2007, 2006),
            "rev": ("Importe neto de la cifra de negocios 29 17.468.037 11.017.408", (17468037, 11017408)),
            "proc": ("Aprovisionamientos 30 (9.177.114) (5.217.048)", (9177114, 5217048)),
            "gm": ("8.290.923 5.800.360", (8290923, 5800360)),
            "ebit": ("BENEFICIO DE EXPLOTACIÓN 3.697.465 2.654.450", (3697465, 2654450)),
            "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.098.806 2.386.176", (3098806, 2386176)),
            "tax": ("Impuesto sobre Sociedades 26 (702.739) (695.291)", (702739, 695291)),
            "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.353.736 1.660,256", (2353736, 1660256)),
            "eps": ("BENEFICIO POR ACCIÓN EN EUROS (BÁSICO Y DILUIDO) 48 0,525 0,461", (0.525, 0.461)),
            "shares": ("Número medio de acciones en circulación 4.482.841.867 3.604.735.106", (4482841867, 3604735106)),
            "split": "el número medio de las acciones correspondientes al ejercicio 2006 ha sido ajustado por el desdoblamiento del valor nominal efectuado en el ejercicio 2007"},
    "IB4": {"years": (2008, 2007),
            "rev": ("Importe neto de la cifra de negocios 28 25.196.172 17.468.037", (25196172, 17468037)),
            "proc": ("Aprovisionamientos 20 (15.195.578) (9.177.114)", (15195578, 9177114)),
            "gm": ("10.000.594 8.290.923", (10000594, 8290923)),
            "ebit": ("BENEFICIO DE EXPLOTACIÓN 4.261.524 3.697.465", (4261524, 3697465)),
            "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3,864,009 3.098.806", (3864009, 3098806)),
            "tax": ("Impuesto sobre Sociedades 25 (895.311) (702,789)", (895311, 702789)),
            "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.860.606 2,353,736", (2860606, 2353736)),
            "eps": ("Beneficio básico por acción (euros) 0,584 0,525", (0.584, 0.525)),
            "shares": ("Número medio de acciones en circulación 4,894.890.845 4,482.841.867", (4894890845, 4482841867)),
            "diluted": "el beneficio diluido por acción coincide con el beneficio"},
}
# OCR readings the statement's own arithmetic corrects: (source, row, column) -> (value, why); the needle stays the OCR text
OCR_FIX = {("IB3", "tax", 0): (702789, "the OCR reads (702.739); profit before tax 3.098.806 less the year's net profit 2.396.017 is 702.789, "
                                        "as the FY2008 accounts' 2007 column prints it")}
NETY = {"IB1": ("BENEFICIO NETO DEL EJERCICIO 1.404.560 1.207.839", (1404560, 1207839)),
        "IB2": ("BENEFICIO NETO DEL EJERCICIO 1.690.885 1.404,560", (1690885, 1404560)),
        "IB3": ("BENEFICIO NETO DEL EJERCICIO 2.396.017 1.690.885", (2396017, 1690885)),
        "IB4": ("BENEFICIO NETO DEL EJERCICIO 2.968.698 2.396.017", (2968698, 2396017))}


def annual(dirn):
    out = {}
    for sid, a in ANNUAL.items():
        f = SRC[sid]["file"]
        for k in ("rev", "proc", "gm", "ebit", "pbt", "tax", "np", "eps", "shares"):
            need(dirn, f, a[k][0])
        need(dirn, f, NETY[sid][0])
        for k in ("diluted", "split"):
            if k in a:
                need(dirn, f, a[k])
        y0, y1 = a["years"]
        v = {k: list(a[k][1]) for k in ("rev", "proc", "gm", "ebit", "pbt", "tax", "np", "eps", "shares")}
        for (s_, k, i), (x, _) in OCR_FIX.items():
            if s_ == sid:
                v[k][i] = x
        for i in (0, 1):
            assert v["rev"][i] - v["proc"][i] == v["gm"][i], (sid, "revenue less procurements must equal the gross margin")
            assert v["pbt"][i] - v["tax"][i] == NETY[sid][1][i], (sid, i, "profit before tax less tax must equal the year's net profit")
            assert abs(v["np"][i] * 1000 / v["shares"][i] - v["eps"][i]) < 0.001, (sid, i, "net profit over the average shares (the accounts print 3 decimals; 2005 truncated in IB1)")
        out[sid] = {y: {k: v[k][i] for k in v} for i, y in enumerate((y0, y1))}
    # the same year in two accounts agrees (the split year's per-share figures excepted)
    for (s0, s1, y) in (("IB1", "IB2", 2005), ("IB2", "IB3", 2006), ("IB3", "IB4", 2007)):
        for k in ("rev", "gm", "ebit", "pbt", "np"):
            assert out[s0][y][k] == out[s1][y][k], (y, k, s0, s1)
    return out


def r1(x):
    return round(x + 0.0, 1)


def growth(a, b):
    return r1((b / a - 1) * 100) if a > 0 else r1((b - a) / abs(a) * 100)


def mg(x, rev):
    return x / rev * 100


def main(dirn):
    days = trading_days()
    sources = {}
    for sid, s in SRC.items():
        pub, rt = dated(days, s)
        e = {"published": pub, "release_time": rt, "title": s["title"], "url": s["url"], "listed_on": s["listed_on"], "file": s["file"] + ".txt",
             "supports": s["supports"]}
        if "reg" in s:
            e["registered"] = s["reg"]
        sources[sid] = e
    # the relevant facts' document URLs (the register's links); the accounts' URLs are fixed paths
    with open(os.path.join(dirn, "hr_urls.json"), encoding="utf-8") as fh:
        urls = json.load(fh)
    for sid, s in SRC.items():
        if "nreg" in s:
            sources[sid]["url"] = urls[s["nreg"]]
    A = annual(dirn)

    # ── year-to-date figures and the derived quarters ──
    ytd = {}
    for k, y in YTD.items():
        f = y["file"]
        for key in KEYS:
            (cur, prior), needles = y[key]
            for n in needles:
                need(dirn, f, n)
            joined = " ".join(needles)
            for x in (cur, prior):
                assert es(x) in joined, (k, key, x)
            assert abs(growth(prior, cur) - y["pct"][key]) <= 0.15, (k, key, growth(prior, cur), y["pct"][key], "the stated growth")
        ytd[k] = {key: y[key][0] for key in KEYS}
    prints = []
    for quarter, fy, q, cur_k, prev_k, sid in PRINTS:
        c = ytd[cur_k]
        p = ytd[prev_k] if prev_k else None
        raw = {}
        for key in KEYS:
            raw[f"{key}_m"] = r1(c[key][0] - (p[key][0] if p else 0))
            raw[f"{key}_prior_m"] = r1(c[key][1] - (p[key][1] if p else 0))
        pub = sources[sid]["published"]
        pr = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": sid,
              "release": sources[sid]["registered"][:10], "release_time": sources[sid]["release_time"],
              "ytd": {"period": YTD[cur_k]["period"], "source": sid, **{key: list(c[key]) for key in KEYS}},
              "derived": (f"{quarter} is {YTD[cur_k]['period']} less {YTD[prev_k]['period']} ({prints[-1]['source'] if prev_k else ''}), "
                          f"each column as its own document prints it" if prev_k else f"{quarter} is the document's three months"),
              "raw": raw}
        if prev_k:
            pr["ytd_prev"] = {"period": YTD[prev_k]["period"], "source": [x for x in prints if x["quarter"].startswith(f"Q{q - 1} ")][-1]["source"],
                              **{key: list(p[key]) for key in KEYS}}
            pr["derived"] = (f"{quarter} is {YTD[cur_k]['period']} ({sid}) less {YTD[prev_k]['period']} ({pr['ytd_prev']['source']}), each "
                             "column as its own document prints it (Iberdrola reports cumulative periods)")
        rr = raw
        pr.update(sales_b=round(rr["rev_m"] / 1000, 4), sales_pct=growth(rr["rev_prior_m"], rr["rev_m"]),
                  gm_pct=growth(rr["gm_prior_m"], rr["gm_m"]),
                  opm=round(mg(rr["ebit_m"], rr["rev_m"]), 2),
                  opm_bp=r1((mg(rr["ebit_m"], rr["rev_m"]) - mg(rr["ebit_prior_m"], rr["rev_prior_m"])) * 100),
                  ptm=round(mg(rr["pbt_m"], rr["rev_m"]), 2),
                  ptm_bp=r1((mg(rr["pbt_m"], rr["rev_m"]) - mg(rr["pbt_prior_m"], rr["rev_prior_m"])) * 100),
                  np_pct=growth(rr["np_prior_m"], rr["np_m"]))
        y1 = fy + 1 if q == 4 else fy
        pr["next_print"] = NEXT[q].format(y=fy, y1=fy + 1) + " (its date is announced by a relevant-fact notice nearer the time)"
        prints.append(pr)
    # the Q4 2008 report's year (its EPS on the year-end share count, as it prints it)
    q408 = [p for p in prints if p["quarter"] == "Q4 2008"][0]
    need(dirn, "103814", "Beneficio por acción (5.002.323.716 acc. a 31/12/08) E 0,57 0,47")
    q408["fy_actual"] = {"fy": 2008, "fy_label": "FY08", "eps_normalized": 0.57, "revenue_eur_b": 25.1961, "diluted_shares_m": 5002.323716,
                         "sales_growth": 44.2, "net_profit_m": 2860.6,
                         "normalization_note": ("FY2008 EPS €0.57 from the Q4 2008 report (IB18), 'Beneficio por acción (5.002.323.716 acc. a "
                                                "31/12/08)': net profit over the year-end share count, as the report prints it, until the "
                                                "FY2008 accounts' weighted-average figure")}
    q407 = [p for p in prints if p["quarter"] == "Q4 2007"][0]
    q407["fy_eps_later"] = ("the Q4 2007 presentation (IB11) prints 2007's net profit (€2,353.7M) and that 'Beneficio y Cash Flow por "
                            "acciones medias crecen un 14% y un 18%', but no EPS figure; the year's EPS enters with the FY2007 accounts (IB3)")
    need(dirn, "89519", "Beneficio y Cash Flow por acciones medias crecen un 14% y un 18%")

    # ── history vintages (EPS in euros as each filing prints it; per-share figures before the split's effective date are restated
    #    by the builder; revenue € bn; average shares M) ──
    def vint(sid, years, carried, prev=None):
        pub = sources[sid]["published"]
        eps, epsp, rev, sh, shp, np_, src = {}, {}, {}, {}, {}, {}, {}
        for y, from_sid in carried + [(y, sid) for y in years]:
            a = A[from_sid][y]
            eps[str(y)], epsp[str(y)] = a["eps"], sources[from_sid]["published"]
            rev[str(y)] = round(a["rev"] / 1e6, 6)
            sh[str(y)], shp[str(y)] = round(a["shares"] / 1e6, 6), sources[from_sid]["published"]
            np_[str(y)] = round(a["np"] / 1000, 3)
            src[str(y)] = from_sid
        last = max(years)
        a, b = A[sid][last], A[sid][last - 1]
        return {"published": pub, "source": sid, "sources": list(dict.fromkeys([src[y] for y in sorted(src)])), "fy_label": f"FY{last % 100:02d}",
                "eps_normalized": eps, "eps_published": epsp, "eps_source": src, "revenue_eur_b": rev, "diluted_shares_m": sh,
                "shares_published": shp, "net_profit_m": np_,
                "eps_basis": ("IFRS earnings per share (basic and diluted: the notes state they coincide), each year from the latest accounts "
                              "that report it; the Spanish-GAAP accounts of 1997-2004 print no EPS, so the history starts with 2004, the "
                              "first year the IFRS accounts print"),
                "prev_fy_op_margin": round(mg(a["ebit"], a["rev"]), 2), "check_pretax_margin": round(mg(a["pbt"], a["rev"]), 2),
                "tax_rate": round(a["tax"] / a["pbt"], 4), "prev_fy_sales_growth": growth(b["rev"], a["rev"]),
                "groups": [["Iberdrola Group", round(a["rev"] / 1e6, 3), growth(b["rev"], a["rev"])]]}
    V06 = vint("IB2", [2005, 2006], [(2004, "IB1")])
    V07 = vint("IB3", [2006, 2007], [(2004, "IB1"), (2005, "IB2")])
    V08 = vint("IB4", [2007, 2008], [(2004, "IB1"), (2005, "IB2"), (2006, "IB3")])
    vintages = [V06, V07, V08]

    # ── dividends: the dividend per share for the last full year (interim plus complementary; the attendance premium excluded) ──
    need(dirn, "22772", "una retribución de 1,06 euros por título (1,04")
    need(dirn, "22772", "euros de dividendo + 0,02 euros de prima de")
    need(dirn, "26038", "Dividendo a cuenta bruto (02/01/08) 0,115")
    need(dirn, "26038", "Dividendo complementario bruto")
    need(dirn, "26038", "PER (precio a 31/03/08 / BPA 07) 18,88 0,156")
    need(dirn, "103814", "La mencionada propuesta asciende a")
    need(dirn, "103814", "0,327 E por acción.")
    dividends = [
        {"year": 2006, "annual": 1.04, "published": sources["IB5"]["published"], "source": "IB5",
         "note": "2006: 1,04 euros of dividend a share proposed (plus 0,02 attendance premium), before the 2007 split"},
        {"year": 2007, "annual": 0.271, "published": sources["IB12"]["published"], "source": "IB12",
         "note": "2007: 0,115 interim (paid 2 January 2008) plus 0,156 complementary (payable 2 July 2008), the attendance premium excluded"},
        {"year": 2008, "annual": 0.327, "published": sources["IB18"]["published"], "source": "IB18",
         "note": "2008: the proposed total of 0,327 euros a share (0,143 interim paid 2 January 2009), the attendance premium excluded"},
    ]

    # ── the FY2008 EPS guide and its bound ──
    need(dirn, "27216", "Confirming Expected Expected 2008 EPS growth: 2008 DPS growth")
    need(dirn, "27216", "~25%")
    need(dirn, "99237", "que nos permite reafirmar crecimiento de BPA 2008")
    need(dirn, "99237", "por encima del 27%, con un crecimiento en línea del DPA")
    need(dirn, "85187", "Crecimiento medio anual del 11% del Beneficio por Acción")
    need(dirn, "85187", "El Beneficio Neto superará los 3.500 MM Eur en 2010")
    eps_guides = [
        {"fy": 2008, "published": sources["IB15"]["published"], "source": "IB15", "doc": "Energy East presentation of 2008-09-11",
         "kind": "growth_point", "growth_pct": 25.0, "quote": "Confirming 2008 EPS growth: ~25%" ,
         "note": "'~25%' with an upward arrow beside it, read as a point (the 'approximately' rule); EPS growth on FY2007's EPS"},
        {"fy": 2008, "published": sources["IB17"]["published"], "source": "IB17", "doc": "Q3 2008 presentation",
         "kind": "bound", "quote": "reafirmar crecimiento de BPA 2008 por encima del 27%",
         "note": "a one-sided bound ('por encima del 27%'): no field (the UNH, AXP, SYK and BMW 'at least' rule), so the ~25% point no longer stands"},
    ]
    multi_year = {"published": sources["IB10"]["published"], "source": "IB10",
                  "quote": "Crecimiento medio anual del 11% del Beneficio por Acción; El Beneficio Neto superará los 3.500 MM Eur en 2010",
                  "note": "the Strategic Plan 2008-2010's targets: multi-year objectives, display only (the ACN and MA rule)"}

    # ── the split, the Energy East acquisition, Iberdrola's own words for the kind ──
    need(dirn, "84170", "mediante el desdoblamiento del")
    need(dirn, "84170", "número de acciones en circulación a razón de cuatro (4) acciones nuevas por cada acción")
    need(dirn, "84170", "La operación, que no tiene ningún coste para los accionistas, será efectiva el próximo")
    need(dirn, "84170", "8 de octubre de 2007")
    splits = [{"effective": "2007-10-08", "ratio": 4.0, "published": sources["IB8"]["published"], "source": "IB8",
               "note": "four new shares for each old share (nominal €3 to €0.75), effective 8 October 2007 (Yahoo's split date)"}]
    need(dirn, "85187", "inversión orgánica y adquisición de Energy East")
    need(dirn, "85187", "…que opera en los Estados de New York, Maine,")
    need(dirn, "85187", "Massachussets y New Hampshire")
    need(dirn, "97663", "se perfeccionó ayer, 16 de septiembre de 2008")
    pending = [{"published": sources["IB10"]["published"], "source": "IB10",
                "note": ("the agreed acquisition of Energy East Corporation ('…que opera en los Estados de New York, Maine, Connecticut, "
                         "Massachussets y New Hampshire', the plan's slide) is pending regulatory approvals: text, in no figure until it closes")}]
    closings = [{"published": sources["IB16"]["published"], "source": "IB16", "deal": "IB10",
                 "note": "Energy East Corporation joined the group on 16 September 2008 (US$4,560M for its shares): in the group's figures as published from its completion"}]

    # ── rule T: the annual changes the IFRS accounts public on 2008-01-04 report (2005 from IB1, 2006 from IB2) ──
    def rt_vals(k):
        vals, raw = {}, {}
        for sid, y in (("IB1", 2005), ("IB2", 2006)):
            a, b = A[sid][y], A[sid][y - 1]
            if k in ("op_margin", "ptm"):
                x = "ebit" if k == "op_margin" else "pbt"
                vals[str(y)] = r1((mg(a[x], a["rev"]) - mg(b[x], b["rev"])) * 100)
                raw[str(y)] = {f"{x}_k": [b[x], a[x]], "rev_k": [b["rev"], a["rev"]], "source": sid}
            else:
                x = {"revenue": "rev", "gm": "gm", "np": "np"}[k]
                vals[str(y)] = round((a[x] / b[x] - 1) * 100 + 0.0, 2)
                raw[str(y)] = {f"{x}_k": [b[x], a[x]], "source": sid}
        return vals, raw
    rule_t = {}
    for k, unit in (("revenue", 1), ("gm", 1), ("op_margin", 10), ("ptm", 10), ("np", 1)):
        vals, raw = rt_vals(k)
        v = sorted(vals.values())
        med = (v[0] + v[1]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        th = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[1]))
        rule_t[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw,
                     "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), th)),
                     "note": "the IFRS years the accounts public on 2008-01-04 report (2004-2006, two annual changes: the bounds rule)"}

    sheet = {
        "_doc": ("Iberdrola, S.A. (Mercado Continuo: IBE; Yahoo IBE.MC, euros): dated facts from the filings Iberdrola registered with the "
                 "CNMV, generated by retro/generators/ibe/gen_ibe.py (retro/README.md, 'IBE'). Never type a number here by hand."),
        "ticker": "IBE", "yahoo_symbol": "IBE.MC", "listed_symbol": "IBE", "company": "Iberdrola, S.A.", "currency": "EUR",
        "exchange": "Mercado Continuo", "sources": sources, "history_vintages": vintages, "prints": prints,
        "eps_guides": eps_guides, "multi_year_targets": [multi_year], "guides": [], "dividends": dividends, "splits": splits,
        "distributions": [], "events": [], "company_names": [],
        "listings": [{"published": "2000-01-03", "effective": "2000-01-03", "exchange": "Mercado Continuo", "symbol": "IBE",
                      "note": "Iberdrola's shares trade on the Spanish exchanges' Mercado Continuo (Yahoo's IBE.MC series starts on 2000-01-03)"}],
        "pending_deals": pending, "deal_closings": closings, "rule_t": rule_t,
        "kind_reading": ("no Iberdrola document read for these dates calls its business cyclical (the presentations, reports and accounts "
                         "contain no 'cíclico'); the MU, MMM and AXP rule: a kind from the company's own words"),
        "business_quote": "Iberdrola: networks, generation and renewables in Spain, the United Kingdom (ScottishPower) and the Americas",
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(sheet, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    cl = {os.path.join(dirn, f + ".txt"): sorted(set(v)) for f, v in CHECK.items()}
    with open(os.path.join(dirn, "checklist.json"), "w", encoding="utf-8") as fh:
        json.dump(cl, fh, ensure_ascii=False, indent=1)
    print(f"{OUT}: {len(prints)} prints, {len(vintages)} vintages, {sum(len(v) for v in cl.values())} verbatim strings")


if __name__ == "__main__":
    main(sys.argv[1])
