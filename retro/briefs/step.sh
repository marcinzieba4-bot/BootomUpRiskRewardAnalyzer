#!/bin/bash
# step.sh T RANGE "state text" "N weekly dates" "what was checked" [BRANCH]: state row, commit, fin.sh (merge and push). Only after reading the logs.
S=${SCRATCH:?}; cd /home/user/BootomUpRiskRewardAnalyzer || exit 1
python3 -I retro/briefs/state.py set "$1" "$2" "$3" || exit 1
git add retro/briefs && git commit -qm "State: $1 $2 checked

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XUZFMmdg6TZRBnKDMYcJis"
timeout 110 bash $S/fin.sh "$1" "$2" "$4" "$5" $6 2>&1 | tail -4
