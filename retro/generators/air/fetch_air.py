#!/usr/bin/env python3
"""
Download the AIR (EADS N.V.) documents (session scratchpad, never committed) and convert them to text for gen_air.py.

    python3 retro/generators/air/fetch_air.py DIR

One source, a generic client name, no contact address: cnmv.es, the official register of the Spanish securities regulator (EADS was also
listed in Madrid), index at https://www.cnmv.es/portal/HR/BusquedaHR. robots.txt closes only *.shtml pages; the legal notice allows other use
of the information if it is reproduced faithfully and the source is named (both read 2026-12-24). The company's own site is not used: its terms
prohibit extracting or re-using its content (read 2026-12-24). Older releases and accounts are scans without a text layer: gen_air.py holds the
figures read from their pages.
For 2022-2026 a second register is used, the Dutch regulator's (www.afm.nl, below).
Each PDF gets NAME.txt (pdftotext -layout) and NAME.raw.txt (reading order, for sentences in two-column pages).
"""
import html
import io
import os
import re
import subprocess
import sys
import time
import urllib.request
import zipfile

UA = {"User-Agent": "retro-research/1.0"}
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
    "9839": ("2001-03-19 11:38", "https://www.cnmv.es/webservices/verdocumento/ver?e=iAE%2f1ToZMgDWg6rofeyjph%2f4NXo3a%2fZf%2bL1UYBcVzRF1eq1W238ebQFWOKTuGvYU"),
    "12157": ("2002-03-21 17:54", "https://www.cnmv.es/webservices/verdocumento/ver?e=CZJcFFO7wyUWt%2bXGq%2bFiSHoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "13951": ("2003-03-10 08:18", "https://www.cnmv.es/webservices/verdocumento/ver?e=sUL1u2WZNi%2fQS3cd2MY7RXoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "15979": ("2004-03-08 08:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=KGjI4HBS9sc2i9POL8xwznoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "17975": ("2005-03-09 08:43", "https://www.cnmv.es/webservices/verdocumento/ver?e=CPxGEEYGSpC7im6USdDjq3oVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "20636": ("2006-05-16 08:41", "https://www.cnmv.es/webservices/verdocumento/ver?e=RWqnLcMg3KvIkacgXQoYN3oVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "65986": ("2006-04-24 13:26", "https://www.cnmv.es/webservices/verdocumento/ver?e=iABuDROh0RIOdRmRgdTSRnoVWDfesgkpo6eZDnmbdpma3phc%2fKDdGHMm7I9fO0VE"),
    "113729": ("2009-09-15 08:22", "https://www.cnmv.es/webservices/verdocumento/ver?e=020kWLkTYtsIFyL3GLXoqrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
}
# the annual accounts the register holds as scans, by file number: (date the register shows, address)
AUDITA = {
    "8458": ("2004-07-21", "https://www.cnmv.es/AUDITA/2003/8458.pdf"),
    "10177": ("2007-06-14", "https://www.cnmv.es/AUDITA/2006/10177.pdf"),      # the register shows 2007-06-13, two letters bound into the file say 2007-06-14
}
# 2010-2013: the releases read for the second range (gen_air_2010.py)
CNMV_2010 = {
    "122088": ("2010-03-09 08:33", "https://www.cnmv.es/webservices/verdocumento/ver?e=oQVgwAm9zA%2bBxYosMImFKrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "122089": ("2010-03-09 08:36", "https://www.cnmv.es/webservices/verdocumento/ver?e=yhaZ5XdU5t8HfzKS8HUc3bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "125309": ("2010-05-14 08:36", "https://www.cnmv.es/webservices/verdocumento/ver?e=YDSaQFtYI1Gv9lgCOiDE%2fLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "128778": ("2010-07-30 09:54", "https://www.cnmv.es/webservices/verdocumento/ver?e=S0n5RSW9pFFQZpW1LdNL7Lojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "128818": ("2010-07-30 11:46", "https://www.cnmv.es/webservices/verdocumento/ver?e=zAFZTJ117k6vAkJ7kLGYPbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "130626": ("2010-09-22 16:46", "https://www.cnmv.es/webservices/verdocumento/ver?e=WDfcSfKNmsEHeu8SImbRC7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "132784": ("2010-11-08 09:25", "https://www.cnmv.es/webservices/verdocumento/ver?e=SaOy9%2bZNauympCysWNU%2bG7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "132948": ("2010-11-12 07:42", "https://www.cnmv.es/webservices/verdocumento/ver?e=V%2fCQveX2s0r%2fIq7lipBcx7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "139870": ("2011-03-09 12:13", "https://www.cnmv.es/webservices/verdocumento/ver?e=2%2b0NUmYr1dV0H9g2ZeHDFrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "141113": ("2011-03-29 08:24", "https://www.cnmv.es/webservices/verdocumento/ver?e=mdUKXO%2by%2fyR82dDaIrfEvrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "141896": ("2011-04-07 15:33", "https://www.cnmv.es/webservices/verdocumento/ver?e=blACNvrP7zSnqPW8X8hBgbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "143897": ("2011-05-13 10:52", "https://www.cnmv.es/webservices/verdocumento/ver?e=W71zXwVbJfyjEBuPBBo3JLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "144218": ("2011-05-20 12:12", "https://www.cnmv.es/webservices/verdocumento/ver?e=1NPaJ3waQLRcd3rhr5%2bhubojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "148344": ("2011-07-27 11:45", "https://www.cnmv.es/webservices/verdocumento/ver?e=mWNDFNV6dkBaG5BRU3fHjLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "148617": ("2011-07-29 10:47", "https://www.cnmv.es/webservices/verdocumento/ver?e=O3AV2pU9ms8kyYNFJvXQybojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "148725": ("2011-08-02 07:10", "https://www.cnmv.es/webservices/verdocumento/ver?e=CpeQ2LtHsCTRi%2bMTVp5vr7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "153071": ("2011-11-10 08:11", "https://www.cnmv.es/webservices/verdocumento/ver?e=DAznr38avGaQJYVlTeXDpLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "159897": ("2012-03-08 08:00", "https://www.cnmv.es/webservices/verdocumento/ver?e=QJs%2fS2SskAb%2b2UrwzzeqaLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "164139": ("2012-05-16 09:33", "https://www.cnmv.es/webservices/verdocumento/ver?e=NCaqSRnmcmCfYnc9yRzqHbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "171141": ("2012-07-27 08:17", "https://www.cnmv.es/webservices/verdocumento/ver?e=KlzOmyRl38jyYJC5N9ti7rojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "173502": ("2012-09-12 19:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=Yt3ZKsvltg2Dwjws5p4F2bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "174685": ("2012-10-10 15:53", "https://www.cnmv.es/webservices/verdocumento/ver?e=Gnalft7dpXUjifjeulId07ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "176449": ("2012-11-08 10:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=v5tAYSFytCzTOlxTrPaCJrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "178394": ("2012-12-05 18:51", "https://www.cnmv.es/webservices/verdocumento/ver?e=l8GcD9L6ifB1zHJ77ypnOLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "182818": ("2013-02-27 09:21", "https://www.cnmv.es/webservices/verdocumento/ver?e=ni5ExNLN%2b6JIom0JDB1Vwbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "182822": ("2013-02-27 10:01", "https://www.cnmv.es/webservices/verdocumento/ver?e=9Ax%2fZ%2bpT1Qq0ZvhjgnVuWLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "184572": ("2013-03-27 21:44", "https://www.cnmv.es/webservices/verdocumento/ver?e=WwPK2iiqDK1Fg8dxF8KS2bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "184704": ("2013-04-03 12:59", "https://www.cnmv.es/webservices/verdocumento/ver?e=VGjwFRh2vtsN%2fuUpaQUaXbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "184997": ("2013-04-09 13:53", "https://www.cnmv.es/webservices/verdocumento/ver?e=lk%2bJ%2bGm8%2fbWvMQWskNa3ILojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "185277": ("2013-04-17 16:50", "https://www.cnmv.es/webservices/verdocumento/ver?e=uYjU0MgPBMYD5%2bV1dbtjdLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "187208": ("2013-05-14 08:31", "https://www.cnmv.es/webservices/verdocumento/ver?e=bA4s4PSDEmVb5K%2fS0Pp3l7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "190099": ("2013-07-04 14:29", "https://www.cnmv.es/webservices/verdocumento/ver?e=BR1hNUSSGP3Vy8Dq7Q6WG7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "191392": ("2013-07-31 07:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=35OH7zJX%2fDeolco0EErN17ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "193476": ("2013-10-04 16:26", "https://www.cnmv.es/webservices/verdocumento/ver?e=pztzbK%2bZmLwKQZzmqLj93bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "195180": ("2013-11-14 11:57", "https://www.cnmv.es/webservices/verdocumento/ver?e=0cfbkA3xQbTqcrAzOOuOdbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "196634": ("2013-12-10 09:47", "https://www.cnmv.es/webservices/verdocumento/ver?e=u2VrqFhCPW5nPjg83PUgyrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "196708": ("2013-12-11 18:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=eF%2fzjU360bUJbgK%2bRw%2b6O7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
}
CNMV.update(CNMV_2010)
# 2014-2017: the documents read for the third range (gen_air_2014.py)
CNMV_2014 = {
    "198329": ("2014-01-03 19:29", "https://www.cnmv.es/webservices/verdocumento/ver?e=QwjN01%2fZw6AghkSrUxJeObojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "200903": ("2014-02-26 09:06", "https://www.cnmv.es/webservices/verdocumento/ver?e=ViIhbB3zA4gjPCz81aHm0rojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "205379": ("2014-05-13 09:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=VvwnKSajr0zKk0pZZmZFBLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "206444": ("2014-05-28 20:18", "https://www.cnmv.es/webservices/verdocumento/ver?e=fU9AbW6HODMoCygM%2bmbDSbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "207917": ("2014-07-01 11:29", "https://www.cnmv.es/webservices/verdocumento/ver?e=dd5yPpv2WswNzoD6%2bLwGirojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "208424": ("2014-07-14 09:31", "https://www.cnmv.es/webservices/verdocumento/ver?e=l2rCu1QudutxBhUtjfEbVbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "209292": ("2014-07-30 08:55", "https://www.cnmv.es/webservices/verdocumento/ver?e=xQ8W8sY53bL0%2bRZ96Jhj87ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "210822": ("2014-09-16 20:01", "https://www.cnmv.es/webservices/verdocumento/ver?e=abo2uNGeZ7jgzFmzjl%2fK%2b7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "214099": ("2014-11-14 09:05", "https://www.cnmv.es/webservices/verdocumento/ver?e=GPtrfyyahYkTTeF1xVMyaLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "214726": ("2014-11-28 19:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=vYtQuEcJlz3DvU01FeoCEbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "215118": ("2014-12-09 13:41", "https://www.cnmv.es/webservices/verdocumento/ver?e=Uaj%2b94S5mER3HLITNnuAubojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "215281": ("2014-12-12 10:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=CNzvRkc5kNpUT3McVCwtBLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "219241": ("2015-02-27 07:52", "https://www.cnmv.es/webservices/verdocumento/ver?e=9UDzRWxXL7ycK8doAPormLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "222161": ("2015-04-30 08:28", "https://www.cnmv.es/webservices/verdocumento/ver?e=1M5NF7tApPse1K%2f%2fPFLVubojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "223609": ("2015-05-28 10:14", "https://www.cnmv.es/webservices/verdocumento/ver?e=EWqzdkSOPyElI8Hd2RDDNbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "225121": ("2015-06-25 15:10", "https://www.cnmv.es/webservices/verdocumento/ver?e=6VAMq%2bnFgF2IqX3IBffTKbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "227172": ("2015-07-31 08:51", "https://www.cnmv.es/webservices/verdocumento/ver?e=qrP6nvzuSX8EdS61%2b0sUnLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "229864": ("2015-10-20 11:57", "https://www.cnmv.es/webservices/verdocumento/ver?e=CIO2PW4pISw9wmRYobfgVLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "230312": ("2015-10-30 08:31", "https://www.cnmv.es/webservices/verdocumento/ver?e=Il9Ld3cJ11qdUy%2fnm8VdJbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "235214": ("2016-02-24 08:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=StVmLjHWCIX2qjqL%2f3cNA7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "236436": ("2016-03-17 16:15", "https://www.cnmv.es/webservices/verdocumento/ver?e=j4H9UgPx9%2f%2bzRc6cLuISdrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "236551": ("2016-03-19 10:33", "https://www.cnmv.es/webservices/verdocumento/ver?e=e6P0Sfb0QLuxapoM%2fI7lO7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "236963": ("2016-04-04 08:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=sRLfBuIFXHZ057dbb5hgJ7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "237912": ("2016-04-28 08:41", "https://www.cnmv.es/webservices/verdocumento/ver?e=bN9aaJXtWrt4JZVJxlek4rojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "239594": ("2016-06-10 08:57", "https://www.cnmv.es/webservices/verdocumento/ver?e=TudIAGYl5%2buk3c044cqbnLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "241274": ("2016-07-27 08:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=CiakaP%2fKtLUN9ePp5Db%2bg7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "243236": ("2016-09-30 08:44", "https://www.cnmv.es/webservices/verdocumento/ver?e=uB2TjTX%2fu7j2wOSnwKeWgbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "244036": ("2016-10-26 08:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=nZ9po7egBQzNQiPX3%2fJ4jrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "246041": ("2016-12-15 13:04", "https://www.cnmv.es/webservices/verdocumento/ver?e=ozNKRfZlBSTSEjMkQiXfurojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "248352": ("2017-02-22 08:36", "https://www.cnmv.es/webservices/verdocumento/ver?e=aGQTeBPZO7oPaeqX5aWJD7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "249314": ("2017-03-08 15:27", "https://www.cnmv.es/webservices/verdocumento/ver?e=0PuNZeR13tqD3hKhaXIttLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "249657": ("2017-03-17 08:52", "https://www.cnmv.es/webservices/verdocumento/ver?e=kY%2f6vuH7%2fplwX0Z2d9RN4bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "250711": ("2017-04-12 23:12", "https://www.cnmv.es/webservices/verdocumento/ver?e=NqNPEenciP%2bcvu9Cp1%2f%2fbrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "251213": ("2017-04-27 08:45", "https://www.cnmv.es/webservices/verdocumento/ver?e=JEBpqtftV0alSDwF9onO97ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "255096": ("2017-07-27 08:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=Uj82TeqXDbLquOUOm60UY7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "257504": ("2017-10-18 08:41", "https://www.cnmv.es/webservices/verdocumento/ver?e=FKpRBe5PNtZsafmfDwnmZLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "258021": ("2017-10-31 08:40", "https://www.cnmv.es/webservices/verdocumento/ver?e=OBz0Z1xxY%2bYBWwYrPWXDErojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "259558": ("2017-12-15 08:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=DAWcnB0qfvOlfMJrrk6hCLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
}
CNMV.update(CNMV_2014)
# from February 2020 the register keeps two lists, each with its own numbers: IP (inside information) and OIR (other relevant information)
CNMV_2018 = {      # 2018-2021, for gen_air_2018.py
    "261175": ("2018-02-01 09:02", "https://www.cnmv.es/webservices/verdocumento/ver?e=CBU6Bb2y6bIMl2iK%2bKdxQLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "261404": ("2018-02-07 18:24", "https://www.cnmv.es/webservices/verdocumento/ver?e=2kXpO%2fLJAL1YQAzfz2RBH7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "261502": ("2018-02-12 08:55", "https://www.cnmv.es/webservices/verdocumento/ver?e=eWntgAVQsYwGnXULJUtQhrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "261593": ("2018-02-15 08:40", "https://www.cnmv.es/webservices/verdocumento/ver?e=3PGJXF94JyJOOmJxoiXyorojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "262239": ("2018-02-28 08:45", "https://www.cnmv.es/webservices/verdocumento/ver?e=i7%2bRL7hDRQMffH%2f%2favrMwrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "262552": ("2018-03-05 16:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=Y2VPBbigz3FkWZ6zMGeRGrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "263127": ("2018-03-20 20:30", "https://www.cnmv.es/webservices/verdocumento/ver?e=YzdUsytWNbTyHKLDDII7sbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "263845": ("2018-04-09 09:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=ffkBci8EzOAZj0Zn72d3Ybojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "263988": ("2018-04-12 08:50", "https://www.cnmv.es/webservices/verdocumento/ver?e=0hPCEbTutrppgksdARcz5rojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "264797": ("2018-04-27 08:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=Ctg17zy7rPxXKVjsPIqzq7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "268373": ("2018-07-26 08:43", "https://www.cnmv.es/webservices/verdocumento/ver?e=MaD20Yuw6AVvrIYhW08MVrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "270325": ("2018-10-08 19:44", "https://www.cnmv.es/webservices/verdocumento/ver?e=d5kEAq9IRo7OCFOvJn3VTLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "271078": ("2018-10-31 08:40", "https://www.cnmv.es/webservices/verdocumento/ver?e=AMQ7GuiW4Mla6kEBEOvIDLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "271741": ("2018-11-21 09:15", "https://www.cnmv.es/webservices/verdocumento/ver?e=P2ePF9RLst4vF%2bOwghU2s7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "271742": ("2018-11-21 09:18", "https://www.cnmv.es/webservices/verdocumento/ver?e=nijsVG%2f5RNP3CMmV%2fkJ5Drojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "274445": ("2019-02-04 11:16", "https://www.cnmv.es/webservices/verdocumento/ver?e=dJawq2C8HqypLfqTgwJAV7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "274712": ("2019-02-14 08:42", "https://www.cnmv.es/webservices/verdocumento/ver?e=ipni5HEqlBMYQDjDHwvFVrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "274714": ("2019-02-14 08:46", "https://www.cnmv.es/webservices/verdocumento/ver?e=qXBvien6BcfHdA59g5HDw7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "275218": ("2019-02-27 08:58", "https://www.cnmv.es/webservices/verdocumento/ver?e=GWmgzCY%2boBmyqr0OWypGv7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "275718": ("2019-03-05 17:18", "https://www.cnmv.es/webservices/verdocumento/ver?e=fcjsVxdKVXlHDhZO3fqd9Lojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "276998": ("2019-04-11 08:45", "https://www.cnmv.es/webservices/verdocumento/ver?e=wsnVKO7iN95UuGQdZmqJP7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "277032": ("2019-04-11 14:35", "https://www.cnmv.es/webservices/verdocumento/ver?e=LPg7%2fxwcW95wqPMVAF6MPbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "277606": ("2019-04-30 08:37", "https://www.cnmv.es/webservices/verdocumento/ver?e=1f6MVxbDHE2qKkAA7V8%2f2bojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "280962": ("2019-07-31 08:38", "https://www.cnmv.es/webservices/verdocumento/ver?e=8dnb8LeT2lDS%2bfbWhUrOPbojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "283029": ("2019-10-30 08:42", "https://www.cnmv.es/webservices/verdocumento/ver?e=Z6Gk8kSsQ%2fsNDefPRqMCJ7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "284028": ("2019-11-29 08:44", "https://www.cnmv.es/webservices/verdocumento/ver?e=T%2bmHz%2fWfGqUE1efjj1L9p7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "286238": ("2020-01-28 09:12", "https://www.cnmv.es/webservices/verdocumento/ver?e=yvby%2bQfv%2fNp0Vpah03YGGrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "286287": ("2020-01-29 09:04", "https://www.cnmv.es/webservices/verdocumento/ver?e=GnANcD8lGfgP%2fPXwIwuwQ7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "286407": ("2020-02-03 08:48", "https://www.cnmv.es/webservices/verdocumento/ver?e=dO3hwzLJ4cVp9nm5l%2bxItLojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "286556": ("2020-02-06 09:21", "https://www.cnmv.es/webservices/verdocumento/ver?e=yO8icGbbDUOZd9Bd2hLb%2b7ojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV"),
    "IP8": ("2020-02-13 08:50", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b4daa23b4-387a-4e32-a5eb-dcd29d9f62a4%7d"),
    "IP9": ("2020-02-13 09:05", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b83d3fb20-a6d8-49c7-8045-d5b7c5a88303%7d"),
    "OIR764": ("2020-03-05 08:52", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7be891fe17-b70b-4675-b4a2-e878fe2ecb1d%7d"),
    "OIR778": ("2020-03-05 15:51", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b737fa9d4-1f84-461e-b1ef-beae2803a728%7d"),
    "IP107": ("2020-03-23 08:44", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b05b92071-b568-4944-a4e5-364d0e87e69d%7d"),
    "OIR1115": ("2020-03-23 12:19", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b17dac2d5-bd75-45af-8433-76e5e522843f%7d"),
    "IP161": ("2020-04-09 08:40", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bdcf4dcde-f9a6-45ef-8325-303261bda3bf%7d"),
    "OIR1589": ("2020-04-16 18:57", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bc01ce971-b958-4233-8f6c-15834b748b7d%7d"),
    "OIR1823": ("2020-04-29 08:19", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b1269517e-52aa-49c4-90ae-0fa237134a4b%7d"),
    "IP313": ("2020-07-01 08:38", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bf028877d-f2e5-4a59-bc5f-fd9eb4959ee4%7d"),
    "OIR3585": ("2020-07-24 09:05", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b01615123-2c41-401c-90e4-426b1118cb90%7d"),
    "OIR3773": ("2020-07-30 08:42", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b79b970c3-d402-4f1f-bd4a-300150d9c52a%7d"),
    "OIR3777": ("2020-07-30 10:40", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bb8d5d124-95f3-4939-896b-462c54b82fdd%7d"),
    "OIR5347": ("2020-10-29 08:41", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b908a8bfd-6bc1-4483-bdc9-8f9dfa2e2e37%7d"),
    "IP683": ("2021-01-21 20:38", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7ba508c503-841f-4964-ac60-452ca45265c7%7d"),
    "OIR6934": ("2021-02-03 09:04", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b72048c7e-336c-4033-8737-4649c28f3b99%7d"),
    "IP727": ("2021-02-18 08:32", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7be9efbefd-005b-4596-9eb9-1a7fc01e72b8%7d"),
    "OIR7881": ("2021-03-10 13:29", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b6d5e6d89-7a3c-4d7c-ba9e-861527d7dbd1%7d"),
    "OIR8553": ("2021-04-13 10:03", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b60791931-b4ab-4062-8e59-b8aeecfdf535%7d"),
    "OIR8652": ("2021-04-14 19:32", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b24bca48e-4323-453f-87ec-7900b6a4183e%7d"),
    "OIR8993": ("2021-04-29 10:55", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b19338617-c741-4785-bfc3-3f4c80df68a0%7d"),
    "OIR9670": ("2021-05-27 14:32", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bfa422039-5724-4340-a749-593d629dfbc5%7d"),
    "OIR10979": ("2021-07-29 09:18", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b420dfd5e-dd9a-41e1-94e8-54f5ba14305e%7d"),
    "OIR12417": ("2021-10-28 10:41", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b72ca4247-319b-4f8d-99c7-1df9fb32608a%7d"),
}
CNMV.update(CNMV_2018)
CNMV_2022 = {                                           # 2022-2026: after the first half of 2022 the register has no results release
    "OIR16082": ("2022-05-06 11:52", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b45b395e5-07e8-473f-b648-48e1e418444d%7d"),
    "OIR17684": ("2022-07-28 10:40", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b7ce6db6d-c614-43cb-8c5f-bc309506f82c%7d"),
    "OIR36570": ("2025-09-08 09:44", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7bf8d49ecb-c59b-4939-ae08-998f9bd30ee4%7d"),
    "OIR42747": ("2026-09-15 16:18", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b794490cf-0c80-436b-9da7-47e6efd5ad37%7d"),
    "OIR43593": ("2026-11-10 16:43", "https://www.cnmv.es/webservices/verdocumento/ver?t=%7b97aad37c-3018-4fe9-b085-d7299b127006%7d"),
}
CNMV.update(CNMV_2022)
# (2022-2026) the public registers of the Dutch regulator, www.afm.nl: robots.txt closes only /sitecore; its disclaimer allows copying if the AFM is
# named as the source (both read 2026-12-24). Id: registered, Amsterdam time. Ids with a C are press releases ("Publication of inside information"), the
# others financial reports ("Financial reporting"); the document's address is the entry's page, which links the file.
AFM = {
    "68858": "2022-02-23 08:35",
    "A2204-02164": "2023-02-28 17:18",
    "A2304-04043": "2024-02-15 06:45",
    "A2402-07201": "2025-02-20 16:55",
    "A2412-00268": "2025-07-30 18:04",
    "A2510-03552": "2026-02-19 06:10",
    "C2502-04216": "2025-02-20 07:00",
    "C2505-09934": "2025-04-30 08:00",
    "C2507-02103": "2025-07-30 17:45",
    "C2510-01615": "2025-10-29 18:00",
    "C2512-00279": "2025-12-03 07:30",
    "C2602-01215": "2026-02-19 06:10",
    "C2604-01079": "2026-04-14 16:00",
    "C2604-02021": "2026-04-28 17:45",
    "C2607-01423": "2026-07-21 18:00",
    "C2607-01824": "2026-07-29 18:00",
    "C2610-01548": "2026-10-28 18:00",
}
AFM_PAGE = "https://www.afm.nl/en/sector/registers/meldingenregisters/{}/details?id={}"
AFM_URLS = {f"F{i}": AFM_PAGE.format("openbaarmaking-voorwetenschap" if i[0] == "C" else "financiele-verslaggeving", i) for i in AFM}
URLS = {**{f"R{n}": u for n, (_, u) in CNMV.items()}, **{f"A{n}": u for n, (_, u) in AUDITA.items()}}


def afm_document(page, base):
    """The file an AFM entry links: a PDF, or for annual reports a zip whose XHTML report is written as text, one line per block."""
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
    link = re.search(r'href="(/downloadregisterfile[^"]*)"', get(page).decode("utf-8", "replace"))
    b = get("https://www.afm.nl" + html.unescape(link[1]))
    time.sleep(1)
    if b.startswith(b"%PDF"):
        with open(base + ".pdf", "wb") as fh:
            fh.write(b)
        return
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        t = z.read(next(n for n in z.namelist() if "/reports/" in n and n.endswith("html"))).decode("utf-8", "replace")
    t = re.sub(r"<(script|style)\b.*?</\1>|<ix:header>.*?</ix:header>", "", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(div|p|tr|td|h\d|li)>", "\n", t)))
    with open(base + ".txt", "w", encoding="utf-8") as fh:
        fh.write(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\u00a0\ua880]+", " ", t)))


def main(d):
    os.makedirs(d, exist_ok=True)
    refused = []
    for name, url in AFM_URLS.items():
        base = os.path.join(d, name)
        if not os.path.exists(base + ".pdf") and not os.path.exists(base + ".txt"):
            afm_document(url, base)
        if os.path.exists(base + ".pdf"):
            subprocess.run(["pdftotext", "-layout", base + ".pdf", base + ".txt"], check=True, stderr=subprocess.DEVNULL)
        with open(base + ".txt", encoding="utf-8") as fh:
            t = fh.read()
        with open(base + ".txt", "w", encoding="utf-8") as fh:
            fh.write(t.replace("\u200b", ""))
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
        with open(os.path.join(d, name + ".txt"), encoding="utf-8") as fh:
            t = fh.read()
        if "\u200b" in t:                                  # zero-width spaces of the releases of 2020 and 2021
            with open(os.path.join(d, name + ".txt"), "w", encoding="utf-8") as fh:
                fh.write(t.replace("\u200b", ""))
    print(len(URLS) + len(AFM_URLS) - len(refused), "documents;", "no PDF answered: " + ", ".join(refused) if refused else "none refused")


if __name__ == "__main__":
    main(sys.argv[1])
