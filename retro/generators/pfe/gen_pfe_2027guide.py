#!/usr/bin/env python3
"""
Append Pfizer's full-year 2027 guidance (8-K of 2026-12-15) to retro/facts/PFE.json (the PFE gap fill of 2026-12-28).

    python3 -I retro/generators/pfe/gen_pfe_2027guide.py RELEASE_ROWS CHECKLIST_OUT

RELEASE_ROWS   the converted press release, 8-K 0000078003-26-000139 ex.99.1 (edgar.py fetch: EX-99.1__pfe-12152026xexh99.rows.txt)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

Both 2027 ranges are read from the comparison table, each from its own row and column, and must agree with the ranges in the release's
own sentences. The 2026 column is a reaffirmation: it must equal the ranges the fact sheet already holds from the Q3 2026 release, and
then adds nothing (the 8-K of 2024-12-17 rule). The script refuses to run twice (a FY2027 guide already present).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "PFE.json")
rel_path, check_out = sys.argv[1:3]
rel = open(rel_path, encoding="utf-8").read().splitlines()
text = re.sub(r"\s+", " ", " ".join(rel))


def one(start):
    """The only line that begins with `start`."""
    hit = [l for l in rel if l.startswith(start)]
    assert len(hit) == 1, (start, len(hit))
    return hit[0]


head = one("2026 Financial Guidance(2) (as of December 15, 2026) | 2027 Financial Guidance(2)")
i = rel.index(head)
R = {"rev": one("Revenues(5) ($ in billions) | "), "eps": one("Adjusted(3) Diluted EPS | ")}
assert all(i < rel.index(l) < i + 7 for l in R.values()), "a guidance row lies outside the comparison table"


def ranges(line):
    """[[lo, hi] of 2026, [lo, hi] of 2027] from one row of the table."""
    cells = line.split(" | ")[1:]
    assert len(cells) == 2, line
    out = []
    for c in cells:
        m = re.fullmatch(r"\$(\d+\.\d+) – \$(\d+\.\d+)", c.strip())
        assert m, c
        out.append([float(m.group(1)), float(m.group(2))])
    return out


(rev26, rev27), (eps26, eps27) = ranges(R["rev"]), ranges(R["eps"])
Q = [f"Pfizer anticipates full-year 2027 revenues to be in the range of ${rev27[0]:.1f} to ${rev27[1]:.1f} billion.",
     f"Pfizer anticipates full-year 2027 Adjusted(3) diluted EPS to be in a range of ${eps27[0]:.2f} to ${eps27[1]:.2f}.",
     f"Full-Year 2027 Revenue Guidance(2) Range of ${rev27[0]:.1f} to ${rev27[1]:.1f} Billion",
     f"Full-Year 2027 Adjusted(3) Diluted EPS Guidance(2) Range of ${eps27[0]:.2f} to ${eps27[1]:.2f}",
     "reaffirmed all components of its November 3, 2026 full-year 2026 guidance(2)",
     "Revenues is defined as revenues in accordance with U.S. GAAP."]
NONE = ("does not provide guidance for U.S. generally accepted accounting principles (GAAP) Reported financial measures "
        "(other than revenues)")
for q in Q + [NONE]:
    assert q in text, q

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
assert json.dumps(F, indent=1, ensure_ascii=False) + "\n" == raw, "the fact sheet's format differs"
if any(g["fy"] == 2027 for g in F["guides"]):
    raise SystemExit("a FY2027 guide is already in the fact sheet")
last = F["guides"][-1]
assert (last["fy"], last["published"], last["rev_guide_usd_b"], last["eps_adj"]) == (2026, "2026-11-03", rev26, eps26), \
    "the reaffirmed 2026 ranges differ from the Q3 2026 release's"
assert last["eps_none"] == NONE and "PF118" not in F["sources"]

F["sources"]["PF118"] = {
    "published": "2026-12-15", "filed": "2026-12-15 07:05 ET (before the open)",
    "title": "Pfizer 8-K of 2026-12-15: 2027 guidance; 2026 guidance reaffirmed",
    "url": "https://www.sec.gov/Archives/edgar/data/78003/000007800326000139/pfe-12152026xexh99.htm",
    "supports": "2027 revenue and adjusted EPS ranges"}
F["guides"].append({"fy": 2027, "published": "2026-12-15", "source": "PF118", "doc": "8-K of 2026-12-15",
                    "rev_guide_usd_b": rev27, "rev_label": "revenues", "eps_adj": eps27, "eps_none": NONE})
old = "Guides may come from 8-Ks between releases (2023-10-13, 2023-12-13, 2024-12-17, 2025-12-16)"
assert F["_doc"].count(old) == 1
F["_doc"] = F["_doc"].replace(old, old[:-1] + ", 2026-12-15)")
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + "\n")
json.dump({os.path.abspath(rel_path): [head, R["rev"], R["eps"]] + Q + [NONE]}, open(check_out, "w"), indent=1, ensure_ascii=False)
print("FY2027 guide: revenues", rev27, "adjusted EPS", eps27, "| 2026 reaffirmed at", rev26, eps26)
