"""After python3 retro/tools/edgar.py index 732717 SCRATCH, run python3 -I retro/generators/t/download.py SCRATCH.
Read the full SEC submissions. Convert only narrative and news documents to rows, leaving out image, XBRL and contract files.
"""
from pathlib import Path
import json, sys, re, time, subprocess
tools = Path(__file__).resolve().parents[2] / 'tools'
sys.path.insert(0,str(tools))
import edgar
folder=Path(sys.argv[1])
rows = edgar.load_rows(folder)
def priority(r):
    date, _, form, acc, primary, items, desc = r
    if date>'2026-12-11': return 99
    if form=='10-K' and date>='2001': return 1
    if form.startswith('8-K') and date>='2007': return 0 if '2.02' in items else 2 if '7.01' in items else 3
    if form.startswith('10-Q') and date>='2007': return 4
    return 99
failed=[]
for r in sorted(rows,key=priority):
    if priority(r)==99: break
    d, _, form, a, primary, items, desc = r
    base = folder/edgar.sub(form)
    base.mkdir(exist_ok=True)
    file=base/(a+'.txt')
    dest = base/a
    if not file.exists():
        url=f"https://www.sec.gov/Archives/edgar/data/732717/{a.replace('-', '')}/{a}.txt"
        print(d,a,url,flush=True)
        try:
            body=edgar.get(url,edgar.UA,.85)
        except edgar.urllib.error.HTTPError as ex:
            if ex.code == 403: raise
            failed.append(a)
            continue
        except RuntimeError as ex:
            failed.append(a)
            continue
        if b'<DOCUMENT>' not in body: raise RuntimeError(url)
        file.write_bytes(body)
    dest.mkdir(exist_ok=True)
    convert=[]
    for doc in re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',file.read_text('latin-1'),re.S):
        ty = re.search(r'<TYPE>([^\n<]+)',doc)[1].strip()
        name = (re.search(r'<FILENAME>([^\n<]+)',doc) or re.search(r'<SEQUENCE>([^\n<]+)',doc))[1].strip()
        if not ty.startswith(('8-K','10-K','10-Q','EX-99','EX-13','EX-11')): continue
        body = re.search(r'<TEXT>(.*)</TEXT>',doc,re.S)
        body = body[1] if body else doc
        target=dest/(ty.replace('/','_')+'__'+Path(name).name)
        if not target.exists(): target.write_text(body,'latin-1')
        if target.suffix.lower() in ('.htm', '.html') and not target.with_suffix('.rows.txt').exists(): convert.append(target)
    if convert: subprocess.run([sys.executable,'-I',str(tools/'html2rows.py'),*map(str,convert)],check=True)
if failed: sys.exit(f'Incomplete {failed}')

sys.path.insert(0,str(Path(__file__).resolve().parent))
import dividends
subprocess.run([sys.executable,'-I',str(tools/'html2rows.py'),*dividends.download(folder)],check=True)
