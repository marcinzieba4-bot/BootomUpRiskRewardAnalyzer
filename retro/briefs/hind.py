"""two-year results by label from a git ref: hind.py REF Y0 Y1 T..."""
import json,subprocess,sys,statistics as st
ref,a,b,*T=sys.argv[1:]
names=[]
for t in T:
    for d in subprocess.run(["git","ls-tree","-d","--name-only",ref,f"staging/retrospective/{t}/"],capture_output=True,text=True).stdout.split():
        if a<=d.split("/")[-1][:4]<=b: names+= [f"{ref}:{d}/outcome.json",f"{ref}:{d}/analysis.json"]
p=subprocess.run(["git","cat-file","--batch"],input="\n".join(names).encode(),capture_output=True).stdout
i=0; J=[]
for n in names:
    e=p.index(b"\n",i); size=int(p[i:e].split()[-1]); J.append(json.loads(p[e+1:e+1+size])); i=e+1+size+1
R=[];un=0
for o,x in zip(J[::2],J[1::2]):
    h=(o.get("horizons") or {}).get("2y") or {}
    if h.get("total_return_pct") is None: un+=1; continue
    R.append((o["ticker"],x["classification"]["price_state"],h["total_return_pct"],h["excess_pct"],bool(o["call_check_2y"]["hit"])))
print("no 2y result yet:",un); print("t class n med2y med_excess beatSPY held")
for t in T+["ALL"]:
    for c in ("CHEAP","FAIR","RICH","any"):
        x=[r for r in R if t in (r[0],"ALL") and c in (r[1],"any")]
        if x: print(t,c,len(x),round(st.median(r[2] for r in x),1),round(st.median(r[3] for r in x),1),sum(r[3]>0 for r in x),sum(r[4] for r in x))
