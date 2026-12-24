# state.py add "T|RANGE|SESSION|STARTED|STATE"...   |   state.py set T RANGE "new state"   |   state.py note "text"
import sys
p="/home/user/BootomUpRiskRewardAnalyzer/retro/briefs/STATE.md"; s=open(p,encoding="utf-8").read(); a=sys.argv[1:]
mark="\n## Decisions given to sessions\n"
if a[0]=="add":
    i=s.index(mark); s=s[:i].rstrip("\n")+"\n"+"".join("| "+" | ".join(x.split("|"))+" |\n" for x in a[1:])+s[i:]
elif a[0]=="set":
    l=s.split("\n"); k=[i for i,x in enumerate(l) if x.startswith(f"| {a[1]} | {a[2]} |")]; assert len(k)==1,k
    c=l[k[0]].split(" | "); c[4:]=[a[3]+" |"]; l[k[0]]=" | ".join(c); s="\n".join(l)
elif a[0]=="note": s=s.rstrip("\n")+"\n\n- "+a[1]+"\n" if s.rstrip().endswith("sessions") else s.rstrip("\n")+"\n- "+a[1]+"\n"
open(p,"w",encoding="utf-8").write(s)
