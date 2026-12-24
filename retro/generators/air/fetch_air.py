#!/usr/bin/env python3
"""
Download the AIR (EADS N.V.) documents (session scratchpad, never committed) and convert them to text for gen_air.py.

    python3 retro/generators/air/fetch_air.py DIR

One source, a generic client name, no contact address: cnmv.es, the official register of the Spanish securities regulator (EADS was also
listed in Madrid), index at https://www.cnmv.es/portal/HR/BusquedaHR. robots.txt closes only *.shtml pages; the legal notice allows other use
of the information if it is reproduced faithfully and the source is named (both read 2026-12-24). The company's own site is not used: its terms
prohibit extracting or re-using its content (read 2026-12-24). Older releases and accounts are scans without a text layer: gen_air.py holds the
figures read from their pages.
Each PDF gets NAME.txt (pdftotext -layout) and NAME.raw.txt (reading order, for sentences in two-column pages).
"""
import os
import subprocess
import sys
import time
import urllib.request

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
URLS = {**{f"R{n}": u for n, (_, u) in CNMV.items()}, **{f"A{n}": u for n, (_, u) in AUDITA.items()}}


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
    print(len(URLS) - len(refused), "documents;", "no PDF answered: " + ", ".join(refused) if refused else "none refused")


if __name__ == "__main__":
    main(sys.argv[1])
