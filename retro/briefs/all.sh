#!/bin/bash
# all.sh T RANGE CUTOFF [BRANCH]: chk.sh, then terms.sh beside one firewall cutoff in the check's own checkout; prints everything short
S=${SCRATCH:?}; export SCRATCH; T=$1; RG=$2; cd /home/user/BootomUpRiskRewardAnalyzer
bash $S/chk.sh $T $RG claude/wonderful-planck-lci8zu $4; cp -n $S/wt/$T/retro/.cache/* $S/cache/ 2>/dev/null
( bash $S/terms.sh $T claude/wonderful-planck-lci8zu ) > $S/t1_$T 2>&1 &
( cd $S/wt/$T; rm -rf .rb; git checkout -q -- staging; [ $T = SAP ] && ln -sfn SAP.DE.json retro/.cache/SAP.json; python3 retro/tools/firewall.py $3 $T ) > $S/t2_$T 2>&1 &
wait; cut -c1-420 $S/chk_$T-$RG.log; echo "== terms"; cut -c1-300 $S/t1_$T; echo "== firewall $3"; tail -5 $S/t2_$T | cut -c1-300
