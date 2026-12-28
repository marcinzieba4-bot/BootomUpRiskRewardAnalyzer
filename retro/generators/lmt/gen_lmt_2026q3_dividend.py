#!/usr/bin/env python3
"""
Append the $3.60 quarterly dividend stated by Lockheed Martin's Q3 2026 10-Q to retro/facts/LMT.json (the LMT gap fill of 2026-12-28).

    python3 -I retro/generators/lmt/gen_lmt_2026q3_dividend.py TENQ_ROWS CHECKLIST_OUT

TENQ_ROWS      Q3 2026 10-Q, 0001628280-26-066928 (edgar.py fetch: 10-Q__lmt-20260927.rows.txt)
CHECKLIST_OUT  the verbatim checklist for retro/tools/verbatim.py

The Q3 2026 release (LM113) says only that the dividend was raised "for the 24th year in a row". The 10-Q, accepted 2026-10-22 17:13 ET
(after the close, so dated 2026-10-23), is the first filing that states the rate. Nothing else is taken from it. The new rate, the
raise and the old rate are read from the one sentence and checked against each other and the sheet's latest rate. The script refuses
to run twice.
"""
import json
import os
import re
import sys

FACTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "LMT.json")
rows_p, check_out = sys.argv[1:3]
SENTENCE = ("In October 2026, subsequent to our third quarter, we authorized a fourth quarter 2026 dividend payment of $3.60 per share, "
            "an increase of $0.15 per share over our third quarter 2026 dividend of $3.45 per share.")
DECLARED = "Dividends declared ($3.45 per share) | — | — | (802) | — | (802)"
with open(rows_p, encoding="utf-8") as fh:
    lines = fh.read().splitlines()
assert sum(SENTENCE in l for l in lines) == 1 and DECLARED in lines
rate, raised, old = (float(x) for x in re.findall(r"\$(\d+\.\d\d) per share", SENTENCE))

with open(FACTS, encoding="utf-8") as fh:
    facts = json.load(fh)
assert "LM114" not in facts["sources"] and max(d["published"] for d in facts["dividends"]) == "2025-10-21", "already run"
last = facts["dividends"][-1]
assert last["quarterly"] == old and round(old + raised, 2) == rate

facts["sources"]["LM114"] = {
    "published": "2026-10-23",
    "filed": "2026-10-22 17:13 ET, after the close (dated the next trading day)",
    "title": "Lockheed Martin Q3 2026 10-Q",
    "url": "https://www.sec.gov/Archives/edgar/data/936468/000162828026066928/lmt-20260927.htm",
    "supports": f"the fourth quarter 2026 dividend of ${rate:.2f} per share (Management's Discussion and Analysis, Dividends)",
}
facts["dividends"].append({
    "published": "2026-10-23", "source": "LM114", "quarterly": rate,
    "note": f"${rate:.2f} quarterly ('{SENTENCE.rstrip('.')}', Q3 2026 10-Q; the Q3 2026 release states no amount)",
})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(facts, indent=1, ensure_ascii=False))
with open(check_out, "w", encoding="utf-8") as fh:
    json.dump({os.path.abspath(rows_p): [SENTENCE, DECLARED]}, fh, ensure_ascii=False, indent=1)
print(f"LM114 and one dividend record added: ${old:.2f} -> ${rate:.2f} from 2026-10-23")
