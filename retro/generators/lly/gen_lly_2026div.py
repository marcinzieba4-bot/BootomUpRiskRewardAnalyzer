#!/usr/bin/env python3
"""
Append Eli Lilly's dividend declaration of 2026-12-07 (8-K, Item 8.01) to retro/facts/LLY.json (the LLY gap fill of 2026-12-28).

    python3 -I retro/generators/lly/gen_lly_2026div.py EIGHTK_ROWS CHECKLIST_OUT

EIGHTK_ROWS    the converted 8-K 0000059478-26-000127 (edgar.py fetch: 8-K__lly-20261207.rows.txt)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

The new rate, the stated increase and the prior rate are read from the declaration's own sentence. The prior rate must be the one the
latest vintage holds, and the stated percent must be the ratio of the two. The same 8-K's new repurchase program gets no field: LLY's
buyback text comes from the releases and the 10-Ks (the 8-K of 2013-10-03 entered with the Q3 2013 release), so only the source names it.
The script refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "LLY.json")
rows_path, check_out = sys.argv[1:3]
lines = [re.sub(r"\s+", " ", l).strip() for l in open(rows_path, encoding="utf-8")]


def one(start):
    """The only line that begins with `start`."""
    hit = [l for l in lines if l.startswith(start)]
    assert len(hit) == 1, (start, len(hit))
    return hit[0]


div = one('On December 7, 2026, Eli Lilly and Company (the "Company") declared a quarterly cash dividend')
buy = one("The Company also announced that its Board of Directors authorized a new program to repurchase")
assert lines.index("Item 8.01. Other Events.") + 1 == lines.index(div) == lines.index(buy) - 1, "not the text of Item 8.01"
m = re.match(r'(On December 7, 2026, Eli Lilly and Company \(the "Company"\) (declared a quarterly cash dividend for the first quarter of '
             r"2027 of \$(\d+\.\d\d) per share on the Company's outstanding common stock, an increase of (\d+) percent from the prior "
             r"quarterly dividend of \$(\d+\.\d\d) per share\.)) The dividend is payable on ", div)
assert m, div
quote, rate, pct, prior = m.group(2), float(m.group(3)), int(m.group(4)), float(m.group(5))
b = re.match(r"The Company also announced that its Board of Directors authorized a new program to repurchase up to \$(\d+) billion of the "
             r"Company's common stock\.", buy)
assert b, buy

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
assert json.dumps(F, indent=1, ensure_ascii=False) + "\n" == raw, "the fact sheet's format differs"
if "LL134" in F["sources"] or any(d["published"] == "2026-12-07" for d in F["dividends"]):
    raise SystemExit("the declaration of 2026-12-07 is already in the fact sheet")
h = F["history_vintages"][-1]
assert (h["published"], round(h["dividend_annual"], 2)) == ("2026-02-12", round(prior * 4, 2)), "the prior rate is not the FY2025 10-K's"
assert round((rate / prior - 1) * 100) == pct, "the stated percent is not the ratio of the two rates"

F["sources"]["LL134"] = {
    "published": "2026-12-07", "filed": "2026-12-07 12:38 ET, during the session",
    "title": "Eli Lilly 8-K of 2026-12-07: quarterly dividend declared",
    "url": "https://www.sec.gov/Archives/edgar/data/59478/000005947826000127/lly-20261207.htm",
    "supports": f"dividend: ${rate:.2f} a share quarterly, from ${prior:.2f}; a new share repurchase program of up to ${b.group(1)} billion "
                "(no field: the buyback term is the history's share count)"}
F["dividends"].append({"published": "2026-12-07", "source": "LL134", "quarterly": rate,
                       "note": f"${rate:.2f} quarterly ('{quote}', 8-K of 2026-12-07)"})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + "\n")
json.dump({os.path.abspath(rows_path): [m.group(1), quote, f"${rate:.2f}", f"${prior:.2f}", b.group(0)]}, open(check_out, "w"), indent=1,
          ensure_ascii=False)
print(f"dividend ${rate:.2f} a quarter from ${prior:.2f} (+{pct}%); new program ${b.group(1)}B, no field")
