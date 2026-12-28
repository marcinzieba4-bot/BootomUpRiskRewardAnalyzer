#!/usr/bin/env python3
"""CHTR: the Q3 2026 print's capital expenditure outlook (retro/README.md, "CHTR 2026 (gap fill)").

    python3 retro/tools/edgar.py fetch 1091667 <dir> --from 2026-11-06 --to 2026-11-06 --forms 8-K
    python3 -I retro/generators/chtr/gen_chtr_q3_2026_capex.py --filings <dir>        # retro/facts/CHTR.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_chtr_q3_2026_capex.json

gen_chtr_2226.py looks for "Charter currently expects ..."; the Q3 2026 release words it "Charter expects pro forma ...", so the print was
written without its outlook and the models said it was "in words". This fills the print's existing 'capex_outlook' field (display only: a
cost component, no revenue, EPS or margin guide) with the release's whole sentence. It runs on gen_chtr_2226.py's sheet, reads the sentence
from the release, asserts it is the only one of its kind there, and asserts that nothing else in the sheet changes.
"""
import argparse
import copy
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "CHTR.json")
ACC = "0001091667-26-000072"
SENTENCE = ("Charter expects pro forma full year 2026 capital expenditures, excluding transition capital expenditures, to total "
            "approximately $13.0 billion.")

ap = argparse.ArgumentParser()
ap.add_argument("--filings", required=True)
ap.add_argument("--facts-in", default=FACTS)
ap.add_argument("--out", default=FACTS)
A = ap.parse_args()

paths = glob.glob(os.path.join(A.filings, "eightk", ACC, "EX-99.1__*.rows.txt"))
assert len(paths) == 1, paths
with open(paths[0], encoding="utf-8") as fh:
    text = re.sub(r"\s+", " ", fh.read())
found = [s for s in re.findall(r"Charter (?:currently |now |continues to )?expects? [^.]*(?:\.\d[^.]*)*\.", text) if "capital expenditures" in s]
assert found == [SENTENCE], found

with open(A.facts_in, encoding="utf-8") as fh:
    old = json.load(fh)
f = copy.deepcopy(old)
hits = [p for p in f["prints"] if p["quarter"] == "Q3 2026"]
assert len(hits) == 1 and ACC.replace("-", "") in f["sources"][hits[0]["source"]]["url"]
assert hits[0].get("capex_outlook") in (None, SENTENCE)
hits[0]["capex_outlook"] = SENTENCE
check = copy.deepcopy(f)
for a, b in zip(check["prints"], old["prints"], strict=True):
    if a["quarter"] == "Q3 2026":
        a.pop("capex_outlook")
        b = {k: v for k, v in b.items() if k != "capex_outlook"}
    assert a == b
assert {k: v for k, v in check.items() if k != "prints"} == {k: v for k, v in old.items() if k != "prints"}

with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = os.path.join(A.filings, "checklist_chtr_q3_2026_capex.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump({paths[0]: [SENTENCE]}, fh, indent=1, ensure_ascii=False)
print(f"{os.path.normpath(A.out)}: Q3 2026 print, capex_outlook; checklist {cl}")
