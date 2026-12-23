#!/usr/bin/env python3
"""
Download the documents behind retro/facts/RHO.json (2008-2009) and convert each to DIR/<name>.txt.

    python3 retro/generators/rho/fetch_rho.py DIR

Roche files no annual or quarterly report with the SEC. Annual reports come from KU Leuven's library, two reports from the company's own file
server, the sales releases from sites that reprint them, and the releases on Ventana and Genentech from EDGAR (tender offer exhibits).
Not used, whatever they hold: assets.roche.com (its robots.txt reserves the content against AI training), www.annualreports.com (its robots.txt
closes the PDF folder) and yumpu.com (the same reservation). A generic client name, never a personal address. PDFs need poppler's pdftotext.
"""
import concurrent.futures as cf
import html
import os
import re
import subprocess
import sys
import time
import urllib.request

UA = "BottomUpRetro research-bot"
KUL = "https://bib.kuleuven.be/files/ebib/jaarverslagen/ROCHE_{}.pdf"
CWP = "https://assets.cwp.roche.com/f/126832/"
WPN, PN = "https://www.worldpharmanews.com/roche/", "https://www.pharmanews.eu/roche/"
SEC = "https://www.sec.gov/Archives/edgar/data/"
URLS = {
    "ar1999": KUL.format(1999), "ar2000": KUL.format(2000), "ar2002": KUL.format(2002), "ar2003": KUL.format(2003), "fr2005": CWP + "4ff92c8f51/fb05e.pdf",
    "ar2006": KUL.format(2006), "hy2007": CWP + "ed5cbcaed9/hy07e.pdf", "ar2007": KUL.format(2007), "ar2008": KUL.format(2008),
    "9m2007": WPN + "170-strong-sales-growth-in-the-first-nine-months-of-2007",
    "h12008": "https://www.swiss-press.com/en/roche-posts-very-good-results-strong-market/312912",
    "9m2008": WPN + "579-roche-posts-sustained-double-digit-sales-growth-for-the-first-nine-months-of-2008",
    "q12009": WPN + "755-roche-strongly-outperforms-market-in-first-quarter",
    "9m2009": PN + "352-roche-reports-further-accelerated-sales-growth-in-third-quarter",
    "ventana1": SEC + "889131/000095010308000100/dp08279_ex-a5xvii.htm", "ventana2": SEC + "889131/000095010308000395/dp08700_ex-a5xxi.htm",
    "genentech0": SEC + "318771/000031877108000015/dna-10q_0208.htm",
    "genentech1": SEC + "318771/000095012309002224/y74405exv99waw5wxxxvii.htm", "genentech2": SEC + "318771/000095010309000440/dp12679_ex-a5xxxxiii.htm",
    "genentech3": SEC + "318771/000095010309000520/dp12786_ex-a5li.htm",
}


def page_text(raw):
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</(p|tr|h\d|li|div)>|<br[^>]*>", "\n", t)))
    return "\n".join(x for x in (re.sub(r"\s+", " ", line).strip() for line in t.split("\n")) if x)


def fetch(name, d):
    out = os.path.join(d, name + ".txt")
    if os.path.exists(out):
        return f"{name}: there already"
    url = URLS[name]
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=50) as r:
                body = r.read()
            break
        except OSError as e:
            if getattr(e, "code", None) in (401, 403, 404, 410) or i == 3:      # a refusal is final: no way round it
                return f"{name}: FAILED {e}"
            time.sleep(2 ** i)
    if url.endswith(".pdf"):
        pdf = os.path.join(d, name + ".pdf")
        with open(pdf, "wb") as fh:
            fh.write(body)
        subprocess.run(["pdftotext", "-layout", pdf, out], check=True)
    else:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(page_text(body.decode("utf-8", errors="replace")))
    return f"{name}: {os.path.getsize(out):,} bytes"


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    with cf.ThreadPoolExecutor(5) as ex:
        res = list(ex.map(lambda n: fetch(n, sys.argv[1]), URLS))
    print("\n".join(res))
    sys.exit(any("FAILED" in r for r in res))
