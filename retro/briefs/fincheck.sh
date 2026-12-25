#!/bin/bash
# fincheck.sh REF T...: the merged tree, one checkout per ticker run after another: rebuild all dates, point-in-time run of all dates, rescore, all-years tables
S=${SCRATCH:?}; REF=$1; shift; R=/home/user/BootomUpRiskRewardAnalyzer; A=staging/retrospective; W=$S/wt/FINAL
cd $R; rm -rf $W; git worktree prune; mkdir -p $S/wt; git worktree add -q --no-checkout --detach $W $REF; cd $W
git sparse-checkout set retro data scripts reports routines $(for t in "$@"; do echo $A/$t; done); git checkout -q; mkdir -p retro/.cache; cp $S/cache/* retro/.cache/ 2>/dev/null; ln -sfn ASML.AS.json retro/.cache/ASML.json
echo "final check of $(git log -1 --format='%h %s')"
for T in "$@"; do lo=${T,,}; SECONDS=0; B=$W/.rb; rm -rf $B; mkdir $B; AD=$(ls -d $A/$T/20*/ | xargs -n1 basename)
  python3 retro/build_$lo.py $(echo "$AD" | head -1) --out $B/warm > $B/warm.log 2>&1 || echo "!! $T first build failed"
  echo "$AD" | split -n l/4 - $B/d_
  for p in $B/d_??; do ( python3 retro/build_$lo.py $(cat $p) --out $B/out > $p.log 2>&1 || { echo "!! $T build failed"; tail -2 $p.log | cut -c1-300; } ) & done; wait
  bad=0; for d in $AD; do cmp -s $A/$T/$d/model.py $B/out/$d/model.py || bad=$((bad+1)); done; t1=$SECONDS
  for p in $B/d_??; do ( python3 $S/fastrun.py --archive $A run $(sed "s#^#$A/$T/#" $p) --no-index > $p.run 2>&1 || { echo "!! $T run failed"; tail -3 $p.run | cut -c1-300; } ) & done; wait
  ch=$(git diff -U0 -- $A/$T | grep -E '^[+-] ' | grep -vc '"generated"'); git checkout -q -- $A; t2=$SECONDS
  ay=$(python3 -I retro/tools/all_years_summary.py $T --check 2>&1 | tail -1)
  echo "$T: $(echo "$AD" | wc -l) dates $(echo "$AD" | head -1) to $(echo "$AD" | tail -1); rebuild differs $bad; run changed $ch lines; all-years: $ay  [${t1}s, ${t2}s]"
done; rm -rf $W/.rb
