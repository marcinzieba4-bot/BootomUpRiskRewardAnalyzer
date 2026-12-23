#!/usr/bin/env python3
"""HINDSIGHT. Write outcome.json for the DSV dates with retro_tool's own scorer, on Yahoo's DSV.CO rows with volume and without one dividend.

    python3 retro/generators/dsv/outcome_dsv.py staging/retrospective/DSV/20*/
    python3 retro/generators/dsv/outcome_dsv.py --series       # after 'retro_tool.py ... series DSV': its SERIES.md in kroner, with the latest print

Yahoo lists DKK 0.25 on 2009-05-01. The annual report 2008 proposes no dividend for 2008 and the reports of 2009 show none paid (retro/README.md,
"DSV", Prices), so it is left out. Rows without volume repeat the last close and are dropped, as in the builder. Nothing else differs; the shared
tool is unchanged. Run it only after the models, README section and firewall result are committed. No index is written (the merge rebuilds it).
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

SYMBOL = "DSV.CO"
UNPAID = ("2009-05-01", 0.25)
if sys.argv[1:] == ["--series"]:                  # the shared table prints '$' and finds no print in these source titles
    base = os.path.join(T.ROOT, "staging", "retrospective", "DSV")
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
    if symbol != SYMBOL:
        return closes, divs
    assert [x for x in divs if x[0] == UNPAID[0]] == [UNPAID], "Yahoo's list no longer holds the unpaid dividend as described: review this correction"
    return {d: v for d, v in closes.items() if d not in DROP}, [x for x in divs if x != UNPAID]


T.fetch_prices = fetch_traded
T.DEFER_INDEX = True
n = 0
for folder in sys.argv[1:]:
    with contextlib.redirect_stdout(io.StringIO()):
        T.cmd_outcome(folder)
    p = os.path.join(folder, "outcome.json")
    if os.path.exists(p):
        o = json.load(open(p, encoding="utf-8"))
        o["data_source"] = "Yahoo Finance daily closes + dividends (DSV.CO in kroner, rows with no volume and an unpaid 2009 dividend dropped; benchmark SPY in dollars)"
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(o, fh, ensure_ascii=False, indent=1)
        n += 1
print(f"{n} outcomes written")
