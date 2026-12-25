#!/usr/bin/env python3
"""HINDSIGHT. Tables for staging/retrospective/FNMA/FINDINGS.md from outcome.json (labels, never inputs).

    python3 retro/generators/fnma/findings_tables.py 2008,2009
    python3 retro/generators/fnma/findings_tables.py 2010,2011,2012,2013
    python3 retro/generators/fnma/findings_tables.py 2014,2015,2016,2017
    python3 retro/generators/fnma/findings_tables.py 2018,2019,2020,2021
    python3 retro/generators/fnma/findings_tables.py 2022,2023,2024,2025,2026

Run it only after the models, README section and firewall result are committed. Nothing it prints may feed a fact sheet, a builder or a rule.
"""
import glob
import json
import os
import statistics as st
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = []
for d in sorted(glob.glob(os.path.join(REPO, "staging", "retrospective", "FNMA", "20*"))):
    if os.path.basename(d)[:4] in sys.argv[1].split(","):
        a, o = (json.load(open(os.path.join(d, f))) for f in ("analysis.json", "outcome.json"))
        R.append((a["as_of"], a["price"], a["classification"]["price_state"], a["legacy_signal_short"], o["horizons"], o))
GROUPS = [("before the FY2007 loss", "2008-01-04", "2008-02-22"), ("FY2007 loss known, to the Q1 2008 print", "2008-02-28", "2008-05-02"),
          ("Q1 and Q2 2008 prints, before conservatorship", "2008-05-07", "2008-09-05"), ("conservatorship, 2008", "2008-09-12", "2008-12-31"),
          ("conservatorship, to the Q2 2009 print", "2009-01-01", "2009-08-06"), ("conservatorship, after it", "2009-08-07", "2009-12-31"),
          ("all", "2008-01-01", "2009-12-31")]
if "2010" in sys.argv[1]:
    GROUPS = [("on the NYSE", "2010-01-04", "2010-07-02"), ("over the counter, to the third amendment", "2010-07-09", "2012-08-16"),
              ("third amendment, to the FY2012 10-K", "2012-08-17", "2013-04-01"), ("FY2012's $0.24, CHEAP", "2013-04-02", "2013-12-31"),
              ("FY2012's $0.24, RICH", "2013-04-02", "2013-12-31"), ("all", "2010-01-04", "2013-12-31")]
if "2014" in sys.argv[1]:
    GROUPS = [("FY2012's $0.24, to the FY2013 loss", "2014-01-06", "2014-02-20"), ("FY2013 loss known", "2014-02-21", "2015-02-19"),
              ("FY2014 loss known", "2015-02-20", "2016-02-18"), ("FY2015 loss known", "2016-02-19", "2017-02-16"),
              ("FY2016's $0.01", "2017-02-17", "2017-12-31"), ("all", "2014-01-06", "2017-12-31")]
if "2018" in sys.argv[1]:
    GROUPS = [("FY2016's $0.01, FY2017 not yet known", "2018-01-01", "2018-02-13"), ("FY2016's $0.01, FY2017 loss known", "2018-02-14", "2019-02-13"),
              ("FY2018's $0.57", "2019-02-14", "2020-02-12"), ("FY2019's $0.03, to the FY2020 10-K", "2020-02-13", "2021-02-11"),
              ("FY2019's $0.03, after it", "2021-02-12", "2021-12-31"), ("all RICH", "2018-01-01", "2021-12-31"), ("all FAIR", "2018-01-01", "2021-12-31"),
              ("all CHEAP", "2018-01-01", "2021-12-31"), ("all", "2018-01-01", "2021-12-31")]
if "2022" in sys.argv[1]:
    GROUPS = [("FY2019's $0.03", "2022-01-03", "2022-02-14"), ("FY2021's $0.01, to the FY2022 10-K", "2022-02-15", "2023-02-13"),
              ("FY2021's $0.01, 2023 while CHEAP", "2023-02-14", "2023-12-15"), ("the turn to RICH, and 2024", "2023-12-22", "2024-12-31"),
              ("2025", "2025-01-01", "2025-12-31"), ("all RICH", "2022-01-03", "2026-12-18"), ("all FAIR", "2022-01-03", "2026-12-18"),
              ("all CHEAP", "2022-01-03", "2026-12-18"), ("all", "2022-01-03", "2026-12-18")]
for h in ("1y", "2y", "3y"):
    print(f"\n{h}\n| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |\n|---|---|---|---|---|---|")
    for n, a, b in GROUPS:
        x = [r[4][h] for r in R if a <= r[0] <= b and r[4].get(h) and (r[2] == n[-5:] or n[-5:] != "CHEAP") and (r[2] == n[-4:] or n[-4:] not in ("RICH", "FAIR"))]
        v = [y["total_return_pct"] for y in x]
        if v:
            print(f"| {n} ({a} to {b}) | {len(v)} | {st.median(v):+.1f}% | {min(v):+.1f}% to {max(v):+.1f}% | "
                  f"{sum(y['total_return_pct'] >= y['hurdle_pct'] for y in x)} | {sum(y['excess_pct'] > 0 for y in x)} |")
