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
    # 2010-2013
    "D.10-0131-fiche": AMF + "2010/D.10-0131/2CA132A37B606847D510612CD9CCE1EC949B0E22347AD75BB98DECC839D6DF00.pdf",
    "D.10-0131": AMF + "2010/D.10-0131/DEC78A6D6A67AB07E3B083A0BC3553D9BA1330B58E1CA750A50F9DA8FA724B8D.pdf",
    "D.11-0143-fiche": AMF + "2011/D.11-0143/C45F24A0B79B0B4FA067B5AE83ED81D68C065185A0A9647994329387DA290F6F.pdf",
    "D.11-0143": AMF + "2011/D.11-0143/6150168126A2AAF626B6ECE5642B4A318AF8C67616BB35FEE3E37F9C178A3592.pdf",
    "D.11-0143-ra": AMF + "2011/D.11-0143/387B299AC4B8B27D01B994F02712C3C016FA8AE74B70434BD0F358642610847A.pdf",
    "D.12-0155-fiche": AMF + "2012/D.12-0155/654C1D251B5A8BB481A0B06C3CBB62B210D7E7ECD350F3E861276308D07FA95B.pdf",
    "D.12-0155": AMF + "2012/D.12-0155/FC08D2E61F0D5885E96E54279B5540F311EE2F3BF64A8A7FF03D65596AB0C9EB.pdf",
    "D.13-0171-fiche": AMF + "2013/D.13-0171/C0CF8F6D01C51F740B211D7B79214F9D9B3964DE83FD7C129F4FEF1C51DC022E.pdf",
    "D.13-0171": AMF + "2013/D.13-0171/FFB5F0E76FB9A346B27B24173DAC1B67A350165CD86A7E651DF2FBFFB7165626.pdf",
    "FCCNS024439_20100105": REG + "2010/01/FCCNS024439_20100105.pdf",
    "FCCNS025389_20100215": REG + "2010/02/FCCNS025389_20100215.pdf",
    "FCCNS026690_20100421": REG + "2010/04/FCCNS026690_20100421.pdf",
    "FCCNS026739_20100422": REG + "2010/04/FCCNS026739_20100422.pdf",
    "FCCNS027942_20100601": REG + "2010/06/FCCNS027942_20100601.pdf",
    "FCCNS028794_20100712": REG + "2010/07/FCCNS028794_20100712.pdf",
    "FCCNS029600_20100825": REG + "2010/08/FCCNS029600_20100825.pdf",
    "FCCNS030722_20101021": REG + "2010/10/FCCNS030722_20101021.pdf",
    "FCCNS100345_20101213": REG + "2010/12/FCCNS100345_20101213.pdf",
    "FCCNS100378_20101213": REG + "2010/12/FCCNS100378_20101213.pdf",
    "FCCNS101337_20110210": REG + "2011/02/FCCNS101337_20110210.pdf",
    "FCCNS101606_20110225": REG + "2011/02/FCCNS101606_20110225.pdf",
    "FCCNS102653_20110419": REG + "2011/04/FCCNS102653_20110419.pdf",
    "FCCNS104787_20110712": REG + "2011/07/FCCNS104787_20110712.pdf",
    "FCCNS105647_20110830": REG + "2011/08/FCCNS105647_20110830.pdf",
    "FCCNS106994_20111107": REG + "2011/11/FCCNS106994_20111107.pdf",
    "FCCNS107132_20111110": REG + "2011/11/FCCNS107132_20111110.pdf",
    "FCCNS107653_20111215": REG + "2011/12/FCCNS107653_20111215.pdf",
    "FCCNS108525_20120213": REG + "2012/02/FCCNS108525_20120213.pdf",
    "FCCNS109681_20120412": REG + "2012/04/FCCNS109681_20120412.pdf",
    "FCCNS110020_20120426": REG + "2012/04/FCCNS110020_20120426.pdf",
    "FCCNS111846_20120713": REG + "2012/07/FCCNS111846_20120713.pdf",
    "FCCNS112095_20120726": REG + "2012/07/FCCNS112095_20120726.pdf",
    "FCCNS112610_20120828": REG + "2012/08/FCCNS112610_20120828.pdf",
    "FCCNS113660_20121024": REG + "2012/10/FCCNS113660_20121024.pdf",
    "FCCNS113821_20121031": REG + "2012/10/FCCNS113821_20121031.pdf",
    "FCCNS113935_20121106": REG + "2012/11/FCCNS113935_20121106.pdf",
    "FCCNS114299_20121126": REG + "2012/11/FCCNS114299_20121126.pdf",
    "FCCNS115546_20130211": REG + "2013/02/FCCNS115546_20130211.pdf",
    "FCCNS116816_20130415": REG + "2013/04/FCCNS116816_20130415.pdf",
    "FCCNS116941_20130418": REG + "2013/04/FCCNS116941_20130418.pdf",
    "FCCNS119077_20130716": REG + "2013/07/FCCNS119077_20130716.pdf",
    "FCCNS119868_20130815": REG + "2013/08/FCCNS119868_20130815.pdf",
    "FCCNS120012_20130829": REG + "2013/08/FCCNS120012_20130829.pdf",
    "FCCNS120916_20131015": REG + "2013/10/FCCNS120916_20131015.pdf",
    "FCCNS120977_20131017": REG + "2013/10/FCCNS120977_20131017.pdf",
    "FCCNS121212_20131030": REG + "2013/10/FCCNS121212_20131030.pdf",
    "FCCNS121744_20131119": REG + "2013/11/FCCNS121744_20131119.pdf",
    "FCCNS121905_20131129": REG + "2013/11/FCCNS121905_20131129.pdf",
    "FCCNS122179_20131213": REG + "2013/12/FCCNS122179_20131213.pdf",
}
# the company's releases as France Bourse reprints them (web pages, tags stripped)
PAGES = {f"fb_{n}": f"https://www.francebourse.com/fiche_news_{n}.fb" for n in (22761, 23729, 26030, 28990, 49168)}
BALO = ["2005021682595", "200708060712404", "200709210714509", "200711140717083", "200802080800929", "200805140806146", "200808130811405"]
balo_url = lambda n: f"https://www.journal-officiel.gouv.fr/telechargements/BALO/pdf/{n[:4]}/{n[4:8]}/{n}.pdf"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()


OVERPRINTED = {"FCCNS102653_20110419"}        # the first-quarter 2011 release prints parts of its words twice


def overprinted(p):
    """Text of a PDF that prints parts of its words twice, one on top of the other: a word whose box lies inside the box of another on its line is dropped."""
    x = subprocess.run(["pdftotext", "-bbox", p, "-"], check=True, capture_output=True, text=True).stdout
    out = []
    for page in x.split("<page ")[1:]:
        lines = {}
        for a, b, c, d, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page):
            lines.setdefault(round(float(d)), []).append((float(a), float(c), html.unescape(w)))
        for y in sorted(lines):
            ws = lines[y]
            keep = [v for i, v in enumerate(ws) if not any(j != i and u[0] <= v[0] + 0.1 and v[1] <= u[1] + 0.1 and (u[1] - u[0] > v[1] - v[0] + 0.05 or j < i) for j, u in enumerate(ws))]
            out.append(" ".join(w for _, _, w in sorted(keep)))
        out.append("")
    return "\n".join(out)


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
        if name in OVERPRINTED:
            with open(p[:-4] + ".txt", "w", encoding="utf-8") as fh:
                fh.write(overprinted(p))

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
