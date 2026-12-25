"""rescore.py T...: in the final checkout, score every date again with retro_tool.cmd_outcome and compare with the committed outcome.json (day stamp aside)"""
import sys,os,json,glob,io,contextlib,copy
sys.path.insert(0,"retro"); import retro_tool as R
R.DEFER_INDEX=True; R.ARCHIVE=getattr(R,"ARCHIVE",None)
fp,_c=R.fetch_prices,{}
R.fetch_prices=lambda s,*a,**k: tuple(copy.copy(x) for x in _c.setdefault(s,fp(s,*a,**k) if s not in _c else None)) if s in _c else _c.setdefault(s,fp(s,*a,**k))
for t in sys.argv[1:]:
    n=bad=0; first=[]
    for f in sorted(glob.glob(f"staging/retrospective/{t}/20*")):
        o=json.load(open(f+"/outcome.json"))
        with contextlib.redirect_stdout(io.StringIO()): R.cmd_outcome(f)
        x=json.load(open(f+"/outcome.json")); o.pop("computed"); x.pop("computed"); n+=1
        if o!=x:
            bad+=1
            if len(first)<3: first.append((os.path.basename(f),[k for k in set(o)|set(x) if o.get(k)!=x.get(k)]))
    print(t,n,"dates scored again,",bad,"differ",first)
