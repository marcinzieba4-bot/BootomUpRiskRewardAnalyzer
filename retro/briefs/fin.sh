#!/bin/bash
# fin.sh T RANGE "N weekly dates" "what was checked": writes the merge message, merges (mrg.sh), removes the worktree. Only after reading chk and terms logs.
T=$1; RG=$2; S=${SCRATCH:?set SCRATCH to a scratch directory}; export SCRATCH
printf 'Merge %s %s: %s\n\nChecked: %s\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01XUZFMmdg6TZRBnKDMYcJis\n' "$T" "$RG" "$3" "$4" > $S/m_$T.txt
bash $S/mrg.sh $T $RG $S/m_$T.txt $5; cd /home/user/BootomUpRiskRewardAnalyzer; git worktree remove --force $S/wt/$T; git status --short | head -3
