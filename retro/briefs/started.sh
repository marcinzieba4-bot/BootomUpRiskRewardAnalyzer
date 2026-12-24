#!/bin/bash
# started.sh T RANGE SESSION: adds the row of a new session, commits, pushes
cd /home/user/BootomUpRiskRewardAnalyzer || exit 1
python3 -I retro/briefs/state.py add "$1|$2|$3|$(date -u +'%m-%d %H:%M')|running" && git add retro/briefs && git commit -qm "State: $1 $2 started

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XUZFMiFRoC8r7xupCdm9cp" && timeout 100 git push -q origin claude/wonderful-planck-lci8zu && echo pushed
