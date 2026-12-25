#!/bin/bash
# started.sh T RANGE SESSION: adds the row of a new session, commits, pushes
cd /home/user/BootomUpRiskRewardAnalyzer || exit 1
python3 -I retro/briefs/state.py add "$1|$2|$3|$(date -u +'%m-%d %H:%M')|running" && git add retro/briefs && git commit -qm "State: $1 $2 started

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XUZFMmdg6TZRBnKDMYcJis" && timeout 100 git push -q origin claude/practical-bohr-alyc6t && echo pushed
