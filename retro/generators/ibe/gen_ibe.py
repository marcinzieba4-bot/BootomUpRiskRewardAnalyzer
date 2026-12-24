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
OIR_LIST = "https://www.cnmv.es/portal/otra-informacion-relevante/resultado-oir.aspx?nif=A-48010615"
IP_LIST = "https://www.cnmv.es/portal/informacion-privilegiada/resultado-ip.aspx?nif=A-48010615"
# ── 2018-2021 (retro/README.md, "IBE 2018-2021"): the same registers to 2020-02-08; from then the relevant-fact register is replaced
#    by the CNMV's 'otra información relevante' (OIR, its own register numbers, files OIR<n>) and 'información privilegiada' (IP<n>)
#    registers; the Q1 and Q3 reports of 2018-2020 from the interim financial information register (the Spanish report is each
#    entry's third document, IFI<nreg>_3), those of 2021 from the OIR register; the FY2020 accounts are the ESEF filing (the
#    consolidated report's XHTML, converted to text), the first not served as a PDF ──
SRC.update({
    "IB90": dict(file="261772", reg="2018-02-21 08:46", nreg="261772", title="Iberdrola, resultados 2017: informe trimestral (relevant fact 261772)",
                 url=None, listed_on=HR_LIST, supports="the FY2017 income statement (the Q4 2017 print), its EPS of 0,44 on the year-end share count and the 2017 non-recurring impacts"),
    "IB91": dict(file="261773", reg="2018-02-21 08:48", nreg="261773", title="Iberdrola, presentación resultados 2017 (relevant fact 261773)",
                 url=None, listed_on=HR_LIST, supports="the shareholder remuneration proposed for 2017 (0,32 Eur/acción)"),
    "IB92": dict(file="261774", reg="2018-02-21 08:53", nreg="261774", title="Iberdrola, Perspectivas 2018-2022 - 01: Visión Estratégica (relevant fact 261774)",
                 url=None, listed_on=HR_LIST, supports="the 2022 net profit target (multi-year, display only)"),
    "IB93": dict(file="261747", reg="2018-02-20 14:57", nreg="261747", title="Iberdrola, programa de recompra de acciones (relevant fact 261747)",
                 url=None, listed_on=HR_LIST, supports="a buyback programme of up to 1,543% of the share capital, for its redemption"),
    "IB94": dict(file="17334", accounts=("2018-02-23", "2018-02-23 10:17", "2018-02-23 12:42"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2017 (audited annual accounts, CNMV register no. 17334)",
                 url="https://www.cnmv.es/AUDITA/2017/17334.pdf", listed_on=IFA_LIST,
                 supports="the FY2017 history vintage: 2016 (restated, discontinued operations out) and 2017 from the consolidated statements; the theme readings"),
    "IB95": dict(file="IFI2018048850_3", reg="2018-04-24 17:38", nreg="264542", title="Iberdrola, resultados primer trimestre 2018 (interim financial information, CNMV nreg 2018048850; relevant fact 264542)",
                 url=None, listed_on=IFI_LIST, supports="the Q1 2018 income statement (the Q1 2018 print) and its share count at 31 March 2018"),
    "IB96": dict(file="264543", reg="2018-04-24 17:42", nreg="264543", title="Iberdrola, presentación de resultados primer trimestre 2018 (relevant fact 264543)",
                 url=None, listed_on=HR_LIST, supports="'Perspectivas 2018': a reported net profit of close to 3.000 M€ in 2018 (the FY2018 guide)"),
    "IB97": dict(file="268271", reg="2018-07-25 08:17", nreg="268271", title="Iberdrola, resultados primer semestre de 2018: informe trimestral (relevant fact 268271)",
                 url=None, listed_on=HR_LIST, supports="the H1 2018 income statement (the Q2 2018 print)"),
    "IB98": dict(file="IFI2018119952_3", reg="2018-10-24 08:14", nreg="270772", title="Iberdrola, resultados nueve meses 2018 (interim financial information, CNMV nreg 2018119952; relevant fact 270772)",
                 url=None, listed_on=IFI_LIST, supports="the 9M 2018 income statement (the Q3 2018 print)"),
    "IB99": dict(file="274930", reg="2019-02-20 08:17", nreg="274930", title="Iberdrola, resultados 2018: informe trimestral (relevant fact 274930)",
                 url=None, listed_on=HR_LIST, supports="the FY2018 income statement (the Q4 2018 print) and its EPS of 0,47 on the year-end share count"),
    "IB100": dict(file="274932", reg="2019-02-20 08:46", nreg="274932", title="Iberdrola, presentación de resultados 2018 (relevant fact 274932)",
                  url=None, listed_on=HR_LIST, supports="the shareholder remuneration proposed for 2018 (0,351 EUR/acción); the 2019 outlook in words"),
    "IB101": dict(file="274908", reg="2019-02-19 17:44", nreg="274908", title="Iberdrola, programa de recompra de acciones (relevant fact 274908)",
                  url=None, listed_on=HR_LIST, supports="a buyback programme of up to 2,07% of the share capital, for its redemption"),
    "IB102": dict(file="275112", reg="2019-02-26 07:50", nreg="275112", title="Iberdrola, Actualización Perspectivas 2018-2022 (relevant fact 275112)",
                  url=None, listed_on=HR_LIST, supports="the updated 2022 net profit target (multi-year, display only)"),
    "IB103": dict(file="17820", accounts=("2019-02-22", "2019-02-21 15:02", "2019-02-22 14:15"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2018 (audited annual accounts, CNMV register no. 17820)",
                  url="https://www.cnmv.es/AUDITA/2018/17820.pdf", listed_on=IFA_LIST,
                  supports="the FY2018 history vintage: 2017 (EPS restated) and 2018 from the consolidated statements; the theme readings"),
    "IB104": dict(file="IFI2019047320_3", reg="2019-04-25 08:25", nreg="277380", title="Iberdrola, resultados primer trimestre 2019 (interim financial information, CNMV nreg 2019047320; relevant fact 277380)",
                  url=None, listed_on=IFI_LIST, supports="the Q1 2019 income statement (the Q1 2019 print)"),
    "IB105": dict(file="280485", reg="2019-07-24 08:08", nreg="280485", title="Iberdrola, resultados primer semestre 2019: informe trimestral (relevant fact 280485)",
                  url=None, listed_on=HR_LIST, supports="the H1 2019 income statement (the Q2 2019 print)"),
    "IB106": dict(file="IFI2019119424_3", reg="2019-10-30 08:09", nreg="283015", title="Iberdrola, resultados nueve meses 2019 (interim financial information, CNMV nreg 2019119424; relevant fact 283015)",
                  url=None, listed_on=IFI_LIST, supports="the 9M 2019 income statement (the Q3 2019 print)"),
    "IB107": dict(file="OIR315", reg="2020-02-26 08:22", nreg="OIR315", title="Iberdrola, resultados correspondiente al año 2019 (other relevant information, CNMV register no. 315)",
                  url=None, listed_on=OIR_LIST, supports="the FY2019 income statement (the Q4 2019 print), its EPS of 0,54 on the year-end share count and the 2019 non-recurring items"),
    "IB108": dict(file="OIR317", reg="2020-02-26 08:46", nreg="OIR317", title="Iberdrola, presentación de resultados 2019 (other relevant information, CNMV register no. 317)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration proposed for 2019 (0,40 EUR/acción); the 2020 outlook in words"),
    "IB109": dict(file="OIR237", reg="2020-02-24 19:18", nreg="OIR237", title="Iberdrola, programa de recompra de acciones (other relevant information, CNMV register no. 237)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 1,733% of the share capital, for its redemption"),
    "IB110": dict(file="18362", accounts=("2020-02-28", "2020-02-24 11:09", "2020-02-28 13:09"), title="Iberdrola, S.A., cuentas anuales individuales y consolidadas 2019 (audited annual accounts, CNMV register no. 18362)",
                  url="https://www.cnmv.es/AUDITA/2019/18362.pdf", listed_on=IFA_LIST,
                  supports="the FY2019 history vintage: 2018 (EPS restated) and 2019 from the consolidated statements; the theme readings"),
    "IB111": dict(file="IFI2020046569_3", reg="2020-04-29 08:36", nreg="OIR1827", title="Iberdrola, resultados primer trimestre 2020 (interim financial information, CNMV nreg 2020046569; declaración intermedia de gestión, other relevant information 1827)",
                  url=None, listed_on=IFI_LIST, supports="the Q1 2020 income statement (the Q1 2020 print)"),
    "IB112": dict(file="OIR3517", reg="2020-07-22 08:14", nreg="OIR3517", title="Iberdrola, resultados correspondientes al primer semestre de 2020 (other relevant information, CNMV register no. 3517)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2020 income statement (the Q2 2020 print)"),
    "IB113": dict(file="IFI2020108092_3", reg="2020-10-21 08:20", nreg="OIR5113", title="Iberdrola, resultados nueve meses 2020 (interim financial information, CNMV nreg 2020108092; declaración intermedia de gestión, other relevant information 5113)",
                  url=None, listed_on=IFI_LIST, supports="the 9M 2020 income statement (the Q3 2020 print)"),
    "IB114": dict(file="OIR7281", reg="2021-02-24 08:51", nreg="OIR7281", title="Iberdrola, resultados correspondiente a los 12 meses 2020 (other relevant information, CNMV register no. 7281)",
                  url=None, listed_on=OIR_LIST, supports="the FY2020 income statement (the Q4 2020 print) and its EPS of 0,55 on the year-end share count"),
    "IB115": dict(file="OIR7280", reg="2021-02-24 08:50", nreg="OIR7280", title="Iberdrola, presentación resultados correspondiente a los 12 meses 2020 (other relevant information, CNMV register no. 7280)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration proposed for 2020 (0,42 EUR/acción) and the 2021 net profit expected, 3.700-3.800 M EUR (the FY2021 guide)"),
    "IB116": dict(file="18803", accounts=("2021-02-26", "2021-02-26 10:11"), esef=True, title="Iberdrola, S.A., informe financiero anual 2020, consolidado (audited annual accounts in ESEF format, CNMV register no. 18803; the consolidated report's XHTML)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=o6YEZc5hGuGt9Pm%2fj4cWVkvGON43wHHcXbrRTjRnO%2bCze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2020 history vintage: 2019 (restated) and 2020 from the consolidated statements, in millions; the theme readings"),
    "IB117": dict(file="OIR9367", reg="2021-05-12 08:28", nreg="OIR9367", title="Iberdrola, resultados correspondiente al primer trimestre de 2021 (other relevant information, CNMV register no. 9367)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2021 income statement (the Q1 2021 print)"),
    "IB118": dict(file="OIR10721", reg="2021-07-21 08:20", nreg="OIR10721", title="Iberdrola, resultados correspondiente al primer semestre de 2021 (other relevant information, CNMV register no. 10721)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2021 income statement (the Q2 2021 print)"),
    "IB119": dict(file="OIR12384", reg="2021-10-27 08:15", nreg="OIR12384", title="Iberdrola, resultados correspondientes a los 9 meses del ejercicio 2021 (other relevant information, CNMV register no. 12384)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2021 income statement (the Q3 2021 print)"),
    "IB120": dict(file="OIR9361", reg="2021-05-11 18:23", nreg="OIR9361", title="Iberdrola, programa de recompra de acciones (other relevant information, CNMV register no. 9361)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,234% of the share capital, for its redemption"),
    "IB121": dict(file="IP286", reg="2020-06-17 00:36", nreg="IP286", title="Iberdrola, anuncio de la oferta para adquirir el 100 % de los valores vinculados emitidos por Infigen Energy (inside information, CNMV register no. 286)",
                  url=None, listed_on=IP_LIST, supports="the offer by Iberdrola Renewables Australia for Infigen Energy, pending its conditions"),
    "IB122": dict(file="OIR4102", reg="2020-08-21 08:19", nreg="OIR4102", title="Iberdrola, nombramiento por Infigen de una mayoría de consejeros a propuesta de Iberdrola Renewables Australia (other relevant information, CNMV register no. 4102)",
                  url=None, listed_on=OIR_LIST, supports="the completion of the takeover of control of Infigen and its incorporation into the group"),
    "IB123": dict(file="OIR5107", reg="2020-10-21 07:24", nreg="OIR5107", title="Iberdrola, suscripción por Avangrid, Inc. de un acuerdo de fusión para la adquisición del 100% de PNM Resources (other relevant information, CNMV register no. 5107)",
                  url=None, listed_on=OIR_LIST, supports="the agreed merger of PNM Resources into Avangrid (81,5% held by Iberdrola), pending its conditions"),
    "IB124": dict(file="OIR5530", reg="2020-11-05 08:44", nreg="OIR5530", title="Iberdrola, presentación de las Perspectivas 2020-2025 (other relevant information, CNMV register no. 5530)",
                  url=None, listed_on=OIR_LIST, supports="the 2022 net profit estimate, with PNM Resources (multi-year, display only)"),
})
# the interim-information reports (Q1 and Q3) are linked from their own pages of the CNMV's interim financial information register
IFI_DOCS = {"IB25": "IFI2010050459_1", "IB27": "IFI2010130854_1", "IB33": "IFI2011066265_1", "IB36": "IFI2011135049_1",
            "IB40": "IFI2012068746_1", "IB42": "IFI2012145319_1", "IB47": "IFI2013053411_1", "IB50": "IFI2013139789_1",
            "IB58": "IFI2014057400_1", "IB60": "IFI2014125531_1", "IB66": "IFI2015051385_1", "IB68": "IFI2015117892_1",
            "IB75": "IFI2016047704_1", "IB79": "IFI2016117580_1", "IB85": "IFI2017047615_1", "IB87": "IFI2017122234_1"}
IFI_DOCS.update({"IB95": "IFI2018048850_3", "IB98": "IFI2018119952_3", "IB104": "IFI2019047320_3", "IB106": "IFI2019119424_3",
                 "IB111": "IFI2020046569_3", "IB113": "IFI2020108092_3"})

# ── 2022-2026 (retro/README.md, "IBE 2022-2026"): the same OIR and IP registers; every quarter from the OIR 'Resultados' notice
#    (its 'Cuenta de Pérdidas y Ganancias'; from Q1 2026 continuing and discontinued operations, the reported net profit read);
#    the presentations that carry a guide or the remuneration; the FY2021-FY2025 accounts, ESEF filings whose consolidated XHTML is
#    read from the register's ZIP (retro/generators/ibe/esef_ibe.py), dated by the register's date and the ZIP's file timestamps;
#    the Capital Markets Days, the buyback notices, the 2025 share issue and the deals' notices ──
SRC.update({
    "IB125": dict(file="OIR14208", reg="2022-02-23 08:36", nreg="OIR14208", title="Iberdrola, Resultados 12meses 2021 (other relevant information, CNMV register no. 14208)",
                  url=None, listed_on=OIR_LIST, supports="the FY2021 income statement (the Q4 2021 print), its EPS of 0,584 on the year-end share count and the 2021 non-recurring items"),
    "IB126": dict(file="OIR14209", reg="2022-02-23 08:38", nreg="OIR14209", title="Iberdrola, Presentación de resultados 12 meses ejercicio 2021 (other relevant information, CNMV register no. 14209)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration for 2021 (0,440 EUR/acción) and the 2022 net profit outlook of 4.000-4.200 M EUR (the FY2022 guide)"),
    "IB127": dict(file="19237", accounts=("2022-02-25", "2022-02-25 11:28"), esef=True, title="Iberdrola, S.A., informe financiero anual 2021, consolidado (audited annual accounts in ESEF format, CNMV register no. 19237; the consolidated report's XHTML in the register's ZIP)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=BSFMpT%2fRnpa4eOrsUT5TBOUI3MytjNtoCr3CkuvEbTuze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2021 history vintage: 2020 (restated) and 2021 from the consolidated statements, in millions; the theme readings"),
    "IB128": dict(file="OIR15789", reg="2022-04-27 08:16", nreg="OIR15789", title="Iberdrola, Resultados correspondiente al primer trimestre 2022 (other relevant information, CNMV register no. 15789)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2022 income statement (the Q1 2022 print)"),
    "IB129": dict(file="OIR17576", reg="2022-07-27 08:16", nreg="OIR17576", title="Iberdrola, Resultados correspondientes al primer semestre de 2022 (other relevant information, CNMV register no. 17576)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2022 income statement (the Q2 2022 print)"),
    "IB130": dict(file="OIR18844", reg="2022-10-26 08:16", nreg="OIR18844", title="Iberdrola, Resultados correspondientes a los 9 meses de 2022 (other relevant information, CNMV register no. 18844)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2022 income statement (the Q3 2022 print)"),
    "IB131": dict(file="OIR20543", reg="2023-02-22 08:14", nreg="OIR20543", title="Iberdrola, Resultados correspondiente a los 12 meses de 2022 (other relevant information, CNMV register no. 20543)",
                  url=None, listed_on=OIR_LIST, supports="the FY2022 income statement (the Q4 2022 print) and its EPS of 0,652 on the year-end share count"),
    "IB132": dict(file="OIR20546", reg="2023-02-22 08:29", nreg="OIR20546", title="Iberdrola, Presentación de Resultados correspondiente a los 12 meses de 2022 (other relevant information, CNMV register no. 20546)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration for 2022 (0,49 EUR/acción); the 2023 outlook in words and a growth range excluding the levy on revenues in Spain"),
    "IB133": dict(file="19646", accounts=("2023-02-28", "2023-02-27 10:44"), esef=True, title="Iberdrola, S.A., informe financiero anual 2022, consolidado (audited annual accounts in ESEF format, CNMV register no. 19646; the consolidated report's XHTML in the register's ZIP)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=LlK3eRbKUecqgsjtLOYaMOUI3MytjNtoCr3CkuvEbTuze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2022 history vintage: 2021 (EPS restated) and 2022 from the consolidated statements, in millions; the theme readings"),
    "IB134": dict(file="OIR22107", reg="2023-04-26 08:16", nreg="OIR22107", title="Iberdrola, Resultados correspondientes al primer trimestre de 2023 (other relevant information, CNMV register no. 22107)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2023 income statement (the Q1 2023 print)"),
    "IB135": dict(file="OIR23857", reg="2023-07-27 08:15", nreg="OIR23857", title="Iberdrola, Resultados correspondiente al primer semestre de 2023 (other relevant information, CNMV register no. 23857)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2023 income statement (the Q2 2023 print)"),
    "IB136": dict(file="OIR23859", reg="2023-07-27 08:29", nreg="OIR23859", title="Iberdrola, Presentación de Resultados correspondiente al primer semestre de 2023 (other relevant information, CNMV register no. 23859)",
                  url=None, listed_on=OIR_LIST, supports="the revised 2023 outlook in words ('High Single Digit')"),
    "IB137": dict(file="OIR25038", reg="2023-10-26 08:16", nreg="OIR25038", title="Iberdrola, Resultados correspondiente a los 9 meses de 2023 (other relevant information, CNMV register no. 25038)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2023 income statement (the Q3 2023 print)"),
    "IB138": dict(file="OIR25039", reg="2023-10-26 08:29", nreg="OIR25039", title="Iberdrola, Presentación de Resultados correspondiente a los 9 meses de 2023 (other relevant information, CNMV register no. 25039)",
                  url=None, listed_on=OIR_LIST, supports="the revised 2023 outlook in words ('doble dígito')"),
    "IB139": dict(file="OIR26682", reg="2024-02-22 08:15", nreg="OIR26682", title="Iberdrola, La Sociedad remite el anuncio de Presentación de Resultados correspondiente al ejercicio 2023 (other relevant information, CNMV register no. 26682)",
                  url=None, listed_on=OIR_LIST, supports="the FY2023 income statement (the Q4 2023 print) and its EPS of 0,719 on the year-end share count; registered under the title of an announcement of the results presentation"),
    "IB140": dict(file="OIR26684", reg="2024-02-22 08:30", nreg="OIR26684", title="Iberdrola, Presentación Resultados ejercicio 2023 (other relevant information, CNMV register no. 26684)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration for 2023 (0,55 Eur/acción) and the 2024 outlook, net profit growth of 5-7% (the FY2024 guide)"),
    "IB141": dict(file="20050", accounts=("2024-02-23", "2024-02-23 11:40"), esef=True, title="Iberdrola, S.A., informe financiero anual 2023, consolidado (audited annual accounts in ESEF format, CNMV register no. 20050; the consolidated report's XHTML in the register's ZIP)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=37OTJhLqWYrGyyd7FsGcguUI3MytjNtoCr3CkuvEbTuze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2023 history vintage: 2022 (EPS restated) and 2023 from the consolidated statements, in millions; the theme readings"),
    "IB142": dict(file="OIR28170", reg="2024-04-24 08:19", nreg="OIR28170", title="Iberdrola, La Sociedad remite los resultados correspondiente al primer trimestre de 2024 (other relevant information, CNMV register no. 28170)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2024 income statement (the Q1 2024 print)"),
    "IB143": dict(file="OIR28171", reg="2024-04-24 08:48", nreg="OIR28171", title="Iberdrola, La Sociedad remite la Presentación de Resultados correspondiente al primer trimestre de 2024 (other relevant information, CNMV register no. 28171)",
                  url=None, listed_on=OIR_LIST, supports="the revised 2024 outlook in words ('high single digit', excluding asset-rotation gains)"),
    "IB144": dict(file="OIR29838", reg="2024-07-24 08:16", nreg="OIR29838", title="Iberdrola, La Sociedad remite los resultados del primer semestre de 2024 (other relevant information, CNMV register no. 29838)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2024 income statement (the Q2 2024 print)"),
    "IB145": dict(file="OIR29840", reg="2024-07-24 08:45", nreg="OIR29840", title="Iberdrola, La Sociedad remite la presentación de resultados del primer semestre de 2024 (other relevant information, CNMV register no. 29840)",
                  url=None, listed_on=OIR_LIST, supports="the revised 2024 outlook in words ('crecimiento a doble dígito', excluding asset-rotation gains)"),
    "IB146": dict(file="OIR30982", reg="2024-10-23 08:16", nreg="OIR30982", title="Iberdrola, Resultados correspondiente a los 9 meses de 2024 (other relevant information, CNMV register no. 30982)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2024 income statement (the Q3 2024 print) and its share count at 30 September 2024"),
    "IB147": dict(file="OIR30983", reg="2024-10-23 08:30", nreg="OIR30983", title="Iberdrola, Presentación de resultados correspondiente a los 9 meses de 2024 (other relevant information, CNMV register no. 30983)",
                  url=None, listed_on=OIR_LIST, supports="the 2024 net profit outlook of ~5.500 M Eur excluding asset-rotation gains"),
    "IB148": dict(file="OIR32900", reg="2025-02-27 08:17", nreg="OIR32900", title="Iberdrola, La compañía remite los resultados correspondiente al ejercicio 2024 (other relevant information, CNMV register no. 32900)",
                  url=None, listed_on=OIR_LIST, supports="the FY2024 income statement (the Q4 2024 print), its EPS of 0,841 on the year-end share count, the 2024 adjusted items and the completed Avangrid merger"),
    "IB149": dict(file="OIR32901", reg="2025-02-27 08:19", nreg="OIR32901", title="Iberdrola, La compañía remite la presentación de resultados correspondiente al ejercicio 2024 (other relevant information, CNMV register no. 32901)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration for 2024 (0,635 Eur/acción) and the 2025 outlook in words"),
    "IB150": dict(file="20515", accounts=("2025-02-28", "2025-02-28 11:59"), esef=True, title="Iberdrola, S.A., informe financiero anual 2024, consolidado (audited annual accounts in ESEF format, CNMV register no. 20515; the consolidated report's XHTML in the register's ZIP)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=InFm9XzpazEYwfhw8%2fCSseUI3MytjNtoCr3CkuvEbTuze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2024 history vintage: 2023 (EPS restated) and 2024 from the consolidated statements, in millions; the theme readings"),
    "IB151": dict(file="OIR34407", reg="2025-04-30 08:15", nreg="OIR34407", title="Iberdrola, Resultados correspondiente al primer trimestre de 2025 (other relevant information, CNMV register no. 34407)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2025 income statement (the Q1 2025 print)"),
    "IB152": dict(file="OIR35954", reg="2025-07-23 07:30", nreg="OIR35954", title="Iberdrola, La Compañía remite los resultados correspondiente al primer semestre de 2025 (other relevant information, CNMV register no. 35954)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2025 income statement (the Q2 2025 print)"),
    "IB153": dict(file="OIR35959", reg="2025-07-23 07:44", nreg="OIR35959", title="Iberdrola, La Compañía remite la presentación de resultados correspondiente al primer semestre de 2025 (other relevant information, CNMV register no. 35959)",
                  url=None, listed_on=OIR_LIST, supports="the 2025 outlook in words ('Double Digit Growth')"),
    "IB154": dict(file="OIR37363", reg="2025-10-28 08:21", nreg="OIR37363", title="Iberdrola, Resultados correspondiente a los nueve meses de 2025 (other relevant information, CNMV register no. 37363)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2025 income statement (the Q3 2025 print) and the completed purchase of Previ's Neoenergia stake"),
    "IB155": dict(file="OIR37362", reg="2025-10-28 08:18", nreg="OIR37362", title="Iberdrola, Presentación de Resultados correspondiente a los nueve meses de 2025 (other relevant information, CNMV register no. 37362)",
                  url=None, listed_on=OIR_LIST, supports="the 2025 adjusted net profit outlook (>6.200 M Eur, a bound, with the UK capital allowances adjusted)"),
    "IB156": dict(file="OIR39086", reg="2026-02-25 08:15", nreg="OIR39086", title="Iberdrola, Presentación de resultados correspondiente al año 2025 (other relevant information, CNMV register no. 39086)",
                  url=None, listed_on=OIR_LIST, supports="the FY2025 income statement (the Q4 2025 print), its EPS of 0,925 on the year-end share count and the 2025 adjusted items"),
    "IB157": dict(file="OIR39089", reg="2026-02-25 08:29", nreg="OIR39089", title="Iberdrola, La Sociedad remite la presentación de resultados para el año 2025 (presentación) (other relevant information, CNMV register no. 39089)",
                  url=None, listed_on=OIR_LIST, supports="the shareholder remuneration for 2025 (0,680 EUR/acción) and the 2026 adjusted net profit outlook (>6.600, a bound)"),
    "IB158": dict(file="20934", accounts=("2026-02-27", "2026-02-27 15:15"), esef=True, title="Iberdrola, S.A., informe financiero anual 2025, consolidado (audited annual accounts in ESEF format, CNMV register no. 20934; the consolidated report's XHTML in the register's ZIP)",
                  url="https://www.cnmv.es/webservices/verdocumento/ver?e=QoMIxzQb%2bN0EUHgZdcRm2yGw2QTM6ULZ9HZIRl%2fTkPmze5HLI2BThe6mgBjw3Gx%2f", listed_on=IFA_LIST,
                  supports="the FY2025 history vintage: 2024 (restated, Mexico discontinued) and 2025 from the consolidated statements, in millions; the theme readings"),
    "IB159": dict(file="OIR40512", reg="2026-04-29 08:15", nreg="OIR40512", title="Iberdrola, La Sociedad remite los resultados correspondiente al primer trimestre de 2026 (other relevant information, CNMV register no. 40512)",
                  url=None, listed_on=OIR_LIST, supports="the Q1 2026 income statement (the Q1 2026 print; Mexico in discontinued operations)"),
    "IB160": dict(file="OIR40513", reg="2026-04-29 08:17", nreg="OIR40513", title="Iberdrola, La Sociedad remite la presentación de resultados correspondiente al primer trimestre de 2026 (other relevant information, CNMV register no. 40513)",
                  url=None, listed_on=OIR_LIST, supports="the 2026 adjusted net profit outlook (>8%, a bound)"),
    "IB161": dict(file="OIR41998", reg="2026-07-22 08:17", nreg="OIR41998", title="Iberdrola, La compañía remite los Resultados correspondiente al primer semestre de 2026 (other relevant information, CNMV register no. 41998)",
                  url=None, listed_on=OIR_LIST, supports="the H1 2026 income statement (the Q2 2026 print)"),
    "IB162": dict(file="OIR41999", reg="2026-07-22 08:19", nreg="OIR41999", title="Iberdrola, Presentación de resultados correspondiente al primer semestre de 2026 (other relevant information, CNMV register no. 41999)",
                  url=None, listed_on=OIR_LIST, supports="the 2026 adjusted net profit outlook reaffirmed (>8%)"),
    "IB163": dict(file="OIR43241", reg="2026-10-21 08:19", nreg="OIR43241", title="Iberdrola, Resultados correspondiente a los nueve meses del ejercicio 2026 (other relevant information, CNMV register no. 43241)",
                  url=None, listed_on=OIR_LIST, supports="the 9M 2026 income statement (the Q3 2026 print)"),
    "IB164": dict(file="OIR43243", reg="2026-10-21 08:20", nreg="OIR43243", title="Iberdrola, Presentación de Resultados correspondiente a los nueve meses del ejercicio 2026 (other relevant information, CNMV register no. 43243)",
                  url=None, listed_on=OIR_LIST, supports="the 2026 adjusted net profit outlook (>10%, a bound)"),
    "IB165": dict(file="IP1651", reg="2022-11-09 09:00", nreg="IP1651", title="Iberdrola, Visión Estratégica (inside information, CNMV register no. 1651)",
                  url=None, listed_on=IP_LIST, supports="the Perspectivas 2023-2025: 2025 net profit target (multi-year, display only)"),
    "IB166": dict(file="IP2173", reg="2024-03-21 08:59", nreg="IP2173", title="Iberdrola, Visión Estratégica (inside information, CNMV register no. 2173)",
                  url=None, listed_on=IP_LIST, supports="the Capital Markets Day 2024: 2026 net profit target (multi-year, display only)"),
    "IB167": dict(file="IP2898", reg="2025-09-24 08:56", nreg="IP2898", title="Iberdrola, 1. Actualización del Plan Estratégico (inside information, CNMV register no. 2898)",
                  url=None, listed_on=IP_LIST, supports="the Capital Markets Day 2025: 2028 adjusted net profit target (multi-year, display only)"),
    "IB168": dict(file="OIR16203", reg="2022-05-10 17:38", nreg="OIR16203", title="Iberdrola, Lanzamiento del programa de recompra de acciones de Iberdrola, S.A. representativas de un máximo del 0,233 % del capital social para su amortización (other relevant information, CNMV register no. 16203)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,233% of the share capital, for its redemption"),
    "IB169": dict(file="OIR22261", reg="2023-04-28 13:43", nreg="OIR22261", title="Iberdrola, Lanzamiento del programa de recompra de acciones de Iberdrola, S.A. representativas de un máximo del 0,652 % del capital social para su amortización (other relevant information, CNMV register no. 22261)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,652% of the share capital, for its redemption"),
    "IB170": dict(file="OIR28173", reg="2024-04-24 08:53", nreg="OIR28173", title="Iberdrola, Lanzamiento del programa de recompra de acciones de “Iberdrola, S.A.” representativas de un máximo del 0,386 % del capital social para su amortización (other relevant information, CNMV register no. 28173)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,386% of the share capital, for its redemption"),
    "IB171": dict(file="OIR35075", reg="2025-05-30 17:48", nreg="OIR35075", title="Iberdrola, Lanzamiento del programa de recompra de acciones de “Iberdrola, S.A.” representativas de un máximo del 0,066 % del capital social para su amortización (other relevant information, CNMV register no. 35075)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,066% of the share capital, for its redemption"),
    "IB172": dict(file="OIR41149", reg="2026-05-29 14:57", nreg="OIR41149", title="Iberdrola, Lanzamiento del programa de recompra de acciones de “Iberdrola, S.A.” representativas de un máximo del 0,081 % del capital social para su amortización (other relevant information, CNMV register no. 41149)",
                  url=None, listed_on=OIR_LIST, supports="a buyback programme of up to 0,081% of the share capital, for its redemption"),
    "IB173": dict(file="IP2820", reg="2025-07-23 14:54", nreg="IP2820", title="Iberdrola, Fijación del precio y volumen definitivos del aumento de capital de “Iberdrola, S.A.” mediante una colocación acelerada por importe de 5.016.556.294,20 euros (inside information, CNMV register no. 2820)",
                  url=None, listed_on=IP_LIST, supports="the price and size of the share issue by accelerated placement (5.016.556.294,20 euros), preemptive rights excluded"),
    "IB174": dict(file="OIR26005", reg="2024-01-02 07:42", nreg="OIR26005", title="Iberdrola, Extinción del acuerdo de fusión de Avangrid, Inc. y PNM Resources, Inc (other relevant information, CNMV register no. 26005)",
                  url=None, listed_on=OIR_LIST, supports="the termination of the Avangrid-PNM Resources merger agreement"),
    "IB175": dict(file="IP1821", reg="2023-04-04 19:30", nreg="IP1821", title="Iberdrola, Acuerdo de intenciones para la venta de activos de generación con una capacidad instalada de 8.539 MW en México (inside information, CNMV register no. 1821)",
                  url=None, listed_on=IP_LIST, supports="the letter of intent to sell generation assets of 8.539 MW in Mexico, pending"),
    "IB176": dict(file="OIR26759", reg="2024-02-26 20:17", nreg="OIR26759", title="Iberdrola, Cierre de la venta de activos de generación de electricidad con una capacidad instalada de 8.539 MW en México (other relevant information, CNMV register no. 26759)",
                  url=None, listed_on=OIR_LIST, supports="the completion of the sale of the 8.539 MW of generation assets in Mexico"),
    "IB177": dict(file="IP2259", reg="2024-05-17 20:28", nreg="IP2259", title="Iberdrola, Anuncio del acuerdo de fusión para adquirir la totalidad de las acciones ordinarias de Avangrid que no sean propiedad de Iberdrola (inside information, CNMV register no. 2259)",
                  url=None, listed_on=IP_LIST, supports="the merger agreement to acquire every Avangrid share not owned by Iberdrola, pending its conditions"),
    "IB178": dict(file="IP2364", reg="2024-08-02 14:55", nreg="IP2364", title="Iberdrola, Acuerdo para la adquisición de una participación de aproximadamente el 88% de Electricity North West (inside information, CNMV register no. 2364)",
                  url=None, listed_on=IP_LIST, supports="the agreement to acquire about 88% of Electricity North West, pending its conditions"),
    "IB179": dict(file="OIR30974", reg="2024-10-22 17:38", nreg="OIR30974", title="Iberdrola, Cierre de la adquisición de una participación del 88% del capital social de 'Electricity North West Limited' (other relevant information, CNMV register no. 30974)",
                  url=None, listed_on=OIR_LIST, supports="the completion of the acquisition of 88% of Electricity North West"),
    "IB180": dict(file="IP2864", reg="2025-07-31 18:13", nreg="IP2864", title="Iberdrola, Acuerdo para la venta de Iberdrola México S.A. de C.V (inside information, CNMV register no. 2864)",
                  url=None, listed_on=IP_LIST, supports="the agreement to sell Iberdrola México S.A. de C.V., pending its conditions"),
    "IB181": dict(file="IP2884", reg="2025-09-11 06:59", nreg="IP2884", title="Iberdrola, Acuerdo para la adquisición a Previ de su participación del 30,29 % en “Neoenergia S.A.” (inside information, CNMV register no. 2884)",
                  url=None, listed_on=IP_LIST, supports="the agreement to acquire Previ's 30,29% of Neoenergia, pending its conditions"),
    "IB182": dict(file="OIR37838", reg="2025-11-24 12:48", nreg="OIR37838", title="Iberdrola, Formulación de oferta pública de adquisición de las acciones de “Neoenergia S.A.” no controladas por el Grupo Iberdrola para su potencial exclusión de negociación (other relevant information, CNMV register no. 37838)",
                  url=None, listed_on=OIR_LIST, supports="the tender offer for the Neoenergia shares the group does not control, pending"),
    "IB183": dict(file="OIR40182", reg="2026-04-09 23:21", nreg="OIR40182", title="Iberdrola, Publicación del resultado de la oferta pública de adquisición de las acciones de “Neoenergia S.A.” no controladas por el Grupo Iberdrola para su potencial exclusión de negociación (other relevant information, CNMV register no. 40182)",
                  url=None, listed_on=OIR_LIST, supports="the result of the Neoenergia tender offer"),
    "IB184": dict(file="OIR40437", reg="2026-04-24 20:29", nreg="OIR40437", title="Iberdrola, Cierre de la venta de “Iberdrola México S.A. de C.V.” a “COX Asset México, S.A. de C.V.” (other relevant information, CNMV register no. 40437)",
                  url=None, listed_on=OIR_LIST, supports="the completion of the sale of Iberdrola México S.A. de C.V."),
    "IB185": dict(file="IP3284", reg="2026-07-21 18:27", nreg="IP3284", title="Iberdrola, Acuerdo para la adquisición de una participación indirecta del 80 % en el capital social de “Caruna Oy” y “Caruna Espoo Oy” (inside information, CNMV register no. 3284)",
                  url=None, listed_on=IP_LIST, supports="the agreement to acquire an indirect 80% of Caruna Oy and Caruna Espoo Oy, pending its conditions"),
})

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
        if s.get("esef"):   # (2018-2021) the FY2020 accounts: an ESEF ZIP, its files' own timestamps in place of a PDF's
            return next_day(days, later), (f"the CNMV register's publication date {reg} (the date of the last substitution; no time stated) "
                                           f"and the ESEF ZIP's file timestamps {pdf}: counted from the next IBE.MC trading day after {later}")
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
# 2018-2021 (retro/README.md, "IBE 2018-2021"): each results document's 'Cuenta de Pérdidas y Ganancias' (revenue labelled 'Ingresos'
# or 'INGRESOS'); the year-ago columns as each document prints them (restated where it says so: 'Re-expresado', '(*)')
def _y(file, period, label, rows, pct):
    d = dict(file=file, period=period, label=label, pct=dict(zip(KEYS5, pct)))
    for k, (cur, prior, needle) in zip(KEYS5, rows):
        d[k] = ((cur, prior), [needle])
    return d


KEYS5 = ("rev", "gm", "ebit", "pbt", "np")
YTD.update({
    "12M17": _y("261772", "FY2017 (twelve months)", "2017", [
        (31263.3, 28759.1, "Ingresos 31.263,3 28.759,1 8,7"), (13363.8, 12935.4, "MARGEN BRUTO 13.363,8 12.935,4 3,3"),
        (2712.6, 4685.9, "EBIT 2.712,6 4.685,9 (42,1)"), (1772.8, 3778.0, "BAI 1.772,8 3.778,0 (53,1)"),
        (2804.0, 2705.0, "Beneficio neto 2.804,0 2.705,0 3,7")], (8.7, 3.3, -42.1, -53.1, 3.7)),
    "1T18": _y("IFI2018048850_3", "Q1 2018 (three months)", "1T 2018", [
        (9343.5, 8195.4, "INGRESOS 9.343,5 8.195,4 14,0"), (4008.8, 3555.4, "MARGEN BRUTO 4.008,8 3.555,4 12,8"),
        (1387.2, 1039.6, "EBIT 1.387,2 1.039,6 33,4"), (1099.7, 1109.8, "BAI 1.099,7 1.109,8 (0,9)"),
        (838.0, 827.6, "BENEFICIO NETO 838,0 827,6 1,2")], (14.0, 12.8, 33.4, -0.9, 1.2)),
    "1S18": _y("268271", "H1 2018 (six months)", "1S 2018", [
        (17586.6, 14965.9, "INGRESOS 17.586,6 14.965,9 17,5"), (7668.4, 6832.6, "MARGEN BRUTO 7.668,4 6.832,6 12,2"),
        (2527.3, 2152.9, "EBIT 2.527,3 2.152,9 17,4"), (1978.4, 1998.2, "BAI 1.978,4 1.998,2 (1,0)"),
        (1410.5, 1518.4, "BENEFICIO NETO 1.410,5 1.518,4 (7,1)")], (17.5, 12.2, 17.4, -1.0, -7.1)),
    "9M18": _y("IFI2018119952_3", "9M 2018 (nine months)", "9M 2018", [
        (26282.6, 21955.9, "INGRESOS 26.282,6 21.955,9 19,7"), (11336.1, 9740.6, "MARGEN BRUTO 11.336,1 9.740,6 16,4"),
        (3836.4, 3001.3, "EBIT 3.836,4 3.001,3 27,8"), (2995.6, 3092.5, "BAI 2.995,6 3.092,5 (3,1)"),
        (2090.9, 2416.6, "BENEFICIO NETO 2.090,9 2.416,6 (13,5)")], (19.7, 16.4, 27.8, -3.1, -13.5)),
    "12M18": _y("274930", "FY2018 (twelve months)", "2018", [
        (35075.9, 31263.3, "INGRESOS 35.075,9 31.263,3 12,2"), (15435.1, 13363.8, "MARGEN BRUTO 15.435,1 13.363,8 15,5"),
        (5439.4, 2712.6, "EBIT 5.439,4 2.712,6 100,5"), (4296.9, 1772.8, "BAI 4.296,9 1.772,8 142,4"),
        (3014.1, 2804.0, "BENEFICIO NETO 3.014,1 2.804,0 7,5")], (12.2, 15.5, 100.5, 142.4, 7.5)),
    "1T19": _y("IFI2019047320_3", "Q1 2019 (three months)", "1T 2019", [
        (10138.9, 9343.5, "INGRESOS 10.138,9 9.343,5 8,5"), (4323.1, 4008.8, "MARGEN BRUTO 4.323,1 4.008,8 7,8"),
        (1632.2, 1387.2, "EBIT 1.632,2 1.387,2 17,7"), (1335.9, 1099.7, "BAI 1.335,9 1.099,7 21,5"),
        (963.9, 838.0, "BENEFICIO NETO 963,9 838,0 15,0")], (8.5, 7.8, 17.7, 21.5, 15.0)),
    "1S19": _y("280485", "H1 2019 (six months)", "1S 2019", [
        (18281.0, 17586.6, "INGRESOS 18.281,0 17.586,6 3,9"), (8230.0, 7668.4, "MARGEN BRUTO 8.230,0 7.668,4 7,3"),
        (2990.7, 2527.3, "EBIT 2.990,7 2.527,3 18,3"), (2378.4, 1978.4, "BAI 2.378,4 1.978,4 20,2"),
        (1644.4, 1410.5, "BENEFICIO NETO 1.644,4 1.410,5 16,6")], (3.9, 7.3, 18.3, 20.2, 16.6)),
    "9M19": _y("IFI2019119424_3", "9M 2019 (nine months)", "9M 2019", [
        (26457.5, 26282.6, "INGRESOS 26.457,5 26.282,6 0,7"), (12086.7, 11336.1, "MARGEN BRUTO 12.086,7 11.336,1 6,6"),
        (4488.9, 3836.4, "EBIT 4.488,9 3.836,4 17,0"), (3699.8, 2995.6, "BAI 3.699,8 2.995,6 23,5"),
        (2516.7, 2090.9, "BENEFICIO NETO 2.516,7 2.090,9 20,4")], (0.7, 6.6, 17.0, 23.5, 20.4)),
    "12M19": _y("OIR315", "FY2019 (twelve months)", "2019", [
        (36437.9, 35075.9, "INGRESOS 36.437,9 35.075,9 3,9"), (16263.4, 15435.1, "MARGEN BRUTO 16.263,4 15.435,1 5,4"),
        (5877.2, 5439.4, "EBIT 5.877,2 5.439,4 8,0"), (4728.6, 4296.9, "BAI 4.728,6 4.296,9 10,0"),
        (3406.3, 3014.1, "BENEFICIO NETO 3.406,3 3.014,1 13,0")], (3.9, 5.4, 8.0, 10.0, 13.0)),
    "1T20": _y("IFI2020046569_3", "Q1 2020 (three months)", "1T 2020", [
        (9425.9, 10138.9, "INGRESOS 9.425,9 10.138,9 (7,0)"), (4544.8, 4323.1, "MARGEN BRUTO 4.544,8 4.323,1 5,1"),
        (1642.6, 1632.2, "EBIT 1.642,6 1.632,2 0,6"), (1968.9, 1335.9, "BAI 1.968,9 1.335,9 47,4"),
        (1257.0, 963.9, "BENEFICIO NETO 1.257,0 963,9 30,4")], (-7.0, 5.1, 0.6, 47.4, 30.4)),
    "1S20": _y("OIR3517", "H1 2020 (six months)", "1S 2020", [
        (16467.4, 18281.0, "INGRESOS 16.467,4 18.281,0 (9,9)"), (8050.3, 8230.0, "MARGEN BRUTO 8.050,3 8.230,0 (-2,2)"),
        (2674.8, 2990.7, "EBIT 2.674,8 2.990,7 (10,6)"), (2771.1, 2378.4, "BAI 2.771,1 2.378,4 16,5"),
        (1844.9, 1644.4, "BENEFICIO NETO 1.844,9 1.644,4 12,2")], (-9.9, -2.2, -10.6, 16.5, 12.2)),
    "9M20": _y("IFI2020108092_3", "9M 2020 (nine months)", "9M 2020", [
        (24248.0, 26457.5, "INGRESOS 24.248,0 26.457,5 (8,4)"), (11841.3, 12086.7, "MARGEN BRUTO 11.841,3 12.086,7 (2,0)"),
        (3987.9, 4488.9, "EBIT / Bº Explotación 3.987,9 4.488,9 (11,2)"), (3842.6, 3699.8, "BAI 3.842,6 3.699,8 3,9"),
        (2681.0, 2560.9, "BENEFICIO NETO 2.681,0 2.560,9 4,7")], (-8.4, -2.0, -11.2, 3.9, 4.7)),
    "12M20": _y("OIR7281", "FY2020 (twelve months)", "2020", [
        (33145.1, 36437.9, "INGRESOS 33.145,1 36.437,9 (9,0)"), (16145.1, 16263.4, "MARGEN BRUTO 16.145,1 16.263,4 (0,7)"),
        (5536.3, 5877.2, "EBIT 5.536,3 5.877,2 (5,8)"), (5033.9, 4728.6, "BAI 5.033,9 4.728,6 6,5"),
        (3610.7, 3466.4, "BENEFICIO NETO 3.610,7 3.466,4 4,2")], (-9.0, -0.7, -5.8, 6.5, 4.2)),
    "1T21": _y("OIR9367", "Q1 2021 (three months)", "1T 2021", [
        (10088.4, 9425.9, "INGRESOS 10.088,4 9.425,9 7,0"), (4604.1, 4544.8, "MARGEN BRUTO 4.604,1 4.544,8 1,3"),
        (1712.7, 1663.5, "EBIT 1.712,7 1.663,5 3,0"), (1443.4, 1968.9, "BAI 1.443,4 1.968,9 (50,7)"),
        (1025.2, 1272.7, "BENEFICIO NETO 1.025,2 1.272,7 (19,5)")], (7.0, 1.3, 3.0, -50.7, -19.5)),
    "1S21": _y("OIR10721", "H1 2021 (six months)", "1S 2021", [
        (18752.2, 16467.4, "INGRESOS 18.752,2 16.467,4 13,9"), (8506.0, 8050.3, "MARGEN BRUTO 8.506,0 8.050,3 5,7"),
        (3241.5, 2695.4, "EBIT 3.241,5 2.695,4 20,3"), (2768.0, 2771.1, "BAI 2.768,0 2.771,1 (,1)"),
        (1531.3, 1876.4, "BENEFICIO NETO 1.531,3 1.876,4 (18,4)")], (13.9, 5.7, 20.3, -0.1, -18.4)),
    "9M21": _y("OIR12384", "9M 2021 (nine months)", "9M 2021", [
        (27999.8, 24248.0, "INGRESOS 27.999,8 24.248,0 15,5"), (12585.9, 11841.3, "MARGEN BRUTO 12.585,9 11.841,3 6,3"),
        (4781.1, 4018.1, "EBIT 4.781,1 4.018,1 19,0"), (4090.0, 3842.6, "BAI 4.090,0 3.842,6 6,4"),
        (2408.2, 2681.0, "BENEFICIO NETO 2.408,2 2.681,0 (10,2)")], (15.5, 6.3, 19.0, 6.4, -10.2)),
})
# 2022-2026 (retro/README.md, "IBE 2022-2026"): the same table; from the Q1 2026 report the statement splits continuing and
# discontinued operations (Mexico, sold 2026-04-24) and the year-ago columns are restated without them; 'np' is the reported net
# profit ('BENEFICIO NETO REPORTADO'), the total the earlier reports print as 'BENEFICIO NETO'
YTD.update({
    "12M21": _y("OIR14208", "FY2021 (twelve months)", "2021", [
        (39113.5, 33145.1, "INGRESOS 39.113,5 33.145,1 18,0"), (17061.7, 16145.1, "MARGEN BRUTO 17.061,7 16.145,1 5,7"), (7342.8, 5564.3, "EBIT 7.342,8 5.564,3 32,0"), (6265.6, 5033.9, "BAI 6.265,6 5.033,9 24,5"), (3884.8, 3610.7, "BENEFICIO NETO 3.884,8 3.610,7 7,6")], (18.0, 5.7, 32.0, 24.5, 7.6)),
    "1T22": _y("OIR15789", "Q1 2022 (three months)", "1T 2022", [
        (12150.0, 10088.4, "INGRESOS 12.150,0 10.088,4 20,4"), (4685.4, 4604.1, "MARGEN BRUTO 4.685,4 4.604,1 1,8"), (1747.1, 1712.7, "EBIT 1.747,1 1.712,7 2,0"), (1563.4, 1443.4, "BAI 1.563,4 1.443,4 8,3"), (1058.3, 1025.2, "BENEFICIO NETO 1.058,3 1.025,2 3,2")], (20.4, 1.8, 2.0, 8.3, 3.2)),
    "1S22": _y("OIR17576", "H1 2022 (six months)", "1S 2022", [
        (24430.0, 18752.2, "INGRESOS 24.430,0 18.752,2 30,3"), (9868.8, 8506.0, "MARGEN BRUTO 9.868,8 8.506,0 16,0"), (3922.3, 3241.5, "EBIT 3.922,3 3.241,5 21,0"), (3167.4, 2768.0, "BENEFICIO ANTES IMPUESTOS 3.167,4 2.768,0 14,4"), (2075.0, 1531.3, "BENEFICIO NETO 2.075,0 1.531,3 35,5")], (30.3, 16.0, 21.0, 14.4, 35.5)),
    "9M22": _y("OIR18844", "9M 2022 (nine months)", "9M 2022", [
        (37903.3, 27999.8, "INGRESOS 37.903,3 27.999,8 35,4"), (14655.9, 12585.9, "MARGEN BRUTO 14.655,9 12.585,9 16,4"), (5663.4, 4781.1, "EBIT 5.663,4 4.781,1 18,5"), (4455.8, 4090.0, "BENEFICIO ANTES IMPUESTOS 4.455,8 4.090,0 8,9"), (3103.6, 2408.2, "BENEFICIO NETO 3.103,6 2.408,2 28,9")], (35.4, 16.4, 18.5, 8.9, 28.9)),
    "12M22": _y("OIR20543", "FY2022 (twelve months)", "2022", [
        (53949.4, 39113.5, "INGRESOS 53.949,4 39.113,5 37,9"), (20199.4, 17061.7, "MARGEN BRUTO 20.199,4 17.061,7 18,4"), (7983.9, 7342.8, "EBIT 7.983,9 7.342,8 8,7"), (6220.9, 6265.6, "BAI 6.220,9 6.265,6 (0,7)"), (4338.6, 3884.8, "BENEFICIO NETO 4.338,6 3.884,8 11,7")], (37.9, 18.4, 8.7, -0.7, 11.7)),
    "1T23": _y("OIR22107", "Q1 2023 (three months)", "1T 2023", [
        (15460.6, 12150.0, "INGRESOS 15.460,6 12.150,0 27,2"), (6708.5, 4685.4, "MARGEN BRUTO 6.708,5 4.685,4 43,2"), (2738.0, 1747.1, "EBIT 2.738,0 1.747,1 56,7"), (2231.3, 1563.4, "BAI 2.231,3 1.563,4 42,7"), (1485.4, 1058.3, "BENEFICIO NETO 1.485,4 1.058,3 40,4")], (27.2, 43.2, 56.7, 42.7, 40.4)),
    "1S23": _y("OIR23857", "H1 2023 (six months)", "1S 2023", [
        (26263.2, 24429.9, "INGRESOS 26.263,2 24.429,9 7,5"), (12123.6, 9868.8, "MARGEN BRUTO 12.123,6 9.868,8 22,8"), (4911.0, 3922.3, "EBIT 4.911,0 3.922,3 25,2"), (3777.7, 3167.4, "BAI 3.777,7 3.167,4 19,3"), (2520.7, 2075.0, "BENEFICIO NETO 2.520,7 2.075,0 21,5")], (7.5, 22.8, 25.2, 19.3, 21.5)),
    "9M23": _y("OIR25038", "9M 2023 (nine months)", "9M 2023", [
        (37193.0, 37903.3, "INGRESOS 37.193,0 37.903,3 (1,9)"), (17199.7, 14655.9, "MARGEN BRUTO 17.199,7 14.655,9 17,4"), (6812.9, 5663.4, "EBIT 6.812,9 5.663,4 20,3"), (5359.6, 4455.8, "BENEFICIO ANTES DE IMPUESTOS 5.359,6 4.455,8 20,3"), (3637.0, 3103.6, "BENEFICIO NETO 3.637,0 3.103,6 17,2")], (-1.9, 17.4, 20.3, 20.3, 17.2)),
    "12M23": _y("OIR26682", "FY2023 (twelve months)", "2023", [
        (49334.9, 53949.4, "INGRESOS 49.334,9 53.949,4 (8,6)"), (23301.5, 20199.4, "MARGEN BRUTO 23.301,5 20.199,4 15,4"), (8973.1, 7983.9, "EBIT 8.973,1 7.983,9 12,4"), (7004.2, 6220.9, "BAI 7.004,2 6.220,9 12,6"), (4802.8, 4338.6, "BENEFICIO NETO 4.802,8 4.338,6 10,7")], (-8.6, 15.4, 12.4, 12.6, 10.7)),
    "1T24": _y("OIR28170", "Q1 2024 (three months)", "1T 2024", [
        (12678.5, 15460.6, "INGRESOS 12.678,5 15.460,6 (18,0)"), (6831.7, 6708.5, "MARGEN BRUTO 6.831,7 6.708,5 1,8"), (4500.6, 2738.0, "EBIT 4.500,6 2.738,0 64,4"), (3981.3, 2231.3, "BAI 3.981,3 2.231,3 78,4"), (2759.7, 1485.4, "BENEFICIO NETO 2.759,7 1.485,4 85,8")], (-18.0, 1.8, 64.4, 78.4, 85.8)),
    "1S24": _y("OIR29838", "H1 2024 (six months)", "1S 2024", [
        (22637.0, 26263.2, "INGRESOS 22.637,0 26.263,2 (13,8)"), (12489.2, 12123.6, "MARGEN BRUTO 12.489,2 12.123,6 3,0"), (6859.2, 4911.0, "EBIT 6.859,2 4.911,0 39,7"), (6012.2, 3777.7, "BAI 6.012,2 3.777,7 59,2"), (4133.9, 2520.7, "BENEFICIO NETO 4.133,9 2.520,7 64,0")], (-13.8, 3.0, 39.7, 59.2, 64.0)),
    "9M24": _y("OIR30982", "9M 2024 (nine months)", "9M 2024", [
        (33116.8, 37193.0, "INGRESOS 33.116,8 37.193,0 (11,0)"), (18045.3, 17199.7, "MARGEN BRUTO 18.045,3 17.199,7 4,9"), (9071.3, 6812.9, "EBIT 9.071,3 6.812,9 33,1"), (7899.5, 5359.6, "BAI 7.899,5 5.359,6 47,4"), (5470.7, 3637.0, "BENEFICIO NETO 5.470,7 3.637,0 50,4")], (-11.0, 4.9, 33.1, 47.4, 50.4)),
    "12M24": _y("OIR32900", "FY2024 (twelve months)", "2024", [
        (44739.3, 49334.9, "INGRESOS 44.739,3 49.334,9 (9,3)"), (23876.1, 23301.5, "MARGEN BRUTO 23.876,1 23.301,5 2,5"), (9729.1, 8973.1, "EBIT 9.729,1 8.973,1 8,4"), (8098.1, 7004.2, "BAI 8.098,1 7.004,2 15,6"), (5611.9, 4802.8, "BENEFICIO NETO 5.611,9 4.802,8 16,8")], (-9.3, 2.5, 8.4, 15.6, 16.8)),
    "1T25": _y("OIR34407", "Q1 2025 (three months)", "1T 2025", [
        (12864.7, 12678.5, "INGRESOS 12.864,7 12.678,5 1,5"), (7201.7, 6831.7, "MARGEN BRUTO 7.201,7 6.831,7 5,4"), (3256.1, 4500.6, "EBIT 3.256,1 4.500,6 (27,7)"), (2783.9, 3981.3, "BAI 2.783,9 3.981,3 (30,1)"), (2004.4, 2759.7, "BENEFICIO NETO 2.004,4 2.759,7 (27,4)")], (1.5, 5.4, -27.7, -30.1, -27.4)),
    "1S25": _y("OIR35954", "H1 2025 (six months)", "1S 2025", [
        (22743.1, 22637.0, "INGRESOS 22.743,1 22.637,0 0,5"), (12692.6, 12489.2, "MARGEN BRUTO 12.692,6 12.489,2 1,6"), (5466.7, 6859.2, "EBIT 5.466,7 6.859,2 (20,3)"), (4842.3, 6012.2, "BAI 4.842,3 6.012,2 (19,5)"), (3562.2, 4133.9, "BENEFICIO NETO 3.562,2 4.133,9 (13,8)")], (0.5, 1.6, -20.3, -19.5, -13.8)),
    "9M25": _y("OIR37363", "9M 2025 (nine months)", "9M 2025", [
        (33863.2, 33116.8, "INGRESOS 33.863,2 33.116,8 2,3"), (18406.6, 18045.3, "MARGEN BRUTO 18.406,6 18.045,3 2,0"), (8166.5, 9071.3, "EBIT 8.166,5 9.071,3 (10,0)"), (6974.7, 7899.5, "BAI 6.974,7 7.899,5 (11,7)"), (5307.0, 5470.7, "BENEFICIO NETO 5.307,0 5.470,7 (3,0)")], (2.3, 2.0, -10.0, -11.7, -3.0)),
    "12M25": _y("OIR39086", "FY2025 (twelve months)", "2025", [
        (45546.8, 44739.3, "INGRESOS 45.546,8 44.739,3 1,8"), (24828.7, 23876.1, "MARGEN BRUTO 24.828,7 23.876,1 4,0"), (10276.4, 9729.1, "EBIT 10.276,4 9.729,1 5,6"), (8491.9, 8098.1, "BAI 8.491,9 8.098,1 4,9"), (6285.0, 5611.9, "BENEFICIO NETO 6.285,0 5.611,9 12,0")], (1.8, 4.0, 5.6, 4.9, 12.0)),
    "1T26": _y("OIR40512", "Q1 2026 (three months)", "1T 2026", [
        (12017.6, 12582.9, "INGRESOS 12.017,6 12.582,9 (4,5)"), (6429.3, 7022.0, "MARGEN BRUTO 6.429,3 7.022,0 (8,4)"), (2591.4, 3145.2, "EBIT 2.591,4 3.145,2 (17,6)"), (2126.6, 2677.9, "BAI 2.126,6 2.677,9 (20,6)"), (1711.3, 2004.3, "BENEFICIO NETO REPORTADO 1.711,3 2.004,3 (14,6)")], (-4.5, -8.4, -17.6, -20.6, -14.6)),
    "1S26": _y("OIR41998", "H1 2026 (six months)", "1S 2026", [
        (22469.1, 22100.5, "INGRESOS 22.469,1 22.100,5 1,7"), (12256.7, 12352.9, "MARGEN BRUTO 12.256,7 12.352,9 (0,8)"), (5225.6, 5261.0, "EBIT 5.225,6 5.261,0 (0,7)"), (4167.3, 4704.3, "BAI 4.167,3 4.704,3 (11,4)"), (4336.4, 3562.2, "Beneficio neto reportado 4.336,4 3.562,2 21,7")], (1.7, -0.8, -0.7, -11.4, 21.7)),
    "9M26": _y("OIR43241", "9M 2026 (nine months)", "9M 2026", [
        (34405.0, 32400.5, "INGRESOS 34.405,0 32.400,5 6,2"), (18031.3, 17823.9, "MARGEN BRUTO 18.031,3 17.823,9 1,2"), (7645.1, 7783.1, "EBIT 7.645,1 7.783,1 (1,8)"), (6022.5, 6685.8, "BAI 6.022,5 6.685,8 (9,9)"), (5816.1, 5307.0, "Beneficio neto reportado 5.816,1 5.307,0 9,6")], (6.2, 1.2, -1.8, -9.9, 9.6)),
})
KEYS = ("rev", "gm", "ebit", "pbt", "np")
# (2018-2021) the Q1 2021 report's BAI row prints (50,7) beside 1.443,4 and 1.968,9 (-26,7%): the figures are what the quarter reads
# (the row's own income statement arithmetic: EBIT, financial and other results), the printed rate is not used
MISPRINTED_RATE = {("1T21", "pbt"): "BAI 1.443,4 1.968,9 (50,7): -26,7% on the printed figures"}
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
    # 2018-2021
    ("Q4 2017", 2017, 4, "12M17", "9M17", "IB90"),
    ("Q1 2018", 2018, 1, "1T18", None, "IB95"),
    ("Q2 2018", 2018, 2, "1S18", "1T18", "IB97"),
    ("Q3 2018", 2018, 3, "9M18", "1S18", "IB98"),
    ("Q4 2018", 2018, 4, "12M18", "9M18", "IB99"),
    ("Q1 2019", 2019, 1, "1T19", None, "IB104"),
    ("Q2 2019", 2019, 2, "1S19", "1T19", "IB105"),
    ("Q3 2019", 2019, 3, "9M19", "1S19", "IB106"),
    ("Q4 2019", 2019, 4, "12M19", "9M19", "IB107"),
    ("Q1 2020", 2020, 1, "1T20", None, "IB111"),
    ("Q2 2020", 2020, 2, "1S20", "1T20", "IB112"),
    ("Q3 2020", 2020, 3, "9M20", "1S20", "IB113"),
    ("Q4 2020", 2020, 4, "12M20", "9M20", "IB114"),
    ("Q1 2021", 2021, 1, "1T21", None, "IB117"),
    ("Q2 2021", 2021, 2, "1S21", "1T21", "IB118"),
    ("Q3 2021", 2021, 3, "9M21", "1S21", "IB119"),
]
# 2022-2026
PRINTS += [
    ("Q4 2021", 2021, 4, "12M21", "9M21", "IB125"),
    ("Q1 2022", 2022, 1, "1T22", None, "IB128"),
    ("Q2 2022", 2022, 2, "1S22", "1T22", "IB129"),
    ("Q3 2022", 2022, 3, "9M22", "1S22", "IB130"),
    ("Q4 2022", 2022, 4, "12M22", "9M22", "IB131"),
    ("Q1 2023", 2023, 1, "1T23", None, "IB134"),
    ("Q2 2023", 2023, 2, "1S23", "1T23", "IB135"),
    ("Q3 2023", 2023, 3, "9M23", "1S23", "IB137"),
    ("Q4 2023", 2023, 4, "12M23", "9M23", "IB139"),
    ("Q1 2024", 2024, 1, "1T24", None, "IB142"),
    ("Q2 2024", 2024, 2, "1S24", "1T24", "IB144"),
    ("Q3 2024", 2024, 3, "9M24", "1S24", "IB146"),
    ("Q4 2024", 2024, 4, "12M24", "9M24", "IB148"),
    ("Q1 2025", 2025, 1, "1T25", None, "IB151"),
    ("Q2 2025", 2025, 2, "1S25", "1T25", "IB152"),
    ("Q3 2025", 2025, 3, "9M25", "1S25", "IB154"),
    ("Q4 2025", 2025, 4, "12M25", "9M25", "IB156"),
    ("Q1 2026", 2026, 1, "1T26", None, "IB159"),
    ("Q2 2026", 2026, 2, "1S26", "1T26", "IB161"),
    ("Q3 2026", 2026, 3, "9M26", "1S26", "IB163"),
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
# 2018-2021 (retro/README.md, "IBE 2018-2021"): from the FY2017 accounts the statement splits continuing and discontinued operations
# (the discontinued businesses' results on one line) and prints EPS from continuing operations (basic) and the discontinued per-share
# loss, never a total EPS; 'np' is the continuing net profit attributable to the parent as the EPS note states it (from FY2020 after
# the perpetual subordinated bonds' accrued interest, 'Beneficio neto ajustado'), checked against the statement's attributable total
# ('np_total') with the discontinued result ('disc') and the bonds' interest ('coupons'); the FY2020 accounts (ESEF) print millions,
# stored here in thousands
ANNUAL.update({
    "IB94": {"years": (2017, 2016),
             "rev": ("Importe neto de la cifra de negocios 35 31.263.262 28.759.148", (31263262, 28759148)),
             "proc": ("Aprovisionamientos 37 (17.899.454) (15.823.727)", (17899454, 15823727)),
             "gm": ("MARGEN BRUTO 13.363.808 12.935.421", (13363808, 12935421)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 2.712.631 4.685.853", (2712631, 4685853)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 2.025.850 3.878.662", (2025850, 3878662)),
             "tax": ("Impuesto sobre sociedades 30 1.397.127 (935.157)", (-1397127, 935157)),
             "np": ("Benefico neto procedente de actividades continuadas (miles de euros) 3.057.005 2.805.646", (3057005, 2805646)),
             "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 54 0,478 0,423 PROCEDENTE DE ACTIVIDADES CONTINUADAS", (0.478, 0.423)),
             "shares": ("Número medio de acciones en circulación 6.399.797.609 6.625.942.701", (6399797609, 6625942701)),
             "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 2.803.994 2.704.983", (2803994, 2704983)),
             "disc": ("Resultado neto procedente de actividades discontinuadas (miles de euros) (253.011) (100.663)", (-253011, -100663)),
             "bonus": "De acuerdo a lo establecido en la NIC 33: “Ganancias por acción”, estas ampliaciones"},
    "IB103": {"years": (2018, 2017),
              "rev": ("Importe neto de la cifra de negocios 35 35.075.873 31.263.262", (35075873, 31263262)),
              "proc": ("Aprovisionamientos 36 (19.640.736) (17.899.454)", (19640736, 17899454)),
              "gm": ("MARGEN BRUTO 15.435.137 13.363.808", (15435137, 13363808)),
              "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 5.439.373 2.712.631", (5439373, 2712631)),
              "pbt": ("BENEFICIO ANTES DE IMPUESTOS 4.348.034 2.025.850", (4348034, 2025850)),
              "tax": ("Impuesto sobre sociedades 31 (959.499) 1.397.127", (959499, -1397127)),
              "np": ("Beneficio neto procedente de actividades continuadas de la Sociedad 3.065.220 3.057.005 dominante (*) (miles de euros)", (3065220, 3057005)),
              "eps": ("BENEFICIO BÁSICO Y DILUIDO POR ACCIÓN EN EUROS 53 0,475 0,458 PROCEDENTE DE ACTIVIDADES CONTINUADAS", (0.475, 0.458)),
              "shares": ("Número medio de acciones en circulación 6.457.566.964 6.680.254.609", (6457566964, 6680254609)),
              "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 3.014.052 2.803.994", (3014052, 2803994)),
              "disc": ("Resultado neto procedente de actividades discontinuadas (miles de euros) (51.168) (253.011)", (-51168, -253011)),
              "bonus": "De acuerdo con lo establecido en la NIC 33: “Ganancias por acción”, estas ampliaciones"},
    "IB110": {"years": (2019, 2018),
              "rev": ("Importe neto de la cifra de negocios 36 36.437.908 35.075.873", (36437908, 35075873)),
              "proc": ("Aprovisionamientos 37 (20.174.529) (19.640.736)", (20174529, 19640736)),
              "gm": ("MARGEN BRUTO 16.263.379 15.435.137", (16263379, 15435137)),
              "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 5.877.221 5.439.373", (5877221, 5439373)),
              "pbt": ("BENEFICIO ANTES DE IMPUESTOS 4.793.927 4.348.034", (4793927, 4348034)),
              "tax": ("Impuesto sobre sociedades 33 (914.016) (959.499)", (914016, 959499)),
              "np": ("Beneficio neto procedente de actividades continuadas 3.471.665 3.471.608 3.065.220 3.064.927 de la Sociedad dominante (*) (miles de euros)", (3471665, 3065220)),
              "eps": ("BENEFICIO BÁSICO POR ACCIÓN EN EUROS PROCEDENTE DE 53 0,534 0,455 ACTIVIDADES CONTINUADAS", (0.534, 0.455)),
              "shares": ("Número medio de acciones en circulación 6.496.010.261 6.513.568.155 6.739.846.883 6.743.965.611", (6496010261, 6739846883)),
              "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 3.406.311 3.014.052", (3406311, 3014052)),
              "disc": ("Resultado neto procedente de actividades (65.354) (65.354) (51.167) (51.167) discontinuadas (miles de euros)", (-65354, -51167)),
              "diluted": "BENEFICIO DILUIDO POR ACCIÓN EN EUROS PROCEDENTE DE 53 0,533 0,454 ACTIVIDADES CONTINUADAS"},
    "IB116": {"years": (2020, 2019), "unit": "millions",
              "rev": ("Importe neto de la cifra de negocios 38 33.145 36.438", (33145000, 36438000)),
              "proc": ("Aprovisionamientos 39 (17.000) (20.175)", (17000000, 20175000)),
              "gm": ("MARGEN BRUTO 16.145 16.263", (16145000, 16263000)),
              "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 5.536 5.877", (5536000, 5877000)),
              "pbt": ("BENEFICIO ANTES DE IMPUESTOS 5.053 4.794", (5053000, 4794000)),
              "tax": ("Impuesto sobre sociedades 35 (1.083) (914)", (1083000, 914000)),
              "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 3.555 3.555 3.472 3.472", (3555000, 3472000)),
              "eps": ("BENEFICIO BÁSICO POR ACCIÓN EN EUROS PROCEDENTE DE ACTIVIDADES CONTINUADAS 55 0,552 0,520", (0.552, 0.52)),
              "shares": ("Número medio de acciones en circulación 6.437.104.371 6.448.208.623 6.674.166.261 6.691.724.155", (6437104371, 6674166261)),
              "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 3.611 3.466", (3611000, 3466000)),
              "disc": ("Resultado neto procedente de actividades discontinuadas (millones de euros) (18) (18) (66) (66)", (-18000, -66000)),
              "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (74) (74) (60) (60)", (74000, 60000))},
})
# 2022-2026 (retro/README.md, "IBE 2022-2026"): the FY2021-FY2025 accounts (ESEF, millions, stored in thousands), the same
# encoding as the FY2020 accounts; the FY2025 accounts restate 2024 with the Mexican business discontinued ('Reexpresado (Nota 2.c)')
ANNUAL.update({
    "IB127": {"years": (2021, 2020), "unit": "millions",
             "rev": ("Importe neto de la cifra de negocios 37 39.114 33.145", (39114000, 33145000)),
             "proc": ("Aprovisionamientos 38 (22.052) (17.000)", (22052000, 17000000)),
             "gm": ("MARGEN BRUTO 17.062 16.145", (17062000, 16145000)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 7.343 5.564", (7343000, 5564000)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 6.301 5.053", (6301000, 5053000)),
             "tax": ("Impuesto sobre sociedades 34 (1.914) (1.083)", (1914000, 1083000)),
             "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 3.765 3.764 3.555 3.555", (3765000, 3555000)),
             "eps": ("BENEFICIO BÁSICO POR ACCIÓN EN EUROS PROCEDENTE DE ACTIVIDADES CONTINUADAS 52 0,585 0,536", (0.585, 0.536)),
             "shares": ("Número medio de acciones en circulación 6.439.532.098 6.452.373.306 6.634.667.371 6.645.771.623", (6439532098, 6634667371)),
             "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 3.885 3.611", (3885000, 3611000)),
             "disc": ("Resultado neto procedente de actividades discontinuadas (millones de euros) (35) (35) (18) (18)", (-35000, -18000)),
             "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (Nota 21) (155) (155) (74) (74)", (155000, 74000))},
    "IB133": {"years": (2022, 2021), "unit": "millions",
             "rev": ("Importe neto de la cifra de negocios 37 53.949 39.114", (53949000, 39114000)),
             "proc": ("Aprovisionamientos 38 (33.750) (22.052)", (33750000, 22052000)),
             "gm": ("MARGEN BRUTO 20.199 17.062", (20199000, 17062000)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 7.984 7.343", (7984000, 7343000)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 6.292 6.301", (6292000, 6301000)),
             "tax": ("Impuesto sobre sociedades 34 (1.161) (1.914)", (1161000, 1914000)),
             "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 4.241 4.242 3.765 3.764", (4241000, 3765000)),
             "eps": ("BENEFICIO BÁSICO POR ACCIÓN EN EUROS PROCEDENTE DE ACTIVIDADES CONTINUADAS 52 0,655 0,567", (0.655, 0.567)),
             "shares": ("Número medio de acciones en circulación 6.472.869.744 6.487.178.318 6.645.896.098 6.658.737.306", (6472869744, 6645896098)),
             "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 4.339 3.885", (4339000, 3885000)),
             "disc": ("Resultado neto procedente de actividades discontinuadas (millones de euros) (71) (71) (35) (35)", (-71000, -35000)),
             "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (Nota 21) (169) (169) (155) (155)", (169000, 155000))},
    "IB141": {"years": (2023, 2022), "unit": "millions",
             "rev": ("Importe neto de la cifra de negocios 38 49.335 53.949", (49335000, 53949000)),
             "proc": ("Aprovisionamientos 39 (26.033) (33.750)", (26033000, 33750000)),
             "gm": ("MARGEN BRUTO 23.302 20.199", (23302000, 20199000)),
             "ebit": ("BENEFICIO DE EXPLOTACIÓN - EBIT 8.973 7.984", (8973000, 7984000)),
             "pbt": ("BENEFICIO ANTES DE IMPUESTOS 7.025 6.292", (7025000, 6292000)),
             "tax": ("Impuesto sobre sociedades 35 (1.610) (1.161)", (1610000, 1161000)),
             "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 4.621 4.621 4.241 4.242", (4621000, 4241000)),
             "eps": ("BENEFICIO BÁSICO POR ACCIÓN EN EUROS PROCEDENTE DE ACTIVIDADES CONTINUADAS 53 0,718 0,637", (0.718, 0.637)),
             "shares": ("Número medio de acciones en circulación 6.431.576.450 6.448.090.485 6.657.792.549 6.672.101.123", (6431576450, 6657792549)),
             "np_total": ("BENEFICIO NETO ATRIBUIDO A LA SOCIEDAD DOMINANTE 4.803 4.339", (4803000, 4339000)),
             "disc": ("Resultado neto procedente de actividades discontinuadas (millones de euros) (21) (21) (71) (71)", (-21000, -71000)),
             "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (Nota 22) (203) (203) (169) (169)", (203000, 169000))},
    "IB150": {"years": (2024, 2023), "unit": "millions",
             "rev": ("Importe neto de la cifra de negocios 38 44.739 49.335", (44739000, 49335000)),
             "proc": ("Aprovisionamientos 39 (20.863) (26.033)", (20863000, 26033000)),
             "gm": ("Margen bruto sin dato 23.876 23.302", (23876000, 23302000)),
             "ebit": ("Beneficio de explotación - EBIT sin dato 9.729 8.973", (9729000, 8973000)),
             "pbt": ("Beneficio antes de impuestos sin dato 8.117 7.025", (8117000, 7025000)),
             "tax": ("Impuesto sobre sociedades 35 (2.150) (1.610)", (2150000, 1610000)),
             "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 5.412 5.412 4.621 4.621", (5412000, 4621000)),
             "eps": ("Beneficio básico por acción en euros procedente de actividades continuadas 53 0,840 0,697", (0.84, 0.697)),
             "shares": ("Número medio de acciones en circulación 6.440.265.033 6.456.292.802 6.632.137.450 6.648.651.485", (6440265033, 6632137450)),
             "np_total": ("Beneficio neto atribuido a la sociedad dominante sin dato 5.612 4.803", (5612000, 4803000)),
             "disc": ("Resultado neto procedente de actividades discontinuadas (millones de euros) (19) (19) (21) (21)", (-19000, -21000)),
             "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (Nota 22) (219) (219) (203) (203)", (219000, 203000))},
    "IB158": {"years": (2025, 2024), "unit": "millions",
             "rev": ("Importe neto de la cifra de negocios 38 44.076 42.988", (44076000, 42988000)),
             "proc": ("Aprovisionamientos 39 (20.028) (19.777)", (20028000, 19777000)),
             "gm": ("Margen bruto sin dato 24.048 23.211", (24048000, 23211000)),
             "ebit": ("Beneficio de explotación - EBIT sin dato 9.755 7.639", (9755000, 7639000)),
             "pbt": ("Beneficio antes de impuestos sin dato 8.097 5.812", (8097000, 5812000)),
             "tax": ("Impuesto sobre sociedades 35 (1.671) (1.343)", (1671000, 1343000)),
             "np": ("Beneficio neto ajustado procedente de actividades continuadas (millones de euros) 5.691 5.691 3.914 3.914", (5691000, 3914000)),
             "eps": ("Beneficio básico por acción en euros procedente de actividades continuadas 53 0,845 0,59", (0.845, 0.59)),
             "shares": ("Número medio de acciones en circulación 6.733.657.443 6.747.391.353 6.626.984.808 6.643.012.577", (6733657443, 6626984808)),
             "np_total": ("Beneficio neto atribuido a la sociedad dominante sin dato 6.285 5.612", (6285000, 5612000)),
             "disc": ("Beneficio neto procedente de actividades discontinuadas (millones de euros) 364 364 1.479 1.479", (364000, 1479000)),
             "coupons": ("Intereses devengados por las obligaciones perpetuas subordinadas (millones de euros) (Nota 22) (230) (230) (219) (219)", (230000, 219000))},
})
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
        "IB84": ("BENEFICIO NETO DEL EJERCICIO 2.842.842 2.459.529", (2842842, 2459529)),
        # 2018-2021: the year's net result from continuing operations (profit before tax less tax)
        "IB94": ("BENEFICIO NETO DEL EJERCICIO PROCEDENTE DE OPERACIONES 3.422.977 2.943.505 CONTINUADAS", (3422977, 2943505)),
        "IB103": ("RESULTADO NETO DEL EJERCICIO PROCEDENTE DE 3.388.535 3.422.977 OPERACIONES CONTINUADAS", (3388535, 3422977)),
        "IB110": ("RESULTADO NETO DEL EJERCICIO PROCEDENTE DE 3.879.911 3.388.535 OPERACIONES CONTINUADAS", (3879911, 3388535)),
        "IB116": ("RESULTADO NETO DEL EJERCICIO PROCEDENTE DE OPERACIONES CONTINUADAS 3.970 3.880", (3970000, 3880000)),
        # 2022-2026: the same
        "IB127": ("BENEFICIO NETO DEL EJERCICIO PROCEDENTE DE ACTIVIDADES CONTINUADAS 4.387 3.970", (4387000, 3970000)),
        "IB133": ("BENEFICIO NETO DEL EJERCICIO PROCEDENTE DE ACTIVIDADES CONTINUADAS 5.131 4.387", (5131000, 4387000)),
        "IB141": ("BENEFICIO NETO DEL EJERCICIO PROCEDENTE DE ACTIVIDADES CONTINUADAS 5.415 5.131", (5415000, 5131000)),
        "IB150": ("Beneficio neto del ejercicio procedente de actividades continuadas sin dato 5.967 5.415", (5967000, 5415000)),
        "IB158": ("Beneficio neto del ejercicio procedente de actividades continuadas 6.426 4.469", (6426000, 4469000))}
# a year two accounts report differently, as published (each year is read from the latest accounts that report it): the FY2010
# accounts restate 2009's revenue and procurements ('Reexpresado Nota 2.a y 2.c'); the gross margin and every line below it agree
# (2014-2017) the FY2013 accounts restate 2012 for the revised IAS 19 ('Notas 2.a y 2.c'): profit before tax, tax and net profit;
# the FY2014 accounts restate 2013 for IFRS 11 ('Nota 2.a'): revenue, procurements, the gross margin, operating profit, profit
# before tax and tax (net profit unchanged)
RESTATED = {(2009, "IB24", "IB30"): ("rev", "proc"), (2012, "IB46", "IB57"): ("pbt", "tax", "np"),
            (2013, "IB57", "IB64"): ("rev", "proc", "gm", "ebit", "pbt", "tax")}
# (2018-2021) the FY2017 accounts restate 2016 with the discontinued operations out ('Re-expresado (Nota 2.c)'): every line, and the
# net profit compared is continuing; the FY2020 accounts print millions, so 2019 agrees with the FY2019 accounts to the rounding
RESTATED[(2016, "IB84", "IB94")] = ("rev", "proc", "gm", "ebit", "pbt", "tax", "np")
ROUNDED = {"IB116"}
# (2022-2026) every accounts from FY2021 print millions; the FY2021 accounts restate 2020's EBIT (the new income statement format,
# 'Reexpresado (Nota 2.c)'); the FY2025 accounts restate 2024 with the Mexican business discontinued: every line
ROUNDED |= {"IB127", "IB133", "IB141", "IB150", "IB158"}
RESTATED[(2020, "IB116", "IB127")] = ("ebit",)
RESTATED[(2024, "IB150", "IB158")] = ("rev", "proc", "gm", "ebit", "pbt", "tax", "np")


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
        for k in ("np_total", "disc", "coupons"):   # (2018-2021) continuing and discontinued operations
            if k in a:
                need(dirn, f, a[k][0])
        y0, y1 = a["years"]
        v = {k: list(a[k][1]) for k in ("rev", "proc", "gm", "ebit", "pbt", "tax", "np", "eps", "shares")}
        if "np_total" in a:
            for i in (0, 1):
                tot = v["np"][i] + a["disc"][1][i] + (a["coupons"][1][i] if "coupons" in a else 0)
                assert abs(tot - a["np_total"][1][i]) <= 1, (sid, i, "continuing plus discontinued (and the bonds' interest) must equal the attributable total")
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
                        ("IB64", "IB74", 2014), ("IB74", "IB84", 2015),
                        ("IB84", "IB94", 2016), ("IB94", "IB103", 2017), ("IB103", "IB110", 2018), ("IB110", "IB116", 2019),
                        ("IB116", "IB127", 2020), ("IB127", "IB133", 2021), ("IB133", "IB141", 2022), ("IB141", "IB150", 2023),
                        ("IB150", "IB158", 2024)):
        for k in ("rev", "gm", "ebit", "pbt", "np"):
            if k in RESTATED.get((y, s0, s1), ()):
                assert out[s0][y][k] != out[s1][y][k], (y, k, s0, s1, "a recorded restatement")
                continue
            if s1 in ROUNDED:
                assert abs(out[s0][y][k] - out[s1][y][k]) <= 500, (y, k, s0, s1, "millions")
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
            if (k, key) in MISPRINTED_RATE:   # (2018-2021) a rate the document misprints: the figures stand, the rate is not used
                assert abs(growth(prior, cur) - y["pct"][key]) > 1, (k, key, "a recorded misprint")
                continue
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
    # 2018-2021 (retro/README.md, "IBE 2018-2021"): four more vintages, the consolidated statements of the FY2017-FY2020 accounts; from
    # the FY2017 accounts EPS is from continuing operations (basic), as each accounts print it (2016 as the FY2017 accounts restate it,
    # the discontinued operations out; 2017 and 2018 as the next accounts restate their EPS for the scrip issues under IAS 33; 2019 as
    # the FY2020 accounts restate it for the scrip issues and the perpetual bonds' interest); the years to 2015 as first published,
    # when the group reported no discontinued operation; the ten fiscal years to the latest one
    cont = ("IFRS earnings per share from continuing operations (basic), each year from the latest accounts that report it (from 2016, "
            "as the FY2017 and later accounts present the discontinued operations apart; the years to 2015 as first published, when the "
            "group reported none); the ten fiscal years to the latest one")
    V17 = vint("IB94", [2016, 2017], [(2008, "IB24"), (2009, "IB30"), (2010, "IB39"), (2011, "IB46"), (2012, "IB57"), (2013, "IB64"),
                                      (2014, "IB74"), (2015, "IB84")], basis=cont)
    V18 = vint("IB103", [2017, 2018], [(2009, "IB30"), (2010, "IB39"), (2011, "IB46"), (2012, "IB57"), (2013, "IB64"), (2014, "IB74"),
                                       (2015, "IB84"), (2016, "IB94")], basis=cont)
    V19 = vint("IB110", [2018, 2019], [(2010, "IB39"), (2011, "IB46"), (2012, "IB57"), (2013, "IB64"), (2014, "IB74"), (2015, "IB84"),
                                       (2016, "IB94"), (2017, "IB103")], basis=cont)
    V20 = vint("IB116", [2019, 2020], [(2011, "IB46"), (2012, "IB57"), (2013, "IB64"), (2014, "IB74"), (2015, "IB84"), (2016, "IB94"),
                                       (2017, "IB103"), (2018, "IB110")], basis=cont)
    for v_ in (V17, V18, V19, V20):
        assert len(v_["eps_normalized"]) == 10, (v_["source"], "ten fiscal years")
    vintages += [V17, V18, V19, V20]
    # 2022-2026 (retro/README.md, "IBE 2022-2026"): five more vintages, the consolidated statements of the FY2021-FY2025 accounts (ESEF),
    # each year from the latest accounts that report it (2020's EPS as the FY2021 accounts restate it; 2021-2023 as the next accounts
    # restate their EPS for the scrip issues under IAS 33; 2024 as the FY2025 accounts restate it with the Mexican business
    # discontinued), EPS from continuing operations as from 2016; the ten fiscal years to the latest one
    V21 = vint("IB127", [2020, 2021], [(2012, "IB57"), (2013, "IB64"), (2014, "IB74"), (2015, "IB84"), (2016, "IB94"), (2017, "IB103"),
                                       (2018, "IB110"), (2019, "IB116")], basis=cont)
    V22 = vint("IB133", [2021, 2022], [(2013, "IB64"), (2014, "IB74"), (2015, "IB84"), (2016, "IB94"), (2017, "IB103"), (2018, "IB110"),
                                       (2019, "IB116"), (2020, "IB127")], basis=cont)
    V23 = vint("IB141", [2022, 2023], [(2014, "IB74"), (2015, "IB84"), (2016, "IB94"), (2017, "IB103"), (2018, "IB110"), (2019, "IB116"),
                                       (2020, "IB127"), (2021, "IB133")], basis=cont)
    V24 = vint("IB150", [2023, 2024], [(2015, "IB84"), (2016, "IB94"), (2017, "IB103"), (2018, "IB110"), (2019, "IB116"), (2020, "IB127"),
                                       (2021, "IB133"), (2022, "IB141")], basis=cont)
    V25 = vint("IB158", [2024, 2025], [(2016, "IB94"), (2017, "IB103"), (2018, "IB110"), (2019, "IB116"), (2020, "IB127"), (2021, "IB133"),
                                       (2022, "IB141"), (2023, "IB150")], basis=cont)
    for v_ in (V21, V22, V23, V24, V25):
        assert len(v_["eps_normalized"]) == 10, (v_["source"], "ten fiscal years")
    vintages += [V21, V22, V23, V24, V25]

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

    # 2018-2021: the Q4 reports of 2017-2020 print the year's EPS on the year-end share count (net profit attributable, total), which
    # extends the history until the accounts; from the FY2019 report the per-share row prints the figures before the share counts
    for quarter, sid, fy, needle, eps_, shares_, ytdk in (
            ("Q4 2017", "IB90", 2017, "Beneficio por acción (6.362.079.000 acc. a 31/12/2016 y 6.317.515.000 acc. a 31/12/2017) € 0,44 0,43", 0.44, 6317.515, "12M17"),
            ("Q4 2018", "IB99", 2018, "Beneficio por acción (6.397.629.000 acc. a 31/12/2018 y 6.317.515.000 acc. a 31/12/2017) € 0,47 0,44", 0.47, 6397.629, "12M18"),
            ("Q4 2019", "IB107", 2019, "Beneficio por acción € 0,54 0,47 (6.362.072.000 acc. a 31/12/2019 y 6.397.629.000 acc. a 31/12/2018)", 0.54, 6362.072, "12M19"),
            ("Q4 2020", "IB114", 2020, "Beneficio por acción € 0,55 0,53 (6.350.061.000 acc. a 31/12/2020 y 6.362.072.000 acc. a 31/12/2019)", 0.55, 6350.061, "12M20")):
        need(dirn, SRC[sid]["file"], needle, es(eps_, 2))
        pq = [p for p in prints if p["quarter"] == quarter][0]
        y_ = YTD[ytdk]
        lab = needle
        pq["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_, "revenue_eur_b": round(y_["rev"][0][0] / 1000, 4),
                           "diluted_shares_m": shares_, "sales_growth": y_["pct"]["rev"], "net_profit_m": y_["np"][0][0],
                           "normalization_note": (f"FY{fy} EPS €{eps_:.2f} from the Q4 {fy} report ({sid}), '{lab}': net profit over the "
                                                  f"year-end share count ({shares_:,.3f}M), as the report prints it, until the FY{fy} "
                                                  "accounts' weighted-average figure from continuing operations")}
    # 2022-2026: the Q4 reports of 2021-2025 print the year's EPS on the year-end share count, which extends the history until the
    # accounts (the same encoding; each accounts came two or three trading days after the report)
    for quarter, sid, fy, needle, eps_, shares_, ytdk in (
            ("Q4 2021", "IB125", 2021, "Beneficio por acción € 0,584 0,552 (6.366.088.000 acc. a 31/12/2021 y 6.350.061.000 acc. a 31/12/2021)", 0.584, 6366.088, "12M21"),
            ("Q4 2022", "IB131", 2022, "Beneficio por acción € 0,652 0,584 (6.362.094.000 acc. a 31/12/2022 y 6.366.088.000 acc. a 31/12/2021)", 0.652, 6362.094, "12M22"),
            ("Q4 2023", "IB139", 2023, "Beneficio por acción € 0,719 0,652 (6.350.278.000 acc. a 31/12/2023 y 6.362.094.000 acc. a 31/12/2022)", 0.719, 6350.278, "12M23"),
            ("Q4 2024", "IB148", 2024, "Beneficio por acción € 0,841 0,719 (6.364.251.000 acc. a 31/12/2024 y 6.350.278.000 acc. a 31/12/2023)", 0.841, 6364.251, "12M24"),
            ("Q4 2025", "IB156", 2025, "Beneficio por acción € 0,925 0,841 (6.681.227.377 acc. a 31.12.2025 y 6.364.251.000 acc. a 31.12.2024)", 0.925, 6681.227377, "12M25")):
        need(dirn, SRC[sid]["file"], needle, es(eps_, 3))
        pq = [p for p in prints if p["quarter"] == quarter][0]
        y_ = YTD[ytdk]
        pq["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_, "revenue_eur_b": round(y_["rev"][0][0] / 1000, 4),
                           "diluted_shares_m": shares_, "sales_growth": y_["pct"]["rev"], "net_profit_m": y_["np"][0][0],
                           "normalization_note": (f"FY{fy} EPS €{eps_:.3f} from the Q4 {fy} report ({sid}), '{needle}': net profit over the "
                                                  f"year-end share count ({shares_:,.3f}M), as the report prints it, until the FY{fy} "
                                                  "accounts' weighted-average figure from continuing operations")}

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
    # 2017-2020 (2018-2021 batch): the shareholder remuneration charged to the year, as the year's results presentation states it
    need(dirn, "261773", "Propuesta incremento de Remuneración al Accionista hasta 0,32 Eur/acción")
    need(dirn, "261773", "2017 0,140 Eur/acción2")
    need(dirn, "274932", "Propuesta de remuneración complementaria de 0,2 EUR/acción, pagadero en Julio, para alcanzar una remuneración total de 0,351 EUR/acción")
    need(dirn, "OIR317", "Remuneración complementaria propuesta de 0,232 EUR/acción, para alcanzar un total de 0,40 EUR/acción")
    need(dirn, "OIR7280", "Remuneración Total al Accionista 2020 0,42 EUR/acción")
    dividends += [
        {"year": 2017, "annual": 0.32, "published": sources["IB91"]["published"], "source": "IB91",
         "note": ("2017: a proposed remuneration 'hasta 0,32 Eur/acción' (0,140 paid in January 2018 through the scrip issue, plus 0,180 "
                  "payable in July 2018, subject to the general meeting)")},
        {"year": 2018, "annual": 0.351, "published": sources["IB100"]["published"], "source": "IB100",
         "note": ("2018: 'una remuneración total de 0,351 EUR/acción' (0,151 paid on 5 February 2019 through 'Iberdrola Retribución "
                  "Flexible', plus a proposed complementary 0,2 payable in July 2019)")},
        {"year": 2019, "annual": 0.40, "published": sources["IB108"]["published"], "source": "IB108",
         "note": ("2019: 'un total de 0,40 EUR/acción' (0,168 paid on 5 February 2020, plus a proposed complementary 0,232 payable in July "
                  "2020)")},
        {"year": 2020, "annual": 0.42, "published": sources["IB115"]["published"], "source": "IB115",
         "note": ("2020: 'Remuneración Total al Accionista 2020 0,42 EUR/acción' (0,168 paid in February 2021, plus a proposed "
                  "complementary 0,252 payable in July 2021)")},
    ]
    # 2021-2025 (2022-2026 batch): the dividend charged to the year, as the year's results presentation states it
    for f_, n_ in (("OIR14209", "Remuneración total del accionista en 2021"), ("OIR14209", "0,440 EUR/acción"),
                   ("OIR14209", "Dividendo Complementario 0,270 EUR/acción"),
                   ("OIR20546", "Remuneración total al accionista 2022"), ("OIR20546", "0,49 EUR/acción"),
                   ("OIR20546", "Dividendo complementario 0,31 EUR/acción"),
                   ("OIR26684", "en el dividendo de 2023"), ("OIR26684", "0,55 Eur/acción…"),
                   ("OIR32901", "… aumentando el dividendo total en 2024 un 15% hasta los 0,635 Eur/acción"),
                   ("OIR39089", "para obtener un dividendo total 2025 de 0,680 EUR/acción")):
        need(dirn, f_, n_)
    dividends += [
        {"year": 2021, "annual": 0.44, "published": sources["IB126"]["published"], "source": "IB126",
         "note": ("2021: 'Remuneración total del accionista en 2021 0,440 EUR/acción' (0,170 paid on 1 February 2022, plus a proposed "
                  "complementary 0,270 payable in July 2022)")},
        {"year": 2022, "annual": 0.49, "published": sources["IB132"]["published"], "source": "IB132",
         "note": ("2022: 'Remuneración total al accionista 2022 0,49 EUR/acción' (0,18 paid on 31 January 2023, plus a proposed "
                  "complementary 0,31 payable in July 2023)")},
        {"year": 2023, "annual": 0.55, "published": sources["IB140"]["published"], "source": "IB140",
         "note": "2023: a proposed 'aumento del 10,8% en el dividendo de 2023 hasta 0,55 Eur/acción' (interim and complementary)"},
        {"year": 2024, "annual": 0.635, "published": sources["IB149"]["published"], "source": "IB149",
         "note": "2024: 'aumentando el dividendo total en 2024 un 15% hasta los 0,635 Eur/acción' (interim and a proposed complementary 0,404)"},
        {"year": 2025, "annual": 0.68, "published": sources["IB157"]["published"], "source": "IB157",
         "note": "2025: 'un dividendo total 2025 de 0,680 EUR/acción' (interim and a proposed complementary 0,427)"},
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
    # 2018-2021 (retro/README.md, "IBE 2018-2021"): the Q1 2018 presentation's 'Perspectivas 2018' gives 'cerca de 3.000 M€ a nivel de
    # Beneficio Neto Reportado en 2018', a net profit point (the 'approximately' rule), over the Q1 2018 report's shares (the H1 and
    # 9M 2018 presentations repeat it: no new field); 2019 and 2020 are guided in words ('mid single-digit', 'from mid to high
    # single-digit', 'from high single-digit to low double digit', 'doble dígito'; 'high single-digit ... excluyendo plusvalías' for
    # 2020), so the last full year's EPS stands; the Q4 2020 presentation's 'Beneficio Neto esperado de 3.700-3.800 M EUR en 2021' is a
    # net profit range in euros (new kind 'np_range'), its midpoint over the Q4 2020 report's year-end shares (the Q1 2021 presentation
    # repeats it, the later ones reaffirm it in words)
    need(dirn, "264543", "y de cerca de 3.000 M€ a nivel de Beneficio Neto Reportado en 2018")
    need(dirn, "IFI2018048850_3", "Beneficio por acción (6.438.374.000 acc. a 31/03/2018 y 6.459.990.000 acc. a 31/03/2017) € 0,130 0,128")
    need(dirn, "274932", "…que nos lleva a un crecimiento “mid single-digit” a nivel de EBITDA y Beneficio Neto 2019")
    need(dirn, "OIR317", "…llevan a perspectivas de crecimiento high single-digit1 en Beneficio Neto 2020")
    need(dirn, "OIR7280", "Beneficio Neto esperado de 3.700-3.800 M EUR en 2021…")
    eps_guides += [
        {"fy": 2018, "published": sources["IB96"]["published"], "source": "IB96", "doc": "Q1 2018 presentation",
         "kind": "np_point", "np_m": 3000.0, "shares_m": 6438.374, "shares_source": "IB95",
         "quote": "Perspectivas 2018: cerca de 3.000 M€ a nivel de Beneficio Neto Reportado en 2018",
         "note": ("the 2018 reported net profit 'cerca de 3.000 M€' (a point, the 'approximately' rule), over the 6,438.374M shares of "
                  "the Q1 2018 report (IB95), the latest print that day")},
        {"fy": 2021, "published": sources["IB115"]["published"], "source": "IB115", "doc": "FY2020 results presentation",
         "kind": "np_range", "low_m": 3700.0, "high_m": 3800.0, "shares_m": 6350.061, "shares_source": "IB114",
         "quote": "Beneficio Neto esperado de 3.700-3.800 M EUR en 2021",
         "note": ("the 2021 net profit expected, a range in euros: its midpoint over the 6,350.061M year-end shares of the Q4 2020 report "
                  "(IB114), the latest print that day")},
    ]
    # 2022-2026 (retro/README.md, "IBE 2022-2026"): the Q4 2021 presentation reaffirms 'perspectivas de beneficio neto para 2022 de
    # 4.000 – 4.200 M EUR', a net profit range in euros for the current year (the 2021 encoding; the Perspectivas 2020-2025 had stated it
    # with Iberdrola's estimate for the pending PNM Resources merger, used as published). Every later guide gives no field ('no_field',
    # new, with its reason): words ('mid single-digit', 'high single digit', 'doble dígito'), one-sided bounds ('>6.200', '>8%'), or
    # figures that leave out items that recur: the ~200 M EUR levy on revenues in Spain (charged in each year it is in force, 2023-2024),
    # the gains on the asset rotation the group carries out every year ('plusvalías por rotación de activos', the VMC gains reading) and,
    # from the Capital Markets Day 2025, the UK 'capital allowances' (a tax effect of each year's investment); the 2024 range of 5-7% (on
    # the reported 2023 net profit) is a field until the Q1 2024 presentation revises it in words (the 2016 encoding: a later revision
    # with no field ends the earlier figure)
    for f_, n_ in (("OIR14209", "… PERMITEN REAFIRMAR PERSPECTIVAS DE BENEFICIO NETO PARA 2022 DE 4.000 – 4.200 M EUR"),
                   ("OIR20546", "EL BENEFICIO NETO 2023 CRECE “MID SINGLE-DIGIT”"),
                   ("OIR20546", "CRECIMIENTO DEL 8% - 10% EXCLUYENDO LA TASA SOBRE INGRESOS EN ESPAÑA"),
                   ("OIR20546", "~200 M EUR de contribución fiscal"), ("OIR20546", "sobre ingresos (1,2% ventas en España)"),
                   ("OIR23859", "Aumento en la previsión de Beneficio Neto 2023 a “High Single Digit”"),
                   ("OIR25039", "PREVISIÓN DE 2023 A CRECIMIENTO DE DOBLE DÍGITO…"),
                   ("OIR26684", "Perspectivas 2024 : CRECIMIENTO DEL 5-7% EN EL BENEFICIO NETO"),
                   ("OIR26682", "Beneficio por acción € 0,719 0,652"),
                   ("OIR28171", "MEJORANDO NUESTRA PREVISIÓN DE BENEFICIO NETO PARA 2024"),
                   ("OIR28171", "a crecimiento “HIGH SINGLE DIGIT”1 (sin incluir plusvalías por rotación de activos)…"),
                   ("OIR29840", "…LLEVAN A UN INCREMENTO DE LAS PREVISIONES PARA 2024"),
                   ("OIR29840", "A “CRECIMIENTO A DOBLE DÍGITO”1 (excluyendo plusvalías por rotación de activos)"),
                   ("OIR30983", "Excluyendo plusvalías por rotación de activos, Previsión de Beneficio Neto a 2024 de~5.500 M Eur"),
                   ("OIR32901", "PERSPECTIVAS Bº NETO 2025: CRECIMIENTO “MID TO HIGH SINGLE DIGIT”"),
                   ("OIR35959", "reafirmando el guidance de Beneficio Neto para 2025 de “Double Digit Growth\""),
                   ("OIR37362", "Mejorando perspectivas para 2025 a “Crecimiento a Doble Dígito”…"), ("OIR37362", ">6.200"),
                   ("OIR37362", "+ “Capital allowances” R. Unido"),
                   ("OIR39089", "1.000 M EUR >6.600"), ("IP2898", "Cifras de Beneficio Neto 2024 y 2028e ajustadas por “Capital Allowance”"),
                   ("OIR40513", "…impulsa una mejora del guidance a crecimiento >8% en el Beneficio Neto Ajustado"),
                   ("OIR43243", "Mejora del Guidance para 2026…"), ("OIR43243", "Ajustado >10%")):
        need(dirn, f_, n_)
    nf = lambda fy, sid, doc, quote, why: {"fy": fy, "published": sources[sid]["published"], "source": sid, "doc": doc, "kind": "no_field",
                                           "quote": quote, "note": why}
    levy = ("'mid single-digit' is words; the 8%-10% leaves out the levy on revenues in Spain ('~200 M EUR de contribución fiscal sobre "
            "ingresos (1,2% ventas en España)'), charged in each year it is in force, so a figure without it removes a recurring cost (no field)")
    rot = "the gains on the asset rotation the group carries out every year recur, so a figure without them gives no field"
    adj = ("the adjusted net profit leaves out the asset-rotation gains and, from the Capital Markets Day 2025, the UK 'capital "
           "allowances', which recur, and the figure is a one-sided bound: no field")
    eps_guides += [
        {"fy": 2022, "published": sources["IB126"]["published"], "source": "IB126", "doc": "FY2021 results presentation",
         "kind": "np_range", "low_m": 4000.0, "high_m": 4200.0, "shares_m": 6366.088, "shares_source": "IB125",
         "quote": "PERMITEN REAFIRMAR PERSPECTIVAS DE BENEFICIO NETO PARA 2022 DE 4.000 – 4.200 M EUR",
         "note": ("the 2022 net profit outlook reaffirmed, a range in euros: its midpoint over the 6,366.088M year-end shares of the Q4 2021 "
                  "report (IB125), the latest print that day")},
        nf(2023, "IB132", "FY2022 results presentation",
           "EL BENEFICIO NETO 2023 CRECE “MID SINGLE-DIGIT”; CRECIMIENTO DEL 8% - 10% EXCLUYENDO LA TASA SOBRE INGRESOS EN ESPAÑA", levy),
        nf(2023, "IB136", "H1 2023 presentation", "Aumento en la previsión de Beneficio Neto 2023 a “High Single Digit”", "words: no field"),
        nf(2023, "IB138", "9M 2023 presentation", "PREVISIÓN DE 2023 A CRECIMIENTO DE DOBLE DÍGITO", "words: no field"),
        {"fy": 2024, "published": sources["IB140"]["published"], "source": "IB140", "doc": "FY2023 results presentation",
         "kind": "np_growth_range", "low_pct": 5.0, "high_pct": 7.0, "base_np_m": YTD["12M23"]["np"][0][0], "base_source": "IB139",
         "shares_m": 6350.278, "shares_source": "IB139", "quote": "Perspectivas 2024: CRECIMIENTO DEL 5-7% EN EL BENEFICIO NETO",
         "note": ("the 2024 net profit growth range, on the reported 2023 net profit (€4,802.8M, IB139): its midpoint over the 6,350.278M "
                  "year-end shares of the Q4 2023 report (IB139), the latest print that day")},
        nf(2024, "IB143", "Q1 2024 presentation",
           "MEJORANDO NUESTRA PREVISIÓN DE BENEFICIO NETO PARA 2024 a crecimiento “HIGH SINGLE DIGIT” (sin incluir plusvalías por rotación de activos)",
           "words, which revise the 5-7% range and end it (the 2016 encoding); " + rot),
        nf(2024, "IB145", "H1 2024 presentation",
           "INCREMENTO DE LAS PREVISIONES PARA 2024 A “CRECIMIENTO A DOBLE DÍGITO” (excluyendo plusvalías por rotación de activos)", "words; " + rot),
        nf(2024, "IB147", "9M 2024 presentation",
           "Excluyendo plusvalías por rotación de activos, Previsión de Beneficio Neto a 2024 de ~5.500 M Eur", rot),
        nf(2025, "IB149", "FY2024 results presentation",
           "PERSPECTIVAS Bº NETO 2025: CRECIMIENTO “MID TO HIGH SINGLE DIGIT” excluyendo plusvalías por rotación de activos", "words; " + rot),
        nf(2025, "IB153", "H1 2025 presentation", "reafirmando el guidance de Beneficio Neto para 2025 de “Double Digit Growth”", "words: no field"),
        nf(2025, "IB155", "9M 2025 presentation",
           "Mejorando perspectivas para 2025 a “Crecimiento a Doble Dígito”: >6.200 M Eur de Beneficio Neto Ajustado (+ “Capital allowances” R. Unido)", adj),
        nf(2026, "IB157", "FY2025 results presentation", "Beneficio neto ajustado 2026 (Guidance): >6.600 M EUR", adj),
        nf(2026, "IB160", "Q1 2026 presentation", "mejora del guidance a crecimiento >8% en el Beneficio Neto Ajustado", adj),
        nf(2026, "IB164", "9M 2026 presentation", "Mejora del Guidance para 2026: crecimiento del Beneficio Neto Ajustado >10%", adj),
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
    need(dirn, "261774", "El Beneficio Neto en 2022 alcanzará entre 3.500 y 3.700 M EUR")
    need(dirn, "275112", "Beneficio Neto a 2022 de entre 3.700 y 3.900 M EUR")
    need(dirn, "OIR5530", "Beneficio Neto 2022e 4.000 – 4.200 M Eur1 Beneficio Neto 2022e Plan anterior 3.700 – 3.900 M Eur")
    need(dirn, "OIR5530", "1/ Beneficio Neto 2022e Incluye la estimación de Iberdrola para PNM Resources")
    multi_year_later += [
        {"published": sources["IB92"]["published"], "source": "IB92",
         "quote": "Perspectivas 2018-2022: El Beneficio Neto en 2022 alcanzará entre 3.500 y 3.700 M EUR",
         "note": "the Perspectivas 2018-2022's net profit target for the plan's last year (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB102"]["published"], "source": "IB102",
         "quote": "Actualización Perspectivas 2018-2022: Beneficio Neto a 2022 de entre 3.700 y 3.900 M EUR",
         "note": "the updated net profit target for the plan's last year (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB124"]["published"], "source": "IB124",
         "quote": "Perspectivas 2020-2025: Beneficio Neto 2022e 4.000 – 4.200 M Eur (incluye la estimación de Iberdrola para PNM Resources)",
         "note": "the Perspectivas 2020-2025's net profit estimate for the plan's third year, with the pending PNM Resources merger (multi-year): display only (the ACN and MA rule)"},
    ]
    # 2022-2026: the Capital Markets Days' targets for the plans' last years (multi-year): display only
    need(dirn, "IP1651", "BENEFICIO NETO DE 5.200–5.400 M EUR EN 2025, CRECIENDO 8%-10% ANUAL…")
    need(dirn, "IP2173", "Beneficio Neto de 5.600-5.800 M Eur en 2026 (crecimiento “mid to high single digit”)…")
    need(dirn, "IP2898", "en el Beneficio neto ajustado hasta alcanzar ~7.600 M Eur en 2028")
    multi_year_later += [
        {"published": sources["IB165"]["published"], "source": "IB165",
         "quote": "Perspectivas 2023-2025: BENEFICIO NETO DE 5.200–5.400 M EUR EN 2025, CRECIENDO 8%-10% ANUAL",
         "note": "the Perspectivas 2023-2025's net profit target for the plan's last year (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB166"]["published"], "source": "IB166",
         "quote": "Capital Markets Day 2024: Beneficio Neto de 5.600-5.800 M Eur en 2026 (crecimiento “mid to high single digit”)",
         "note": "the Capital Markets Day 2024's net profit target for the plan's last year (multi-year): display only (the ACN and MA rule)"},
        {"published": sources["IB167"]["published"], "source": "IB167",
         "quote": "Actualización del Plan Estratégico: Beneficio neto ajustado hasta alcanzar ~7.600 M Eur en 2028",
         "note": "the Capital Markets Day 2025's adjusted net profit target for the plan's last year (multi-year): display only (the ACN and MA rule)"},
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
    # 2018-2021: the Infigen offer (Iberdrola Renewables Australia) is text until control (a majority of Infigen's directors, 2020-08-21);
    # Avangrid's agreed merger with PNM Resources (2020-10-21) is pending on every later date of the range
    need(dirn, "IP286", "Anuncio de la oferta para adquirir el 100 % de los valores vinculados emitidos por Infigen Energy Limited e Infigen Energy RE Limited")
    need(dirn, "OIR4102", "Con ello se consuma la toma de control por Iberdrola Renewables Australia de Infigen y su incorporación al grupo")
    need(dirn, "OIR5107", "sociedad controlada al 81,5 % por Iberdrola, S.A. (“Iberdrola”) ha anunciado la suscripción con PNM Resources, Inc. (“PNM”)")
    pending += [
        {"published": sources["IB121"]["published"], "source": "IB121",
         "note": ("the offer of Iberdrola Renewables Australia for 100% of Infigen Energy Limited and Infigen Energy RE Limited is "
                  "subject to its conditions: text, in no figure until it closes")},
        {"published": sources["IB123"]["published"], "source": "IB123",
         "note": ("Avangrid, Inc. (81.5% held by Iberdrola) has agreed to merge with PNM Resources, Inc. (NYSE), subject to its "
                  "conditions and regulatory approvals: text, in no figure until it closes")},
    ]
    # 2022-2026 (retro/README.md, "IBE 2022-2026"): the deals agreed from 2022, each text until a filing states it completed, then in
    # the figures as published (the Avangrid and Neoenergia minority buy-outs included); the PNM merger ends with its termination
    # (2024-01-02: 'deal_terminations', new)
    for f_, n_ in (("IP1821", "una capacidad instalada total de 8.539 MW en México, de los que 8.436 MW corresponden a ciclos combinados de gas"),
                   ("OIR26759", "se ha producido el cierre de la venta"),
                   ("IP2259", "Iberdrola adquirirá todas las acciones ordinarias de Avangrid que no sean ya propiedad de Iberdrola"),
                   ("OIR32900", "titular del 100 % del capital social de Avangrid,"),
                   ("IP2364", "determinados contratos para la adquisición de un 88% del capital social de ENW Holding"),
                   ("OIR30974", "se ha cerrado la adquisición por SPENHL del 88 % del capital social de North West Electricity Networks (Jersey) Limited"),
                   ("IP2864", "un contrato de compraventa de su filial “Iberdrola México S.A. de C.V.”"),
                   ("OIR40437", "se ha producido la consumación de la venta"),
                   ("IP2884", "Al cierre de la Operación el Grupo Iberdrola será titular del 83,8% del capital social de Neoenergia"),
                   ("OIR37838", "consumada el 31 de octubre de 2025"),
                   ("OIR37838", "representativas de aproximadamente el 16,2 % de su capital social"),
                   ("OIR40512", "liquidación de la subasta de la OPA sobre los"),
                   ("IP3284", "para la adquisición −directa o indirecta− del 80 % del capital social de “Suomi Power Networks MidCo B.V.”"),
                   ("OIR26005", "ha anunciado con esta fecha su decisión de resolver el contrato de fusión suscrito con PNM Resources, Inc.")):
        need(dirn, f_, n_)
    pending += [
        {"published": sources["IB175"]["published"], "source": "IB175",
         "note": ("the agreed sale of generation assets in Mexico with 'una capacidad instalada total de 8.539 MW' (combined-cycle gas plants and "
                  "a wind farm) to a trust managed by Mexico Infrastructure Partners is subject to its conditions: text until it closes")},
        {"published": sources["IB177"]["published"], "source": "IB177",
         "note": ("Iberdrola's merger agreement to acquire every Avangrid share it does not own (US$35.75 a share in cash) is subject "
                  "to its conditions: text until it closes")},
        {"published": sources["IB178"]["published"], "source": "IB178",
         "note": ("the agreed acquisition of about 88% of Electricity North West, a UK electricity distributor, is subject to its "
                  "conditions: text until it closes")},
        {"published": sources["IB180"]["published"], "source": "IB180",
         "note": "the agreed sale of Iberdrola México S.A. de C.V. to COX ABG Group is subject to its conditions: text until it closes"},
        {"published": sources["IB181"]["published"], "source": "IB181",
         "note": ("the agreed purchase of Previ's 30.29% of Neoenergia (the group to hold 83.8%) is subject to its conditions: text until it "
                  "closes")},
        {"published": sources["IB182"]["published"], "source": "IB182",
         "note": ("the tender offer for the Neoenergia shares the group does not control (about 16.2%), to delist them, is pending: text "
                  "until it settles")},
        {"published": sources["IB185"]["published"], "source": "IB185",
         "note": ("the agreed acquisition of an indirect 80% of Caruna Oy and Caruna Espoo Oy, the main electricity distribution operator in Finland, "
                  "is subject to its conditions: text until it closes")},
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
        {"published": sources["IB122"]["published"], "source": "IB122", "deal": "IB121",
         "note": ("Iberdrola Renewables Australia took control of Infigen ('se consuma la toma de control ... y su incorporación al "
                  "grupo', 2020-08-21): in the group's figures as published from then")},
    ]
    closings_later += [
        {"published": sources["IB176"]["published"], "source": "IB176", "deal": "IB175",
         "note": "the sale of the 8,539 MW of generation assets in Mexico closed on 26 February 2024: in the group's figures as published from then"},
        {"published": sources["IB148"]["published"], "source": "IB148", "deal": "IB177",
         "note": ("the FY2024 report states the Avangrid merger completed, Iberdrola 'titular del 100 % del capital social de Avangrid': in "
                  "the group's figures as published")},
        {"published": sources["IB179"]["published"], "source": "IB179", "deal": "IB178",
         "note": "the acquisition of 88% of Electricity North West closed on 22 October 2024: in the group's figures as published from then"},
        {"published": sources["IB182"]["published"], "source": "IB182", "deal": "IB181",
         "note": "the purchase of Previ's 30.29% of Neoenergia was 'consumada el 31 de octubre de 2025': in the group's figures as published"},
        {"published": sources["IB159"]["published"], "source": "IB159", "deal": "IB182",
         "note": ("the Neoenergia tender offer settled on 24 April 2026 with 98% acceptance (the Q1 2026 report): in the group's figures as "
                  "published")},
        {"published": sources["IB184"]["published"], "source": "IB184", "deal": "IB180",
         "note": ("the sale of Iberdrola México S.A. de C.V. was completed on 24 April 2026 (from the Q1 2026 report a discontinued "
                  "operation, the year-ago figures restated): in the group's figures as published")},
    ]
    deal_terminations = [
        {"published": sources["IB174"]["published"], "source": "IB174", "deal": "IB123",
         "note": ("Avangrid terminated its merger agreement with PNM Resources on 2 January 2024, the conditions not having been met in "
                  "time: the deal ends, in no figure")}]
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
    # 2018-2021: the same, one programme a year
    for f_, n_ in (("261747", "acciones, representativas del 1,543 %, aproximadamente, del capital social de Iberdrola"),
                   ("274908", "acciones, representativas del 2,07 %, aproximadamente, del capital social de Iberdrola"),
                   ("OIR237", "acciones, representativas del 1,733 %, aproximadamente, del capital social de Iberdrola"),
                   ("OIR9361", "acciones, representativas del 0,234 %, aproximadamente, del capital social de Iberdrola")):
        need(dirn, f_, n_)
    capital_notes += [
        {"published": sources[k]["published"], "source": k,
         "note": f"a buyback programme of up to {pct} of the share capital for its redemption, a capital reduction ({y})"}
        for k, pct, y in (("IB93", "1.543%", 2018), ("IB101", "2.07%", 2019), ("IB109", "1.733%", 2020), ("IB120", "0.234%", 2021))]
    # 2022-2026: one buyback programme a year, and the July 2025 share issue by accelerated placement (no preemptive rights, so no
    # price factor): text, the shares in BASE through the share counts
    for f_, n_ in (("OIR16203", "0,233 %"), ("OIR22261", "0,652 %"), ("OIR28173", "0,386 %"), ("OIR35075", "0,066 %"), ("OIR41149", "0,081 %"),
                   ("IP2820", "con exclusión del derecho de suscripción preferente"),
                   ("IP2820", "se fija en 15,15 euros por Acción Nueva")):
        need(dirn, f_, n_)
    capital_notes += [
        {"published": sources[k]["published"], "source": k,
         "note": f"a buyback programme of up to {pct} of the share capital for its redemption, a capital reduction ({y})"}
        for k, pct, y in (("IB168", "0.233%", 2022), ("IB169", "0.652%", 2023), ("IB170", "0.386%", 2024), ("IB171", "0.066%", 2025),
                          ("IB172", "0.081%", 2026))]
    capital_notes.append(
        {"published": sources["IB173"]["published"], "source": "IB173",
         "note": ("a share issue of €5,016.6M by accelerated placement at €15.15 a new share, 'con exclusión del derecho de suscripción "
                  "preferente' (July 2025; no rights, so no price factor)")})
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
    # 2018-2021 (retro/README.md, "IBE 2018-2021"): every live theme read on each new accounts' own words; EV (live 2020-01-01) first on
    # the FY2018 accounts (the latest on its live date), CRYPTO (2020-10-21) first on the FY2019 accounts. Out of scope: an electricity
    # utility outsources no data centres (the 'Cloud' words are a US wind company of the group, a procurement tool 'en la nube' and its
    # own 'Iberdrola Energy Cloud', a virtual battery for solar customers); no physical retail (the FY2020 accounts' one 'comercio
    # electrónico' is a director's former advisory board); no television business; no oil, gas or coal reserves and no refinery (coal
    # and gas are fuels it buys; its last coal plants closed in 2020); battery-electric vehicles are load and a charging business of
    # its own, not a displaced powertrain, parts or fuel-retail business; 'blockchain' is a technology it adopts, no payments business
    fc2 = "Flying Cloud Power Partners, LLC EE.UU. Energía 81,50 81,50 G"
    fuel2 = {"IB94": "materias primas (gas natural, carbón, fuelóleo, gasóleo, derechos de emisión, etc.), cuyo precio está",
             "IB103": "materias primas (gas natural, carbón, fuelóleo, gasóleo, derechos de emisión, etc.), cuyo precio está",
             "IB110": "materias primas (gas natural y otros combustibles) y derechos de emisión, cuyo precio está sometido",
             "IB116": "materias primas (gas natural y otros combustibles) y derechos de emisión, cuyo precio está sometido"}
    extra = {"IB94": ("cloud", None), "IB103": ("cloud", None),
             "IB110": ("cloud", "el cambio tecnológico de la herramienta de licitaciones a una solución SAP-ARIBA en la nube"),
             "IB116": ("cloud", "se ha lanzado un nuevo producto, el Iberdrola Energy Cloud, una batería virtual")}
    coal = {"IB94": "se procedió al cierre de la central térmica de carbón de Longannet en Reino Unido",
            "IB103": "La reducción con respecto al 2016 se debe al cierre de la central térmica de Longannet",
            "IB110": None,
            "IB116": "en 2017 el Grupo IBERDROLA solicitó el cierre de sus últimas centrales de carbón lo que ha tenido lugar en el ejercicio 2020"}
    tv = {"IB94": "emitido en varias televisiones españolas", "IB103": "emitido en varias televisiones españolas"}
    ev = {"IB103": "permite reservar y usar los puntos de recarga de la red de Iberdrola",
          "IB110": "diferentes iniciativas para potenciar el despliegue del vehículo eléctrico (nuevos puntos de recarga",
          "IB116": "Dentro de Smart Mobility, destaca el despliegue de la red de puntos de recarga"}
    bc = {"IB110": "introduciendo nuevas tecnologías como blockchain, big data, internet de las cosas",
          "IB116": "introduciendo nuevas tecnologías como blockchain , big data , internet de las cosas"}
    ec = {"IB116": "Mercado Eletrônico, compañía dedicada al comercio electrónico B2B"}
    fy2 = {"IB94": "FY2017", "IB103": "FY2018", "IB110": "FY2019", "IB116": "FY2020"}
    for k in ("IB94", "IB103", "IB110", "IB116"):
        f_ = SRC[k]["file"]
        for n_ in [fc2, fuel2[k]] + [x for x in (extra[k][1], coal[k], tv.get(k), ev.get(k), bc.get(k), ec.get(k)) if x]:
            need(dirn, f_, n_)
        cw = ("its one 'Cloud' is 'Flying Cloud Power Partners, LLC', a US wind company of the group" if not extra[k][1] else
              f"its 'Cloud' and 'nube' words are 'Flying Cloud Power Partners, LLC', a US wind company of the group, and '{extra[k][1]}'")
        theme_reads.append({"theme": "CLOUD", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no data-center outsourcing; the {fy2[k]} accounts name no "
                                        f"cloud computing service it sells or is displaced by ({cw})")})
        theme_reads.append({"theme": "ECOMMERCE", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no physical retail; the {fy2[k]} accounts contain no "
                                        "e-commerce" + (f" but a director's former advisory board seat ('{ec[k]}')" if k in ec else
                                                        " and no 'comercio electrónico'"))})
        theme_reads.append({"theme": "STREAMING", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no television business; the {fy2[k]} accounts contain no "
                                        "'streaming'" + (f" (their 'televisiones' is a documentary it advised, '{tv[k]}')" if k in tv else
                                                         " or 'televisión'"))})
        theme_reads.append({"theme": "ENERGY_TRANSITION", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: Iberdrola holds no oil, gas or coal reserves and no refinery; the {fy2[k]} accounts "
                                        f"name gas and other fuels among the commodities it buys ('{fuel2[k]}')"
                                        + (f"; '{coal[k]}'" if coal[k] else ""))})
        if k in ev:
            theme_reads.append({"theme": "EV", "published": sources[k]["published"], "source": k,
                                "reading": (f"out of scope: battery-electric vehicles are load for an electricity utility and a charging "
                                            f"business of its own, not a displaced powertrain, parts or fuel-retail business; the "
                                            f"{fy2[k]} accounts: '{ev[k]}'")})
        if k in bc:
            theme_reads.append({"theme": "CRYPTO", "published": sources[k]["published"], "source": k,
                                "reading": (f"out of scope: no payments, banking or exchange business; the {fy2[k]} accounts contain no "
                                            f"crypto words, their one 'blockchain' a technology the group adopts ('{bc[k]}')")})
    # 2022-2026 (retro/README.md, "IBE 2022-2026"): every live theme read on each new accounts' own words; GENAI (live 2022-11-30)
    # first on the FY2021 accounts (the latest on its live date), GLP1 (2023-08-08) first on the FY2022 accounts. All out of scope, as
    # before; AI is a technology the group adopts (and a risk it governs), data centres are demand for its electricity; no accounts
    # name GLP-1 drugs or obesity (the FY2022 accounts' 'GLP' is liquefied petroleum gas)
    fuel3 = "materias primas (gas natural y otros combustibles) y derechos de emisión, cuyo precio está sometido"
    cl3 = {"IB127": "adoptando tecnologías como inteligencia artificial (IA), internet de las cosas (IoT), la nube y Blockchain",
           "IB133": "plataforma “en la nube” de gestión y visualización", "IB141": "desarrollando el producto Solar Cloud",
           "IB150": "Servicios de computación en la nube y de centros de datos", "IB158": "análisis del efecto bloqueo mediante computación en la nube"}
    ec3 = {"IB127": "Mercado Eletrônico, compañía dedicada al comercio electrónico B2B", "IB133": "compañía dedicada al comercio electrónico B2B"}
    ev3 = {"IB127": "Programa de infraestructura de recarga de vehículo eléctrico de UI", "IB133": "Servicios de Recarga Vehículo Eléctrico (VE)",
           "IB141": "optimiza la carga del vehículo eléctrico", "IB150": "nuevos usos: vehículo eléctrico, bomba de calor y centros de datos",
           "IB158": "Smart Mobility: solución para recarga de vehículo eléctrico con energía 100 % renovable"}
    bc3 = {"IB127": cl3["IB127"],
           "IB133": "introduciendo nuevas tecnologías como blockchain, big data, internet de las cosas, realidad virtual, inteligencia artificial",
           "IB141": "introduciendo nuevas tecnologías como blockchain, big data, internet de las cosas, realidad virtual, inteligencia artificial",
           "IB150": "introduciendo nuevas tecnologías como blockchain, big data, internet de las cosas, realidad virtual, inteligencia artificial",
           "IB158": "plataforma basada en tecnología blockchain para la comercialización de certificados de generación renovable"}
    ai3 = {"IB127": cl3["IB127"], "IB133": "descarbonización de sectores como los centros de datos",
           "IB141": "El uso de la inteligencia artificial generativa en IBERDROLA requiere por tanto de gobierno, supervisión y análisis",
           "IB150": "facilitado por la adopción acelerada de tecnologías Cloud y del uso de IA Generativa",
           "IB158": "el incremento en la demanda debido al avance de los centros de datos"}
    coal3 = {"IB127": "Las últimas centrales de carbón fueron cerradas en el ejercicio 2020"}
    glp = "En el sector de carburantes GLP Repsol y"
    fy3 = {"IB127": "FY2021", "IB133": "FY2022", "IB141": "FY2023", "IB150": "FY2024", "IB158": "FY2025"}
    for k in ("IB127", "IB133", "IB141", "IB150", "IB158"):
        f_ = SRC[k]["file"]
        for n_ in ["Flying Cloud Power Partners, LLC" if k != "IB150" else "Flying Cloud Power Partners,", fuel3, cl3[k], ev3[k], bc3[k], ai3[k]] + \
                [x for x in (ec3.get(k), coal3.get(k), glp if k == "IB133" else None) if x]:
            need(dirn, f_, n_)
        theme_reads.append({"theme": "CLOUD", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no data-center outsourcing; the {fy3[k]} accounts' 'Cloud' and "
                                        f"'nube' words are 'Flying Cloud Power Partners, LLC', a US wind company of the group, and '{cl3[k]}'")})
        theme_reads.append({"theme": "ECOMMERCE", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no physical retail; the {fy3[k]} accounts contain no "
                                        "e-commerce" + (f" but a director's former advisory board seat ('{ec3[k]}')" if k in ec3 else
                                                        " and no 'comercio electrónico'"))})
        theme_reads.append({"theme": "STREAMING", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility, no television business; the {fy3[k]} accounts contain no "
                                        "'streaming' or 'televisión'")})
        theme_reads.append({"theme": "ENERGY_TRANSITION", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: Iberdrola holds no oil, gas or coal reserves and no refinery; the {fy3[k]} accounts "
                                        f"name gas and other fuels among the commodities it buys ('{fuel3}')"
                                        + (f"; '{coal3[k]}'" if k in coal3 else ""))})
        theme_reads.append({"theme": "EV", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: battery-electric vehicles are load for an electricity utility and a charging "
                                        f"business of its own, not a displaced powertrain, parts or fuel-retail business; the {fy3[k]} "
                                        f"accounts: '{ev3[k]}'")})
        theme_reads.append({"theme": "CRYPTO", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: no payments, banking or exchange business; the {fy3[k]} accounts contain no crypto "
                                        f"words, their 'blockchain' a technology the group adopts ('{bc3[k]}')")})
        theme_reads.append({"theme": "GENAI", "published": sources[k]["published"], "source": k,
                            "reading": (f"out of scope: an electricity utility sells no software seats, IT services, BPO hours or "
                                        f"information products; the {fy3[k]} accounts name artificial intelligence as a technology the "
                                        f"group adopts and data centres as demand for its electricity ('{ai3[k]}')")})
        if k != "IB127":
            theme_reads.append({"theme": "GLP1", "published": sources[k]["published"], "source": k,
                                "reading": (f"out of scope: an electricity utility sells no snacks, beverages or medical devices; the "
                                            f"{fy3[k]} accounts name no GLP-1 drug or obesity" + (f" (their 'GLP' is liquefied petroleum gas, "
                                            f"'{glp}')" if k == "IB133" else ""))})
    # the one-off tests' items (2018-2021): each Q4 report's listed non-recurring impacts, net (the FY2013 reading); far from either
    # test on the lines summed (retro/README.md, "IBE 2018-2021")
    need(dirn, "261772", "en Beneficio Neto de 1.445 M Eur. y 1.544 M Eur.")
    need(dirn, "261772", "impacto conjunto en Beneficio Neto de 1.455 M Eur.")
    for n_ in ("Cesión fibra óptica: 151", "Venta contratos de gas: 67 M Eur", "Exención del Withholding tax en EE.UU: 123 M Eur",
               "Medidas de eficiencia: 38 M Eur", "Reino Unido: 86 M Eur"):
        need(dirn, "OIR315", n_)
    # 2022-2026: the Q4 reports' listed items (retro/README.md, "IBE 2022-2026"); each year far from either test, on the lines summed and
    # on the gross benefits alike: 2021's +800 (court rulings and regulatory measures in Spain), -455 (UK deferred taxes) and -166
    # (efficiency and provisions) against an adjusted 3.705; 2022 and 2023 list no year item (2023's Mexico deferred tax, -140, a
    # half-year one); 2024's asset-rotation gains (Mexico) and its adjustments and efficiencies, reported 5.611,9 against an adjusted
    # 5.529,8; 2025's smart-meter gain (379) and the US cost recognition (389) against an adjusted 6.231,0
    for f_, n_ in (("OIR14208", "Neto ajustado en 2021 se sitúa en 3.705,2 M Eur"), ("OIR14208", "España (+800 M Eur)."),
                   ("OIR14208", "Reino Unido (-455 M Eur), de medidas de eficien-"), ("OIR14208", "cia y provisiones no recurrentes (-166 M Eur) y de"),
                   ("OIR32900", "tado alcanza los 5.529,8 M Eur (+15,1%)."),
                   ("OIR39086", "El Beneficio Neto Ajustado se sitúa en 6.231,0 M Eur"), ("OIR39086", "inteligentes en Reino Unido (379 M"),
                   ("OIR39086", "pasados en EE.UU. sin impacto en caja (389 M Eur) e")):
        need(dirn, f_, n_)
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

    need(dirn, "20515", "nuevas herramientas de diseño MT con cargas cíclicas.")
    need(dirn, "20515", "carácter cíclico y continuo")
    need(dirn, "20934", "revisiones cíclicas")
    sheet = {
        "_doc": ("Iberdrola, S.A. (Mercado Continuo: IBE; Yahoo IBE.MC, euros): dated facts from the filings Iberdrola registered with the "
                 "CNMV, generated by retro/generators/ibe/gen_ibe.py (retro/README.md, 'IBE'). Never type a number here by hand."),
        "ticker": "IBE", "yahoo_symbol": "IBE.MC", "listed_symbol": "IBE", "company": "Iberdrola, S.A.", "currency": "EUR",
        "exchange": "Mercado Continuo", "sources": sources, "history_vintages": vintages, "prints": prints,
        "eps_guides": eps_guides, "multi_year_targets": [multi_year] + multi_year_later, "guides": [], "dividends": dividends, "splits": splits,
        "distributions": [], "events": [], "company_names": [],
        "listings": [{"published": "2000-01-03", "effective": "2000-01-03", "exchange": "Mercado Continuo", "symbol": "IBE",
                      "note": "Iberdrola's shares trade on the Spanish exchanges' Mercado Continuo (Yahoo's IBE.MC series starts on 2000-01-03)"}],
        "pending_deals": pending, "deal_closings": closings, "deal_terminations": deal_terminations, "capital_notes": capital_notes, "theme_reads": theme_reads, "rule_t": rule_t,
        "kind_reading": ("no Iberdrola document read for these dates calls its business cyclical (the presentations, reports and accounts "
                         "contain no 'cíclico'); the MU, MMM and AXP rule: a kind from the company's own words"),
        "business_quote": "Iberdrola: networks, generation and renewables in Spain, the United Kingdom (ScottishPower) and the Americas",
        # (2022-2026) from the FY2024 accounts a 'cíclic' word appears, never for the business: 'cargas cíclicas' (cyclic loads in grid
        # design tools) and the 'carácter cíclico' of a monitoring calendar, then 'revisiones cíclicas'
        "kind_reading_later": {"published": sources["IB150"]["published"], "source": "IB150",
                               "reading": ("no Iberdrola document read for these dates calls its business cyclical: the accounts' "
                                           "'cíclico' words are cyclic loads in grid design tools ('cargas cíclicas') and the 'carácter "
                                           "cíclico' of a monitoring calendar, not the business; the MU, MMM and AXP rule: a kind from the "
                                           "company's own words")},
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
