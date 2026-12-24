#!/bin/bash
# rd.sh T RANGE [HEADING-START]: prints the README subsection of a range branch, source links left out
S=/tmp/claude-0/s/502189464899/scratchpad; cd /home/user/BootomUpRiskRewardAnalyzer; T=$1; b=claude/${T,,}-retro-$2; H=${3:-${2%%-*}}
for i in 1 2 3; do git fetch -q origin "+refs/heads/$b:refs/remotes/origin/$b" && break; sleep 3; done
git show origin/$b:retro/README.md | sed -n "/^## $T (/,/<!-- end of $T/p" > $S/rd_$T.txt; n=$(grep -n "^###* $T $H" $S/rd_$T.txt | head -1 | cut -d: -f1); echo "$(git log -1 --format='%h %s' origin/$b) | from line ${n:-?} of $(wc -l < $S/rd_$T.txt)"
sed -n "${n:-1},\$p" $S/rd_$T.txt | grep -v 'https://www.sec.gov' | cut -c1-${4:-520}
