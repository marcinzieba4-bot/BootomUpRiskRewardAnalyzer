"""final_edits.py REF [write]: README sentences on the search left to the coordinating session, status lines in TICKERS.md. Each pattern must be found exactly as often as given."""
import re,sys,json,subprocess,collections
REF=sys.argv[1]; W=len(sys.argv)>2
T=["LRCX","ORCL","PANW","SAP","CSCO","NOW","INTU"]
DONE="a search of every ticker's models on the merged branch (2026-12-24) found none before its date"
p="retro/README.md"; s=open(p,encoding="utf-8").read()
def block(t):
    a=re.search(rf"^## {t}\b",s,re.M).start(); b=s.index(f"<!-- end of {t} -->",a); return a,b
def sub(t,pat,rep,n):
    global s
    a,b=block(t); x,k=re.subn(pat,rep,s[a:b],flags=re.S)
    print(t,"pattern",pat[:50].replace("\n"," "),"found",k,"expected",n,"" if k==n else "<<<<<< CHECK"); s=s[:a]+x+s[b:]
sub("INTU",r"the models themselves are for the\s+coordinating session to search \(this checkout is partial\)",DONE,4)
sub("CSCO",r"the partial checkout leaves\s+the other tickers' models to the\s+coordinating session",DONE,4)
sub("CSCO",r"The other tickers' models are not in this partial checkout \(a `git grep` over them has to download each one and did not finish\), so the terms were\n  checked",DONE[0].upper()+DONE[1:]+".\n  The terms were also checked",1)
sub("ORCL",r"the\n  models themselves are outside this checkout and were not searched",DONE,1)
sub("PANW",r"A search of the archive's models was started and stopped \(this partial clone fetches each\n  file\); no other fact sheet, builder, template or generator contains them\. \*\*The coordinator should run it in a full checkout\.\*\*","No other fact sheet, builder, template or generator contains them, and\n  "+DONE+".",1)
sub("SAP",r"\*\*Not done here:\*\* the search of every other ticker's models for the (\w+) new terms \(the checkout does not hold them\)",lambda m:f"**New terms ({m[1]}):** {DONE}",int(sys.argv[3]) if len(sys.argv)>3 else 3)
sub("SAP",r'\*\*One check was done differently:\*\* the search of every other ticker\'s models for the new anachronisms \(`git grep` on HEAD\) needs about 149,000 files this checkout does not hold, and was stopped\. The facts, builders and\ntemplates that generate them were searched instead: only','**The search of every other ticker\'s models for the new anachronisms** needs about 149,000 files this checkout does not hold;\n'+DONE+'. The facts, builders and\ntemplates that generate them were searched here: only',1)
if W: open(p,"w",encoding="utf-8").write(s)
p="retro/TICKERS.md"; q=open(p,encoding="utf-8").read()
names=subprocess.run(["git","ls-tree","-d","--name-only",REF]+[f"staging/retrospective/{t}/" for t in T],capture_output=True,text=True,check=True).stdout.split()
by=collections.defaultdict(list)
for n in names: _,_,t,d=n.split("/"); by[t].append(d)
r=subprocess.run(["git","cat-file","--batch"],input="".join(f"{REF}:{n}/analysis.json\n" for n in names),capture_output=True,text=True).stdout
cl=collections.defaultdict(collections.Counter)
dec=json.JSONDecoder(); pos=0
while pos<len(r):
    e=r.index("\n",pos); o,j=dec.raw_decode(r,e+1); cl[o["ticker"]][o["classification"]["price_state"]]+=1; pos=j
    while pos<len(r) and r[pos]=="\n": pos+=1
REFUSED={"PANW":"816 refused (every date before 2023-08-22)","NOW":"234 refused (every date before 2012-06-29)"}
for t in T:
    c=cl[t]; n=len(by[t]); assert sum(c.values())==n,(t,c,n)
    line=f"  *Status 2026-12-24:* {n} weekly dates, {min(by[t])} to {max(by[t])}, {REFUSED.get(t,'none refused')}. CHEAP {c['CHEAP']}, FAIR {c['FAIR']}, RICH {c['RICH']}.\n"
    print(t,line.strip())
    if W and line not in q: q=q.replace(f"<!-- {t} notes end -->",line+f"<!-- {t} notes end -->",1)
if W: open(p,"w",encoding="utf-8").write(q)
