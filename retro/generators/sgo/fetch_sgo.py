#!/usr/bin/env python3
"""
Download the SGO documents (session scratchpad, never committed) and convert them to text for gen_sgo.py.

    python3 retro/generators/sgo/fetch_sgo.py DIR

Three official French registers, a generic client name, no contact address:
  - info-financiere.gouv.fr, the register of regulated information (dataset flux-amf-new-prod, ISIN FR0000125007);
  - bdif.amf-france.org, the AMF's own database (issuer RS00001264): registration documents and their update;
  - journal-officiel.gouv.fr, the BALO, the official gazette of compulsory legal notices (SIREN 542 039 532).
Each file keeps the register's own name; URLS below is the whole list. Later ranges append to it.
"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "retro-research/1.0"}
REG = "https://fr.ftp.opendatasoft.com/datadila/INFOFI/"
AMF = "https://bdif.amf-france.org/back/api/v1/documents/"
URLS = {
    "2007-024700": AMF + "2007/D.07-0247/D4E0BDEB77817EF77D6BCF3084870D9F6154AEB33770A96BAF5793449EAF7EAA.pdf",
    "2008-021400": AMF + "2008/D.08-0214/FD3709353884E192B8C7CE9877A83C4387E17037EA65E28D6499C0C9AC81A0C2.pdf",
    "2008-0214-A01-00": AMF + "2009/D.08-0214-A01/E2F7B7334D554E8F422A1FA562976B9D286E6D21D17092E1E945CA521130C99E.pdf",
    "2009-014900": AMF + "2009/D.09-0149/06D9C2AE63AF41551D439368CBEAA3E262E2EA9C5DDCF0E64DC60125C3847D0F.pdf",
    "2007-04135501": AMF + "2007/CP.07.041355/7450F6A2C7CE3745755043966527DC7A973F381FC92E4AB2C2782C43419232F7.PDF",
    "FCMAN093232_20090731": REG + "MAN/2009/07/FCMAN093232_20090731.pdf",
    "FCECO009038_20081022": REG + "ECO/2008/10/FCECO009038_20081022.pdf",
    "FCECO009340_20081112": REG + "ECO/2008/11/FCECO009340_20081112.pdf",
    "FCECO010536_20090220": REG + "ECO/2009/02/FCECO010536_20090220.pdf",
    "FCECO010805_20090318": REG + "ECO/2009/03/FCECO010805_20090318.pdf",
    "FCECO010903_20090326": REG + "ECO/2009/03/FCECO010903_20090326.pdf",
    "FCECO011387_20090429": REG + "ECO/2009/04/FCECO011387_20090429.pdf",
    "FCECO012562_20090723": REG + "ECO/2009/07/FCECO012562_20090723.pdf",
    "FCECO013545_20091022": REG + "ECO/2009/10/FCECO013545_20091022.pdf",
}
BALO = ["200709050713986", "200710310716207", "200804300804782", "200807300810882"]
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
            with open(p, "wb") as fh:
                fh.write(get(url))
        subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(__file__), "..", "..", "tools", "pdf2text.py"), p], check=True)

    def notice(n):                               # the gazette's own text field, one record per notice
        q = urllib.parse.urlencode({"where": f"fichiers_joints_fichier_pdf_text='{n}.pdf'", "limit": 1})
        r = json.loads(get("https://www.journal-officiel.gouv.fr/api/explore/v2.1/catalog/datasets/balo/records?" + q))
        assert r["total_count"] == 1, n
        with open(os.path.join(d, n + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(f"BALO {r['results'][0]['dateparution']}\n{r['results'][0]['ftcontent']}\n")

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(pdf, URLS.items()))
        list(ex.map(notice, BALO))


if __name__ == "__main__":
    main(sys.argv[1])
