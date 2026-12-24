#!/usr/bin/env python3
"""
Download the SU documents (session scratchpad, never committed) and convert them to text for gen_su.py.

    python3 retro/generators/su/fetch_su.py DIR

Schneider Electric files nothing with the SEC. A generic client name, no contact address; each host's robots.txt was read first (2026-12-24):
  - echanges.dila.gouv.fr (no robots.txt, open index): the open-data server of the DILA, publisher of the French register of regulated
    information (info-financiere.gouv.fr). It holds the register's own files under the register's own names. The register's other file host,
    fr.ftp.opendatasoft.com, closes itself to robots, and so does the register's /api/: neither is used here;
  - www.journal-officiel.gouv.fr (/telechargements/ is open, /api/ is not): the BALO, the official gazette of compulsory notices;
  - www.se.com (/assets/, the results page and the newsroom are open): the company's own annual report 2006, accounts and releases from 2014 on;
  - www.bnains.org (closes nothing): an archive of the company's own PDFs, for documents older than the register;
  - www.automation.com (closes nothing): the company's English releases of October 2007 and January 2008, with their datelines;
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
    # 2014-2017: from February 2015 to October 2016 the company filed through another service, whose files DILA keeps under BWR
    **{f"FC{t}_{d}": f"{REG}{t[:3]}/{d[:4]}/{d[4:6]}/FC{t}_{d}.pdf" for t, d in (x.split("_") for x in """
        ECO032289_20140117 ECO032428_20140205 ECO032573_20140220 ECO032577_20140220 ECO032882_20140321 ECO033053_20140403 ECO033275_20140424 ECO034281_20140730
        ECO034283_20140730 ECO034768_20141001 ECO034986_20141029 BWR083373_20150219 BWR083375_20150219 BWR083959_20150320 BWR086711_20150720 BWR086973_20150729
        BWR088818_20151029 BWR088836_20151030 BWR089732_20151211 BWR089787_20151215 BWR090987_20160217 BWR092320_20160421 BWR094607_20160728 BWR094609_20160728
        BWR096480_20161027 ECO042122_20170109 ECO042725_20170317 ECO042851_20170403 ECO043041_20170420 ECO043539_20170601 ECO044143_20170727 ECO044155_20170727
        ECO044431_20170905 ECO044933_20171026 ECO044983_20171031""".split())},
    **{n: f"https://www.se.com/ww/en/assets/564/document/{u}.pdf" for n, u in (
        ("se_a2014", "15505/accounts-full-year-2014"), ("se_q12015", "57420/release-first-quarter-2015"), ("se_ah2015", "31557/accounts-half-year-2015"),
        ("se_a2015", "38133/accounts-full-year-2015"), ("se_fy2016", "66785/release-full-year-2016"), ("se_a2016", "63829/accounts-full-year-2016"),
        ("se_h12017", "18484/release-half-year-2017"))},
    **{f"rd{y}": f"{BNAINS}{d}_Document_de_reference_{y}_Schneider_Electric.pdf" for y, d in ((2013, "20140320"), (2014, "20150319"), (2015, "20160317"), (2016, "20170317"))},
    # 2018-2021: every address below is linked from se.com's results page (English or French), from bnains.org's page for the share or from DILA's index
    **{f"FC{t}_{d}": f"{REG}{t[:3]}/{d[:4]}/{d[4:6]}/FC{t}_{d}.pdf" for t, d in (x.split("_") for x in """
        ECO045711_20180125 ECO046056_20180301 ECO046267_20180319 ECO046835_20180501 ECO049825_20190214 ECO049827_20190214 ECO050236_20190318 ECO050303_20190325
        ECO050660_20190418 ECO051210_20190527 ECO051353_20190607 ECO053236_20191205 ECO053849_20200213 ECO055779_20200710 ECO056056_20200804 ECO056176_20200825 ECO056200_20200831 ECO057017_20201116
        ECO057035_20201117 ECO057312_20201217 ECO057976_20210303 ECO058199_20210319 ECO058240_20210323 ECO059410_20210628 ECO059855_20210730 ECO060958_20211130""".split())},
    **{n: f"https://www.se.com/ww/en/assets/564/document/{u}.pdf" for n, u in (
        ("se_fy2017", "29436/15-release-full-year-results-2017"), ("se_a2017", "50885/15-accounts-full-year-results-2017"), ("se_q12018", "27563/revenues-first-quarter-2018"),
        ("se_h12018", "23254/26-release-half-year-results-2018"), ("se_ah2018", "70191/26-accounts-half-year-results-2018"),
        ("se_h12019", "31621/25-release-half-year-results-2019"), ("se_ah2019", "20094/25-accounts-half-year-results-2019"),
        ("se_q32019", "72530/24-release-third-quarter-results-2019"), ("se_fy2019", "119965/release-full-year-2019-annual-results"),
        ("se_a2019", "119963/accounts-full-year-2019-annual-results"), ("se_q12020", "132160/release-2020-first-quarter-financial-results"),
        ("se_h12020", "150047/release-half-year-results-2020"), ("se_ah2020", "150050/accounts-half-year-results-2020"), ("se_q32020", "167073/release-third-quarter-revenues-2020"),
        ("se_fy2020", "189255/release-2020-full-year-financial-results"), ("se_a2020", "189253/accounts-full-year-results-2020"),
        ("se_q12021", "201107/release-first-quarter-revenues-2021"), ("se_ah2021", "220699/accounts-half-year-results-2021"), ("se_q32021", "234505/release-q3-2021-revenues"))},
    "se_q32018fr": "https://www.se.com/ww/fr/assets/342/document/45797/25-presentation-T32018_FR_vF.pdf.pdf",      # the release itself (8888/...) is gone from the site
    "se_q32018call": "https://www.se.com/ww/en/assets/564/document/61743/25-2018-transcript-third-quarter-results.pdf.pdf",      # a check on the slides only
    "rd2017": BNAINS + "20180316_Document_de_reference_2017_Schneider_Electric.pdf",
    "rd2018": BNAINS + "20190315_Document_de_reference_2018_Schneider_Electric.pdf",
    "rd2019": BNAINS + "20200317_Document_d_enregistrement_universel_2019_Schneider_Electric.pdf",
    "rd2020": BNAINS + "20210323_Document_d_enregistrement_universel_2020_Schneider_Electric.pdf",
}
PAGES = {
    "am_20071023": "https://www.automation.com/article/schneider-electric-sales-up-in-third-quarter",
    "am_20080122": "https://www.automation.com/article/schneider-reports-record-growth-in-2007",
    # the company's newsroom (2018-2021)
    "se_20200323": "https://www.se.com/ww/en/about-us/newsroom/news/press-releases/schneider-electric-update-on-covid-19-5ef4b0f61416ef783d4e2487",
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
