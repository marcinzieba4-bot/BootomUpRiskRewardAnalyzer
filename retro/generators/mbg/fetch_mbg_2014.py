#!/usr/bin/env python3
"""
Download the Daimler documents of 2014-2017 from the company's own sites and convert them to text.

    python3 retro/generators/mbg/fetch_mbg_2014.py DIR            # DIR/co/<id>.<ext> and DIR/co/<id>.txt; files already there are kept
    python3 retro/generators/mbg/fetch_mbg_2014.py --urls         # id, release day, address

The same sites as fetch_mbg_2010.py: the investor site (group.mercedes-benz.com, robots.txt closes only /index.html and /system/ics/) and the
Italian and Dutch press sites (robots.txt: Allow: /, Crawl-delay: 5). This script waits 5 seconds after every request to a host and asks each host one
thing at a time. Needs pdftotext and LibreOffice (soffice). The release day is the one printed on the page or in the document;
the Annual Reports 2015 and 2016 print none and no calendar gives one, so the day of the hosted file's last change stands.
The files of MB73, MB91 and MB92 are refused (HTTP 403), so the site's own page of each release is read instead.
"""
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_mbg_2010 import convert, ext  # noqa: E402

G = "https://group.mercedes-benz.com/"
IT = "https://media.mercedes-benz.it/"
NL = "https://media.mercedes-benz.nl/"
AR = G + "documents/investors/berichte/geschaeftsberichte/daimler/"
FY = G + "dokumente/investoren/berichte/geschaeftsberichte/daimler/daimler-ir-factsheet-fy-%d.pdf"
fs = lambda y, q: G + f"dokumente/investoren/berichte/zwischenberichte/q{q}/daimler-ir-factsheet-q{q}-{y}.pdf"
ir = lambda y, q: G + ("documents/investors/berichte/zwischenberichte" if y < 2017 else "documents/investors/reports/interim-reports") + f"/q{q}/daimler-ir-interimreport-q{q}-{y}.pdf"
adhoc = lambda n: G + f"investors/reports-news/ad-hoc/adhoc-release-{n}.html"
CO = {      # id: (release day, address)
    "MB61": ("2014-02-06", IT + "download/320295/2428093-x2427925-daimler-fy-2013-results.docx"),
    "MB62": ("2014-02-21", FY % 2013),
    "MB63": ("2014-02-21", AR + "daimler-ir-annualreport-2013.pdf"),
    "MB64": ("2014-04-30", IT + "download/319057/2468656-20140430-daimler-press-information-results-q1-2014-engl.docx"),
    "MB65": ("2014-04-30", fs(2014, 1)),
    "MB66": ("2014-04-30", ir(2014, 1)),
    "MB67": ("2014-07-23", IT + "download/321023/2503975-20140723-final-pr-q2-2014-engl.docx"),
    "MB68": ("2014-07-23", fs(2014, 2)),
    "MB70": ("2014-10-23", IT + "download/322503/2549750-20141023-daimler-ag-press-information-q3-2014-results.docx"),
    "MB71": ("2014-10-23", fs(2014, 3)),
    "MB72": ("2014-10-23", ir(2014, 3)),
    "MB73": ("2015-02-05", IT + "daimler-on-a-successful-path-record-levels-of-unit-sales-revenue-and-earnings-in-2014--highest-ever-dividend-proposed/"),
    "MB74": ("2015-02-05", FY % 2014),
    "MB75": ("2015-02-17", AR + "daimler-ir-annualreport-2014.pdf"),
    "MB76": ("2015-04-28", IT + "download/321507/2630380-20150428-daimler-press-information-q1-2015-results.docx"),
    "MB77": ("2015-04-28", fs(2015, 1)),
    "MB79": ("2015-07-23", IT + "download/323418/2663964-20150723-daimler-ag-press-information-q2-2015.docx"),
    "MB80": ("2015-07-23", fs(2015, 2)),
    "MB82": ("2015-10-22", IT + "download/321796/2695780-2695695-20151022-daimler-ag-press-information-q3-2015.docx"),
    "MB83": ("2015-10-22", fs(2015, 3)),
    "MB84": ("2015-10-22", ir(2015, 3)),
    "MB85": ("2016-02-04", IT + "download/322069/2726918-daimler-ag-press-information-apc-2016.docx"),
    "MB86": ("2016-02-18", FY % 2015),
    "MB87": ("2016-03-01", AR + "daimler-ir-annual-report-2015.pdf"),
    "MB88": ("2016-04-22", IT + "download/322338/2753122-20160422-daimler-press-information-q1-2016-results.docx"),
    "MB89": ("2016-04-22", fs(2016, 1)),
    "MB91": ("2016-07-13", IT + "daimler-groups-ebit-adjusted-for-special-reporting-items-significantly-better-than-market-expectations-in-second-quarter-2016/"),
    "MB92": ("2016-07-21", IT + "daimler-continues-along-its-successful-course--record-unit-sales-in-second-quarter-and-first-half-of-2016/"),
    "MB93": ("2016-07-21", fs(2016, 2)),
    "MB95": ("2016-10-21", IT + "download/325549/2799431-20161021-daimler-press-information-results-q3-2016-final-d328351-1-.docx"),
    "MB96": ("2016-10-21", fs(2016, 3)),
    "MB97": ("2016-10-21", ir(2016, 3)),
    "MB98": ("2017-02-02", NL + "daimler-zet-groei-voort-recordafzet--omzet-en-resultaat-in-2016---voorgesteld-dividend-van--325--vooruitzicht-blijft-positief/"),
    "MB99": ("2017-02-02", FY % 2016),
    "MB100": ("2017-03-15", G + "documents/investors/reports/annual-report/daimler/daimler-ir-annualreport-2016.pdf"),
    "MB101": ("2017-04-11", adhoc(223744)),
    "MB102": ("2017-04-26", IT + "daimler-makes-a-very-good-start-to-the-year-2017-best-ever-unit-sales-revenue-and-ebit/"),
    "MB103": ("2017-04-26", fs(2017, 1)),
    "MB105": ("2017-07-26", IT + "download/416679/20170726-irrelease-resultsq22017.pdf"),
    "MB106": ("2017-07-26", fs(2017, 2)),
    "MB108": ("2017-10-16", adhoc(316518)),
    "MB109": ("2017-10-20", IT + "download/466051/20171020-daimler-ag-press-information-results-q3.docx"),
    "MB110": ("2017-10-20", fs(2017, 3)),
    "MB111": ("2017-10-20", ir(2017, 3)),
    "MB112": ("2017-12-22", adhoc(320907)),
}


def host(d, items):
    for i, u in items:
        p = os.path.join(d, f"{i}.{ext(u)}")
        if not os.path.exists(p):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BottomUpRetro research-bot"}), timeout=90) as r:
                    data = r.read()
            except urllib.error.HTTPError as e:
                print(i, u, "refused:", e.code, flush=True)
                time.sleep(5)
                continue
            with open(p, "wb") as fh:
                fh.write(data)
            time.sleep(5)


def main():
    if "--urls" in sys.argv:
        print("\n".join(f"{i} {day} {u}" for i, (day, u) in CO.items()))
        return
    d = os.path.join(sys.argv[1], "co")
    os.makedirs(d, exist_ok=True)
    by = {}
    for i, (_, u) in CO.items():
        by.setdefault(urllib.parse.urlsplit(u).netloc, []).append((i, u))
    ts = [threading.Thread(target=host, args=(d, v)) for v in by.values()]
    [t.start() for t in ts]
    [t.join() for t in ts]
    for i, (_, u) in CO.items():
        if not os.path.exists(os.path.join(d, f"{i}.{ext(u)}")):
            continue
        if not os.path.exists(os.path.join(d, f"{i}.txt")):
            convert(d, i, ext(u))
        print(i, os.path.getsize(os.path.join(d, f"{i}.{ext(u)}")), os.path.getsize(os.path.join(d, f"{i}.txt")))


if __name__ == "__main__":
    main()
