#!/usr/bin/env python3
"""
Download the AIR (EADS N.V.) documents (session scratchpad, never committed) and convert them to text for gen_air.py.

    python3 retro/generators/air/fetch_air.py DIR

Two sources, a generic client name, no contact address:
  - cnmv.es, the official register of the Spanish securities regulator (EADS was also listed in Madrid): every release with its
    registration time, index at https://www.cnmv.es/portal/HR/BusquedaHR. robots.txt closes only *.shtml pages;
  - the company's own site, files under /sites/default/files/2021-07/. A bot check answers some requests with a short HTML page
    instead of the file. Such an answer is a refusal: this script reports it and never repeats the request in the same run. The files
    below are the ones it served on 2026-12-24.
Each PDF gets NAME.txt (pdftotext -layout) and NAME.raw.txt (reading order, for sentences in two-column pages).
"""
import os
import subprocess
import sys
import time
import urllib.request

UA = {"User-Agent": "retro-research/1.0"}
SITE = "https://www.airbus.com/sites/default/files/2021-07/"
CNMV = {      # registration number: (registered, Madrid time; document)
    "17979": ("2005-03-09 18:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=Vilv2ExK8MkCv6xb052R8noVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "20169": ("2006-03-08 09:02", "https://www.cnmv.es/webservices/verdocumento/ver?e=%2bjE2LkiCjc0gmd4EQgoi9noVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "21167": ("2006-07-27 11:11", "https://www.cnmv.es/webservices/verdocumento/ver?e=dNkrAqgBwvciqFNjnUbUW3oVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "21805": ("2006-11-08 10:16", "https://www.cnmv.es/webservices/verdocumento/ver?e=RADzio8GLRiLpNjmvyNG6noVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "22914": ("2007-03-09 08:28", "https://www.cnmv.es/webservices/verdocumento/ver?e=8e4Hhwv0wKbfkZfuSKcv4HoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "23445": ("2007-05-10 08:18", "https://www.cnmv.es/webservices/verdocumento/ver?e=MWHrGsY%2bZGvxDKYX9M1V%2fXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "24000": ("2007-07-26 08:45", "https://www.cnmv.es/webservices/verdocumento/ver?e=q6E4ncn8yz0mmu2R%2fz1fHHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26254": ("2008-05-13 11:07", "https://www.cnmv.es/webservices/verdocumento/ver?e=zZDemh0tJ17%2b1iEJdZQl3HoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "24004": ("2007-07-26 10:21", "https://www.cnmv.es/webservices/verdocumento/ver?e=XdnmeSYtEbMPKF5Pn3BOVHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "85518": ("2007-11-05 08:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=1tKvBvOlUzP0rXCeD7t%2fgHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "85543": ("2007-11-05 18:05", "https://www.cnmv.es/webservices/verdocumento/ver?e=CDSa63yNKRdp0suu7328KHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "24610": ("2007-11-08 08:24", "https://www.cnmv.es/webservices/verdocumento/ver?e=6waNBUhZJ68EBYa6V1tA%2bnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "24614": ("2007-11-08 10:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=tuSAQei7Vy3KPGBCeydFJHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "25774": ("2008-03-11 08:57", "https://www.cnmv.es/webservices/verdocumento/ver?e=xPqgBKpuYQEjF3dKIFwJfnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26256": ("2008-05-13 12:40", "https://www.cnmv.es/webservices/verdocumento/ver?e=SL3H%2fH1i6gtXLp1tKOMuHXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26273": ("2008-05-14 08:59", "https://www.cnmv.es/webservices/verdocumento/ver?e=VHTJ84adoSw2juQuSPNctnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26276": ("2008-05-14 11:26", "https://www.cnmv.es/webservices/verdocumento/ver?e=8N0sVuZU8N8PlZDfkFmBYHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26351": ("2008-05-27 11:59", "https://www.cnmv.es/webservices/verdocumento/ver?e=pzFPjKHJ3aNcWnMtHIH%2fN3oVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26926": ("2008-07-30 09:03", "https://www.cnmv.es/webservices/verdocumento/ver?e=iRH0SmbXvcHDbex6TCNWUnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "26936": ("2008-07-30 14:05", "https://www.cnmv.es/webservices/verdocumento/ver?e=XzEnCQ5GRMOYqXxSeLR4%2fHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "27656": ("2008-11-14 09:01", "https://www.cnmv.es/webservices/verdocumento/ver?e=yhAf4U8%2b2u90KXm4DP72anoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "27661": ("2008-11-14 14:08", "https://www.cnmv.es/webservices/verdocumento/ver?e=5a5BPfjjp0htxznUVHgKJnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "27930": ("2009-01-12 08:40", "https://www.cnmv.es/webservices/verdocumento/ver?e=EOL6rMA4LoUUVGMaQjobRXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "28323": ("2009-03-10 08:51", "https://www.cnmv.es/webservices/verdocumento/ver?e=kzYkKjhQxTlnPCX2NyndwHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "105350": ("2009-03-11 09:26", "https://www.cnmv.es/webservices/verdocumento/ver?e=0rQjXqXFHbnT5gOyMH7m17ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "28688": ("2009-05-12 08:54", "https://www.cnmv.es/webservices/verdocumento/ver?e=vkjcYgixDAw1RrjPLGkFTXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "108236": ("2009-05-12 09:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=GnM2yo7F%2bHN7gTYlmnzrqbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "109289": ("2009-06-02 12:26", "https://www.cnmv.es/webservices/verdocumento/ver?e=ireRLijVvRC1%2fshOU%2b8nb7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "29340": ("2009-07-28 08:53", "https://www.cnmv.es/webservices/verdocumento/ver?e=bru4GRphkRS5z8VNXZvjXnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "29346": ("2009-07-28 13:00", "https://www.cnmv.es/webservices/verdocumento/ver?e=dZZZsXb8K8jhu24MHx55VXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "30043": ("2009-11-16 09:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=xqR02Uq34PgbwSlw53CE6HoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "116360": ("2009-11-16 15:04", "https://www.cnmv.es/webservices/verdocumento/ver?e=38AA1NZGhkfWjEpquOHanrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
}
COMPANY = [
    "annual-report-reference-document-2001-en",
    "result_pre_fy_2002_en",
    "annual-report02-annual-review-en",
    "eads-financial-statements-and-corporate-governance-2003",
    "result_pre_fy_2004_en",
    "result_pre_fy_2005_en",
    "result_pre_fy_2006_en",
    "annual-review-2006",
    "financial-statements-and-corporate-governance-2006",
    "result_pre_h1_2006_en",
    "result_pre_q3_2006_en",
    "result_pre_q1_2006_en",
    "result_pre_h1_2007_en",
    "result_pre_q3_2007_en",
    "result_pre_fy_2007_en",
    "annual-review-2007",
    "financial-statements-and-corporate-governance-2007",
    "Full_year_earnings_2008_en_0",
    "annual-report08-annual-review-en",
    "annual-report08-financial-statements-2008-en",
    "annual-report08-registration-document-business-governance-en-08-1",
    "eads-annual-report-2004",
    "1st_Quarter_earnings_2009_en",
    "eads-annual-review-2009-bringing-our-world-together",
]
URLS = {**{f"R{n}": u for n, (_, u) in CNMV.items()}, **{n: f"{SITE}{n}.pdf" for n in COMPANY}}


def main(d):
    os.makedirs(d, exist_ok=True)
    refused = []
    for name, url in URLS.items():
        pdf = os.path.join(d, name + ".pdf")
        if not os.path.exists(pdf):
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            time.sleep(1)
            if not b.startswith(b"%PDF"):
                refused.append(name)
                continue
            with open(pdf, "wb") as fh:
                fh.write(b)
        subprocess.run(["pdftotext", "-layout", pdf, os.path.join(d, name + ".txt")], check=True, stderr=subprocess.DEVNULL)
        subprocess.run(["pdftotext", pdf, os.path.join(d, name + ".raw.txt")], check=True, stderr=subprocess.DEVNULL)
    print(len(URLS) - len(refused), "documents;", "refused by the site, not repeated: " + ", ".join(refused) if refused else "none refused")


if __name__ == "__main__":
    main(sys.argv[1])
