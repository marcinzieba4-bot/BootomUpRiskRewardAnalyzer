#!/bin/bash
# chk.sh T RANGE BASE_REF [BRANCH]: check one range branch in its own sparse worktree. Nothing is merged or pushed.
T=$1; RG=$2; BASE=$3; lo=${T,,}; BR=${4:-claude/$lo-retro-$RG}; S=${SCRATCH:?set SCRATCH to a scratch directory}; export SCRATCH
R=/home/user/BootomUpRiskRewardAnalyzer; W=$S/wt/$T; A=staging/retrospective; L=$S/chk_$T-$RG.log; exec > $L 2>&1
cd $R; for i in 1 2 3; do git fetch -q origin "+refs/heads/$BR:refs/remotes/origin/$BR" && break; sleep 4; done
echo "== $T $RG $(git log -1 --format='%h %s' origin/$BR)"
git log -1 --format=%B origin/$BR | grep -q "DONE" || echo "!! last commit has no DONE"
MB=$(git merge-base $BASE origin/$BR); echo "merge-base $(git rev-parse --short $MB)  base $(git rev-parse --short $BASE)"
echo "-- files outside its own (expect the 4 shared files only)"
git diff --name-only $MB origin/$BR | grep -vE "^($A/$T/|retro/facts/$T\.json$|retro/generators/$lo/|retro/build_$lo[a-z0-9_]*\.py$|retro/templates/${lo}_engine[a-z0-9_]*\.py\.tmpl$)"
echo "-- shared files, lines outside its markers"
python3 -I - $MB origin/$BR $T <<'PY'
import subprocess, sys, re, json
b, h, T = sys.argv[1:]
g = lambda r, p: subprocess.run(["git", "show", f"{r}:{p}"], capture_output=True, text=True, check=True).stdout
def strip(s, a, z):
    i = s.find(a); assert i >= 0, a
    j = s.find(z, i); assert j >= 0, z
    return s[:i] + s[j:]
import re as _r
p = "retro/README.md"; hd = _r.compile(rf"^## {_r.escape(T)} \(.*$", _r.M)
f = lambda s: s[:hd.search(s).start()] + s[s.index(f"<!-- end of {T} -->"):]
print(p, "same outside" if f(g(b, p)) == f(g(h, p)) else "!! DIFFERS outside the section")
p = "retro/TICKERS.md"; f = lambda s: strip(s, f"<!-- {T} notes start -->", f"<!-- {T} notes end -->")
print(p, "same outside" if f(g(b, p)) == f(g(h, p)) else "!! DIFFERS outside the markers")
p = "retro/tools/firewall.py"
def f(s):
    for t in ("plant", "guide plant", "firewall block"): s = strip(s, f"# <{T} {t}>", f"# </{T} {t}>")
    return s
x, y = f(g(b, p)).split("\n"), f(g(h, p)).split("\n")
d = [l for l in y if l not in set(x)] + ["-" + l for l in x if l not in set(y)]
print(p, "same outside" if x == y else "!! differs: " + " | ".join(l.strip()[:160] for l in d))
p = "retro/taxonomy_eras.json"; x, y = json.loads(g(b, p)), json.loads(g(h, p))
tx, ty = x["anachronisms"].pop("terms"), y["anachronisms"].pop("terms")
new = [t for t in ty if t not in tx]
print(p, "rest same" if x == y and [t for t in ty if t in tx] == tx else "!! other entries changed", f"{len(new)} new terms:", [t["term"] for t in new])
json.dump([t["term"] for t in new], open(__import__("os").environ["SCRATCH"] + f"/terms_{T}.json", "w"))
PY
rm -rf $W; git worktree prune; mkdir -p $S/wt; git worktree add -q --no-checkout --detach $W origin/$BR && cd $W && git sparse-checkout set retro data scripts reports routines $A/$T && git checkout -q 2>&1 | tail -1
git ls-files $A/index.json >/dev/null; mkdir -p retro/.cache; cp $S/cache/* retro/.cache/ 2>/dev/null
ND=$(git diff --name-only --diff-filter=A $MB origin/$BR -- "$A/$T/20*/model.py" | xargs -r -n1 dirname | sort); AD=$(ls -d $A/$T/20*/ | xargs -n1 basename)
echo "-- dates: new $(echo "$ND" | grep -c .), all $(echo "$AD" | wc -l), $(echo "$ND" | head -1 | xargs -r basename) to $(echo "$ND" | tail -1 | xargs -r basename)"
git ls-tree -r --name-only origin/$BR -- $A/$T | awk -F/ '$4~/^20/{n[$4]++; if($5=="model.py")m[$4]=1} END{for(k in n){t++; if(n[k]!=4||!m[k]) {b++; print "!! folder " k " holds " n[k] " files"}} print "date folders: " t ", not with four files: " b+0}'
echo "earlier files changed: $(git diff --name-only --diff-filter=MD $MB origin/$BR -- "$A/$T" | grep -cE '/20[0-9-]+/')"
[ -n "$(git diff --name-only --diff-filter=MD $MB origin/$BR -- "$A/$T/20*/")" ] && git diff --name-only --diff-filter=MD $MB origin/$BR -- "$A/$T/20*/" | sed 's/.*\///' | sort | uniq -c
if [ -z "$ND" ]; then echo "== no new dates (gate only): run --weekly, --gate-md (git status must stay empty), controls, firewall and forward_refs by hand"
  ls $A/$T | tr '\n' ' '; echo; echo "== end $T $RG"; exit 0; fi
F=$(echo "$ND" | head -1); python3 retro/retro_tool.py --archive $A run $F --no-index > $S/r0 2>&1 || tail -5 $S/r0
echo "-- rebuild (all dates) and point-in-time run (new dates)  [t0 ${SECONDS}s]"
rm -rf $W/.rb; mkdir $W/.rb; echo "$AD" | split -n l/4 - $W/.rb/d_; echo "$ND" | sed 1d | split -n l/4 - $W/.rb/n_
python3 retro/build_$lo.py $(echo "$AD" | head -1) --out $W/.rb/warm > $W/.rb/warm.log 2>&1 || echo "!! first build failed"   # fills the price cache once, before the parallel parts
S0=$(echo "$ND" | head -1 | xargs -r basename)
( python3 retro/tools/leak_scan.py $T --from $S0 --show 60 > $W/.rb/leak.log 2>&1 ) & ( python3 retro/tools/forward_refs.py $T --from $S0 > $W/.rb/fwd.log 2>&1 ) &
for p in $W/.rb/d_*; do ( python3 retro/build_$lo.py $(cat $p) --out $W/.rb/out > $p.log 2>&1 || { echo "!! build failed $p"; tail -3 $p.log; } ) & done; wait
bad=0; for d in $AD; do cmp -s $A/$T/$d/model.py $W/.rb/out/$d/model.py || { bad=$((bad+1)); [ $bad -le 5 ] && echo "!! differs $d"; }; done; echo "rebuild: $(echo "$AD" | wc -l) dates, $bad differ  [${SECONDS}s]"
for p in $W/.rb/n_*; do ( [ -s $p ] && { python3 retro/retro_tool.py --archive $A run $(cat $p) --no-index > $p.log 2>&1 || { echo "!! run failed $p"; tail -4 $p.log; }; } ) & done; wait
git checkout -q -- $A/index.json 2>/dev/null
echo "run: files changed beside the day stamp: $(git diff -U0 -- $A/$T | grep -E '^[+-] ' | grep -v '"generated"' | wc -l)"; git status --short | grep -v '^ M' | grep -v '.rb' | head -5
echo "-- leak_scan  [${SECONDS}s]"; cut -c1-260 $W/.rb/leak.log | tail -40
echo "-- forward_refs"; cut -c1-260 $W/.rb/fwd.log | tail -15
echo "-- outcomes with a bar of today or later, classes, tiers"
grep -lE "\"date\": \"(2026-12-2[4-9]|2026-12-3|2027)" $A/$T/20*/outcome.json 2>/dev/null | wc -l
python3 -I - $A/$T $S0 <<'PY'
import glob, json, os, sys, collections
c, t, n = collections.Counter(), collections.Counter(), 0; miss = 0
for f in sorted(glob.glob(sys.argv[1] + "/20*/analysis.json")):
    if os.path.basename(os.path.dirname(f)) < sys.argv[2]: continue
    a = json.load(open(f)); c[a["classification"]["price_state"]] += 1; t[a["legacy_signal_short"]] += 1; last = a
    miss += not os.path.exists(f.replace("analysis", "outcome"))
print(dict(c), dict(t), "no outcome:", miss, "| last", last["as_of"], last["price"], last["classification"]["price_state"], last["legacy_signal_short"], last.get("company"))
PY
ls $A/$T | grep -v ^20 | tr '\n' ' '; echo; echo "== end $T $RG"
