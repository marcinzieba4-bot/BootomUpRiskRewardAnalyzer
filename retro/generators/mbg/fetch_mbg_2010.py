#!/usr/bin/env python3
"""
Download the Daimler documents of 2010-2013 that are not on EDGAR (the company left the SEC with its Form 15F of 2010-06-08) and convert them to text.

    python3 retro/generators/mbg/fetch_mbg_2010.py DIR            # DIR/co/<id>.<ext> and DIR/co/<id>.txt; files already there are kept
    python3 retro/generators/mbg/fetch_mbg_2010.py --urls         # id, release day, address

All are the company's own pages: its investor site (group.mercedes-benz.com, whose robots.txt closes only /index.html and /system/ics/) and its
Italian and Dutch press sites (robots.txt: Allow: /, Crawl-delay: 5, which this script keeps). Needs pdftotext and LibreOffice (soffice).
The release day is the one printed on the page or in the document; a press page prints no usable hour.
"""
import html
import os
import re
import subprocess
import sys
import time
import urllib.request

G = "https://group.mercedes-benz.com/"
IT = "https://media.mercedes-benz.it/"
NL = "https://media.mercedes-benz.nl/"
AR, IR, FS = (G + "documents/investors/berichte/geschaeftsberichte/daimler/daimler-ir-annualreport-%s.pdf",
              G + "documents/investors/berichte/zwischenberichte/%s/daimler-ir-interimreport-%s-2013.pdf",
              G + "dokumente/investoren/berichte/zwischenberichte/%s/daimler-ir-factsheet-%s-2013.pdf")
CO = {      # id: (release day, address)
    "MB35": ("2010-07-16", IT + "download/313437/1899384-1899078-pi-daimlerq2-15072010-en.rtf"),
    "MB36": ("2010-07-27", IT + "download/313472/1902419-q2-englisch.doc"),
    "MB37": ("2010-10-28", IT + "daimler-continues-along-successful-path-group-ebit-of-more-than-70-billion-expected-for-2010/"),
    "MB38": ("2011-02-16", NL + "jaarcijfers-daimler-2010/"),
    "MB39": ("2011-02-16", IT + "daimler-on-a-successful-course-group-ebit-2010-of-73-billion-proposed-dividend-of-185-group-ebit-in-2011-expected-to-be-"
             "significantly-above-prior-year-figure/"),
    "MB40": ("2011-03-02", AR % "2010"),
    "MB41": ("2011-04-29", IT + "download/314821/2011281-excellent-first-quarter-of-2011-daimler-29-04-2011.doc"),
    "MB42": ("2011-07-27", IT + "download/315239/2048843-daimler-press-information-q2-2607201-16-h-en.doc"),
    "MB43": ("2011-10-27", IT + "daimler-remains-on-course-very-successful-third-quarter-group-ebit-from-ongoing-business-of-2110-million-q3-2010-2022-million/"),
    "MB44": ("2011-10-27", "https://media.nl.daimlertruck.com/cijfers-daimler-ag-3e-kwartaal-2011-daimler-ook-in-derde-kwartaal-2011-succesvol-met-concern-"
             "ebit-van-ruim-EUR-21-miljard/"),
    "MB45": ("2012-02-09", IT + "download/315902/2120730-08022012-final-press-information-19-h-en.doc"),
    "MB46": ("2012-02-22", AR % "2011"),
    "MB47": ("2012-04-27", NL + "sterk-eerste-kwartaal-voor-daimler-concern-ebit-stijgt-naar--21-mrd/"),
    "MB48": ("2012-04-27", IT + "strong-first-quarter-daimler-increases-group-ebit-to-21-billion/"),
    "MB49": ("2012-07-25", IT + "download/317283/2202582-2202148-20120723-n-bom-18h-press-information-q2-en.doc"),
    "MB50": ("2012-10-25", IT + "download/317600/2244835-daimler-press-information-q3-en.doc"),
    "MB51": ("2013-02-07", IT + "download/316584/2286121-annual-2013.docx"),
    "MB52": ("2013-02-25", AR % "2012"),
    "MB53": ("2013-04-24", IR % ("q1", "q1")),
    "MB54": ("2013-04-24", FS % ("q1", "q1")),
    "MB55": ("2013-07-24", IR % ("q2", "q2")),
    "MB56": ("2013-07-24", FS % ("q2", "q2")),
    "MB57": ("2013-10-24", IT + "download/320024/2390044-2389999-20131023-pi-q3-2013-engl-final.doc"),
    "MB58": ("2013-10-24", FS % ("q3", "q3")),
    "MB59": ("2013-07-24", IT + "download/318568/2352130-2352085-20130724-daimler-ag-press-information-q2-2013.doc"),
    "MB60": ("2013-04-24", IT + "daimler-achieves-ebit-of-917-million-in-first-quarter-of-2013/"),
}


def ext(url):
    e = url.rsplit(".", 1)[-1]
    return e if e in ("pdf", "doc", "docx", "rtf") else "html"


def page_text(t):
    t = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", t)
    return re.sub(r"\s*\n\s*", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", t))) + "\n"


def convert(d, i, e):
    src, txt = os.path.join(d, f"{i}.{e}"), os.path.join(d, f"{i}.txt")
    if e == "html":
        with open(src, encoding="utf-8", errors="replace") as fh, open(txt, "w", encoding="utf-8") as out:
            out.write(page_text(fh.read()))
    elif e == "pdf":
        subprocess.run(["pdftotext", "-layout", src, txt], check=True)
    else:
        subprocess.run(["soffice", "--headless", "--convert-to", "txt:Text (encoded):UTF8", "--outdir", d, src], check=True, stdout=subprocess.DEVNULL)


def main():
    if "--urls" in sys.argv:
        print("\n".join(f"{i} {day} {u}" for i, (day, u) in CO.items()))
        return
    d = os.path.join(sys.argv[1], "co")
    os.makedirs(d, exist_ok=True)
    for i, (_, u) in CO.items():
        e = ext(u)
        p = os.path.join(d, f"{i}.{e}")
        if not os.path.exists(p):
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BottomUpRetro research-bot"}), timeout=90) as r:
                data = r.read()
            with open(p, "wb") as fh:
                fh.write(data)
            time.sleep(5)
        if not os.path.exists(os.path.join(d, f"{i}.txt")):
            convert(d, i, e)
        print(i, os.path.getsize(p), os.path.getsize(os.path.join(d, f"{i}.txt")))


if __name__ == "__main__":
    main()
