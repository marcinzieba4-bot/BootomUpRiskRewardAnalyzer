#!/usr/bin/env python3
"""HINDSIGHT. Write outcome.json for the NOV dates with retro_tool's own scorer, on Yahoo's NOVO-B.CO rows without the ones that have no volume.

    python3 retro/generators/nov/outcome_nov.py staging/retrospective/NOV/20*/
    python3 retro/generators/nov/outcome_nov.py --series       # after 'retro_tool.py ... series NOV': its SERIES.md in kroner, with the latest print

Yahoo carries the last close forward on some days without trading, at times at twice its level: 2010-05-14 shows 942.80 on the 2010 share basis
between 471.90 and 475.00. That day is the two-year endpoint of 2008-05-16 and the one-year endpoint of 2009-05-15, and it lies in the
two-year window of every date from 2008-05-16 on, so plain `retro_tool.py outcome` misstates them. Nothing else differs; the shared tool is
unchanged. Run it only after the models, README section and firewall result are committed. No index is written (the merge rebuilds it).
"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import retro_tool as T  # noqa: E402

SYMBOL = "NOVO-B.CO"
if sys.argv[1:] == ["--series"]:                  # the shared table prints '$' and finds no print in these source titles
    base = os.path.join(T.ROOT, "staging", "retrospective", "NOV")
    lines = open(os.path.join(base, "SERIES.md"), encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        c = line.split(" | ")
        if line.startswith("| 20"):
            src = open(os.path.join(base, c[0][2:], "model.py"), encoding="utf-8").read()
            c[1] = c[1].replace("$", "DKK ")
            c[2] = re.search(r"^LATEST\s+= \{'quarter': '(Q\d \d{4})'", src, re.M).group(1) + " results"
            lines[i] = " | ".join(c)
    with open(os.path.join(base, "SERIES.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    sys.exit()
c = T.chart(SYMBOL)
q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
DROP = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for i, t in enumerate(c["timestamp"]) if not q["volume"][i]}
fetch = T.fetch_prices


def fetch_traded(symbol, as_traded=False):
    closes, divs = fetch(symbol, as_traded=as_traded)
    return ({d: v for d, v in closes.items() if d not in DROP}, divs) if symbol == SYMBOL else (closes, divs)


T.fetch_prices = fetch_traded
T.DEFER_INDEX = True
n = 0
for folder in sys.argv[1:]:
    with contextlib.redirect_stdout(io.StringIO()):
        T.cmd_outcome(folder)
    p = os.path.join(folder, "outcome.json")
    if os.path.exists(p):
        o = json.load(open(p, encoding="utf-8"))
        o["data_source"] = "Yahoo Finance daily closes + dividends (NOVO-B.CO in kroner, rows with no volume dropped; benchmark SPY in dollars)"
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(o, fh, ensure_ascii=False, indent=1)
        n += 1
print(f"{n} outcomes written")
