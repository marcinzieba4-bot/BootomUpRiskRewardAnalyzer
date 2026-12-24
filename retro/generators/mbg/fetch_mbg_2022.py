#!/usr/bin/env python3
"""
Download the Mercedes-Benz Group documents of 2022-2026 from the company's own sites and convert them to text.

    python3 retro/generators/mbg/fetch_mbg_2022.py DIR            # DIR/co/<id>.<ext> and DIR/co/<id>.txt; files already there are kept
    python3 retro/generators/mbg/fetch_mbg_2022.py --urls         # id, release day, address

The same sites as fetch_mbg_2018.py: group.mercedes-benz.com (robots.txt closes only /index.html and /system/ics/) and media.mercedes-benz.it
and .nl (Allow: /, Crawl-delay: 5). One request at a time per host: 5 seconds after each on a press site, 2 on the group's site, which asks for none.
Needs pdftotext; reports get a second text without -layout (<id>.raw.txt), because their two columns break sentences. The release day is the one
printed on the page or in the document; an annual report prints the day on which the board authorised its publication (for 2021 the day after, printed
on the fact sheet made again with it, stands). MB186 is the Dutch press site's copy, made the day before the results; the group's site holds only one made again
on 2022-03-11. MB248 is the presentation that the release of 2023-02-17 links: the fact sheet of that day was replaced on the group's site by one of 2023-03-13.
The press site holds no release of the first quarters of 2023, 2024 and 2026 and of the third quarter of 2023: the interim reports carry their outlooks.
"""
import os
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_mbg_2010 import convert, ext  # noqa: E402

G = "https://group.mercedes-benz.com/"
IT = "https://media.mercedes-benz.it/"
NL = "https://media.mercedes-benz.nl/"
AR = G + "documents/investors/reports/annual-report/mercedes-benz/mercedes-benz-%sannual-report-%s-incl-combined-management-report-mbg-ag.pdf"
FY = G + "dokumente/investoren/berichte/geschaeftsberichte/mercedes-benz/mercedes-benz-%s.pdf"
fs = lambda q, name: G + f"dokumente/investoren/berichte/zwischenberichte/q{q}/mercedes-benz-{name}.pdf"
ir = lambda q, name: G + f"documents/investors/reports/interim-reports/q{q}/mercedes-benz-{name}.pdf"
adhoc = lambda n: G + f"investors/reports-news/ad-hoc/adhoc-release-{n}.html"
CO = {      # id: (release day, address)
    "MB183": ("2022-02-01", IT + "daimler-embarks-on-a-new-era-as-mercedes-benz-group/"),
    "MB184": ("2022-02-11", adhoc(403136)),
    "MB185": ("2022-02-24", IT + "mercedes-benz-2021-results-transformation-accelerates-with-electric-and-luxury-focus/"),
    "MB186": ("2022-02-24", NL + "download/1143301/mercedes-benz-ir-factsheet-q4-2021.pdf"),
    "MB187": ("2022-03-11", AR % ("ir-", 2021)),
    "MB188": ("2022-04-27", IT + "mercedes-benz-q1-profit-rises-as-pricing-power-and-resilience-offset-headwinds/"),
    "MB189": ("2022-04-27", fs(1, "ir-factsheet-q1-2022")),
    "MB190": ("2022-04-27", ir(1, "ir-interim-report-q1-2022")),
    "MB191": ("2022-07-27", IT + "mercedes-benz-q2-profit-increase-driven-by-strong-demand-and-favourable-model-mix/"),
    "MB192": ("2022-07-27", fs(2, "ir-factsheet-q2-2022")),
    "MB193": ("2022-07-27", ir(2, "ir-interim-report-q2-2022")),
    "MB194": ("2022-10-26", IT + "mercedes-benz-posts-robust-q3-profit-in-a-demanding-environment/"),
    "MB195": ("2022-10-26", fs(3, "ir-factsheet-q3-2022")),
    "MB196": ("2022-10-26", ir(3, "ir-interim-report-q3-2022")),
    "MB197": ("2023-02-16", adhoc(415748)),
    "MB198": ("2023-02-17", IT + "mercedes-benz-delivers-strong-full-year-results-in-2022/"),
    "MB199": ("2023-03-13", FY % "factsheet-q4-2022-final"),
    "MB200": ("2023-03-13", AR % ("", 2022)),
    "MB201": ("2023-04-20", adhoc(416594)),
    "MB202": ("2023-04-28", fs(1, "factsheet-q1-2023-final")),
    "MB203": ("2023-04-28", ir(1, "interim-report-q1-2023")),
    "MB204": ("2023-07-26", adhoc(418250)),
    "MB205": ("2023-07-27", IT + "mercedes-benz-q2-performance-underpinned-by-strong-sales-of-top-end-cars-and-premium-vans/"),
    "MB206": ("2023-07-27", fs(2, "factsheet-q2-2023")),
    "MB207": ("2023-07-27", ir(2, "interim-report-q2-2023")),
    "MB208": ("2023-10-26", fs(3, "factsheet-q3-2023-final")),
    "MB209": ("2023-10-26", ir(3, "interim-report-q3-2023")),
    "MB210": ("2024-02-01", adhoc(421960)),
    "MB211": ("2024-02-21", adhoc(422294)),
    "MB212": ("2024-02-22", IT + "mercedes-benz-group-2023-results-cash-generation-at-work/"),
    "MB213": ("2024-02-22", FY % "factsheet-q4-2023-final"),
    "MB214": ("2024-03-15", AR % ("", 2023)),
    "MB215": ("2024-04-30", fs(1, "factsheet-q1-2024-final")),
    "MB216": ("2024-04-30", ir(1, "interim-report-q1-2024")),
    "MB217": ("2024-07-26", IT + "mercedes-benz-group-q2-results-underscore-solid-financial-performance/"),
    "MB218": ("2024-07-26", fs(2, "factsheet-q2-2024")),
    "MB219": ("2024-07-26", ir(2, "zwischenbericht-q2-2024-en")),
    "MB220": ("2024-09-19", adhoc(427712)),
    "MB221": ("2024-10-25", IT + "mercedes-benz-q3-profitability-impacted-by-market-dynamics-while-preserving-solid-cash-generation/"),
    "MB222": ("2024-10-25", fs(3, "factsheet-q3-2024")),
    "MB223": ("2024-10-25", ir(3, "interim-report-q3-2024")),
    "MB224": ("2025-02-20", IT + "mastering-transformation-mercedes-benz-lays-out-its-roadmap-for-profitable-growth/"),
    "MB225": ("2025-02-20", FY % "factsheet-q4-2024"),
    "MB226": ("2025-03-11", AR % ("", 2024)),
    "MB227": ("2025-04-30", IT + "mercedes-benz-group-delivers-solid-q1-results-in-a-dynamic-market-environment/"),
    "MB228": ("2025-04-30", fs(1, "fact-sheet-q1-2025")),
    "MB229": ("2025-04-30", ir(1, "interim-report-q1-2025")),
    "MB230": ("2025-07-30", IT + "mercedes-benz-group-posts-robust-h1-results-as-efficiency-measures-gain-traction/"),
    "MB231": ("2025-07-30", fs(2, "fact-sheet-q2-2025")),
    "MB232": ("2025-07-30", ir(2, "interim-report-q2-2025")),
    "MB233": ("2025-10-29", IT + "mercedes-benz-group-third-quarter-results-in-line-with-full-year-guidance/"),
    "MB234": ("2025-10-29", fs(3, "fact-sheet-q3-2025")),
    "MB235": ("2025-10-29", ir(3, "interim-report-q3-2025")),
    "MB236": ("2026-02-12", IT + "mercedes-benz-group-ag-solid-cash-generation-and-shareholder-returns-in-2025-as-product-launch-campaign-gains-traction/"),
    "MB237": ("2026-02-12", FY % "factsheet-q4-2025"),
    "MB238": ("2026-03-03", AR % ("", 2025)),
    "MB239": ("2026-04-29", fs(1, "fact-sheet-q1-2026")),
    "MB240": ("2026-04-29", ir(1, "interim-report-q1-2026")),
    "MB241": ("2026-07-28", IT + "advancing-its-product-launch-programme-mercedes-benz-cars-performs-in-line-with-guidance-strong-earnings-at-financial-services-and-vans-full-year-outlook-confirmed/"),
    "MB242": ("2026-07-28", ir(2, "fact-sheet-q2-2026")),
    "MB243": ("2026-07-28", ir(2, "interim-report-q2-2026")),
    "MB244": ("2026-10-27", adhoc(453568)),
    "MB245": ("2026-10-28", IT + "mercedes-benz-group-reports-q3-ebit-of-177-billion-supported-by-financial-services-and-vans-record-bev-sales-and-continued-product-momentum/"),
    "MB246": ("2026-10-28", fs(3, "fact-sheet-q3-2026")),
    "MB247": ("2026-10-28", ir(3, "interim-report-q3-2026")),
    "MB248": ("2023-02-17", G + "dokumente/investoren/praesentationen/mercedes-benz-ir-capitalmarketpresentation-fy-2022.pdf"),
}


def host(d, items):
    for i, u in items:
        p = os.path.join(d, f"{i}.{ext(u)}")
        if os.path.exists(p):
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BottomUpRetro research-bot"}), timeout=90) as r:
                data = r.read()
            with open(p, "wb") as fh:
                fh.write(data)
        except OSError as e:
            print(i, u, e, flush=True)
        time.sleep(5 if "//media." in u else 2)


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
        if ("interim" in u or "annual-report" in u or "zwischenbericht-" in u) and "fact" not in u and not os.path.exists(os.path.join(d, f"{i}.raw.txt")):
            subprocess.run(["pdftotext", os.path.join(d, f"{i}.pdf"), os.path.join(d, f"{i}.raw.txt")], check=True)
        print(i, os.path.getsize(os.path.join(d, f"{i}.{ext(u)}")), os.path.getsize(os.path.join(d, f"{i}.txt")))


if __name__ == "__main__":
    main()
