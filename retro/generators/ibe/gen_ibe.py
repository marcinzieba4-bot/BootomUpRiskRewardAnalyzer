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

Extending: append the later relevant facts and accounts to SRC, YTD, PRINTS, ANNUAL and the vintages; every earlier fact is then
asserted unchanged. 2010-2013 (retro/README.md, "IBE 2010-2013") added the Q1 and Q3 'Informe trimestral' reports of the CNMV's interim
financial information register (https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif=A-48010615; DIR/hr_urls.json maps their
IFI<nreg>_1 files to the register's links), the FY2009-FY2012 accounts, a net profit growth range, the remuneration, capital notes and
the CLOUD reading.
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
IFI_LIST = "https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif=A-48010615"
# ── 2010-2013 (retro/README.md, "IBE 2010-2013"): the results reports ('Resultados ... Informe trimestral'), the interim-information
#    reports of Q1 and Q3 (the CNMV's interim financial information register, each also registered as a relevant fact of category
#    'Información financiera intermedia', whose registration time dates it), the accounts, the presentations that carry a guide,
#    a dividend or a multi-year target, and the notices of the Elektro acquisition, the scrip issues, the Qatar Holding share issue
#    and the Iberdrola Renovables merger ──
SRC.update({
    "IB22": dict(file="121112", reg="2010-02-24 08:24", nreg="121112", title="Iberdrola, resultados 2009: informe trimestral (relevant fact 121112)",
                 url=None, listed_on=HR_LIST, supports="the FY2009 income statement (the Q4 2009 print) and its EPS of 0,54 on the year-end share count"),
    "IB23": dict(file="121127", reg="2010-02-24 10:30", nreg="121127", title="Iberdrola, Investor Day 2010 Londres, presentación 1 (relevant fact 121127)",
                 url=None, listed_on=HR_LIST, supports="the 2010-2012 targets (multi-year, display only)"),
    "IB24": dict(file="11721", accounts=("2010-02-26", "2010-02-26 11:25", "2010-02-26 12:47"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2009 (audited annual accounts, CNMV register no. 11721)",
                 url="https://www.cnmv.es/AUDITA/2009/11721.pdf", listed_on=IFA_LIST,
                 supports="the FY2009 history vintage: 2008 and 2009 (revenue, gross margin, operating profit, profit before tax, tax, net profit, EPS, average shares)"),
    "IB25": dict(file="IFI2010050459_1", reg="2010-04-28 08:19", nreg="124151", title="Iberdrola, resultados primer trimestre 2010: informe trimestral (interim financial information, CNMV nreg 2010050459; relevant fact 124151)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2010 income statement (the Q1 2010 print)"),
    "IB26": dict(file="128152", reg="2010-07-21 11:08", nreg="128152", title="Iberdrola, resultados primer semestre 2010: informe trimestral (relevant fact 128152)",
                 url=None, listed_on=HR_LIST, supports="the H1 2010 income statement (the Q2 2010 print)"),
    "IB27": dict(file="IFI2010130854_1", reg="2010-10-20 08:16", nreg="131768", title="Iberdrola, resultados nueve meses 2010: informe trimestral (interim financial information, CNMV nreg 2010130854; relevant fact 131768)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2010 income statement (the Q3 2010 print)"),
    "IB28": dict(file="138747", reg="2011-02-24 08:38", nreg="138747", title="Iberdrola, resultados 2010: informe trimestral (relevant fact 138747)",
                 url=None, listed_on=HR_LIST, supports="the FY2010 income statement (the Q4 2010 print) and its EPS of 0,52 on the year-end share count"),
    "IB29": dict(file="138763", reg="2011-02-24 09:29", nreg="138763", title="Iberdrola, presentación de resultados 2010 (relevant fact 138763)",
                 url=None, listed_on=HR_LIST, supports="the proposed shareholder remuneration for 2010: at least 0,326 euros a share"),
    "IB30": dict(file="12511", accounts=("2011-02-25", "2011-02-24 12:17", "2011-02-25 09:21"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2010 (audited annual accounts, CNMV register no. 12511)",
                 url="https://www.cnmv.es/AUDITA/2010/12511.pdf", listed_on=IFA_LIST,
                 supports="the FY2010 history vintage: 2009 (restated) and 2010 (revenue, gross margin, operating profit, profit before tax, tax, net profit, EPS, average shares)"),
    "IB31": dict(file="136620", reg="2011-01-19 22:42", nreg="136620", title="Iberdrola, adquisición del 99,68% de Elektro Electricidade e Serviços, S.A. (relevant fact 136620)",
                 url=None, listed_on=HR_LIST, supports="the agreed acquisition of Elektro, pending its conditions"),
    "IB32": dict(file="142886", reg="2011-04-28 08:09", nreg="142886", title="Iberdrola, cierre de la compraventa de Elektro Electricidade e Serviços, S.A. (relevant fact 142886)",
                 url=None, listed_on=HR_LIST, supports="the completion of the Elektro acquisition on 27 April 2011"),
    "IB33": dict(file="IFI2011066265_1", reg="2011-05-05 08:34", nreg="143359", title="Iberdrola, resultados primer trimestre 2011: informe trimestral (interim financial information, CNMV nreg 2011066265; relevant fact 143359)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2011 income statement (the Q1 2011 print)"),
    "IB34": dict(file="147996", reg="2011-07-21 08:29", nreg="147996", title="Iberdrola, resultados primer semestre 2011: informe trimestral (relevant fact 147996)",
                 url=None, listed_on=HR_LIST, supports="the H1 2011 income statement (the Q2 2011 print)"),
    "IB35": dict(file="147260", reg="2011-07-08 17:54", nreg="147260", title="Iberdrola, inscripción de la fusión entre Iberdrola, S.A. e Iberdrola Renovables, S.A. (relevant fact 147260)",
                 url=None, listed_on=HR_LIST, supports="the merger of Iberdrola Renovables into Iberdrola, its shares exchanged for Iberdrola shares"),
    "IB36": dict(file="IFI2011135049_1", reg="2011-10-27 08:21", nreg="152390", title="Iberdrola, resultados nueve meses 2011: informe trimestral (interim financial information, CNMV nreg 2011135049; relevant fact 152390)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2011 income statement (the Q3 2011 print)"),
    "IB37": dict(file="158607", reg="2012-02-23 08:24", nreg="158607", title="Iberdrola, resultados 2011: informe trimestral (relevant fact 158607)",
                 url=None, listed_on=HR_LIST, supports="the FY2011 income statement (the Q4 2011 print) and its EPS of 0,48 on the year-end share count"),
    "IB38": dict(file="158612", reg="2012-02-23 09:07", nreg="158612", title="Iberdrola, presentación de resultados 2011 (relevant fact 158612)",
                 url=None, listed_on=HR_LIST, supports="the proposed shareholder remuneration for 2011: at least 0,326 euros a share"),
    "IB39": dict(file="13305", accounts=("2012-02-23", "2012-02-22 21:33", "2012-02-22 21:33"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2011 (audited annual accounts, CNMV register no. 13305)",
                 url="https://www.cnmv.es/AUDITA/2011/13305.pdf", listed_on=IFA_LIST,
                 supports="the FY2011 history vintage: 2010 (EPS restated for the bonus issues) and 2011; the CLOUD reading"),
    "IB40": dict(file="IFI2012068746_1", reg="2012-05-10 08:08", nreg="163621", title="Iberdrola, resultados primer trimestre 2012: informe trimestral (interim financial information, CNMV nreg 2012068746; relevant fact 163621)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2012 income statement (the Q1 2012 print)"),
    "IB41": dict(file="170681", reg="2012-07-25 08:39", nreg="170681", title="Iberdrola, resultados primer semestre 2012: informe trimestral (relevant fact 170681)",
                 url=None, listed_on=HR_LIST, supports="the H1 2012 income statement (the Q2 2012 print)"),
    "IB42": dict(file="IFI2012145319_1", reg="2012-10-24 08:20", nreg="175574", title="Iberdrola, resultados nueve meses 2012: informe trimestral (interim financial information, CNMV nreg 2012145319; relevant fact 175574)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2012 income statement (the Q3 2012 print)"),
    "IB43": dict(file="175583", reg="2012-10-24 10:21", nreg="175583", title="Iberdrola, Día del Inversor 2012 - 1: Perspectivas 2012-2014 (relevant fact 175583)",
                 url=None, listed_on=HR_LIST, supports="the 2014 targets and the 2012-2014 dividend policy (multi-year, display only)"),
    "IB44": dict(file="182219", reg="2013-02-14 08:38", nreg="182219", title="Iberdrola, resultados 2012: informe trimestral (relevant fact 182219)",
                 url=None, listed_on=HR_LIST, supports="the FY2012 income statement (the Q4 2012 print) and its EPS of 0,46 on the year-end share count"),
    "IB45": dict(file="182223", reg="2013-02-14 09:16", nreg="182223", title="Iberdrola, presentación de resultados 2012 (relevant fact 182223)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration charged to 2012 (0,143 + 0,03 + at least 0,127) and the capital reduction of up to 2,4%"),
    "IB46": dict(file="14096", accounts=("2013-02-15", "2013-02-13 13:55", "2013-03-05 12:42"), title="Iberdrola, S.A. y sociedades dependientes, cuentas anuales consolidadas 2012 (audited annual accounts, CNMV register no. 14096)",
                 url="https://www.cnmv.es/AUDITA/2012/14096.pdf", listed_on=IFA_LIST,
                 supports="the FY2012 history vintage: 2011 (EPS restated for the bonus issues) and 2012; the CLOUD reading"),
    "IB47": dict(file="IFI2013053411_1", reg="2013-04-24 08:16", nreg="185613", title="Iberdrola, resultados primer trimestre 2013: informe trimestral (interim financial information, CNMV nreg 2013053411; relevant fact 185613)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2013 income statement (the Q1 2013 print) and its share count at 31 March 2013"),
    "IB48": dict(file="185617", reg="2013-04-24 09:06", nreg="185617", title="Iberdrola, presentación de resultados primer trimestre 2013 (relevant fact 185617)",
                 url=None, listed_on=HR_LIST, supports="'Perspectivas 2012-2014': EBITDA and net profit 2013 between 0% and -5% vs. 2012 (the FY2013 guide)"),
    "IB49": dict(file="190972", reg="2013-07-24 08:33", nreg="190972", title="Iberdrola, resultados primer semestre 2013: informe trimestral (relevant fact 190972)",
                 url=None, listed_on=HR_LIST, supports="the H1 2013 income statement (the Q2 2013 print)"),
    "IB50": dict(file="IFI2013139789_1", reg="2013-10-23 08:16", nreg="194276", title="Iberdrola, resultados nueve meses 2013: informe trimestral (interim financial information, CNMV nreg 2013139789; relevant fact 194276)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2013 income statement (the Q3 2013 print)"),
    "IB51": dict(file="127184", reg="2010-06-28 18:09", nreg="127184", title="Iberdrola, primera ejecución del aumento de capital liberado (relevant fact 127184)",
                 url=None, listed_on=HR_LIST, supports="the first free-allocation (scrip) capital increase, executed in June 2010"),
    "IB52": dict(file="140127", reg="2011-03-14 08:41", nreg="140127", title="Iberdrola, acuerdo con Qatar Holding LLC y aumento de capital (relevant fact 140127)",
                 url=None, listed_on=HR_LIST, supports="the share issue to Qatar Holding Luxembourg II (6,16% of the enlarged capital)"),
})
# ── 2014-2017 (retro/README.md, "IBE 2014-2017"): the same registers; the results reports, the Q1 and Q3 interim reports, the
#    accounts (each now also holding the parent company's individual accounts: the consolidated statements are read), the
#    presentations that carry a guide, the remuneration or a multi-year target, the buyback programmes, and the notices of the UIL
#    Holdings merger and of Neoenergia's incorporation of Elektro ──
SRC.update({
    "IB53": dict(file="200599", reg="2014-02-19 08:21", nreg="200599", title="Iberdrola, resultados 2013: informe trimestral (relevant fact 200599)",
                 url=None, listed_on=HR_LIST, supports="the FY2013 key figures and income statement (the Q4 2013 print) and its EPS of 0,41 on the year-end share count"),
    "IB54": dict(file="200603", reg="2014-02-19 08:32", nreg="200603", title="Iberdrola, presentación de resultados 2013 (relevant fact 200603)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration charged to 2013 (0,27 Eur/acción approx.) and the 2013 non-recurring items"),
    "IB55": dict(file="200606", reg="2014-02-19 09:55", nreg="200606", title="Iberdrola, Día del Inversor 2014 - 1: Pilares Estratégicos 2014-2016 (relevant fact 200606)",
                 url=None, listed_on=HR_LIST, supports="'Perspectivas 2014-2016': the 2014 estimate of net profit (≈2.300 MM Eur, the FY2014 guide) and the 2014-2016 growth (multi-year, display only)"),
    "IB56": dict(file="200588", reg="2014-02-18 17:50", nreg="200588", title="Iberdrola, programa de recompra de acciones (relevant fact 200588)",
                 url=None, listed_on=HR_LIST, supports="a buyback programme of up to 0,662% of the share capital, for its redemption"),
    "IB57": dict(file="14868", accounts=("2014-02-21", "2014-02-19 09:44", "2014-02-21 09:12"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2013 (audited annual accounts, CNMV register no. 14868)",
                 url="https://www.cnmv.es/AUDITA/2013/14868.pdf", listed_on=IFA_LIST,
                 supports="the FY2013 history vintage: 2012 (restated) and 2013 from the consolidated statements; the theme readings"),
    "IB58": dict(file="IFI2014057400_1", reg="2014-04-30 08:18", nreg="204438", title="Iberdrola, resultados primer trimestre 2014: informe trimestral (interim financial information, CNMV nreg 2014057400; relevant fact 204438)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2014 income statement (the Q1 2014 print)"),
    "IB59": dict(file="208833", reg="2014-07-23 08:40", nreg="208833", title="Iberdrola, resultados primer semestre 2014: informe trimestral (relevant fact 208833)",
                 url=None, listed_on=HR_LIST, supports="the H1 2014 income statement (the Q2 2014 print)"),
    "IB60": dict(file="IFI2014125531_1", reg="2014-10-22 08:21", nreg="212523", title="Iberdrola, resultados nueve meses 2014: informe trimestral (interim financial information, CNMV nreg 2014125531; relevant fact 212523)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2014 income statement (the Q3 2014 print)"),
    "IB61": dict(file="218706", reg="2015-02-18 08:21", nreg="218706", title="Iberdrola, resultados 2014: informe trimestral (relevant fact 218706)",
                 url=None, listed_on=HR_LIST, supports="the FY2014 income statement (the Q4 2014 print) and its EPS of 0,36 on the year-end share count"),
    "IB62": dict(file="218707", reg="2015-02-18 09:03", nreg="218707", title="Iberdrola, presentación de resultados 2014 (relevant fact 218707)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration for 2014 (0,27 Eur por acción, proposed)"),
    "IB63": dict(file="218696", reg="2015-02-17 17:49", nreg="218696", title="Iberdrola, programa de recompra de acciones (relevant fact 218696)",
                 url=None, listed_on=HR_LIST, supports="a buyback programme of up to 0,199% of the share capital, for its redemption"),
    "IB64": dict(file="15538", accounts=("2015-02-20", "2015-02-19 08:30", "2015-02-19 12:58"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2014 (audited annual accounts, CNMV register no. 15538)",
                 url="https://www.cnmv.es/AUDITA/2014/15538.pdf", listed_on=IFA_LIST,
                 supports="the FY2014 history vintage: 2013 (restated) and 2014 from the consolidated statements; the theme readings"),
    "IB65": dict(file="219086", reg="2015-02-26 06:58", nreg="219086", title="Iberdrola, integración de UIL Holdings Corporation en el grupo Iberdrola (relevant fact 219086)",
                 url=None, listed_on=HR_LIST, supports="the agreed merger of UIL Holdings Corporation into a subsidiary of Iberdrola USA, Inc., pending its conditions"),
    "IB66": dict(file="IFI2015051385_1", reg="2015-04-29 08:15", nreg="222041", title="Iberdrola, resultados primer trimestre 2015: informe trimestral (interim financial information, CNMV nreg 2015051385; relevant fact 222041)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2015 income statement (the Q1 2015 print)"),
    "IB67": dict(file="226484", reg="2015-07-22 08:17", nreg="226484", title="Iberdrola, resultados primer semestre 2015: informe trimestral (relevant fact 226484)",
                 url=None, listed_on=HR_LIST, supports="the H1 2015 income statement (the Q2 2015 print)"),
    "IB68": dict(file="IFI2015117892_1", reg="2015-10-21 08:16", nreg="229892", title="Iberdrola, resultados nueve meses 2015: informe trimestral (interim financial information, CNMV nreg 2015117892; relevant fact 229892)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2015 income statement (the Q3 2015 print)"),
    "IB69": dict(file="232510", reg="2015-12-17 07:43", nreg="232510", title="Iberdrola, consumación de la integración de UIL Holdings Corporation en el grupo Iberdrola (relevant fact 232510)",
                 url=None, listed_on=HR_LIST, supports="the completion of the UIL Holdings merger on 16 December 2015 (81,5% held by Iberdrola)"),
    "IB70": dict(file="235204", reg="2016-02-24 08:04", nreg="235204", title="Iberdrola, resultados 2015: informe trimestral (relevant fact 235204)",
                 url=None, listed_on=HR_LIST, supports="the FY2015 income statement (the Q4 2015 print) and its EPS of 0,38 on the year-end share count"),
    "IB71": dict(file="235205", reg="2016-02-24 08:07", nreg="235205", title="Iberdrola, presentación de resultados 2015 (relevant fact 235205)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration proposed for 2015 (0,28 Eur/acción)"),
    "IB72": dict(file="235219", reg="2016-02-24 10:00", nreg="235219", title="Iberdrola, Día del Inversor 2016 - 1: 2016-20 Pilares Estratégicos (relevant fact 235219)",
                 url=None, listed_on=HR_LIST, supports="'Perspectivas 2016-2020': the 2015-2018 and 2015-2020 growth of EBITDA and net profit (multi-year, display only)"),
    "IB73": dict(file="235168", reg="2016-02-23 17:46", nreg="235168", title="Iberdrola, programa de recompra de acciones (relevant fact 235168)",
                 url=None, listed_on=HR_LIST, supports="a buyback programme of up to 0,131% of the share capital, for its redemption"),
    "IB74": dict(file="16209", accounts=("2016-02-26", "2016-02-23 13:45", "2016-02-25 08:30"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2015 (audited annual accounts, CNMV register no. 16209)",
                 url="https://www.cnmv.es/AUDITA/2015/16209.pdf", listed_on=IFA_LIST,
                 supports="the FY2015 history vintage: 2014 (EPS restated) and 2015 from the consolidated statements; the theme readings"),
    "IB75": dict(file="IFI2016047704_1", reg="2016-04-27 08:23", nreg="237851", title="Iberdrola, resultados primer trimestre 2016: informe trimestral (interim financial information, CNMV nreg 2016047704; relevant fact 237851)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2016 income statement (the Q1 2016 print) and its share count at 31 March 2016"),
    "IB76": dict(file="237852", reg="2016-04-27 09:04", nreg="237852", title="Iberdrola, presentación de resultados primer trimestre 2016 (relevant fact 237852)",
                 url=None, listed_on=HR_LIST, supports="'Previsión 2016': the results growth of ~5% (the FY2016 guide)"),
    "IB77": dict(file="240966", reg="2016-07-20 08:18", nreg="240966", title="Iberdrola, resultados primer semestre 2016: informe trimestral (relevant fact 240966)",
                 url=None, listed_on=HR_LIST, supports="the H1 2016 income statement (the Q2 2016 print)"),
    "IB78": dict(file="240971", reg="2016-07-20 09:01", nreg="240971", title="Iberdrola, presentación de resultados primer semestre 2016 (relevant fact 240971)",
                 url=None, listed_on=HR_LIST, supports="'Previsión 2016': net profit to grow faster than EBITDA (~5%), a one-sided bound"),
    "IB79": dict(file="IFI2016117580_1", reg="2016-10-26 08:03", nreg="244027", title="Iberdrola, resultados nueve meses 2016: informe trimestral (interim financial information, CNMV nreg 2016117580; relevant fact 244027)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2016 income statement (the Q3 2016 print)"),
    "IB80": dict(file="248348", reg="2017-02-22 08:18", nreg="248348", title="Iberdrola, resultados 2016: informe trimestral (relevant fact 248348)",
                 url=None, listed_on=HR_LIST, supports="the FY2016 income statement (the Q4 2016 print) and its EPS of 0,43 on the year-end share count"),
    "IB81": dict(file="248360", reg="2017-02-22 08:57", nreg="248360", title="Iberdrola, presentación de resultados 2016 (relevant fact 248360)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration proposed for 2016 (0,31 Eur/acción)"),
    "IB82": dict(file="248367", reg="2017-02-22 10:56", nreg="248367", title="Iberdrola, actualización Perspectivas 2016/2020 - 1: Visión Estratégica (relevant fact 248367)",
                 url=None, listed_on=HR_LIST, supports="the updated 2015-2020 growth of EBITDA and net profit (multi-year, display only)"),
    "IB83": dict(file="248327", reg="2017-02-21 17:42", nreg="248327", title="Iberdrola, programa de recompra de acciones (relevant fact 248327)",
                 url=None, listed_on=HR_LIST, supports="a buyback programme of up to 0,48% of the share capital, for its redemption"),
    "IB84": dict(file="16782", accounts=("2017-02-24", "2017-02-24 08:42", "2017-02-24 10:46"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2016 (audited annual accounts, CNMV register no. 16782)",
                 url="https://www.cnmv.es/AUDITA/2016/16782.pdf", listed_on=IFA_LIST,
                 supports="the FY2016 history vintage: 2015 (EPS restated) and 2016 from the consolidated statements; the theme readings"),
    "IB85": dict(file="IFI2017047615_1", reg="2017-04-26 08:19", nreg="251122", title="Iberdrola, resultados primer trimestre 2017: informe trimestral (interim financial information, CNMV nreg 2017047615; relevant fact 251122)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2017 income statement (the Q1 2017 print)"),
    "IB86": dict(file="254727", reg="2017-07-20 08:14", nreg="254727", title="Iberdrola, resultados primer semestre de 2017: informe trimestral (relevant fact 254727)",
                 url=None, listed_on=HR_LIST, supports="the H1 2017 income statement (the Q2 2017 print)"),
    "IB87": dict(file="IFI2017122234_1", reg="2017-11-07 08:16", nreg="258282", title="Iberdrola, resultados nueve meses 2017: informe trimestral (interim financial information, CNMV nreg 2017122234, a ZIP holding the Spanish and English reports: the Spanish one is read; relevant fact 258282)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2017 income statement (the Q3 2017 print)"),
    "IB88": dict(file="253046", reg="2017-06-08 08:15", nreg="253046", title="Iberdrola, el grupo Neoenergia incorpora la actividad y los negocios de Elektro Holding, S.A. (relevant fact 253046)",
                 url=None, listed_on=HR_LIST, supports="the agreed incorporation of Elektro into Neoenergia (Iberdrola Energía to hold 52,45%), pending its conditions"),
    "IB89": dict(file="255938", reg="2017-08-25 07:35", nreg="255938", title="Iberdrola, consumación de la incorporación por Neoenergia, S.A. de la actividad y los negocios de Elektro Holding, S.A. (relevant fact 255938)",
                 url=None, listed_on=HR_LIST, supports="the completion of Elektro's incorporation into Neoenergia on 24 August 2017 (Iberdrola Energía 52,45%)"),
})
# the interim-information reports (Q1 and Q3) are linked from their own pages of the CNMV's interim financial information register
IFI_DOCS = {"IB25": "IFI2010050459_1", "IB27": "IFI2010130854_1", "IB33": "IFI2011066265_1", "IB36": "IFI2011135049_1",
            "IB40": "IFI2012068746_1", "IB42": "IFI2012145319_1", "IB47": "IFI2013053411_1", "IB50": "IFI2013139789_1",
            "IB58": "IFI2014057400_1", "IB60": "IFI2014125531_1", "IB66": "IFI2015051385_1", "IB68": "IFI2015117892_1",
            "IB75": "IFI2016047704_1", "IB79": "IFI2016117580_1", "IB85": "IFI2017047615_1", "IB87": "IFI2017122234_1"}


def trading_days():
    closes, _ = retro_tool.fetch_prices("IBE.MC", as_traded=True)
    return sorted(closes)


def next_day(days, d):
    return min(x for x in days if x > d)


def dated(days, s):
    """(published, release_time) of a source by the rules in the docstring."""
    if "accounts" in s:
        reg, pdf = s["accounts"][:2]
        mod = s["accounts"][2] if len(s["accounts"]) > 2 else None
        later = max(reg, pdf[:10], (mod or "")[:10])
        if not mod:
            return next_day(days, later), (f"the CNMV register's publication date {reg} (the date of the last substitution; no time stated) "
                                           f"and the scanned PDF's creation {pdf} UTC: counted from the next IBE.MC trading day after {later}")
        # from the 2010-2013 batch: the later of the register's date, the PDF's creation and its modification (the conservative
        # reading; every earlier PDF's modification precedes its creation, so no earlier date moves)
        return next_day(days, later), (f"the CNMV register's publication date {reg} (the date of the last substitution; no time stated), "
                                       f"the PDF's creation {pdf} UTC and its modification {mod} UTC: counted from the next IBE.MC trading "
                                       f"day after the latest, {later}")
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
    # 2010-2013: each period's consolidated income statement in IFRS format ('Formato NIIF') of its own report
    "12M09": dict(file="121112", period="FY2009 (twelve months)", label="2009",
                 rev=((24558.9, 25196.2), ["INGRESOS 24.558,9 25.196,2 (2,5)"]),
                 gm=((10788.0, 10000.6), ["MARGEN BRUTO 10.788,0 10.000,6 7,9"]),
                 ebit=((4509.2, 4261.5), ["EBIT 4.509,2 4.261,5 5,8"]),
                 pbt=((3657.5, 3864.0), ["BAI 3.657,5 3.864,0 (5,3)"]),
                 np=((2824.3, 2860.6), ["BENEFICIO NETO 2.824,3 2.860,6 (1,3)"]),
                 pct=dict(rev=-2.5, gm=7.9, ebit=5.8, pbt=-5.3, np=-1.3)),
    "1T10": dict(file="IFI2010050459_1", period="Q1 2010 (three months)", label="1T 2010",
                 rev=((7687.9, 7642.5), ["INGRESOS 7.687,9 7.642,5 0,6"]),
                 gm=((3224.5, 2953.0), ["MARGEN BRUTO 3.224,5 2.953,0 9,2"]),
                 ebit=((1535.9, 1424.8), ["EBIT 1.535,9 1.424,8 7,8"]),
                 pbt=((1310.4, 1144.5), ["BAI 1.310,4 1.144,5 14,5"]),
                 np=((921.7, 792.9), ["BENEFICIO NETO 921,7 792,9 16,2"]),
                 pct=dict(rev=0.6, gm=9.2, ebit=7.8, pbt=14.5, np=16.2)),
    "1S10": dict(file="128152", period="H1 2010 (six months)", label="1S 2010",
                 rev=((15318.5, 13109.0), ["INGRESOS 15.318,5 13.109,0 16,9"]),
                 gm=((5935.0, 5451.3), ["MARGEN BRUTO 5.935,0 5.451,3 8,9"]),
                 ebit=((2498.1, 2337.8), ["EBIT 2.498,1 2.337,8 6,9"]),
                 pbt=((1906.7, 1980.8), ["BAI 1.906,7 1.980,8 (3,7)"]),
                 np=((1467.2, 1506.4), ["BENEFICIO NETO 1.467,2 1.506,4 (2,6)"]),
                 pct=dict(rev=16.9, gm=8.9, ebit=6.9, pbt=-3.7, np=-2.6)),
    "9M10": dict(file="IFI2010130854_1", period="9M 2010 (nine months)", label="9M 2010",
                 rev=((22978.5, 19785.7), ["INGRESOS 22.978,5 19.785,7 16,1"]),
                 gm=((8674.5, 7942.4), ["MARGEN BRUTO 8.674,5 7.942,4 9,2"]),
                 ebit=((3568.4, 3269.7), ["EBIT 3.568,4 3.269,7 9,1"]),
                 pbt=((2681.9, 2660.6), ["BAI 2.681,9 2.660,6 0,8"]),
                 np=((2069.6, 2029.0), ["BENEFICIO NETO 2.069,6 2.029,0 2,0"]),
                 pct=dict(rev=16.1, gm=9.2, ebit=9.1, pbt=0.8, np=2.0)),
    "12M10": dict(file="138747", period="FY2010 (twelve months)", label="2010",
                 rev=((30431.0, 25891.9), ["INGRESOS 30.431,0 25.891,9 17,5"]),
                 gm=((11645.2, 10788.0), ["MARGEN BRUTO 11.645,2 10.788,0 7,9"]),
                 ebit=((4829.7, 4509.2), ["EBIT 4.829,7 4.509,2 7,1"]),
                 pbt=((3841.0, 3657.5), ["BAI 3.841,0 3.657,5 5,0"]),
                 np=((2870.9, 2824.3), ["BENEFICIO NETO 2.870,9 2.824,3 1,6"]),
                 pct=dict(rev=17.5, gm=7.9, ebit=7.1, pbt=5.0, np=1.6)),
    "1T11": dict(file="IFI2011066265_1", period="Q1 2011 (three months)", label="1T 2011",
                 rev=((8483.7, 7687.9), ["INGRESOS 8.483,7 7.687,9 10,4"]),
                 gm=((3255.7, 3224.5), ["MARGEN BRUTO 3.255,7 3.224,5 1,0"]),
                 ebit=((1602.9, 1535.9), ["EBIT 1.602,9 1.535,9 4,4"]),
                 pbt=((1404.7, 1310.5), ["BAI 1.404,7 1.310,5 7,2"]),
                 np=((1014.8, 921.7), ["BENEFICIO NETO 1.014,8 921,7 10,1"]),
                 pct=dict(rev=10.4, gm=1.0, ebit=4.4, pbt=7.2, np=10.1)),
    "1S11": dict(file="147996", period="H1 2011 (six months)", label="1S 2011",
                 rev=((15550.1, 15318.5), ["INGRESOS 15.550,1 15.318,5 1,5"]),
                 gm=((6113.6, 5934.9), ["MARGEN BRUTO 6.113,6 5.934,9 3,0"]),
                 ebit=((2626.7, 2498.1), ["EBIT 2.626,7 2.498,1 5,1"]),
                 pbt=((2142.0, 1906.7), ["BAI 2.142,0 1.906,7 12,3"]),
                 np=((1563.6, 1467.2), ["BENEFICIO NETO 1.563,6 1.467,2 6,6"]),
                 pct=dict(rev=1.5, gm=3.0, ebit=5.1, pbt=12.3, np=6.6)),
    "9M11": dict(file="IFI2011135049_1", period="9M 2011 (nine months)", label="9M 2011",
                 rev=((23368.2, 22978.5), ["INGRESOS 23.368,2 22.978,5 1,7"]),
                 gm=((8827.5, 8674.5), ["MARGEN BRUTO 8.827,5 8.674,5 1,8"]),
                 ebit=((3515.1, 3568.4), ["EBIT 3.515,1 3.568,4 (1,5)"]),
                 pbt=((2787.9, 2681.9), ["BAI 2.787,9 2.681,9 4,0"]),
                 np=((2142.9, 2069.6), ["BENEFICIO NETO 2.142,9 2.069,6 3,5"]),
                 pct=dict(rev=1.7, gm=1.8, ebit=-1.5, pbt=4.0, np=3.5)),
    "12M11": dict(file="158607", period="FY2011 (twelve months)", label="2011",
                 rev=((31648.0, 30431.0), ["INGRESOS 31.648,0 30.431,0 4,0"]),
                 gm=((12025.8, 11645.2), ["MARGEN BRUTO 12.025,8 11.645,2 3,3"]),
                 ebit=((4505.1, 4829.7), ["EBIT 4.505,1 4.829,7 (6,7)"]),
                 pbt=((3454.4, 3841.0), ["BAI 3.454,4 3.841,0 (10,1)"]),
                 np=((2804.5, 2870.9), ["BENEFICIO NETO 2.804,5 2.870,9 (2,3)"]),
                 pct=dict(rev=4.0, gm=3.3, ebit=-6.7, pbt=-10.1, np=-2.3)),
    "1T12": dict(file="IFI2012068746_1", period="Q1 2012 (three months)", label="1T 2012",
                 rev=((9331.0, 8483.7), ["INGRESOS 9.331,0 8.483,7 10,0"]),
                 gm=((3388.4, 3255.7), ["MARGEN BRUTO 3.388,4 3.255,7 4,1"]),
                 ebit=((1623.7, 1602.9), ["EBIT 1.623,7 1.602,9 1,3"]),
                 pbt=((1308.2, 1404.7), ["BAI 1.308,2 1.404,7 (6,9)"]),
                 np=((1022.3, 1014.8), ["BENEFICIO NETO 1.022,3 1.014,8 0,7"]),
                 pct=dict(rev=10.0, gm=4.1, ebit=1.3, pbt=-6.9, np=0.7)),
    "1S12": dict(file="170681", period="H1 2012 (six months)", label="1S 2012",
                 rev=((16992.6, 15550.1), ["INGRESOS 16.992,6 15.550,1 9,3"]),
                 gm=((6309.2, 6113.6), ["MARGEN BRUTO 6.309,2 6.113,6 3,2"]),
                 ebit=((2539.9, 2626.7), ["EBIT 2.539,9 2.626,7 (3,3)"]),
                 pbt=((1805.0, 2142.0), ["BAI 1.805,0 2.142,0 (15,7)"]),
                 np=((1800.5, 1563.6), ["BENEFICIO NETO 1.800,5 1.563,6 15,2"]),
                 pct=dict(rev=9.3, gm=3.2, ebit=-3.3, pbt=-15.7, np=15.2)),
    "9M12": dict(file="IFI2012145319_1", period="9M 2012 (nine months)", label="9M 2012",
                 rev=((25235.6, 23368.2), ["INGRESOS 25.235,6 23.368,2 8,0"]),
                 gm=((9291.6, 8827.5), ["MARGEN BRUTO 9.291,6 8.827,5 5,3"]),
                 ebit=((3430.5, 3515.1), ["EBIT 3.430,5 3.515,1 (2,4)"]),
                 pbt=((2470.4, 2787.9), ["BAI 2.470,4 2.787,9 (11,4)"]),
                 np=((2400.7, 2142.9), ["BENEFICIO NETO 2.400,7 2.142,9 12,0"]),
                 pct=dict(rev=8.0, gm=5.3, ebit=-2.4, pbt=-11.4, np=12.0)),
    "12M12": dict(file="182219", period="FY2012 (twelve months)", label="2012",
                 rev=((34201.2, 31648.0), ["INGRESOS 34.201,2 31.648,0 8,1"]),
                 gm=((12578.1, 12025.8), ["MARGEN BRUTO 12.578,1 12.025,8 4,6"]),
                 ebit=((4376.9, 4505.1), ["EBIT 4.376,9 4.505,1 (2,8)"]),
                 pbt=((3075.1, 3454.4), ["BAI 3.075,1 3.454,4 (11,0)"]),
                 np=((2840.7, 2804.5), ["BENEFICIO NETO 2.840,7 2.804,5 1,3"]),
                 pct=dict(rev=8.1, gm=4.6, ebit=-2.8, pbt=-11.0, np=1.3)),
    "1T13": dict(file="IFI2013053411_1", period="Q1 2013 (three months)", label="1T 2013",
                 rev=((9221.9, 9331.0), ["INGRESOS 9.221,9 9.331,0 (1,2)"]),
                 gm=((3573.1, 3388.4), ["MARGEN BRUTO 3.573,1 3.388,4 5,5"]),
                 ebit=((1513.4, 1623.7), ["EBIT 1.513,4 1.623,7 (6,8)"]),
                 pbt=((1243.8, 1308.2), ["BAI 1.243,8 1.308,2 (4,9)"]),
                 np=((878.6, 1022.3), ["BENEFICIO NETO 878,6 1.022,3 (14,1)"]),
                 pct=dict(rev=-1.2, gm=5.5, ebit=-6.8, pbt=-4.9, np=-14.1)),
    "1S13": dict(file="190972", period="H1 2013 (six months)", label="1S 2013",
                 rev=((16836.2, 16992.6), ["INGRESOS 16.836,2 16.992,6 (0,9)"]),
                 gm=((6676.4, 6309.2), ["MARGEN BRUTO 6.676,4 6.309,2 5,8"]),
                 ebit=((881.7, 2539.9), ["EBIT 881,7 2.539,9 (65,3)"]),
                 pbt=((288.3, 1750.5), ["BAI 288,3 1.750,5 (83,5)"]),
                 np=((1728.0, 1763.1), ["BENEFICIO NETO 1.728,0 1.763,1 (2,0)"]),
                 pct=dict(rev=-0.9, gm=5.8, ebit=-65.3, pbt=-83.5, np=-2.0)),
    "9M13": dict(file="IFI2013139789_1", period="9M 2013 (nine months)", label="9M 2013",
                 rev=((24216.8, 25235.6), ["INGRESOS 24.216,8 25.235,6 (4,0)"]),
                 gm=((9459.2, 9291.6), ["MARGEN BRUTO 9.459,2 9.291,6 1,8"]),
                 ebit=((1634.8, 3430.5), ["EBIT 1.634,8 3.430,5 (52,3)"]),
                 pbt=((751.3, 2388.6), ["BAI 751,3 2.388,6 (68,5)"]),
                 np=((2274.8, 2344.5), ["BENEFICIO NETO 2.274,8 2.344,5 (3,0)"]),
                 pct=dict(rev=-4.0, gm=1.8, ebit=-52.3, pbt=-68.5, np=-3.0)),
    # 2014-2017: the FY2013 report's key-figures table and its income statement (whose text layer splits the capitals of some labels:
    # the needles keep the text as converted); then each period's consolidated income statement of its own report, the year-ago
    # columns as each prints them (restated for IFRS 11 from the 2014 reports and for IFRIC 21 from the 2015 reports)
    "12M13": dict(file="200599", period="FY2013 (twelve months)", label="2013",
                 rev=((32807.9, 34201.2), ['Cifra de Ventas MME 32.807,9 34.201,2']),
                 gm=((12576.7, 12578.1), ['MA GE B TO 12.576,7 12.578,1 -']),
                 ebit=((2434.7, 4376.9), ['Beneficio Neto de Explotación (EBIT) MME 2.434,7 4.376,9']),
                 pbt=((1190.0, 2965.1), ['BAI 1.190,0 2.965,1 (59,9)']),
                 np=((2571.8, 2765.1), ['Beneficio Neto MME 2.571,8 2.765,1']),
                 pct=dict(rev=-4.1, gm=0.0, ebit=-44.4, pbt=-59.9, np=-7.0)),
    "1T14": dict(file="IFI2014057400_1", period="Q1 2014 (three months)", label="1T 2014",
                 rev=((8325.0, 8743.3), ['INGRESOS 8.325,0 8.743,3 (4,8)']),
                 gm=((3386.3, 3353.0), ['MARGEN BRUTO 3.386,3 3.353,0 1,0']),
                 ebit=((1438.3, 1414.3), ['EBIT 1.438,3 1.414,3 1,7']),
                 pbt=((1323.6, 1218.7), ['BAI 1.323,6 1.218,7 8,6']),
                 np=((952.6, 878.6), ['BENEFICIO NETO 952,6 878,6 8,4']),
                 pct=dict(rev=-4.8, gm=1.0, ebit=1.7, pbt=8.6, np=8.4)),
    "1S14": dict(file="208833", period="H1 2014 (six months)", label="1S 2014",
                 rev=((15185.4, 15893.7), ['INGRESOS 15.185,4 15.893,7 (4,5)']),
                 gm=((6170.8, 6218.0), ['MARGEN BRUTO 6.170,8 6.218,0 (0,8)']),
                 ebit=((2359.1, 672.9), ['EBIT 2.359,1 672,9 250,6']),
                 pbt=((2155.1, 240.0), ['BAI 2.155,1 240,0 797,8']),
                 np=((1503.1, 1728.0), ['BENEFICIO NETO 1.503,1 1.728,0 (13,0)']),
                 pct=dict(rev=-4.5, gm=-0.8, ebit=250.6, pbt=797.8, np=-13.0)),
    "9M14": dict(file="IFI2014125531_1", period="9M 2014 (nine months)", label="9M 2014",
                 rev=((22196.8, 22901.0), ['INGRESOS 22.196,8 22.901,0 (3,1)']),
                 gm=((8874.2, 8832.9), ['MARGEN BRUTO 8.874,2 8.832,9 ,5']),
                 ebit=((3073.9, 1376.3), ['EBIT 3.073,9 1.376,3 123,3']),
                 pbt=((2604.7, 687.7), ['BAI 2.604,7 687,7 278,7']),
                 np=((1831.3, 2274.8), ['BENEFICIO NETO 1.831,3 2.274,8 (19,5)']),
                 pct=dict(rev=-3.1, gm=0.5, ebit=123.3, pbt=278.7, np=-19.5)),
    "12M14": dict(file="218706", period="FY2014 (twelve months)", label="2014",
                 rev=((30032.3, 31077.1), ['INGRESOS 30.032,3 31.077,1 (3,4)']),
                 gm=((12179.5, 11781.9), ['MARGEN BRUTO 12.179,5 11.781,9 3,4']),
                 ebit=((3940.9, 2219.5), ['EBIT 3.940,9 2.219,5 77,6']),
                 pbt=((3201.8, 1136.1), ['BAI 3.201,8 1.136,1 181,8']),
                 np=((2326.5, 2571.8), ['BENEFICIO NETO 2.326,5 2.571,8 (9,5)']),
                 pct=dict(rev=-3.4, gm=3.4, ebit=77.6, pbt=181.8, np=-9.5)),
    "1T15": dict(file="IFI2015051385_1", period="Q1 2015 (three months)", label="1T 2015",
                 rev=((8780.7, 8325.0), ['INGRESOS 8.780,7 8.325,0 5,5']),
                 gm=((3613.7, 3383.3), ['MARGEN BRUTO 3.613,7 3.383,3 6,8']),
                 ebit=((1343.8, 1275.6), ['EBIT 1.343,8 1.275,6 5,3']),
                 pbt=((1139.1, 1159.7), ['BAI 1.139,1 1.159,7 (1,8)']),
                 np=((840.8, 847.0), ['BENEFICIO NETO 840,8 847,0 (0,7)']),
                 pct=dict(rev=5.5, gm=6.8, ebit=5.3, pbt=-1.8, np=-0.7)),
    "1S15": dict(file="226484", period="H1 2015 (six months)", label="1S 2015",
                 rev=((16125.6, 15185.4), ['INGRESOS 16.125,6 15.185,4 6,2']),
                 gm=((6634.0, 6168.9), ['MARGEN BRUTO 6.634,0 6.168,9 7,5']),
                 ebit=((2168.1, 2203.6), ['EBIT 2.168,1 2.203,6 (1,6)']),
                 pbt=((1755.7, 1997.2), ['BAI 1.755,7 1.997,2 (12,1)']),
                 np=((1505.9, 1402.1), ['BENEFICIO NETO 1.505,9 1.402,1 7,4']),
                 pct=dict(rev=6.2, gm=7.5, ebit=-1.6, pbt=-12.1, np=7.4)),
    "9M15": dict(file="IFI2015117892_1", period="9M 2015 (nine months)", label="9M 2015",
                 rev=((23689.6, 22196.8), ['INGRESOS 23.689,6 22.196,8 6,7']),
                 gm=((9523.9, 8873.1), ['MARGEN BRUTO 9.523,9 8.873,1 7,3']),
                 ebit=((3027.7, 2995.4), ['EBIT 3.027,7 2.995,4 1,1']),
                 pbt=((2374.9, 2525.0), ['BAI 2.374,9 2.525,0 (5,9)']),
                 np=((1919.7, 1780.4), ['BENEFICIO NETO 1.919,7 1.780,4 7,8']),
                 pct=dict(rev=6.7, gm=7.3, ebit=1.1, pbt=-5.9, np=7.8)),
    "12M15": dict(file="235204", period="FY2015 (twelve months)", label="2015",
                 rev=((31418.7, 30032.3), ['INGRESOS 31.418,7 30.032,3 4,6']),
                 gm=((12842.7, 12179.5), ['MARGEN BRUTO 12.842,7 12.179,5 5,4']),
                 ebit=((3829.3, 3940.9), ['EBIT 3.829,3 3.940,9 (2,8)']),
                 pbt=((2986.6, 3201.8), ['BAI 2.986,6 3.201,8 (6,7)']),
                 np=((2421.6, 2326.5), ['BENEFICIO NETO 2.421,6 2.326,5 4,1']),
                 pct=dict(rev=4.6, gm=5.4, ebit=-2.8, pbt=-6.7, np=4.1)),
    "1T16": dict(file="IFI2016047704_1", period="Q1 2016 (three months)", label="1T 2016",
                 rev=((8184.8, 8780.7), ['Ingresos 8.184,8 8.780,7 (6,8)']),
                 gm=((3649.9, 3613.7), ['Margen bruto 3.649,9 3.613,7 1,0']),
                 ebit=((1249.5, 1343.8), ['Ebit 1.249,5 1.343,8 (7,0)']),
                 pbt=((1148.5, 1139.1), ['Bai 1.148,5 1.139,1 0,8']),
                 np=((868.7, 840.8), ['Beneficio neto 868,7 840,8 3,3']),
                 pct=dict(rev=-6.8, gm=1.0, ebit=-7.0, pbt=0.8, np=3.3)),
    "1S16": dict(file="240966", period="H1 2016 (six months)", label="1S 2016",
                 rev=((14898.0, 16125.6), ['Ingresos 14.898,0 16.125,6 (7,6)']),
                 gm=((6776.3, 6634.0), ['Margen bruto 6.776,3 6.634,0 2,1']),
                 ebit=((2253.6, 2168.1), ['Ebit 2.253,6 2.168,1 3,9']),
                 pbt=((1971.0, 1755.7), ['Bai 1.971,0 1.755,7 12,3']),
                 np=((1456.7, 1505.9), ['Beneficio neto 1.456,7 1.505,9 (3,3)']),
                 pct=dict(rev=-7.6, gm=2.1, ebit=3.9, pbt=12.3, np=-3.3)),
    "9M16": dict(file="IFI2016117580_1", period="9M 2016 (nine months)", label="9M 2016",
                 rev=((21537.7, 23689.6), ['Ingresos 21.537,7 23.689,6 (9,1)']),
                 gm=((9740.5, 9523.9), ['Margen bruto 9.740,5 9.523,9 2,3']),
                 ebit=((3257.3, 3027.7), ['EBIT 3.257,3 3.027,7 7,6']),
                 pbt=((2763.9, 2374.9), ['BAI 2.763,9 2.374,9 16,4']),
                 np=((2041.7, 1919.7), ['Beneficio neto 2.041,7 1.919,7 6,4']),
                 pct=dict(rev=-9.1, gm=2.3, ebit=7.6, pbt=16.4, np=6.4)),
    "12M16": dict(file="248348", period="FY2016 (twelve months)", label="2016",
                 rev=((29215.4, 31418.7), ['Ingresos 29.215,4 31.418,7 (7,0)']),
                 gm=((12916.2, 12842.7), ['Margen bruto 12.916,2 12.842,7 0,6']),
                 ebit=((4554.0, 3829.3), ['EBIT 4.554,0 3.829,3 18,9']),
                 pbt=((3747.5, 2986.6), ['BAI 3.747,5 2.986,6 25,5']),
                 np=((2705.0, 2421.6), ['Beneficio neto 2.705,0 2.421,6 11,7']),
                 pct=dict(rev=-7.0, gm=0.6, ebit=18.9, pbt=25.5, np=11.7)),
    "1T17": dict(file="IFI2017047615_1", period="Q1 2017 (three months)", label="1T 2017",
                 rev=((8289.5, 8184.8), ['Ingresos 8.289,5 8.184,8 1,3']),
                 gm=((3566.4, 3649.9), ['MARGEN BRUTO 3.566,4 3.649,9 (-2,3)']),
                 ebit=((1027.0, 1249.5), ['EBIT 1.027,0 1.249,5 (17,8)']),
                 pbt=((1105.3, 1148.5), ['BAI 1.105,3 1.148,5 (3,8)']),
                 np=((827.6, 868.7), ['Beneficio neto 827,6 868,7 (4,7)']),
                 pct=dict(rev=1.3, gm=-2.3, ebit=-17.8, pbt=-3.8, np=-4.7)),
    "1S17": dict(file="254727", period="H1 2017 (six months)", label="1S 2017",
                 rev=((15168.8, 14898.0), ['Ingresos 15.168,8 14.898,0 1,8']),
                 gm=((6851.0, 6776.3), ['MARGEN BRUTO 6.851,0 6.776,3 1,1']),
                 ebit=((2116.5, 2253.6), ['EBIT 2.116,5 2.253,6 (6,1)']),
                 pbt=((1989.7, 1971.0), ['BAI 1.989,7 1.971,0 0,9']),
                 np=((1518.4, 1456.7), ['Beneficio neto 1.518,4 1.456,7 4,2']),
                 pct=dict(rev=1.8, gm=1.1, ebit=-6.1, pbt=0.9, np=4.2)),
    "9M17": dict(file="IFI2017122234_1", period="9M 2017 (nine months)", label="9M 2017",
                 rev=((22284.7, 21537.7), ['Ingresos 22.284,7 21.537,7 3,5']),
                 gm=((9760.4, 9740.5), ['MARGEN BRUTO 9.760,4 9.740,5 ,2']),
                 ebit=((2953.7, 3257.3), ['EBIT 2.953,7 3.257,3 (9,3)']),
                 pbt=((3083.1, 2763.9), ['BAI 3.083,1 2.763,9 11,5']),
                 np=((2416.6, 2041.7), ['Beneficio neto 2.416,6 2.041,7 18,4']),
                 pct=dict(rev=3.5, gm=0.2, ebit=-9.3, pbt=11.5, np=18.4)),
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
    ("Q4 2009", 2009, 4, "12M09", "9M09", "IB22"),
    ("Q1 2010", 2010, 1, "1T10", None, "IB25"),
    ("Q2 2010", 2010, 2, "1S10", "1T10", "IB26"),
    ("Q3 2010", 2010, 3, "9M10", "1S10", "IB27"),
    ("Q4 2010", 2010, 4, "12M10", "9M10", "IB28"),
    ("Q1 2011", 2011, 1, "1T11", None, "IB33"),
    ("Q2 2011", 2011, 2, "1S11", "1T11", "IB34"),
    ("Q3 2011", 2011, 3, "9M11", "1S11", "IB36"),
    ("Q4 2011", 2011, 4, "12M11", "9M11", "IB37"),
    ("Q1 2012", 2012, 1, "1T12", None, "IB40"),
    ("Q2 2012", 2012, 2, "1S12", "1T12", "IB41"),
    ("Q3 2012", 2012, 3, "9M12", "1S12", "IB42"),
    ("Q4 2012", 2012, 4, "12M12", "9M12", "IB44"),
    ("Q1 2013", 2013, 1, "1T13", None, "IB47"),
    ("Q2 2013", 2013, 2, "1S13", "1T13", "IB49"),
    ("Q3 2013", 2013, 3, "9M13", "1S13", "IB50"),
    ("Q4 2013", 2013, 4, "12M13", "9M13", "IB53"),
    ("Q1 2014", 2014, 1, "1T14", None, "IB58"),
    ("Q2 2014", 2014, 2, "1S14", "1T14", "IB59"),
    ("Q3 2014", 2014, 3, "9M14", "1S14", "IB60"),
    ("Q4 2014", 2014, 4, "12M14", "9M14", "IB61"),
    ("Q1 2015", 2015, 1, "1T15", None, "IB66"),
    ("Q2 2015", 2015, 2, "1S15", "1T15", "IB67"),
    ("Q3 2015", 2015, 3, "9M15", "1S15", "IB68"),
    ("Q4 2015", 2015, 4, "12M15", "9M15", "IB70"),
    ("Q1 2016", 2016, 1, "1T16", None, "IB75"),
    ("Q2 2016", 2016, 2, "1S16", "1T16", "IB77"),
    ("Q3 2016", 2016, 3, "9M16", "1S16", "IB79"),
    ("Q4 2016", 2016, 4, "12M16", "9M16", "IB80"),
    ("Q1 2017", 2017, 1, "1T17", None, "IB85"),
    ("Q2 2017", 2017, 2, "1S17", "1T17", "IB86"),
    ("Q3 2017", 2017, 3, "9M17", "1S17", "IB87"),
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
    # 2010-2013: the FY2009 accounts are a scan (OCR, pages 232 and 365); FY2010 on have a text layer (pdf2text)
    "IB24": {"years": (2009, 2008),
             "rev": ("Importe neto de la cifra de negocios 28 24,558,941 25.196.172", (24558941, 25196172)),
             "proc": ("Aprovisionamientos 29 (13.770.957) _(1 5.195.578)", (13770957, 15195578)),
             "gm": ("10.787.984 10.000.594", (10787984, 10000594)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 4.509.183 4.261.524", (4509183, 4261524)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.657.458 3.864.009", (3657458, 3864009)),
             "tax": ("Impuesto sobre Sociedades 25 (718.770) (895.311)", (718770, 895311)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.324.335 2.860.606", (2324335, 2860606)),
             "eps": ("BENEFICIO POR ACCIÓN EN EUROS (BÁSICO Y DILUIDO) 46 0,556 0,584", (0.556, 0.584)),
             "shares": ("Número medio de acciones en circulación 5.075.953.467 —4.894.890.845", (5075953467, 4894890845)),
             "diluted": "coincide con el beneficio básico por acción."},
    "IB30": {"years": (2010, 2009),
             "rev": ("Importe neto de la cifra de negocios 30 30.431.034 25.891.938", (30431034, 25891938)),
             "proc": ("Aprovisionamientos 32 (18.785.835) (15.103.954)", (18785835, 15103954)),
             "gm": ("11.645.199 10.787.984", (11645199, 10787984)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 4.829.741 4.509.183", (4829741, 4509183)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.840.985 3.657.458", (3840985, 3657458)),
             "tax": ("Impuesto sobre Sociedades 26 (899.270) (718.770)", (899270, 718770)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.870.924 2.824.335", (2870924, 2824335)),
             "eps": ("BENEFICIO POR ACCIÓN EN EUROS (BÁSICO Y DILUIDO) 50 0,527 0,532", (0.527, 0.532)),
             "shares": ("Número medio de acciones en circulación 5.444.744.282 5.307.691.548", (5444744282, 5307691548)),
             "bonus": "también ha sido ajustado retroactivamente."},
    "IB39": {"years": (2011, 2010),
             "rev": ("Importe neto de la cifra de negocios 31 31.648.035 30.431.034", (31648035, 30431034)),
             "proc": ("Aprovisionamientos 33 (19.622.228) (18.785.835)", (19622228, 18785835)),
             "gm": ("12.025.807 11.645.199", (12025807, 11645199)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 4.505.093 4.829.741", (4505093, 4829741)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.454.411 3.840.985", (3454411, 3840985)),
             "tax": ("Impuesto sobre Sociedades 27 (549.182) (899.270)", (549182, 899270)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.804.545 2.870.924", (2804545, 2870924)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 51 0,482 0,513", (0.482, 0.513)),
             "shares": ("Numero medio de acciones en circulación 5.815.889.432 5.595.413.282", (5815889432, 5595413282)),
             "bonus": "De acuerdo a lo establecido en la NIC 33 estas ampliaciones"},
    "IB46": {"years": (2012, 2011),
             "rev": ("Importe neto de la cifra de negocios 31 34.201.193 31.648.035", (34201193, 31648035)),
             "proc": ("Aprovisionamientos 33 (21.623.130) (19.622.228)", (21623130, 19622228)),
             "gm": ("12.578.063 12.025.807", (12578063, 12025807)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 4.376.890 4.505.093", (4376890, 4505093)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.075.078 3.454.411", (3075078, 3454411)),
             "tax": ("Impuesto sobre Sociedades 27 (206.539) (549.182)", (206539, 549182)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.840.685 2.804.545", (2840685, 2804545)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 51 0,459 0,458", (0.459, 0.458)),
             "shares": ("Número medio de acciones en circulación 6.186.924.665 6.123.281.437", (6186924665, 6123281437)),
             "bonus": "De acuerdo a lo establecido en la NIC 33 estas ampliaciones"},
    # 2014-2017: each register PDF holds the parent company's individual accounts and then the consolidated accounts; the consolidated
    # statement of income ('Estados consolidados del resultado') and the EPS note are read (tax: an expense positive, a benefit negative)
    "IB57": {"years": (2013, 2012),
             "rev": ("Importe neto de la cifra de negocios 32 32.807.922 34.201.193", (32807922, 34201193)),
             "proc": ("Aprovisionamientos 34 (20.231.179) (21.623.130)", (20231179, 21623130)),
             "gm": ("12.576.743 12.578.063", (12576743, 12578063)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 2.434.713 4.376.890", (2434713, 4376890)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 1.190.035 2.965.054", (1190035, 2965054)),
             "tax": ("Impuesto sobre Sociedades 28 1.423.602 (172.107)", (-1423602, 172107)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.571.804 2.765.093", (2571804, 2765093)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 53 0,405 0,430", (0.405, 0.43)),
             "shares": ("Número medio de acciones en circulación 6.345.033.154 6.430.935.246", (6345033154, 6430935246)),
             "bonus": "De acuerdo a lo establecido en la NIC 33 estas ampliaciones"},
    "IB64": {"years": (2014, 2013),
             "rev": ("Importe neto de la cifra de negocios 32 30.032.270 31.077.112", (30032270, 31077112)),
             "proc": ("Aprovisionamientos 34 (17.852.727) (19.295.221)", (17852727, 19295221)),
             "gm": ("12.179.543 11.781.891", (12179543, 11781891)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 3.940.924 2.219.458", (3940924, 2219458)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.201.787 1.136.055", (3201787, 1136055)),
             "tax": ("Impuesto sobre Sociedades 28 (837.054) 1.466.742", (837054, -1466742)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.326.516 2.571.804", (2326516, 2571804)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 52 0,366 0,396", (0.366, 0.396)),
             "shares": ("Número medio de acciones en circulación 6.356.640.674 6.493.436.268", (6356640674, 6493436268)),
             "bonus": "De acuerdo a lo establecido en la NIC 33 estas ampliaciones"},
    "IB74": {"years": (2015, 2014),
             "rev": ("Importe neto de la cifra de negocios 32 31.418.693 30.032.270", (31418693, 30032270)),
             "proc": ("Aprovisionamientos 34 (18.576.018) (17.852.727)", (18576018, 17852727)),
             "gm": ("12.842.675 12.179.543", (12842675, 12179543)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN 3.829.287 3.940.924", (3829287, 3940924)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 2.986.621 3.201.787", (2986621, 3201787)),
             "tax": ("Impuesto sobre Sociedades 28 (527.092) (837.054)", (527092, 837054)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.421.578 2.326.516", (2421578, 2326516)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 52 0,381 0,359", (0.381, 0.359)),
             "shares": ("Número medio de acciones en circulación 6.351.224.068 6.487.244.422", (6351224068, 6487244422)),
             "bonus": "De acuerdo a lo establecido en la NIC 33: “Ganancias por acción”, estas ampliaciones"},
    "IB84": {"years": (2016, 2015),
             "rev": ("Importe neto de la cifra de negocios 32 29.215.382 31.418.693", (29215382, 31418693)),
             "proc": ("Aprovisionamientos 34 (16.299.160) (18.576.018)", (16299160, 18576018)),
             "gm": ("MARGEN BRUTO 12.916.222 12.842.675", (12916222, 12842675)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN / EBIT 4.554.036 3.829.287", (4554036, 3829287)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 3.747.461 2.986.621", (3747461, 2986621)),
             "tax": ("Impuesto sobre sociedades 28 (904.619) (527.092)", (904619, 527092)),
             "np": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.704.983 2.421.578", (2704983, 2421578)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 52 0,421 0,368", (0.421, 0.368)),
             "shares": ("Número medio de acciones en circulación 6.427.568.701 6.577.621.456", (6427568701, 6577621456)),
             "bonus": "De acuerdo a lo establecido en la NIC 33: “Ganancias por acción”, estas ampliaciones"},
}
# OCR readings the statement's own arithmetic corrects: (source, row, column) -> (value, why); the needle stays the OCR text
OCR_FIX = {("IB3", "tax", 0): (702789, "the OCR reads (702.739); profit before tax 3.098.806 less the year's net profit 2.396.017 is 702.789, "
                                        "as the FY2008 accounts' 2007 column prints it"),
          ("IB24", "np", 0): (2824335, "the OCR reads 2.324.335; the year's net profit 2.938.688 less the minority interests 114.353 is "
                                       "2.824.335, as the FY2010 accounts' 2009 column and the Q4 2009 report (2.824,3) print it")}
NETY = {"IB1": ("BENEFICIO NETO DEL EJERCICIO 1.404.560 1.207.839", (1404560, 1207839)),
        "IB2": ("BENEFICIO NETO DEL EJERCICIO 1.690.885 1.404,560", (1690885, 1404560)),
        "IB3": ("BENEFICIO NETO DEL EJERCICIO 2.396.017 1.690.885", (2396017, 1690885)),
        "IB4": ("BENEFICIO NETO DEL EJERCICIO 2.968.698 2.396.017", (2968698, 2396017)),
        "IB24": ("BENEFICIO NETO DEL EJERCICIO 2.938.688 2.968.698", (2938688, 2968698)),
        "IB30": ("BENEFICIO NETO DEL EJERCICIO 2.941.715 2.938.688", (2941715, 2938688)),
        "IB39": ("BENEFICIO NETO DEL EJERCICIO 2.905.229 2.941.715", (2905229, 2941715)),
        "IB46": ("BENEFICIO NETO DEL EJERCICIO 2.868.539 2.905.229", (2868539, 2905229)),
        "IB57": ("BENEFICIO NETO DEL EJERCICIO 2.613.637 2.792.947", (2613637, 2792947)),
        "IB64": ("BENEFICIO NETO DEL EJERCICIO 2.364.733 2.602.797", (2364733, 2602797)),
        "IB74": ("BENEFICIO NETO DEL EJERCICIO 2.459.529 2.364.733", (2459529, 2364733)),
        "IB84": ("BENEFICIO NETO DEL EJERCICIO 2.842.842 2.459.529", (2842842, 2459529))}
# a year two accounts report differently, as published (each year is read from the latest accounts that report it): the FY2010
# accounts restate 2009's revenue and procurements ('Reexpresado Nota 2.a y 2.c'); the gross margin and every line below it agree
# (2014-2017) the FY2013 accounts restate 2012 for the revised IAS 19 ('Notas 2.a y 2.c'): profit before tax, tax and net profit;
# the FY2014 accounts restate 2013 for IFRS 11 ('Nota 2.a'): revenue, procurements, the gross margin, operating profit, profit
# before tax and tax (net profit unchanged)
RESTATED = {(2009, "IB24", "IB30"): ("rev", "proc"), (2012, "IB46", "IB57"): ("pbt", "tax", "np"),
            (2013, "IB57", "IB64"): ("rev", "proc", "gm", "ebit", "pbt", "tax")}


def annual(dirn):
    out = {}
    for sid, a in ANNUAL.items():
        f = SRC[sid]["file"]
        for k in ("rev", "proc", "gm", "ebit", "pbt", "tax", "np", "eps", "shares"):
            need(dirn, f, a[k][0])
        need(dirn, f, NETY[sid][0])
        for k in ("diluted", "split", "bonus"):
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
    for (s0, s1, y) in (("IB1", "IB2", 2005), ("IB2", "IB3", 2006), ("IB3", "IB4", 2007), ("IB4", "IB24", 2008), ("IB24", "IB30", 2009),
                        ("IB30", "IB39", 2010), ("IB39", "IB46", 2011), ("IB46", "IB57", 2012), ("IB57", "IB64", 2013),
                        ("IB64", "IB74", 2014), ("IB74", "IB84", 2015)):
        for k in ("rev", "gm", "ebit", "pbt", "np"):
            if k in RESTATED.get((y, s0, s1), ()):
                assert out[s0][y][k] != out[s1][y][k], (y, k, s0, s1, "a recorded restatement")
                continue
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
            sources[sid]["url"] = urls[IFI_DOCS[sid]] if sid in IFI_DOCS else urls[s["nreg"]]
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
            # (2014-2017) a rate the document computes from unrounded figures may differ by more than 0.15 when it is large (1S14's
            # BAI +797,8% on 2.155,1 against 240,0): a relative tolerance of 0.05% of the rate as well
            assert abs(growth(prior, cur) - y["pct"][key]) <= max(0.15, abs(y["pct"][key]) * 0.0005), (k, key, growth(prior, cur), y["pct"][key], "the stated growth")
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
    def vint(sid, years, carried, prev=None, basis=None):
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
                "eps_basis": basis or ("IFRS earnings per share (basic and diluted: the notes state they coincide), each year from the latest accounts "
                              "that report it; the Spanish-GAAP accounts of 1997-2004 print no EPS, so the history starts with 2004, the "
                              "first year the IFRS accounts print"),
                "prev_fy_op_margin": round(mg(a["ebit"], a["rev"]), 2), "check_pretax_margin": round(mg(a["pbt"], a["rev"]), 2),
                "tax_rate": round(a["tax"] / a["pbt"], 4), "prev_fy_sales_growth": growth(b["rev"], a["rev"]),
                "groups": [["Iberdrola Group", round(a["rev"] / 1e6, 3), growth(b["rev"], a["rev"])]]}
    V06 = vint("IB2", [2005, 2006], [(2004, "IB1")])
    V07 = vint("IB3", [2006, 2007], [(2004, "IB1"), (2005, "IB2")])
    V08 = vint("IB4", [2007, 2008], [(2004, "IB1"), (2005, "IB2"), (2006, "IB3")])
    vintages = [V06, V07, V08]
    # 2010-2013: four more vintages, each year from the latest accounts that report it (2009's revenue as the FY2010 accounts restate
    # it; 2009-2011's EPS as the next accounts restate it for the free-allocation share issues under IAS 33, the years before as first
    # published: a seam, recorded in retro/README.md, "IBE 2010-2013")
    early = [(2004, "IB1"), (2005, "IB2"), (2006, "IB3")]
    V09 = vint("IB24", [2008, 2009], early + [(2007, "IB4")])
    V10 = vint("IB30", [2009, 2010], early + [(2007, "IB4"), (2008, "IB24")])
    V11 = vint("IB39", [2010, 2011], early + [(2007, "IB4"), (2008, "IB24"), (2009, "IB30")])
    V12 = vint("IB46", [2011, 2012], early + [(2007, "IB4"), (2008, "IB24"), (2009, "IB30"), (2010, "IB39")])
    vintages += [V09, V10, V11, V12]
    # 2014-2017: four more vintages, the consolidated statements of the FY2013-FY2016 accounts; each year from the latest accounts
    # that report it (2012 as the FY2013 accounts restate it for IAS 19 and the scrip issues, 2013 as the FY2014 accounts restate it
    # for IFRS 11 and the scrip issues, 2014 and 2015 for the scrip issues: IAS 33), the years before as first published (a seam);
    # from the FY2014 accounts the history holds the ten fiscal years to the latest one (2004 leaves with them, 2005 with FY2015's, 2006
    # with FY2016's)
    ten = ("IFRS earnings per share (basic and diluted: the notes state they coincide), each year from the latest accounts that report "
           "it; the ten fiscal years to the latest one")
    V13 = vint("IB57", [2012, 2013], early + [(2007, "IB4"), (2008, "IB24"), (2009, "IB30"), (2010, "IB39"), (2011, "IB46")])
    V14 = vint("IB64", [2013, 2014], early[1:] + [(2007, "IB4"), (2008, "IB24"), (2009, "IB30"), (2010, "IB39"), (2011, "IB46"),
                                                 (2012, "IB57")], basis=ten)
    V15 = vint("IB74", [2014, 2015], early[2:] + [(2007, "IB4"), (2008, "IB24"), (2009, "IB30"), (2010, "IB39"), (2011, "IB46"),
                                                 (2012, "IB57"), (2013, "IB64")], basis=ten)
    V16 = vint("IB84", [2015, 2016], [(2007, "IB4"), (2008, "IB24"), (2009, "IB30"), (2010, "IB39"), (2011, "IB46"), (2012, "IB57"),
                                      (2013, "IB64"), (2014, "IB74")], basis=ten)
    for v_ in (V13, V14, V15, V16):
        assert len(v_["eps_normalized"]) == 10, (v_["source"], "ten fiscal years")
    vintages += [V13, V14, V15, V16]

    # the Q4 reports of 2009-2012 print the year's EPS on the year-end share count, which extends the history until the accounts
    # (the Q4 2008 encoding)
    for quarter, sid, fy, needle, eps_, shares_, ytdk in (
            ("Q4 2009", "IB22", 2009, "Beneficio por acción (5.252.323.716 acc. a 31/12/09) E 0,54 0,57", 0.54, 5252.323716, "12M09"),
            ("Q4 2010", "IB28", 2010, "Beneficio por acción (5.483.843.000 acc a 31/12/10 y 5.252.323.716 acc. a 31/12/09) E 0,52 0,54", 0.52, 5483.843, "12M10"),
            ("Q4 2011", "IB37", 2011, "Beneficio por acción (5.882.490.000 acc. a 31/12/11 y 5.483.843.000 acc. a 31/12/10) E 0,48 0,52", 0.48, 5882.49, "12M11"),
            ("Q4 2012", "IB44", 2012, "Beneficio por acción (6.138.893.000 acc. a 31/12/12 y 5.882.490.000 acc. a 31/12/2011) E 0,46 0,47", 0.46, 6138.893, "12M12"),
            ("Q4 2013", "IB53", 2013, "Beneficio por acción (6.239.975.000 acc. a 31/12/13 y 6.138.893.000 acc. a 31/12/2012) E 0,41 0,45", 0.41, 6239.975, "12M13"),
            ("Q4 2014", "IB61", 2014, "Beneficio por acción (6.388.483.000 acc. a 31/12/14 y 6.239.975.000 acc. a 31/12/2013) E 0,36 0,41", 0.36, 6388.483, "12M14"),
            ("Q4 2015", "IB70", 2015, "Beneficio por acción (6.336.870.000 acc. a 31/12/15 y 6.388.483.000 acc. a 31/12/14) E 0,38 0,36", 0.38, 6336.87, "12M15"),
            # the FY2016 report's label lists the two counts in the other order; 2.705,0 over 6.362.079.000 is the printed 0,43
            ("Q4 2016", "IB80", 2016, "Beneficio por acción (6.336.870.000 acc. a 31/12/15 y 6.362.079.000 acc. a 31/12/2016) E 0,43 0,41", 0.43, 6362.079, "12M16")):
        need(dirn, SRC[sid]["file"], needle, es(eps_, 2))
        pq = [p for p in prints if p["quarter"] == quarter][0]
        y_ = YTD[ytdk]
        pq["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_, "revenue_eur_b": round(y_["rev"][0][0] / 1000, 4),
                           "diluted_shares_m": shares_, "sales_growth": y_["pct"]["rev"], "net_profit_m": y_["np"][0][0],
                           "normalization_note": (f"FY{fy} EPS €{eps_:.2f} from the Q4 {fy} report ({sid}), '{needle.split(') E')[0]})': net "
                                                  f"profit over the year-end share count, as the report prints it, until the FY{fy} accounts' "
                                                  "weighted-average figure")}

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
    # 2010-2012: the shareholder remuneration charged to the year, as the year's results presentation states it (the cash dividend
    # plus the price Iberdrola guarantees for the free-allocation rights it pays in place of a dividend; the attendance premium
    # excluded). For 2009 no figure is given ('Mantenimiento del Dividendo por Acción con cargo al ejercicio 2009', words), so 2008's
    # €0.327 stands.
    need(dirn, "121112", "Mantenimiento del Dividendo por Acción con cargo al ejercicio 2009**.")
    need(dirn, "138763", "Propuesta de una remuneración al accionista de al menos")
    need(dirn, "138763", "0,326 Eur/acción, en línea con el ejercicio precedente")
    need(dirn, "158612", "Propuesta a la JGA de una remuneración al accionista de al menos")
    need(dirn, "158612", "0,326 Eur/acción, en línea con el ejercicio precedente")
    for n_ in ("equivalente a 0,143 Eur/acción a través", "0,03 Eur/acción en efectivo", "menos 0,127 Eur/acción",
               "Prima de asistencia: 0,005 Eur/acción", "a 0,305 Eur/acción (aprox.)"):
        need(dirn, "182223", n_)
    dividends += [
        {"year": 2010, "annual": 0.326, "published": sources["IB29"]["published"], "source": "IB29",
         "note": ("2010: a proposed remuneration 'de al menos 0,326 Eur/acción' (0,146 already paid through the purchase of the rights of "
                  "the scrip issue 'ya realizado', plus at least 0,18: 0,03 in cash and at least 0,15 through a scrip issue)")},
        {"year": 2011, "annual": 0.326, "published": sources["IB38"]["published"], "source": "IB38",
         "note": ("2011: a proposed remuneration 'de al menos 0,326 Eur/acción' (0,146 paid in January 2012 through the scrip issue, plus "
                  "at least 0,18: 0,03 in cash and at least 0,15 through a scrip issue)")},
        {"year": 2012, "annual": 0.3, "published": sources["IB45"]["published"], "source": "IB45",
         "note": ("2012: 0,143 in January 2013 through the scrip issue, plus 0,03 in cash and at least 0,127 through a scrip issue in July "
                  "2013 ('0,305 Eur/acción (aprox.)' with the 0,005 attendance premium, excluded here)")},
    ]
    # 2013-2016: the shareholder remuneration charged to the year, as the year's results presentation states it (cash plus the price
    # guaranteed for the scrip rights; the attendance premium excluded)
    for n_ in ("Propuesta JGA de remuneración al accionista de 0,27 Eur/acción (aprox.)", "Enero 2014: 0,126 Eur/acción a",
               "0,03 Eur/acción en efectivo", "en al menos 0,114 Eur/acción"):
        need(dirn, "200603", n_)
    need(dirn, "218707", "Manteniendo remuneración al accionista de 0,27 Eur por acción2")
    for n_ in ("Incremento del 4% hasta 0,28 Eur/acción", "0,127 Eur/acción 0,153 Eur/acción"):
        need(dirn, "235205", n_)
    for n_ in ("hasta 0,31€/acción", "2016 0,135 €/acción2", "+ 0,175 €/acción:"):
        need(dirn, "248360", n_)
    dividends += [
        {"year": 2013, "annual": 0.27, "published": sources["IB54"]["published"], "source": "IB54",
         "note": ("2013: 'Propuesta JGA de remuneración al accionista de 0,27 Eur/acción (aprox.)' (0,126 in January 2014 through the scrip "
                  "issue, plus 0,03 in cash and at least 0,114 through a scrip issue in July 2014; the 0,005 attendance premium excluded)")},
        {"year": 2014, "annual": 0.27, "published": sources["IB62"]["published"], "source": "IB62",
         "note": "2014: 'Manteniendo remuneración al accionista de 0,27 Eur por acción' (proposed to the 2015 general meeting)"},
        {"year": 2015, "annual": 0.28, "published": sources["IB71"]["published"], "source": "IB71",
         "note": ("2015: 'Incremento del 4% hasta 0,28 Eur/acción' (0,127 in January 2016 through the scrip issue, plus 0,153 in July 2016: "
                  "0,03 in cash and at least 0,123 through a scrip issue)")},
        {"year": 2016, "annual": 0.31, "published": sources["IB81"]["published"], "source": "IB81",
         "note": ("2016: a proposed remuneration 'hasta 0,31€/acción' (0,135 paid in January 2017 through the scrip issue, plus 0,175: "
                  "0,03 in cash and at least 0,145 through a scrip issue in July 2017)")},
    ]

    eps_guides = [
        {"fy": 2008, "published": sources["IB15"]["published"], "source": "IB15", "doc": "Energy East presentation of 2008-09-11",
         "kind": "growth_point", "growth_pct": 25.0, "quote": "Confirming 2008 EPS growth: ~25%" ,
         "note": "'~25%' with an upward arrow beside it, read as a point (the 'approximately' rule); EPS growth on FY2007's EPS"},
        {"fy": 2008, "published": sources["IB17"]["published"], "source": "IB17", "doc": "Q3 2008 presentation",
         "kind": "bound", "quote": "reafirmar crecimiento de BPA 2008 por encima del 27%",
         "note": "a one-sided bound ('por encima del 27%'): no field (the UNH, AXP, SYK and BMW 'at least' rule), so the ~25% point no longer stands"},
    ]
    # FY2013: the Q1 2013 presentation's 'Perspectivas 2012-2014' table gives EBITDA and net profit for 2013 'Entre 0% y ‐5% vs.
    # 2012' (the first filing that states it; the Investor Day of 2012-10-24 gives the 2014 targets in words); a net profit growth
    # range, read as FY2012's net profit times the range's midpoint over the share count of the latest print public that day (the
    # Q1 2013 report's, the KMI and OKE 'net income over the latest print's shares' rule)
    need(dirn, "185617", "EBITDA y Entre 0% y ‐5%")
    need(dirn, "185617", "Beneficio Neto ~_ +1% vs. 2012")
    need(dirn, "185617", "cumplimiento de las Perspectivas 2012‐2014…")
    need(dirn, "IFI2013053411_1", "Beneficio por acción (6.281.184.000 acc. a 31/03/13 y 5.972.865.000 acc. a 31/03/2012) E 0,140 0,171")
    eps_guides.append(
        {"fy": 2013, "published": sources["IB48"]["published"], "source": "IB48", "doc": "Q1 2013 presentation",
         "kind": "np_growth_range", "low_pct": -5.0, "high_pct": 0.0, "base_np_m": YTD["12M12"]["np"][0][0], "base_source": "IB44",
         "shares_m": 6281.184, "shares_source": "IB47", "quote": "EBITDA y Beneficio Neto: Entre 0% y ‐5% vs. 2012",
         "note": ("the 'Perspectivas 2012-2014' table's 2013 column for EBITDA and net profit, a range: its midpoint on FY2012's net profit "
                  "(€2,840.7M, IB44) over the 6,281.184M shares of the Q1 2013 report (IB47)")})
    # 2014-2017 (retro/README.md, "IBE 2014-2017"): the Investor Day 2014's 'Perspectivas 2014-2016' gives 2014 net profit as a point
    # ('B. Neto ≈2.300' MM Eur, '2014e', IFRS 11 applied): over the share count of the latest print public that day (the Q4 2013
    # report's year-end shares), as the FY2013 range was read (new kind 'np_point'); 2015 is guided in words ('Superior'), so FY14's
    # EPS stands; the Q1 2016 presentation's 'Previsión 2016' gives the results growth as '~5%' (the Investor Day 2016 names 'EBITDA y
    # BDI' together), read as a net profit growth point on FY2015's net profit over the Q1 2016 report's shares (new kind
    # 'np_growth_point'); the H1 2016 presentation's 'Beneficio Neto crecerá a una tasa superior a la del EBITDA' (~5%) is a one-sided
    # bound, which ends it; 2017 is guided in words ('mid single-digit'), so FY16's EPS stands
    for n_ in ("B. Neto ≈2.300", "Tras impacto de nuevas modificaciones fiscales y regulatorias", "en España, 2014 fija un suelo para los resultados",
               "1. IFRS 11 aplicado"):
        need(dirn, "200606", n_)
    for n_ in ("Previsión 2016", "La evolución del negocio en el trimestre confirma las previsiones para el ejercicio", "Cumpliendo las",
               "crecimiento de resultados:", "Comercial =/+ ~5%"):
        need(dirn, "237852", n_)
    need(dirn, "IFI2016047704_1", "Beneficio por acción (6.397.197.000 acc. a 31/03/16 y 6.388.483.000 acc. a 31/03/2015) E 0,14 0,13")
    for n_ in ("Beneficio Neto crecerá a una tasa superior a la del EBITDA", "EBITDA (~5%), a"):
        need(dirn, "240971", n_)
    eps_guides += [
        {"fy": 2014, "published": sources["IB55"]["published"], "source": "IB55", "doc": "Investor Day 2014 presentation",
         "kind": "np_point", "np_m": 2300.0, "shares_m": 6239.975, "shares_source": "IB53",
         "quote": "Perspectivas 2014-2016: 2014e B. Neto ≈2.300 MM Eur",
         "note": ("the 2014 estimate of net profit, '≈2.300' MM Eur (a point, the 'approximately' rule), over the 6,239.975M year-end "
                  "shares of the Q4 2013 report (IB53), the latest print that day")},
        {"fy": 2016, "published": sources["IB76"]["published"], "source": "IB76", "doc": "Q1 2016 presentation",
         "kind": "np_growth_point", "growth_pct": 5.0, "base_np_m": YTD["12M15"]["np"][0][0], "base_source": "IB70",
         "shares_m": 6397.197, "shares_source": "IB75", "quote": "Previsión 2016: Cumpliendo las perspectivas de crecimiento de resultados: ~5%",
         "note": ("'~5%' growth of results (EBITDA and net profit, as the Investor Day 2016 names them together), a point, on FY2015's net "
                  "profit (€2,421.6M, IB70) over the 6,397.197M shares of the Q1 2016 report (IB75)")},
        {"fy": 2016, "published": sources["IB78"]["published"], "source": "IB78", "doc": "H1 2016 presentation",
         "kind": "bound", "quote": "Beneficio Neto crecerá a una tasa superior a la del EBITDA (~5%)",
         "note": "a one-sided bound (net profit to grow faster than EBITDA's ~5%): no field, so the ~5% point no longer stands"},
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
    need(dirn, "121127", "EBITDA and Recurring Net Profit to grow +5-9% p.a. on average")
    need(dirn, "121127", "2010-12: Growth at low risk with increasing financial strength")
    for n_ in ("Reducción deuda neta Mantenimiento de EBITDA", "(vs. 2011)", "Media anual de ~0,3 Eur/acción,"):
        need(dirn, "175583", n_)
    multi_year_later = [
        {"published": sources["IB23"]["published"], "source": "IB23",
         "quote": "2010-12: Growth at low risk with increasing financial strength; EBITDA and Recurring Net Profit to grow +5-9% p.a. on average",
         "note": "the Investor Day 2010's 2010-2012 targets (recurring net profit, multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB43"]["published"], "source": "IB43",
         "quote": "en 2014 ... Reducción deuda neta en 6.000 MM Eur; Mantenimiento de EBITDA y Beneficio Neto (vs. 2011); Media anual de ~0,3 Eur/acción",
         "note": "the Investor Day 2012's 'Perspectivas 2012-2014': the plan's targets for its last year and its dividend policy (multi-year): display only (the ACN and MA rule)"},
    ]
    need(dirn, "200606", "CAGR en torno al 4% desde 2014")
    for n_ in ("EBITDA y BDI >5% > 6% ~6%", "2015 - 2018 2018 - 2020 2015 - 2020"):
        need(dirn, "235219", n_)
    for n_ in ("Incrementando el crecimiento medio anual del beneficio neto…", "EBITDA ~10Bn >6% 33%"):
        need(dirn, "248367", n_)
    multi_year_later += [
        {"published": sources["IB55"]["published"], "source": "IB55",
         "quote": "Perspectivas 2014-2016: EBITDA y Beneficio Neto, CAGR en torno al 4% desde 2014",
         "note": "the Investor Day 2014's 2014-2016 growth of EBITDA and net profit (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB72"]["published"], "source": "IB72",
         "quote": "Perspectivas 2016-2020: EBITDA y BDI, CAGR 2015-2018 >5%, 2018-2020 >6%, 2015-2020 ~6%",
         "note": "the Investor Day 2016's 2015-2020 growth of EBITDA and net profit (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB82"]["published"], "source": "IB82",
         "quote": "Actualización perspectivas 2016-2020: EBITDA ~10Bn in 2020, CAGR 2015-2020 >6%",
         "note": "the updated 2016-2020 outlook (multi-year): display only (the ACN and MA rule)"},
    ]
    pending = [{"published": sources["IB10"]["published"], "source": "IB10",
                "note": ("the agreed acquisition of Energy East Corporation ('…que opera en los Estados de New York, Maine, Connecticut, "
                         "Massachussets y New Hampshire', the plan's slide) is pending regulatory approvals: text, in no figure until it closes")}]
    need(dirn, "136620", "adquirirá la totalidad de la participación directa e indirecta de AEI en la compañía ELEKTRO")
    need(dirn, "136620", "principalmente en municipios del Estado de Sao Paulo.")
    need(dirn, "142886", "tenido lugar el 27 de abril de 2011, de acuerdo con los términos del Contrato.")
    pending.append({"published": sources["IB31"]["published"], "source": "IB31",
                    "note": ("the agreed acquisition of 99.68% of Elektro (ELEKTRO ELECTRICIDADE E SERVIÇOS, S.A.), an electricity distributor 'principalmente "
                             "en municipios del Estado de Sao Paulo', is subject to its conditions: text, in no figure until it closes")})
    need(dirn, "219086", "han aprobado los términos para integrar UIL en el grupo Iberdrola a través de la absorción de UIL por una "
                         "sociedad íntegramente participada por Iberdrola USA (la “Operación”)")
    need(dirn, "219086", "principalmente al negocio regulado de transmisión y distribución de electricidad y gas en los estados de "
                         "Connecticut y Massachusetts")
    need(dirn, "232510", "con fecha 16 de diciembre de 2015 se ha consumado la fusión por absorción de UIL Holdings Corporation")
    need(dirn, "232510", "está participada en un 81,5 % por Iberdrola, S.A. y en el 18,5 % restante por los antiguos accionistas de UIL")
    need(dirn, "253046", "han alcanzado un acuerdo para que Neoenergia incorpore la actividad y los negocios de Elektro Holding, S.A.")
    need(dirn, "253046", "e Iberdrola Energía pasará a tener el 52,45%")
    need(dirn, "255938", "en el día de ayer, una vez cumplidas las condiciones suspensivas a las que había quedado sujeta la operación, se "
                         "ha consumado la incorporación")
    pending += [
        {"published": sources["IB65"]["published"], "source": "IB65",
         "note": ("the agreed merger of UIL Holdings Corporation (regulated electricity and gas transmission and distribution 'en los estados "
                  "de Connecticut y Massachusetts') into a subsidiary of Iberdrola USA, Inc., its shareholders to receive shares of the US "
                  "company, is subject to its conditions: text, in no figure until it closes")},
        {"published": sources["IB88"]["published"], "source": "IB88",
         "note": ("the agreed incorporation of Elektro's businesses into Neoenergia, S.A. (Iberdrola Energía to hold 52,45%, from 39%), "
                  "is subject to its conditions: text, in no figure until it closes")},
    ]
    closings_later = [{"published": sources["IB32"]["published"], "source": "IB32", "deal": "IB31",
                 "note": "the Elektro acquisition closed on 27 April 2011 ('(2.400) millones de dólares estadounidenses'): in the group's figures as published from its completion"}]
    closings_later += [
        {"published": sources["IB69"]["published"], "source": "IB69", "deal": "IB65",
         "note": ("the UIL Holdings merger closed 'con fecha 16 de diciembre de 2015' (Iberdrola holds 81.5% of the combined US company, "
                  "UIL's former shareholders 18.5%): in the group's figures as published from its completion")},
        {"published": sources["IB89"]["published"], "source": "IB89", "deal": "IB88",
         "note": ("Elektro's incorporation into Neoenergia was completed on 24 August 2017 (Iberdrola Energía 52,45%): in the group's "
                  "figures as published from its completion")},
    ]
    # capital: the free-allocation (scrip) share issues from June 2010, the share issue to Qatar Holding, the Iberdrola Renovables
    # merger and the capital reduction of 2013: text; their shares reach BASE through the share counts (dilution)
    need(dirn, "127184", "En el día de hoy ha finalizado el periodo de negociación de los derechos de")
    need(dirn, "140127", "de una participación del 6,16% en el capital social de Iberdrola")
    need(dirn, "147260", "Renovables ha quedado extinguida.")
    need(dirn, "182223", "Dividendo 2013 Reducción de capital: hasta 2,4%")
    capital_notes = [
        {"published": sources["IB51"]["published"], "source": "IB51",
         "note": "from June 2010 part of the dividend is paid through free-allocation (scrip) share issues, the rights saleable to Iberdrola at a fixed price"},
        {"published": sources["IB52"]["published"], "source": "IB52", "note": "the March 2011 share issue to Qatar Holding (6.16% of the enlarged capital)"},
        {"published": sources["IB35"]["published"], "source": "IB35", "note": "the July 2011 merger of Iberdrola Renovables into Iberdrola, its minority shares exchanged for new Iberdrola shares"},
        {"published": sources["IB45"]["published"], "source": "IB45", "note": "a proposed capital reduction of up to 2.4% through repurchased shares (2013)"},
    ]
    # 2014-2017: each year's buyback programme for a capital reduction (redeeming the shares), offsetting the scrip issues: text, the
    # shares in BASE through the share counts
    need(dirn, "200588", "acciones, representativas del 0,662 % del capital social de Iberdrola, para su amortización")
    need(dirn, "218696", "acciones, representativas del 0,199 % del capital social de Iberdrola, para su amortización")
    need(dirn, "235168", "representativas del 0,131 %, aproximadamente, del capital social de Iberdrola")
    need(dirn, "248327", "con la finalidad de reducir el capital social de la Sociedad")
    need(dirn, "248327", "acciones, representativas del 0,48 %, aproximadamente, del capital social de Iberdrola")
    capital_notes += [
        {"published": sources[k]["published"], "source": k,
         "note": f"a buyback programme of up to {pct} of the share capital for its redemption, a capital reduction ({y})"}
        for k, pct, y in (("IB56", "0.662%", 2014), ("IB63", "0.199%", 2015), ("IB73", "0.131%", 2016), ("IB83", "0.48%", 2017))]
    # CLOUD (live 2012-10-30): read on Iberdrola's own words; the accounts and reports public on the live date name no cloud computing
    # or 'nube': the one 'Cloud' is a US wind subsidiary in the accounts' list of group companies
    need(dirn, "13305", "Flying Cloud Power Partners, LLC EE.UU. Energía 55,00 44,00 Ernst & Young G")
    need(dirn, "14096", "Flying Cloud Power Partners, LLC EE.UU. Energía 55,00 55,00 Ernst & Young G")
    theme_reads = [
        {"theme": "CLOUD", "published": sources["IB39"]["published"], "source": "IB39",
         "reading": ("out of scope: an electricity utility, no data-center outsourcing; the FY2011 accounts name no cloud computing or "
                     "'nube' (their one 'Cloud' is 'Flying Cloud Power Partners, LLC', a US wind company of the group)")},
        {"theme": "CLOUD", "published": sources["IB46"]["published"], "source": "IB46",
         "reading": ("out of scope: an electricity utility, no data-center outsourcing; the FY2012 accounts name no cloud computing or "
                     "'nube' (their one 'Cloud' is 'Flying Cloud Power Partners, LLC', a US wind company of the group)")},
    ]
    # 2014-2017: every live theme read on the latest accounts' own words (ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04,
    # ENERGY_TRANSITION from 2015-12-12; read on each accounts public from the live date, the FY2013 accounts for ECOMMERCE's first
    # dates); no accounts name e-commerce ('comercio electrónico'), streaming or television, and Iberdrola holds no oil, gas or coal
    # reserves and no refinery (it buys coal and gas as fuel)
    fc = {"IB57": "Flying Cloud Power Partners, LLC EE.UU. Energía 55,00 55,00 EY", "IB64": "Flying Cloud Power Partners, LLC EE.UU. Energía 90,00 55,00 EY",
          "IB74": "Flying Cloud Power Partners, LLC EE.UU. Energía 81,50 90,00 (1)", "IB84": "Flying Cloud Power Partners, LLC EE.UU. Energía 81,50 81,50 - G"}
    fuel = {"IB57": "materias primas (electricidad, gas, derechos de emisión de CO2, otros combustibles, etc.)"}
    fuel.update({k: "materias primas (gas natural, carbón, fuelóleo, gasóleo, derechos de emisión, etc.), cuyo precio está" for k in ("IB64", "IB74", "IB84")})
    for k in fc:
        need(dirn, SRC[k]["file"], fc[k])
        need(dirn, SRC[k]["file"], fuel[k])
    need(dirn, "16209", "cierre de nuestra planta de carbón de Longannet")
    need(dirn, "16782", "se ha procedido al cierre de la central térmica de carbón de Longannet en Reino")
    need(dirn, "16782", "integra SW (big data y cloud) y baterías")
    need(dirn, "16782", "con un PPA firmado con Amazon en Carolina")
    fy_ = {"IB57": "FY2013", "IB64": "FY2014", "IB74": "FY2015", "IB84": "FY2016"}
    for k in ("IB57", "IB64", "IB74", "IB84"):
        cloud = ("its one 'Cloud' is 'Flying Cloud Power Partners, LLC', a US wind company of the group" if k != "IB84" else
                 "its 'cloud' words are 'big data y cloud' in the description of Stem, a distributed-storage start-up the group has "
                 "invested in, and 'Flying Cloud Power Partners, LLC', a US wind company of the group")
        theme_reads.append({"theme": "CLOUD", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no data-center outsourcing; the {fy_[k]} accounts name no "
                                        f"cloud computing or 'nube' ({cloud})")})
        theme_reads.append({"theme": "ECOMMERCE", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no physical retail; the {fy_[k]} accounts contain no "
                                        "'comercio electrónico' or e-commerce" + (" (their one 'Amazon' is the buyer under a US wind farm's "
                                        "power purchase agreement, 'con un PPA firmado con Amazon')" if k == "IB84" else ""))})
        if k == "IB57":
            continue
        theme_reads.append({"theme": "STREAMING", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no television business; the {fy_[k]} accounts contain no "
                                        "'streaming' or 'televisión'")})
        theme_reads.append({"theme": "ENERGY_TRANSITION", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: Iberdrola holds no oil, gas or coal reserves and no refinery; the {fy_[k]} accounts "
                                        f"name coal and gas among the commodities it buys as fuel ('{fuel[k]}')"
                                        + ("; the FY2015 accounts record the decision to close the Longannet coal plant ('cierre de "
                                           "nuestra planta de carbón de Longannet')" if k == "IB74" else
                                           "; the FY2016 accounts record its closure ('se ha procedido al cierre de la central térmica de "
                                           "carbón de Longannet en Reino Unido')" if k == "IB84" else ""))})
    closings = [{"published": sources["IB16"]["published"], "source": "IB16", "deal": "IB10",
                 "note": "Energy East Corporation joined the group on 16 September 2008 (US$4,560M for its shares): in the group's figures as published from its completion"}]
    closings += closings_later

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
        "eps_guides": eps_guides, "multi_year_targets": [multi_year] + multi_year_later, "guides": [], "dividends": dividends, "splits": splits,
        "distributions": [], "events": [], "company_names": [],
        "listings": [{"published": "2000-01-03", "effective": "2000-01-03", "exchange": "Mercado Continuo", "symbol": "IBE",
                      "note": "Iberdrola's shares trade on the Spanish exchanges' Mercado Continuo (Yahoo's IBE.MC series starts on 2000-01-03)"}],
        "pending_deals": pending, "deal_closings": closings, "capital_notes": capital_notes, "theme_reads": theme_reads, "rule_t": rule_t,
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
