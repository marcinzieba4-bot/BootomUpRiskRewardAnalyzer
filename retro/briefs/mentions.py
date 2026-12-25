import re,sys
L=open("retro/README.md",encoding="utf-8").read().split("\n")
for t in sys.argv[1:]:
    end=next((i for i,l in enumerate(L) if l.strip()==f"<!-- end of {t} -->"),None)
    st=next((i for i,l in enumerate(L) if re.match(rf"^##+ {t}\b",l)),None)
    print("=====",t,st,end)
    for i in range(st,end):
        if re.search(r"coordinating (session|branch)|coordinator|partial checkout|checkout is partial|checkout does not hold|checkout holds|retro/briefs|[Nn]ot done here|other tickers' models|every other ticker|other ticker's",L[i]): print(i+1,L[i][:330])
