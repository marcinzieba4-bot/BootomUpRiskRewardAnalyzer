#!/bin/bash
# mrg.sh T RANGE MSGFILE: merge a checked branch into the working branch and push
T=$1; RG=$2; M=$3; lo=${T,,}; BR=${4:-claude/$lo-retro-$RG}; cd /home/user/BootomUpRiskRewardAnalyzer
git merge --no-ff -q -F $M origin/$BR 2>&1 | tail -3; git diff --name-only --diff-filter=U | head
python3 -I -c "import json;json.load(open('retro/taxonomy_eras.json'))" && python3 -m py_compile retro/tools/firewall.py retro/retro_tool.py && git log --oneline -1 && for i in 1 2 3; do timeout 100 git push -q origin claude/wonderful-planck-lci8zu && echo pushed && break; sleep 5; done
