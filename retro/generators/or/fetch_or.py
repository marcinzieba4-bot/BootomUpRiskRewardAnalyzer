#!/usr/bin/env python3
"""
Download the L'Oréal documents (session scratchpad, never committed) and convert them to text for gen_or.py.

    python3 retro/generators/or/fetch_or.py DIR

Three official French registers and one financial site that reprinted the company's releases; a generic client name, no contact address:
  - bdif.amf-france.org, the AMF's own database (issuer RS00001556): the documents de référence and the older releases;
  - info-financiere.gouv.fr, the register of regulated information (dataset flux-amf-new-prod, ISIN FR0000120321): releases from October 2008;
  - journal-officiel.gouv.fr, the BALO, the official gazette of compulsory legal notices (SIREN 632 012 100);
  - francebourse.com, whose pages reprint five releases of 2008-2009 that none of the registers holds.
The company's own site is not used: its robots.txt reserves the content against AI training ("ai-train=no"), and this archive is training data.
Later ranges append to the lists below.
"""
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "retro-research/1.0"}
REG = "https://fr.ftp.opendatasoft.com/datadila/INFOFI/CNS/"
AMF = "https://bdif.amf-france.org/back/api/v1/documents/"
URLS = {
    "D.07-0241": AMF + "2007/D.07-0241/5EDEE311475E733091CDA2160DB48FACD4876E07667C12AFB22CFFCA73930BFF.pdf",
    "D.08-0153": AMF + "2008/D.08-0153/3DC39B9C5A5B7EDE2310F595F01CCEE1A17A6D6624D7A103D3F6F4162A5EDCF6.pdf",
    "D.09-0141": AMF + "2009/D.09-0141/B59F504DB2C25E167D4EC53D9143041B3B49450FB2967D4F5FAA63870DA7C0AC.pdf",
    "D.07-0241-fiche": AMF + "2007/D.07-0241/7867E1AC338BD16FA6CD7C85DBB5DFD0C9D344189E703B782DD884952B241E94.pdf",
    "D.08-0153-fiche": AMF + "2008/D.08-0153/1380CF56E231AA933D82DE623EFE40D44FBF43DFF824B10BD4A6130CF35C1614.pdf",
    "D.09-0141-fiche": AMF + "2009/D.09-0141/B54495C2B61EC5269D88FE3165B87BF923100F4D1C7FA54BE56D65D64100A1F5.pdf",
    "CP.06.028179": AMF + "2006/CP.06.028179/90ACD41FA29F8598637F0E71B14834D9E33E0992BBEFA14BD3852A2EEF3A9C42.PDF",
    "FCCNS014781_20081030": REG + "2008/10/FCCNS014781_20081030.pdf",
    "FCCNS017260_20090216": REG + "2009/02/FCCNS017260_20090216.pdf",
    "FCCNS019261_20090506": REG + "2009/05/FCCNS019261_20090506.pdf",
    "FCCNS021890_20090827": REG + "2009/08/FCCNS021890_20090827.pdf",
    "FCCNS023487_20091105": REG + "2009/11/FCCNS023487_20091105.pdf",
}
# the company's releases as France Bourse reprints them (web pages, tags stripped)
PAGES = {f"fb_{n}": f"https://www.francebourse.com/fiche_news_{n}.fb" for n in (22761, 23729, 26030, 28990, 49168)}
BALO = ["2005021682595", "200708060712404", "200709210714509", "200711140717083", "200802080800929", "200805140806146", "200808130811405"]
balo_url = lambda n: f"https://www.journal-officiel.gouv.fr/telechargements/BALO/pdf/{n[:4]}/{n[4:8]}/{n}.pdf"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()


def main(d):
    os.makedirs(d, exist_ok=True)

    def pdf(x):
        name, url = x
        p = os.path.join(d, name + ".pdf")
        if not os.path.exists(p):
            b = get(url)
            with open(p, "wb") as fh:
                fh.write(b)
        subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "pdf2text.py"), p], check=True)

    def notice(n):                               # the gazette's own text field, one record per notice
        q = urllib.parse.urlencode({"where": f"fichiers_joints_fichier_pdf_text='{n}.pdf'", "limit": 1})
        r = json.loads(get("https://www.journal-officiel.gouv.fr/api/explore/v2.1/catalog/datasets/balo/records?" + q))
        assert r["total_count"] == 1, n
        with open(os.path.join(d, n + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(f"BALO {r['results'][0]['dateparution']}\n{r['results'][0]['ftcontent']}\n")

    def page(x):                                 # only the release: the site's own menus carry the day of the download
        name, url = x
        p = os.path.join(d, name + ".txt")
        if os.path.exists(p):
            return
        t = re.sub(r"(?s)<(script|style).*?</\1>", " ", get(url).decode("utf-8", "replace"))
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t)))
        i, j = t.index("Article du "), t.index("Imprimer cette page")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(t[i:j].strip() + "\n")

    with ThreadPoolExecutor(5) as ex:
        list(ex.map(pdf, URLS.items()))
        list(ex.map(page, PAGES.items()))
        list(ex.map(notice, BALO))


if __name__ == "__main__":
    main(sys.argv[1])
