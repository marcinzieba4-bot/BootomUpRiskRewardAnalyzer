#!/usr/bin/env python3
"""
Download the Daimler documents of 2018-2021 from the company's own sites and convert them to text.

    python3 retro/generators/mbg/fetch_mbg_2018.py DIR            # DIR/co/<id>.<ext> and DIR/co/<id>.txt; files already there are kept
    python3 retro/generators/mbg/fetch_mbg_2018.py --urls         # id, release day, address

The same sites as fetch_mbg_2014.py: group.mercedes-benz.com (robots.txt closes only /index.html and /system/ics/), media.mercedes-benz.it and
media.mercedes-benz.nl (Allow: /, Crawl-delay: 5). The script waits 5 seconds after every request to a host and asks each host one thing at a time.
Needs pdftotext; reports get a second text without -layout (<id>.raw.txt), because their two columns break sentences. The release day is the one
printed on the page or in the document. The day of the Annual Reports 2018 and 2020 is in the calendars of the third-quarter reports; those of 2017
and 2019 print none, so the day of the hosted file's last change stands. The fact sheets for 2018 to 2020 are the press site's copies, made
before or on the results day. MB111 (the third-quarter report of 2017, fetch_mbg_2014.py) must be in DIR/co too: it holds the calendar for 2018.
"""
import os
import subprocess
import sys
import threading
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_mbg_2010 import convert, ext  # noqa: E402
from fetch_mbg_2014 import host, ir as ir_2014  # noqa: E402

G = "https://group.mercedes-benz.com/"
IT = "https://media.mercedes-benz.it/"
NL = "https://media.mercedes-benz.nl/"
AR = G + "documents/investors/reports/annual-report/daimler/daimler-ir-annual-report-%s.pdf"
FY = G + "dokumente/investoren/berichte/geschaeftsberichte/daimler/daimler-ir-factsheet-fy-%s.pdf"
fs = lambda y, q: G + f"dokumente/investoren/berichte/zwischenberichte/q{q}/daimler-ir-factsheet-q{q}-{y}.pdf"
ir = lambda y, q: G + f"documents/investors/reports/interim-reports/q{q}/daimler-ir-interim{'-' if (y, q) == (2021, 3) else ''}report-q{q}-{y}.pdf"
adhoc = lambda n: G + f"investors/reports-news/ad-hoc/adhoc-release-{n}.html"
EARLIER = {"MB111": ir_2014(2017, 3)}          # a document of the range before, for its calendar
CO = {      # id: (release day, address)
    "MB113": ("2018-02-01", IT + "daimler-posts-record-results-once-again-unit-sales-revenue-and-ebit-at-new-highs/"),
    "MB114": ("2018-02-01", FY % "2017-pre-ifrs"),
    "MB115": ("2018-03-26", FY % "2017-reflecting-ifrs"),
    "MB116": ("2018-04-11", AR % "2017"),
    "MB117": ("2018-04-27", IT + "daimler-posts-growth-in-unit-sales-and-revenue--in-first-quarter-of-2018/"),
    "MB118": ("2018-04-27", fs(2018, 1)),
    "MB119": ("2018-04-27", ir(2018, 1)),
    "MB120": ("2018-05-16", adhoc(330840)),
    "MB121": ("2018-06-20", adhoc(333065)),
    "MB122": ("2018-07-26", fs(2018, 2)),
    "MB123": ("2018-07-26", ir(2018, 2)),
    "MB124": ("2018-10-19", adhoc(341132)),
    "MB125": ("2018-10-25", IT + "daimler-achieves-third-quarter-ebit-of-25-billion-in-a-volatile-environment/"),
    "MB126": ("2018-10-25", fs(2018, 3)),
    "MB127": ("2018-10-25", ir(2018, 3)),
    "MB128": ("2019-02-06", IT + "daimler-growth-in-unit-sales-and-revenue--ebit-and-dividend-at-high-levels/"),
    "MB129": ("2019-02-06", IT + "download/645021/20190206-fact-sheet-q4-2018-184560.pdf"),
    "MB130": ("2019-02-15", AR % "2018"),
    "MB132": ("2019-04-26", fs(2019, 1)),
    "MB133": ("2019-04-26", ir(2019, 1)),
    "MB134": ("2019-06-23", adhoc(356998)),
    "MB135": ("2019-07-12", adhoc(358339)),
    "MB136": ("2019-07-24", IT + "daimler-reports-second-quarter-2019-results/"),
    "MB137": ("2019-07-24", fs(2019, 2)),
    "MB138": ("2019-07-24", ir(2019, 2)),
    "MB139": ("2019-09-24", adhoc(362308)),
    "MB141": ("2019-10-24", fs(2019, 3)),
    "MB142": ("2019-10-24", ir(2019, 3)),
    "MB144": ("2020-01-22", adhoc(367616)),
    "MB145": ("2020-02-11", IT + "daimler-reports-full-year-2019-results/"),
    "MB146": ("2020-02-11", IT + "download/827355/20200211-fact-sheet-q4-2019.pdf"),
    "MB147": ("2020-03-11", AR % "2019-incl-combined-management-report-daimler-ag"),
    "MB148": ("2020-03-17", adhoc(370178)),
    "MB149": ("2020-04-23", adhoc(371584)),
    "MB150": ("2020-04-29", IT + "daimler-reports-first-quarter-2020-results/"),
    "MB151": ("2020-04-29", fs(2020, 1)),
    "MB152": ("2020-04-29", ir(2020, 1)),
    "MB153": ("2020-07-16", adhoc(374405)),
    "MB154": ("2020-07-23", IT + "daimler-reports-second-quarter-2020-results/"),
    "MB155": ("2020-07-23", fs(2020, 2)),
    "MB156": ("2020-07-23", ir(2020, 2)),
    "MB157": ("2020-08-13", adhoc(375680)),
    "MB158": ("2020-10-15", adhoc(379648)),
    "MB159": ("2020-10-23", IT + "daimler-reports-third-quarter-2020-results/"),
    "MB160": ("2020-10-23", fs(2020, 3)),
    "MB161": ("2020-10-23", ir(2020, 3)),
    "MB162": ("2021-01-28", adhoc(384385)),
    "MB163": ("2021-02-03", adhoc(384706)),
    "MB164": ("2021-02-18", IT + "annual-results-conference-2020-daimler-confident-for-2021/"),
    "MB165": ("2021-02-18", IT + "download/984422/daimler-ir-fact-sheet-fy-2020.pdf"),
    "MB166": ("2021-02-18", AR % "2020-incl-combined-management-report-daimler-ag"),
    "MB167": ("2021-04-16", adhoc(388546)),
    "MB168": ("2021-04-23", IT + "daimler-raises-margin-targets-based-on-strong-first-quarter-performance/"),
    "MB169": ("2021-04-23", fs(2021, 1)),
    "MB170": ("2021-04-23", ir(2021, 1)),
    "MB171": ("2021-07-15", adhoc(392723)),
    "MB172": ("2021-07-21", IT + "daimler-shows-strong-performance-in-second-quarter-despite-semiconductor-shortage/"),
    "MB173": ("2021-07-21", fs(2021, 2)),
    "MB174": ("2021-07-21", ir(2021, 2)),
    "MB175": ("2021-10-01", NL + "aandeelhouders-beslissen-over-afsplitsing-daimler-truck/"),
    "MB176": ("2021-10-29", IT + "daimler-performance-resilient-in-third-quarter/"),
    "MB177": ("2021-10-29", fs(2021, 3)),
    "MB178": ("2021-10-29", ir(2021, 3)),
    "MB179": ("2018-02-01", IT + "download/508712/20180201-daimler-ag-table-results-2017.pdf"),
    "MB180": ("2021-10-29", IT + "download/1097256/20211029-daimlerag-table-results-q32021.pdf"),
    "MB181": ("2021-07-30", IT + "go-ahead-for-mercedes-benz-cars-and-daimler-truck-as-independent-companies-by-board-of-management-and-supervisory-board/"),
    "MB182": ("2021-11-11", G + "investors/events/2021-daimler-truck-capital-market-day.html"),
}


def main():
    if "--urls" in sys.argv:
        print("\n".join(f"{i} {day} {u}" for i, (day, u) in CO.items()))
        return
    d = os.path.join(sys.argv[1], "co")
    os.makedirs(d, exist_ok=True)
    by = {}
    for i, u in (*EARLIER.items(), *((i, u) for i, (_, u) in CO.items())):
        by.setdefault(urllib.parse.urlsplit(u).netloc, []).append((i, u))
    ts = [threading.Thread(target=host, args=(d, v)) for v in by.values()]
    [t.start() for t in ts]
    [t.join() for t in ts]
    for i, u in (*EARLIER.items(), *((i, u) for i, (_, u) in CO.items())):
        if not os.path.exists(os.path.join(d, f"{i}.{ext(u)}")):
            continue
        if not os.path.exists(os.path.join(d, f"{i}.txt")):
            convert(d, i, ext(u))
        if ("interim" in u or "annual-report" in u) and not os.path.exists(os.path.join(d, f"{i}.raw.txt")):
            subprocess.run(["pdftotext", os.path.join(d, f"{i}.pdf"), os.path.join(d, f"{i}.raw.txt")], check=True)
        print(i, os.path.getsize(os.path.join(d, f"{i}.{ext(u)}")), os.path.getsize(os.path.join(d, f"{i}.txt")))


if __name__ == "__main__":
    main()
