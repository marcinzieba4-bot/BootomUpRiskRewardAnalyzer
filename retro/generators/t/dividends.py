"""Public cash distribution cross-checks. Retrieve the two rows tables along with the EDGAR materials."""
from datetime import datetime
import re
from urllib.request import Request, urlopen

ISSUER = 'https://investors.att.com/stock-information/historical-stock-information/historical-common-dividends/ATT-Inc'
RECORD = 'https://www.dividendmax.com/united-states/nyse/telecomms/atandt-inc/dividends'
DGS = 'https://www.dividend-growth-stocks.com/'
EARLY = [
    ('2007-12-11', .40, ISSUER),
    ('2008-12-14', .41, 'https://www.dividendgrowthinvestor.com/2008/12/nine-notable-dividend-increases.html'),
    ('2009-12-18', .42, DGS+'2009/12/5-stocks-giving-gift-of-dividend-growth.html'),
    ('2010-12-17', .43, DGS+'2010/12/6-stocks-giving-gift-of-dividend-growth.html'),
    ('2011-12-16', .44, DGS+'2011/12/5-stocks-raising-dividends-and.html'),
]


def download(root):
    for name,url in [('issuer',ISSUER), ('actions',RECORD)]:
        path=root/(name+'.html')
        if not path.exists():
            with urlopen(Request(url,headers={'User-Agent':'BottomUpRetro research-bot'}),timeout=60) as response:
                path.write_bytes(response.read())
        yield str(path)


def date(s, fmt='%d %b %Y'):
    return datetime.strptime(s,fmt).date().isoformat()


def cash(root, days, sources, check, exhibit, cite):
    history={}
    issuer=root/'issuer.rows.txt'
    for line in issuer.read_text().splitlines():
        if re.search(r'\d\d-\d\d-\d\d [|] \$',line):
            paid,record,cash=line.split(' | ')[-3:]
            day=date(paid,'%m-%d-%y')
            if '2008'<=day<='2026-12-11':
                history[day]=(float(cash[1:]),line)
                check[str(issuer)].append(line)
    assert len(history)==76
    rows=[]

    def add(day, amount, paid, url, action):
        assert history[paid][0]==amount
        published=next(d for d in days if d>day)
        sid='Cash'+day
        when='public by' if day=='2008-12-14' else 'declared'
        sources[sid]=dict(title=f'AT&T common cash dividend {when} {day}',url=url,published=published,
                          cash_url=ISSUER,supports='Common quarterly rate, next session after announcement or confirmation. '
                          'Cash amount independently matched to AT&T investor relations.')
        rows.append(dict(published=published,source=sid,quarterly=amount,declared=day,when=when,
                         rows=[history[paid][1]] + ([action] if action!='Rate change' else [])))

    for (day,value,url),paid in zip(EARLY,sorted(history)[::4]):
        assert all(x[0]==value for d,x in history.items() if d[:4]==paid[:4])
        add(day,value,paid,url,'Rate change')
    path,r=exhibit('08-000003')
    line=next(t for t in r if t.startswith('On Dec. 11, 2007'))
    rows[0]['verification']=dict(**cite(path,'Prior dividend announcement confirmation.',[line]),quote=line)
    record=root/'actions.rows.txt'
    for line in reversed(record.read_text().splitlines()):
        fields=line.split(' | ')
        if fields[:2]!=['Paid','Quarterly'] or not fields[2][0].isdigit():
            continue
        day=date(fields[2])
        if '2012-03'<=day<='2026-12-11':
            action=' | '.join(fields[:8])
            # Use the dated issuer bulletin where it precedes the action record.
            when = '2016-10-22' if day=='2016-10-24' else day
            add(when,round(float(fields[7].removesuffix('c'))/100,4),date(fields[4]),RECORD,action)
            if day=='2016-10-24':
                path,r=exhibit('16-000199')
                quotes=['DALLAS, October 22, 2016', 'quarterly dividend will increase from $0.48 to $0.49 per share']
                src=cite(path,'Announcement of common dividend increase.',quotes)
                assert src['published']<=rows[-1]['published']
                rows[-1].update(declaration_source=src['source'],quotes=quotes)
            check[str(record)].append(action)
            if day=='2022-03-25':
                path,r=exhibit('22-085220')
                quote='a second quarter dividend of $0.2775 per share'
                witness=cite(path,'Common dividend declaration.',[quote])
                assert witness['published']<=rows[-1]['published']
                rows[-1].update(declaration_source=witness['source'],quote=quote)
    assert len(rows)==64 and rows==sorted(rows,key=lambda x:x['published'])
    return rows
