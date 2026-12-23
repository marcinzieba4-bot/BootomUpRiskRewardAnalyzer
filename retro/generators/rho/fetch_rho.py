#!/usr/bin/env python3
"""
Download the documents behind retro/facts/RHO.json (2008-2026) and convert each to DIR/<name>.txt.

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
# 2010-2013 (gen_rho_2010.py). The company's own server gives figures only, where no other copy states them; marktpuls.ch's robots.txt disallows nothing
VSL, REL = "https://www.vanslingerlandt.com/wp-content/uploads/2018/12/1-", "https://assets.cwp.roche.com/imported/en/med-cor-{}-e.pdf"
URLS.update({
    "ar2009": KUL.format(2009), "ar2010": KUL.format(2010), "fr2010": VSL + "2010-Roche-fb10e.pdf", "fr2011": VSL + "2011-Roche-fb11e.pdf", "fr2012": VSL + "2012-Roche-fb12e.pdf",
    "ar2011": CWP + "74f2d63f2b/gb11e.pdf", "hy2010": CWP + "f796568dac/hy10e.pdf", "hy2012": CWP + "e55907a448/hy12e.pdf", "hy2013": CWP + "141c31a4e1/hy13e.pdf",
    "q12010": WPN + "1199-roche-group-sustained-its-strong-sales-growth-in-the-first-three-months-of-2010", "h12010": WPN + "1312-roche-posts-good-half-year-results",
    "9m2010": WPN + "1436-roche-group-posts-solid-sales-growth-in-first-nine-months",
    "q12011": WPN + "1650-roche-groups-first-quarter-2011-sales-on-track-for-full-year-targets", "9m2011": WPN + "1825-roche-achieves-significant-progress-with-personalised-healthcare",
    "fy2011": WPN + "1963-roche-in-2011-strong-results-and-positive-outlook", "q12012": WPN + "2042-roche-on-track-for-full-year-targets-good-sales-growth-in-first-quarter",
    "9m2012": WPN + "2240-roche-group-posts-strong-sales-growth-in-the-third-quarter", "q12013": WPN + "2408-roche-group-posts-strong-sales-growth-in-the-first-quarter",
    "9m2013": WPN + "2584-roche-posts-strong-sales-growth-in-the-first-nine-months-of-2013",
    "fy2012": "https://www.marktpuls.ch/artikel/permalink/15106", "ias19": "https://www.marktpuls.ch/artikel/permalink/21231",
    "r2011h1": REL.format("2011-07-21"), "r20119m": REL.format("2011-10-13"), "r2012q1": REL.format("2012-04-12"), "r2012h1": REL.format("2012-07-26"), "r20129m": REL.format("2012-10-16"),
    "r2013q1": REL.format("2013-04-11"), "r2013h1": REL.format("2013-07-25"), "r20139m": REL.format("2013-10-17"),
    "opex": WPN + "1484-roche-announces-implementation-plans-for-its-operational-excellence-program", "nutley": WPN + "2125-roche-to-streamline-research-and-development-activities",
    "illumina1": SEC + "1110803/000095010312000298/dp28231_sctoc.htm", "illumina2": SEC + "1110803/000095010312002007/dp30025_exa5xxxiv.htm",
    "illumina3": SEC + "1110803/000095010312002061/dp30079_sctota.htm",
})

# 2014-2017 (gen_rho_2014.py). The releases of 2016 on are pages of www.roche.com (its robots.txt allows them); the company's file server gives figures only
RCH, INV = "https://www.roche.com/media/releases/med-cor-", "https://assets.cwp.roche.com/imported/en/inv-update-{}-e.pdf"
URLS.update({
    "fr2013": CWP + "x/2e7a72c005/fb13e.pdf", "fr2014": VSL + "2014-Roche-fb14e.pdf", "fr2015": VSL + "2015-Roche-fb15e.pdf", "fr2016": VSL + "2016-Roche-fb16e.pdf",
    "hy2016": CWP + "edbd6590d4/hy16e.pdf", "r2013fy": REL.format("2014-01-30"), "r2014fy": REL.format("2015-01-28"), "r2015fy": REL.format("2016-01-28"),
    "fy2013": WPN + "2688-roche-delivers-strong-2013-results", "fy2014": "https://www.marktpuls.ch/artikel/permalink/101762", "fy2015": RCH + "2016-01-28", "fy2016": RCH + "2017-02-01",
    "q12014": WPN + "2755-roche-with-good-start-in-2014", "r2014q1": REL.format("2014-04-15"), "r2014h1": REL.format("2014-07-24"), "i2014h1": INV.format("2014-07-24"),
    "9m2014": WPN + "2922-roche-delivers-solid-sales-growth-for-the-first-nine-months-of-2014", "r20149m": REL.format("2014-10-16"),
    "q12015": WPN + "3071-roche-reports-strong-sales-growth-in-the-first-quarter-of-2015", "r2015q1": REL.format("2015-04-22"), "h12015": "https://www.marktpuls.ch/artikel/permalink/127392",
    "9m2015": WPN + "3244-roche-delivers-strong-sales-growth-in-the-first-nine-months-of-2015", "r20159m": REL.format("2015-10-22"),
    "q12016": RCH + "2016-04-19", "h12016": RCH + "2016-07-21", "9m2016": RCH + "2016-10-20", "q12017": RCH + "2017-04-27", "h12017": RCH + "2017-07-27", "i2017h1": INV.format("2017-07-27"),
    "9m2017": RCH + "2017-10-19", "intermune1": WPN + "2868-roche-and-intermune-reach-definitive-merger-agreement", "intermune2": SEC + "1087432/000095010314006680/dp49715_sctota-4.htm",
    "foundation1": WPN + "2984-roche-enters-a-broad-strategic-collaboration-with-foundation-medicine-in-the-field-of-molecular-information-in-oncology",
    "foundation2": SEC + "1488613/000095010315002789/dp55110_sctota-6.htm", "network": WPN + "3273-roche-to-restructure-its-manufacturing-network-for-small-molecules",
    "ignyta": WPN + "4241-roche-and-ignyta-reach-definitive-merger-agreement",
})

# 2018-2021 (gen_rho_2018.py). Releases are pages of www.roche.com; the company's file server gives the reports, figures only
UPD = "https://www.roche.com/investors/updates/inv-update-"
URLS.update({
    "fr2017": VSL + "2017-Roche-fb17e.pdf", "fr2018": CWP + "x/76260d5548/fb18e.pdf", "fr2019": CWP + "dc13dd5d97/fb19e.pdf", "fr2020": CWP + "84508b6936/fb20e.pdf",
    "hy2018": CWP + "6252e62297/hy18e.pdf", "hy2020": CWP + "7be139597b/hy20e.pdf", "hy2021": CWP + "x/b06e53fd15/hy21e.pdf",
    "fy2017": RCH + "2018-02-01", "q12018": RCH + "2018-04-26", "h12018": RCH + "2018-07-26", "9m2018": RCH + "2018-10-17", "fy2018": RCH + "2019-01-31", "q12019": RCH + "2019-04-17",
    "h12019": RCH + "2019-07-25", "9m2019": RCH + "2019-10-16", "fy2019": RCH + "2020-01-30", "q12020": RCH + "2020-04-22", "h12020": RCH + "2020-07-23", "9m2020": UPD + "2020-10-15",
    "fy2020": RCH + "2021-02-04", "q12021": RCH + "2021-04-21", "h12021": RCH + "2021-07-22", "9m2021": RCH + "2021-10-20",
    "ignyta2": RCH + "2018-02-08", "flatiron1": RCH + "2018-02-15", "flatiron2": RCH + "2018-04-06", "fmi1": RCH + "2018-06-19", "fmi2": RCH + "2018-07-31", "spark1": RCH + "2019-02-25",
    "spark2": RCH + "2019-12-17b", "covidtest": RCH + "2020-03-13", "genmark1": RCH + "2021-03-15b", "genmark2": RCH + "2021-04-22", "novartis1": RCH + "2021-11-04", "novartis2": RCH + "2021-11-26",
    "novartis3": UPD + "2021-12-06c",
})

# 2022-2026 (gen_rho_2022.py). The Half-Year Report 2024 and the update on the 2024 results are the company's own files at OTC Markets, where its US certificates trade;
# the tables of 2025 and 2026 came with its releases to Ritzau; the Finance Report 2024 is East Money's copy. Each site's robots.txt was read first
CW2, OTC, RIT = "https://assets.cwp.roche.com/f/176343/", "https://www.otcmarkets.com/", "https://via.ritzau.dk/files/90446/"
URLS.update({
    "fr2021": CWP + "x/8df367bf68/fb21e.pdf", "fr2022": CWP + "x/8971737b76/fb22e.pdf", "hy2022": CWP + "x/e50d5b8b6a/hy22e.pdf", "hy2023": CW2 + "x/40d59063c5/hy23e.pdf",
    "hy2024": OTC + "file/company/financial-report/407926/content", "i2024fy": OTC + "news-otcapi/news/document/content/id?id=79947", "fr2024": "https://pdf.dfcfw.com/pdf/H2_AN202505191675304172_1.pdf",
    "t2025h1": RIT + "14504417/254269/en", "t2025fy": RIT + "14772413/335015/en", "t2026h1": RIT + "15059076/472943/en",
    "fy2021": RCH + "2022-02-03", "q12022": RCH + "2022-04-25", "h12022": RCH + "2022-07-21", "9m2022": RCH + "2022-10-18", "fy2022": RCH + "2023-02-02", "q12023": RCH + "2023-04-26",
    "h12023": RCH + "2023-07-27", "9m2023": RCH + "2023-10-19", "fy2023": RCH + "2024-02-01", "q12024": RCH + "2024-04-24", "h12024": RCH + "2024-07-25", "9m2024": RCH + "2024-10-23",
    "fy2024": RCH + "2025-01-30", "q12025": RCH + "2025-04-24", "h12025": RCH + "2025-07-24", "9m2025": RCH + "2025-10-23", "fy2025": RCH + "2026-01-29", "q12026": RCH + "2026-04-23",
    "h12026": RCH + "2026-07-23", "9m2026": RCH + "2026-10-22",
    "telavant": RCH + "2023-10-23", "carmot": RCH + "2023-12-04", "lumira1": RCH + "2023-12-29", "poseida2": RCH + "2025-01-08", "zealand": RCH + "2025-03-12", "usinvest": RCH + "2025-04-22",
    "certificates": RCH + "2025-07-22", "bio89a": RCH + "2025-09-18", "bio89b": RCH + "2025-10-30", "agm2026": RCH + "2026-03-10", "symbol": RCH + "2026-03-23", "pathai": RCH + "2026-05-07",
})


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
    if url.endswith(".pdf") or body[:4] == b"%PDF":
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
