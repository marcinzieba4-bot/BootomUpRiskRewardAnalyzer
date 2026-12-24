#!/usr/bin/env python3
"""
Download the SU documents (session scratchpad, never committed) and convert them to text for gen_su.py.

    python3 retro/generators/su/fetch_su.py DIR

Schneider Electric files nothing with the SEC. A generic client name, no contact address; each host's robots.txt was read first (2026-12-24):
  - echanges.dila.gouv.fr (no robots.txt, open index): the open-data server of the DILA, publisher of the French register of regulated
    information (info-financiere.gouv.fr). It holds the register's own files under the register's own names. The register's other file host,
    fr.ftp.opendatasoft.com, closes itself to robots, and so does the register's /api/: neither is used here;
  - www.journal-officiel.gouv.fr (/telechargements/ is open, /api/ is not): the BALO, the official gazette of compulsory notices;
  - www.se.com (/assets/ is open): the company's own annual report 2006;
  - www.bnains.org (closes nothing): an archive of the company's own PDFs, for documents older than the register;
  - www.automation.com (closes nothing): the company's English releases of October 2007 and January 2008, with their datelines;
  - www.tradingsat.com (open to this client): dated news items, for a release's day and hour only, never for a figure.
URLS below is the whole list. Later ranges append to it.
"""
import html
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "retro-research/1.0"}
REG = "https://echanges.dila.gouv.fr/OPENDATA/AMF/"
BNAINS = "https://www.bnains.org/archives/communiques/Schneider_Electric/"
BALO = "https://www.journal-officiel.gouv.fr/telechargements/BALO/pdf/"
TS = "https://www.tradingsat.com/schneider-electric-FR0000121972/actualites/schneider-electric-"
URLS = {
    # annual documents
    "rd1999": BNAINS + "20000327_Document_de_reference_1999_Schneider_Electric.pdf",
    "rd2000": BNAINS + "20010418_Document_de_reference_2000_Schneider_Electric.pdf",
    "rd2001": BNAINS + "20020410_Document_de_reference_2001_Schneider_Electric.pdf",
    "rd2002": BNAINS + "20030408_Document_de_reference_2002_Schneider_Electric.pdf",
    "rd2003": BNAINS + "20040324_Document_de_reference_2003_Schneider_Electric.pdf",
    "rd2004": BNAINS + "20050331_Document_de_reference_2004_Schneider_Electric.pdf",
    "rd2005": BNAINS + "20060327_Document_de_reference_2005_Schneider_Electric.pdf",
    "ra2006": "https://www.se.com/ww/fr/assets/342/document/61278/rapport-annuel-2006.pdf",
    "FCMAN141234_20090914": REG + "MAN/2009/09/FCMAN141234_20090914.pdf",
    "FCMAN113453_20090921": REG + "MAN/2009/09/FCMAN113453_20090921.pdf",
    # releases
    "FCMAN151854_20091021": REG + "MAN/2009/10/FCMAN151854_20091021.pdf",
    "bn_20070801": BNAINS + "20070801_Communique_resultats_semestriels_2007_Schneider_Electric.pdf",
    "bn_20080220": BNAINS + "20080220_Communique_resultats_annuels_2007_Schneider_Electric.pdf",
    "bn_20080801": BNAINS + "20080801_Communique_resultats_semestriels_2008_Schneider_Electric.pdf",
    "FCECO009027_20081022": REG + "ECO/2008/10/FCECO009027_20081022.pdf",
    "FCECO009742_20081217": REG + "ECO/2008/12/FCECO009742_20081217.pdf",
    "FCECO010189_20090128": REG + "ECO/2009/01/FCECO010189_20090128.pdf",
    "FCECO010515_20090219": REG + "ECO/2009/02/FCECO010515_20090219.pdf",
    "FCECO010514_20090219": REG + "ECO/2009/02/FCECO010514_20090219.pdf",
    "FCECO010823_20090319": REG + "ECO/2009/03/FCECO010823_20090319.pdf",
    "FCECO011256_20090423": REG + "ECO/2009/04/FCECO011256_20090423.pdf",
    "FCECO011880_20090528": REG + "ECO/2009/05/FCECO011880_20090528.pdf",
    "FCECO012684_20090731": REG + "ECO/2009/07/FCECO012684_20090731.pdf",
    "FCECO012685_20090731": REG + "ECO/2009/07/FCECO012685_20090731.pdf",
    "FCECO013534_20091022": REG + "ECO/2009/10/FCECO013534_20091022.pdf",
    "FCECO014070_20091202": REG + "ECO/2009/12/FCECO014070_20091202.pdf",
    # the official gazette: quarterly sales and the half-year accounts of 2007
    **{n: f"{BALO}{n[:4]}/{n[4:8]}/{n}.pdf" for n in ("200708150713127", "200711120717018", "200802110801019", "200805120805796", "200808060811368")},
    # 2010-2013: results and sales releases (the company's English text), accounts, annual documents, other releases
    **{f"FC{t}_{d}": f"{REG}{t[:3]}/{d[:4]}/{d[4:6]}/FC{t}_{d}.pdf" for t, d in (x.split("_") for x in """
        ECO014543_20100120 ECO014886_20100218 ECO014890_20100218 ECO015655_20100421 ECO016373_20100528 ECO016490_20100607 ECO017154_20100730
        ECO017156_20100730 ECO018098_20101020 ECO019517_20110217 ECO019519_20110217 ECO020375_20110420 ECO021165_20110601 ECO021892_20110729
        ECO021890_20110729 ECO022210_20110831 ECO022802_20111020 ECO024088_20120222 ECO024090_20120222 ECO024848_20120420 ECO026852_20120801 ECO026861_20120801
        ECO027670_20121025 ECO028851_20130221 ECO028849_20130221 ECO029561_20130423 ECO030799_20130731 ECO030801_20130731 ECO030806_20130731
        ECO031597_20131025 MAN095858_20100427 MAN145938_20110510 MAN132403_20120518""".split())},
    "rd2012": BNAINS + "20130321_Document_de_reference_2012_Schneider_Electric.pdf",
}
PAGES = {
    "am_20071023": "https://www.automation.com/article/schneider-electric-sales-up-in-third-quarter",
    "am_20080122": "https://www.automation.com/article/schneider-reports-record-growth-in-2007",
    "ts_20080421": TS + "croissance-organique-des-ventes-de-11-364033.html",
    "ts_20080801": TS + "releve-son-objectif-de-croissance-351222.html",
    "ts_20090731": TS + "schneider-electric-confirme-son-objectif-de-marge-313315.html",
    # 2010-2013: the hours of the four releases that came out on a Friday
    "ts_20100730": TS + "schneider-electric-releve-son-objectif-de-marge-pour-2010-277363.html",
    "ts_20110729": TS + "vise-une-marge-d-ebita-a-15-pour-2011-240101.html",
    "ts_20120420": TS + "croissance-organique-legerement-positive-sur-le-trimestre-214141.html",
    "ts_20131025": TS + "schneider-abaisse-ses-objectifs-2013-a-cause-d-effets-de-change-482103.html",
}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def main(d):
    os.makedirs(d, exist_ok=True)

    def pdf(x):
        name, url = x
        p = os.path.join(d, name + ".pdf")
        if not os.path.exists(p):
            b = get(url)
            assert b[:4] == b"%PDF", (name, "not a PDF")
            with open(p, "wb") as fh:
                fh.write(b)
        subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "pdf2text.py"), p], check=True,
                       stdout=subprocess.DEVNULL)

    def page(x):
        name, url = x
        p = os.path.join(d, name + ".txt")
        if not os.path.exists(p):
            t = re.sub(r"(?s)<(script|style).*?</\1>", " ", get(url).decode("utf-8", "replace"))
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))) + "\n")

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(pdf, URLS.items()))
    for x in PAGES.items():      # one at a time
        page(x)


if __name__ == "__main__":
    main(sys.argv[1])
