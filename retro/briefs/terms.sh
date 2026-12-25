#!/bin/bash
# terms.sh T [REF]: T's new anachronism terms (from chk.sh) against every model of every other ticker at REF, dates before first_seen
T=$1; REF=${2:-origin/claude/worst-case-valuation-analysis-5owe6}; S=${SCRATCH:?set SCRATCH to a scratch directory}; export SCRATCH; cd /home/user/BootomUpRiskRewardAnalyzer
python3 -I - "$T" "$REF" $S <<'PY'
import json, subprocess, sys
T, REF, S = sys.argv[1:]
terms = json.load(open(f"{S}/terms_{T}.json"))
tax = {t["term"]: t for t in json.load(open(f"{S}/wt/{T}/retro/taxonomy_eras.json"))["anachronisms"]["terms"]}
if not terms: sys.exit("no new terms")
args = [x for t in terms for x in ("-e", t)]
r = subprocess.run(["git", "grep", "-oF", "--threads=4", *args, REF, "--", "staging/retrospective/*/20*/model.py", "archive/retrospective/*/20*/model.py"], capture_output=True, text=True)
hits = {}
for l in r.stdout.splitlines():
    path, term = l.split(":", 1)[1].split(":", 1); tk, d = path.split("/")[2:4]
    if tk != T and d[:10] < tax[term]["first_seen"]: hits.setdefault((term, tk), []).append(d)
print(f"{T}: {len(terms)} new terms, {len(r.stdout.splitlines())} uses in other models, too early: {len(hits)}")
for (term, tk), ds in hits.items(): print("!!", repr(term), tax[term]["first_seen"], tk, len(ds), min(ds), max(ds))
PY
