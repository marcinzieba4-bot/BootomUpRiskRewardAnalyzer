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
    # 2010-2013 (gen_sgo_2010.py)
    "2010-019400": AMF + "2010/D.10-0194/2811167EE9C19A31BA685E706CE24331241CAFF2A7221D3AB25C92C70AB324AE.pdf",
    "2013-023500": AMF + "2013/D.13-0235/88833FBC9A32D9F5B702896FEAE39F692D1772C873BC533BED101E4481F008C3.pdf",
    "2012-021200": AMF + "2012/D.12-0212/02EA7E3DF06C3F2E678DBE48117F0D9E35FEA6D8C6EA43A91D4E3718EE7FE0AA.pdf",
    "2011-018900": AMF + "2011/D.11-0189/9DF9ABA969969827D1465DC5B67E80B7FCAF297DA45457D14107C8EA70F3B3CD.pdf",
    "FCECO014974_20100225": REG + "ECO/2010/02/FCECO014974_20100225.pdf",
    "FCECO015388_20100401": REG + "ECO/2010/04/FCECO015388_20100401.pdf",
    "FCECO015669_20100422": REG + "ECO/2010/04/FCECO015669_20100422.pdf",
    "FCECO016719_20100630": REG + "ECO/2010/06/FCECO016719_20100630.pdf",
    "FCECO017141_20100729": REG + "ECO/2010/07/FCECO017141_20100729.pdf",
    "FCECO018031_20101013": REG + "ECO/2010/10/FCECO018031_20101013.pdf",
    "FCECO018117_20101021": REG + "ECO/2010/10/FCECO018117_20101021.pdf",
    "FCECO019610_20110224": REG + "ECO/2011/02/FCECO019610_20110224.pdf",
    "FCECO020034_20110330": REG + "ECO/2011/03/FCECO020034_20110330.pdf",
    "FCECO020529_20110428": REG + "ECO/2011/04/FCECO020529_20110428.pdf",
    "FCECO021232_20110607": REG + "ECO/2011/06/FCECO021232_20110607.pdf",
    "FCECO021371_20110620": REG + "ECO/2011/06/FCECO021371_20110620.pdf",
    "FCECO021872_20110728": REG + "ECO/2011/07/FCECO021872_20110728.pdf",
    "FCECO022860_20111025": REG + "ECO/2011/10/FCECO022860_20111025.pdf",
    "FCECO024050_20120216": REG + "ECO/2012/02/FCECO024050_20120216.pdf",
    "FCECO024487_20120326": REG + "ECO/2012/03/FCECO024487_20120326.pdf",
    "FCECO025105_20120503": REG + "ECO/2012/05/FCECO025105_20120503.pdf",
    "FCECO025479_20120601": REG + "ECO/2012/06/FCECO025479_20120601.pdf",
    "FCECO026766_20120726": REG + "ECO/2012/07/FCECO026766_20120726.pdf",
    "FCECO027693_20121025": REG + "ECO/2012/10/FCECO027693_20121025.pdf",
    "FCECO028439_20130114": REG + "ECO/2013/01/FCECO028439_20130114.pdf",
    "FCECO028490_20130117": REG + "ECO/2013/01/FCECO028490_20130117.pdf",
    "FCECO028839_20130220": REG + "ECO/2013/02/FCECO028839_20130220.pdf",
    "FCECO029275_20130330": REG + "ECO/2013/03/FCECO029275_20130330.pdf",
    "FCECO029636_20130425": REG + "ECO/2013/04/FCECO029636_20130425.pdf",
    "FCECO030396_20130702": REG + "ECO/2013/07/FCECO030396_20130702.pdf",
    "FCECO030439_20130703": REG + "ECO/2013/07/FCECO030439_20130703.pdf",
    "FCECO030677_20130724": REG + "ECO/2013/07/FCECO030677_20130724.pdf",
    "FCECO031578_20131024": REG + "ECO/2013/10/FCECO031578_20131024.pdf",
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
