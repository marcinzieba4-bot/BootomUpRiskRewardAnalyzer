#!/usr/bin/env python3
"""
Append Monster Beverage's investor meeting slides of 2026-12-01 (8-K, Item 7.01) to retro/facts/MNST.json (the MNST gap fill of 2026-12-29).

    python3 -I retro/generators/mnst/gen_mnst_2026slides.py EIGHTK_ROWS SLIDES_ROWS CHECKLIST_OUT

EIGHTK_ROWS    the converted 8-K 0001104659-26-133389 (edgar.py fetch: 8-K__tm2630870d1_8k.rows.txt)
SLIDES_ROWS    its exhibit 99.1, the slides' text layer (EX-99.1__tm2630870d1_ex99-1.rows.txt)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

A `no_guide` fact, as gen_mnst_2226.py records every filed investor meeting deck of 2022-2025: the same quotation of the 8-K, and the same
assertions on the slides' words (no guidance or outlook; every 'forecast' is GlobalData's, or China's energy drink category's). No number
enters. The 8-K was accepted 2026-12-01 16:40 ET, after the close, so it counts from 2026-12-02. The script refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "MNST.json")
rows_path, slides_path, check_out = sys.argv[1:4]
text = lambda p: re.sub(r"\s+", " ", open(p, encoding="utf-8").read())
k8, slides = text(rows_path), text(slides_path)

MEETING = ("On December 1, 2026, Chief Executive Officer, Hilton Schlosberg, and other senior management team members (collectively, the "
           "“Management Team”) of Monster Beverage Corporation (the “Company”) will host an investor meeting to provide an update on the "
           "Company’s business and operations.")
QUOTE = "A copy of the slides that will be used in the meeting is furnished as Exhibit 99.1 hereto."
CHINA = "Source: MEC annual shipments sales (2021-2025 actual, 2026 latest forecast)"
CHINA_CATEGORY = "ENERGY DRINK CATEGORY IN BILLIONS OF USD $ (+$3.2 billion vs. Forecast)"      # 2025's actual against its forecast
WORLD = ("GlobalData forecasts a 5-year compound annual growth rate (CAGR) of 8.6% of global off-trade retail sales of energy drinks "
         "through 2030.")
for s in (MEETING, QUOTE):
    assert k8.count(s) == 1, s
for s in (CHINA, CHINA_CATEGORY, WORLD):
    assert slides.count(s) == 1, s
# the slides: no company outlook in numbers (gen_mnst_2226.py's own test of the earlier decks)
assert not re.search(r"(?i)\bguidance\b|\boutlook\b|we expect (?:net sales|revenue|earnings)", slides)
rest = slides.replace(CHINA, "").replace(CHINA_CATEGORY, "")
for m in re.finditer(r"(?i)forecast", rest):
    assert re.search(r"GlobalData|Global Data", rest[max(0, m.start() - 1200):m.end() + 400]), rest[m.start() - 80:m.end() + 80]
# the GLP1 reading of the FY2025 vintage: still no Monster filing names these drugs
assert not re.search(r"(?i)GLP-1|GLP1|weight[- ]loss|semaglutide", k8 + slides)

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
indent = next(i for i in (1, 2, None) if json.dumps(F, indent=i, ensure_ascii=False) + "\n" == raw)
if "MN203" in F["sources"] or any(x["published"] >= "2026-12-01" for x in F["no_guide"]):
    raise SystemExit("the slides of 2026-12-01 are already in the fact sheet")
assert list(F["sources"])[-1] == "MN202" and F["no_guide"][-1]["quote"] == QUOTE, "the sheet must end with the 2025-12-02 deck"
F["sources"]["MN203"] = {
    "published": "2026-12-02", "filed": "accepted 2026-12-01 16:40 ET, after the close: counts from 2026-12-02",
    "title": "Monster Beverage Corporation 8-K of 2026-12-01 (Item 7.01): investor meeting slides",
    "url": "https://www.sec.gov/Archives/edgar/data/865752/000110465926133389/0001104659-26-133389.txt",
    "supports": "no guide in numbers (display only)"}
F["no_guide"].append({
    "published": "2026-12-02", "source": "MN203", "doc": "8-K of 2026-12-01", "quote": QUOTE,
    "reading": "results to date, third-party forecasts of the energy drink category and markets (GlobalData), and China's energy drink "
               "category in dollars with 2026 'latest forecast' (the market, not Monster's sales), not a company outlook: no field"})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=indent, ensure_ascii=False) + "\n")
json.dump({os.path.abspath(rows_path): [MEETING, QUOTE], os.path.abspath(slides_path): [CHINA, CHINA_CATEGORY, WORLD]},
          open(check_out, "w"), indent=1, ensure_ascii=False)
print("MN203: investor meeting slides of 2026-12-01, no outlook, from 2026-12-02")
