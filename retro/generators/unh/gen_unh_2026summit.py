#!/usr/bin/env python3
"""
Append UnitedHealth Group's 8-K of 2026-12-15 (Item 7.01, before the 2026 Enterprise Summit) to retro/facts/UNH.json: the updated 2026
EPS outlook and the first 2027 outlook (the UNH gap fill of 2026-12-28).

    python3 -I retro/generators/unh/gen_unh_2026summit.py FILING_ROWS CHECKLIST_OUT

FILING_ROWS    the converted 8-K 0000731766-26-000288 (edgar.py fetch: 8-K__unh-20261215.rows.txt); the filing has no exhibit
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

Every figure is read from its own row and column of the filing's reconciliation table and must agree with the filing's own sentences.
Encoding, all by rules already in the UNH series: '~' is a level (the "approximately" encoding of 2009, 2015 and 2016), 'greater than' a
one-sided bound with no field (the CAT rule), GAAP and not the adjusted figure. The script refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "UNH.json")
rows_path, check_out = sys.argv[1:3]
rows = open(rows_path, encoding="utf-8").read().splitlines()
text = re.sub(r"\s+", " ", " ".join(rows))


def one(start):
    """The only line that begins with `start`."""
    hit = [l for l in rows if l.startswith(start)]
    assert len(hit) == 1, (start, len(hit))
    return hit[0]


head = one("(in millions, except per share data) | ")
assert head.split(" | ")[1:] == ["2026", "2027"] and rows[rows.index(head) - 1] == "Projected Year Ended December 31,", head
R = {"gaap": one("Diluted earnings per share | "), "adj": one("Adjusted diluted earnings per share | ")}
assert all(rows.index(head) < rows.index(l) < rows.index(head) + 15 for l in R.values()), "an EPS row lies outside the table"


def cells(line):
    """(2026 level, 2027 lower bound) from one row: '~$x' and '>$y'."""
    m = re.fullmatch(r"[^|]+ \| ~\$(\d+\.\d\d) \| >\s?\$(\d+\.\d\d)", line)
    assert m, line
    return float(m.group(1)), float(m.group(2))


(eps26, eps27), (adj26, adj27) = cells(R["gaap"]), cells(R["adj"])
Q26 = (f"The Company will discuss its projected 2026 results at the summit and now expects 2026 net earnings of ~${eps26:.2f} per share "
       f"and adjusted net earnings of ~${adj26:.2f} per share.")
m = re.search(r"The Company will also introduce its 2027 outlook, which includes revenues greater than \$(\d+) billion, "
              r"net earnings greater than \$(\d+\.\d\d) per share and adjusted net earnings greater than \$(\d+\.\d\d) per share\.", text)
assert m and (float(m.group(2)), float(m.group(3))) == (eps27, adj27), "the 2027 sentence and the table differ"
Q27, rev27 = m.group(0), int(m.group(1))
assert Q26 in text, Q26
RISK = "maintain our quarterly dividend payment cycle, or continue repurchasing shares of our common stock."       # the risk wording
assert text.count(RISK) == 1
for word in ("dividend", "operating margin", "medical care ratio", "repurchas"):       # nothing else the models take is in the filing
    assert word not in text.replace(RISK, "").lower(), word

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
fmt = next((k for k in ({"indent": 1, "ensure_ascii": False}, {"indent": 1}, {"indent": 2, "ensure_ascii": False}, {"indent": 2})
            for end in ("\n", "") if json.dumps(F, **k) + end == raw), None)
assert fmt, "the fact sheet's format differs"
if "UH138" in F["sources"] or any(g["fy"] == 2027 for g in F["guides"]):
    raise SystemExit("the 8-K of 2026-12-15 is already in the fact sheet")
last = F["guides"][-1]
assert (last["fy"], last["published"], last["eps_bound"]) == (2026, "2026-10-13", "at least $19.50"), last

DOC, PUB = "8-K of 2026-12-15", "2026-12-16"
F["sources"]["UH138"] = {
    "published": PUB, "filed": "2026-12-15 16:15 ET, after the close",
    "title": "UnitedHealth Group 8-K of 2026-12-15 (Item 7.01: updated 2026 outlook, 2027 outlook)",
    "url": "https://www.sec.gov/Archives/edgar/data/731766/000073176626000288/unh-20261215.htm",
    "supports": "FY2026 EPS guide; FY2027 guide (bounds)"}
F["guides"] += [
    {"fy": 2026, "published": PUB, "source": "UH138", "doc": DOC, "quotes": [Q26, R["gaap"]],
     "eps_guide": [eps26, eps26],
     "eps_guide_note": f"as published (GAAP): '~${eps26:.2f}' read as the level; the adjusted ~${adj26:.2f} also excludes the amortization of "
                       "acquisition-related intangible assets, which recurs, and the filing's other adjustments: not used",
     "note": "no 2026 revenue or margin figure: the ~5.5% margin stands"},
    {"fy": 2027, "published": PUB, "source": "UH138", "doc": DOC, "quotes": [Q27, R["gaap"]],
     "eps_bound": f"greater than ${eps27:.2f}",
     "note": f"revenues ('greater than ${rev27} billion') and EPS ('greater than ${eps27:.2f}', GAAP; adjusted 'greater than ${adj27:.2f}') "
             "are one-sided bounds, no field (the CAT rule); no margin figure"}]
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, **fmt) + ("\n" if raw.endswith("\n") else ""))
json.dump({os.path.abspath(rows_path): [head, R["gaap"], R["adj"], Q26, Q27]}, open(check_out, "w"), indent=1, ensure_ascii=False)
print("2026: EPS ~", eps26, "(adjusted", adj26, ") | 2027 bounds: revenue >", rev27, "EPS >", eps27, "adjusted >", adj27)
