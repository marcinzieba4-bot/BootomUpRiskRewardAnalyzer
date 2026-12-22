"""Generate T.json from original EDGAR submissions, one statement at a time.

python3 -I retro/generators/t/gen_t.py SCRATCH
python3 -I retro/tools/verbatim.py SCRATCH/checklist.json
"""
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RETRO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(RETRO/'tools'), str(RETRO)]
import edgar
from build_acn import load_series

ROOT = Path(sys.argv[1]).resolve()
DAYS = sorted(load_series("T"))
INDEX = {r[3]: r for r in edgar.load_rows(ROOT) if '2001' <= r[0] <= '2026-12-11'}
SOURCES, CHECK = {}, defaultdict(list)


def docs(form, match='', start='2001', item=''):
    for a, (day, accepted, f, _, primary, items, desc) in INDEX.items():
        if f != form or day < start or item not in items:
            continue
        folder = ROOT/edgar.sub(f)/a
        for path in sorted(folder.glob('*.rows.txt')):
            if re.search(match, path.name, re.I):
                yield day, a, path, path.read_text().splitlines()


def cite(path, supports, rows):
    """Tie each quoted row or phrase to its own statement, retaining the exact exhibit URL."""
    a = path.parent.name
    day, accepted, form, _, primary, items, desc = INDEX[a]
    published, when = edgar.published(accepted, DAYS)
    filename = next(p.name.split('__', 1)[1] for p in path.parent.glob('*.htm*')
                    if p.with_suffix('.rows.txt') == path)
    sid = a + '/' + filename
    url = f"https://www.sec.gov/Archives/edgar/data/732717/{a.replace('-', '')}/{filename}"
    title = f"{'SBC Communications' if day < '2005-11' else 'AT&T'} {form} {day}, {filename}"
    source = SOURCES.setdefault(sid, dict(title=title, published=published, filed=when,
                                        url=url, supports=supports))
    if supports not in source['supports']:
        source['supports'] += ' ' + supports
    for quote in rows:
        assert quote and quote in path.read_text(), (path,quote)
        if quote not in CHECK[str(path)]:
            CHECK[str(path)].append(quote)
    return dict(published=published, source=sid)


def num(val):
    s = val.replace(',', '').replace('$', '').replace(' ', '').replace('(', '-').replace(')', '')
    if s in ('-', '—', '–'):
        return 0
    return float(s) if '.' in s else int(s)


def cells(row):
    return row.split(' | ')[1:]


def find(r, pattern, start=0, stop=None):
    try:
        return next(i for i, t in enumerate(r[start:stop],start) if re.search(pattern,t,re.I))
    except StopIteration:
        raise ValueError((pattern,start,stop,r[start:start+3])) from None


def statement(r):
    """First income statement in each release. Exclude discontinued operations where shown separately."""
    e = find(r, '^Diluted .*Per Share',0,50)
    if '|' not in r[e]:
        e += 1
        assert re.search(r'^(net income|operations attributable|.*continuing operations)',r[e],re.I), r[e]
    rows = dict(revenue=r[find(r, '^(Total )?Operating Revenues [|]')],
                op=r[find(r,'^Operating (Income|Loss).*?[|]')],
                expense=r[find(r,'^Total Operating Expenses [|]')],
                pretax=r[find(r, 'Before *Income Tax.*[|]')], tax=r[find(r,'^Income Tax.*[|]')],
                eps=r[e], shares=r[find(r, 'with dilution.*[|]')])
    return rows


def wireless(r, day):
    if day < '2015-10':
        start = find(r, '^Wireless( [|*]|$)', 25)
    elif day < '2018-10':
        start = find(r, '^(SUPPLEMENTAL OPERATING INFORMATION . )?AT&T MOBILITY$', 30)
    elif day < '2026-04':
        start = find(r, '^Mobility( Results)?$', 30)
    else:
        start = 35
    if '2013-04' <= day < '2014-04':
        # The Wireless table publishes separate service lines this year.
        service = [r[find(r, '^Data [|]',start)], r[find(r, '^Voice, text and other service [|]', start)]]
    else:
        service = [r[find(r, '^(Wireless )?Service( revenues?)? [|]',start)]]
    if day < '2011-04':
        subs = r[find(r, r'^Wireless (Voice )?Customers')]
    elif day < '2015-10':
        subs = r[find(r, '^Total[0-9 ]* [|]',find(r,'^(Volumes|Subscribers and Connections)'))]
    else:
        subs = r[find(r,'^((Total )?(AT&T )?Mobility|Retail Wireless) Subscribers[0-9 ]* [|]')]
    return service, subs


def financials():
    prints, vintages = [], []
    for day, a, path, r in docs('8-K','99','2007-07','2.02'):
        # Secondary 8-Ks with the same statements add no prints.
        if a.endswith(('11-000066','19-000048')) or not any('consolidated statements of income' in l.lower() for l in r[:14]):
            continue
        year, month = map(int,day[:7].split('-'))
        q = ((month-2)//3)%4+1
        fy = year-int(q==4)
        lines = statement(r)
        service, subs = wireless(r, day)
        rows = [*lines.values(), *service, subs]
        src = cite(path, 'Consolidated income statement, domestic wireless results and operating data.', rows)

        def parse(i):
            vals = {k:num(cells(l)[i]) for k,l in lines.items()}
            assert vals['revenue'] - vals.pop('expense') == vals['op'], (day,vals)
            assert vals['shares']>3000 and abs(vals['eps'])<10, (day, vals)
            if i<2:
                vals['subscribers'] = num(cells(subs)[i])
                vals['service'] = sum(num(cells(row)[i]) for row in service)
                assert vals['subscribers']>50000 and 8000<vals['service']<20000, (day,vals)
            return vals

        d = datetime.fromisoformat(INDEX[a][1]).astimezone(edgar.ET)
        timing = "after close" if d.hour>=16 else "before open" if (d.hour,d.minute)<(9,30) else "intraday"
        entry = dict(**src, fy=fy, q=q, quarter=f'Q{q} FY{fy}', release_time=timing,
                     current=parse(0), prior=parse(1), rows=rows)
        if fy==2007 and q>=3:
            brief,notes=exhibit(a[11:])
            sentence=notes[find(notes,'combine revenues from AT&T, BellSouth and Cingular Wireless')]
            note=sentence.split('quarter.')[0]+'quarter.'
            growth=float(re.search(r'up ([0-9.]+) percent versus',note)[1])
            source=cite(brief,'Combined pro forma revenue growth with BellSouth and Cingular Wireless.',[note])
            assert source['published']==entry['published']
            entry.update(comparable_growth=growth,comparable_source=source['source'],quote=note)
        if (fy, q) == (2024, 1):
            line = r[find(r, 'removed connected devices from our total Mobility subscribers')]
            cite(path, 'Definition of Mobility subscribers.', [line])
            entry['rows'].append(line)
        prints.append(entry)
        if q == 4:
            vintage = dict(**src, year=fy, kind='Q4', years={fy:parse(3),fy-1:parse(4)})
            vintages.append(vintage)
    assert len(prints) == 78, [p['quarter'] for p in prints]
    return prints,vintages


def annuals():
    """Each change in the calibration is measured on the last annual table containing both observations."""
    baseline = defaultdict(dict)
    changes = {i:{} for i in range(1997,2007)}
    vintages = []
    for day, a, path, r in docs('10-K','13__|10-K__'):
        y = int(day[:4])-1
        if not (path.name.startswith('EX-13__ex') if y<2018 else
                path.name.startswith('EX-13') if y==2018 else path.name.startswith('10-K')):
            continue
        row_map,cols = {}, {}
        if y in (2000,2003):
            # Two old reports contain tables formatted with spaces.
            pats = dict(revenue=r'Operating revenues', op=r'Operating income',
                        subscribers=r'Wireless customers \(000\) - Cingular/SBC 5')
            if y==2003:
                pats.update(shares=r'outstanding with dilution \(000,000\)',
                            eps=r'assuming dilution: Income before extraordinary item and cumulative effect of accounting changes',
                            service='Service')
            for k,pat in pats.items():
                m=re.search(pat + r'((?: (?:\$ )?[\d,.]+){'+('3' if k=='service' else '5')+'})',r[0])
                assert m,(y,pat)
                row_map[k]=m[0]
                cols[k]=[num(v) for v in m[1].replace('$','').split()]
        else:
            if y <= 2020:
                i = find(r,r'^(financial data )?[0-9 ]*operating revenues [|]')
                e = find(r, 'assuming dilution|^Diluted Earnings Per Common Share',i)
                if '|' not in r[e]:
                    e += 1
                row_map = dict(revenue=r[i], op=r[i+2], eps=r[e],
                               shares=r[find(r, 'with dilution.*[|]',i)])
                if y<=2006:
                    row_map['subscribers'] = r[find(r, '^Wireless customers.*[|]',i)]
                    if y>=2004:
                        row_map['service'] = r[find(r, '^Service [|]',i)]
                if y>=2006:
                    row_map.update(tax=r[find(r,'^Income tax.*[|]',i)],
                                   pretax=r[find(r,'before *income tax.*[|]',i)])
                if y in (2010,2011,2012):
                    row_map['continuing'] = r[find(r, '^Diluted .*continuing operations.*[|]',i)]
            else:
                j=next(i for i,t in enumerate(r) if re.search('before *income tax.*[|]',t,re.I) and len(cells(t))==3)
                i=max(i for i,t in enumerate(r[:j]) if re.search('^total operating revenues [|]',t,re.I))
                row_map = dict(revenue=r[i], op=r[find(r,'^Operating (Income|Loss).*?[|]',i)],
                               tax=r[j+1], pretax=r[j], eps=r[find(r,'^Diluted Earnings.*?[|]',j)],
                               shares=r[find(r, '^Denominator for diluted earnings per share.*[|]',j)])
            for k,row in row_map.items():
                n = (3 if k in ('pretax','service','continuing') or y>=2021 else 5)
                cols[k]=[num(v) for v in cells(row)[:n]]
                assert len(cols[k])==n, (day,k,row)

        cite_rows = list(row_map.values())
        src = cite(path, 'Annual financial statements and comparative financial data.',cite_rows)
        values={}
        for i in range(len(cols['revenue'])):
            data={k:v[i] for k,v in cols.items() if len(v)>i}
            if 'continuing' in data:
                data['eps']=data.pop('continuing')
            if y<=2006:
                baseline[y-i].update(data,source=src['source'])
                if i+1<len(cols['revenue']) and y-i>=1997:
                    for k,v in cols.items():
                        if k in ('revenue','op','subscribers','service') and len(v)>i+1:
                            changes[y-i][k]=dict(now=v[i],prior=v[i+1],source=src['source'])
            values[y-i]=data
        if y>=2006:
            if y==2006:
                values={j:baseline[j] for j in range(1997,2007)}
                calibration=dict(**src,changes=changes)
            vintages.append(dict(**src,year=y,kind='10-K',years=values,rows=cite_rows))
    assert [v['year'] for v in vintages]==list(range(2006,2026))
    return calibration,vintages


def exhibit(short, suffix='99.1'):
    a, = [a for a in INDEX if a.endswith('-'+short) and INDEX[a][2].startswith('8-K')]
    path, = list((ROOT/'eightk'/a).glob(('EX-'+suffix if suffix else '8-K')+'__*.rows.txt'))
    return path,path.read_text().splitlines()


def revisions(prints):
    """Use recasts when they quantify results. Do not synthesize continuing EPS from transaction pro formas."""
    vintages=[]
    def restate(y, q, src, data, note):
        p = next(p for p in prints if (p['fy'],p['q'])==(y,q))
        p.setdefault('restated',[]).append(dict(**src,current=data[0],prior=data[1],note=note))

    for short,y,q,note in [
        ('11-000004',2009,3,'The pension accounting change revises the comparative operating results.'),
        ('15-000083',2014,2,'The change to installation cost accounting revises the comparative operating results.')]:
        path, r = exhibit(short)
        start = [i for i,t in enumerate(r) if t.startswith('Total Operating Revenues |')]
        assert len(start)==3
        tables=[]
        for i,j in zip(start,start[1:]+[len(r)]):
            table = statement(r[i:j]) if y==2014 else {
                'revenue':r[i],'op':r[find(r, '^Operating Income',i)],
                'pretax':r[find(r,'Before Income Taxes',i)],'tax':r[find(r,'^Income Tax',i)],
                'eps':r[find(r,'^Diluted Earnings',i)]}
            tables.append(table)
        rows=[l for t in tables for l in t.values()]
        src=cite(path, note, rows)
        def read(k,col):
            record={f:num(cells(l)[col]) for f,l in tables[k].items() if f!='expense'}
            return record
        vintages.append(dict(**src,year=y,kind='8-K',years={y:read(1,4),y-1:read(2,4)},rows=rows))
        for qtr in (q-1,q):
            restate(y+1,qtr,src,[read(k,qtr-1) for k in (0,1)],note)

    path,r=exhibit('18-000076','99.2')
    rows={k:r[find(r,p)] for k,p in dict(revenue='^Operating revenues [|]',op='^Operating income [|]',
                                            tax='^Income tax.*[|]',pretax='Before Income Taxes.*[|]',
                                            shares='with dilution.*[|]').items()}
    rows['eps']=r[find(r,'assuming dilution')+1]
    src=cite(path,'Annual report recast following changes to segment and benefit cost presentation.',list(rows.values()))
    years={2017-i:{k:num(cells(v)[i]) for k,v in rows.items() if k!='pretax' or i<3} for i in range(5)}
    vintages.append(dict(**src,year=2017,kind='8-K',years=years,rows=list(rows.values())))

    path,r=exhibit('22-000032')
    rows={k:r[find(r,p)] for k,p in dict(revenue='^Revenues from Continuing Operations [|]',
                                         op='^Operating Income from Continuing Operations [|]',
                                         tax='^Income tax expense [|]',pretax='Before Income Taxes.*[|]',
                                         eps='^Diluted [|]').items()}
    evidence=list(rows.values())+[r[find(r,'Diluted EPS does not reflect')]]
    note='Continuing operations after the separation. Diluted EPS here precedes the change to assumed share settlement.'
    src=cite(path,note,evidence)
    def continuing(i):
        return {k:num(cells(v)[i]) for k,v in rows.items()}
    vintages.append(dict(**src,year=2021,kind='8-K',years={2020:continuing(4),2021:continuing(9)},rows=evidence))
    restate(2021,4,src,[continuing(8),continuing(3)],note)
    # The first-quarter release contains two revenue bases. Match the continuing
    # operations comparison, keeping the quarter's published EPS on its stated basis.
    path,r=exhibit('22-000038','99.5')
    rows={k:r[find(r,p)] for k,p in dict(revenue='^Revenues from Continuing Operations [|]',
                                         op='^Operating Income from Continuing Operations [|]',
                                         tax='^Income tax expense [|]',pretax='Before Income Taxes.*[|]').items()}
    note=('Supplemental continuing results exclude WarnerMedia and Vrio, while diluted earnings per share '
          'in the release still include WarnerMedia.')
    src=cite(path, 'First-quarter comparative continuing figures.', list(rows.values()))
    restate(2022,1,src,[continuing(10),continuing(5)],note)
    next(p for p in prints if (p['fy'],p['q'])==(2022,1))['restated'][0]['rows']=list(rows.values())
    return vintages


def adjustments(prints):
    """CAT/F pension reading. Combined measures excluding recurring amortization or venture earnings fail the PFE test."""
    adj=[]
    for p in prints:
        y,q=p['fy'],p['q']
        if y<2010 or ((y,q)>(2015,2) and q!=4):
            continue
        a=p['source'].split('/')[0][11:]
        path,r=exhibit(a,'99.2' if y<=2015 else '99.3')
        margin={}
        if (y,q)<=(2015,2):
            for t in r:
                if re.match('^Adjusted Operating Income Margin[* ]* [|]',t,re.I):
                    vals=[num(s.replace('%','')) for s in cells(t)]
                    i=2 if len(vals) in (3,6) else 1 if len(vals)>1 else 0
                    p['current']['adjusted_margin']=vals[i]
                    if i:
                        p['prior']['adjusted_margin']=vals[i-1]
                    p['rows'].append(t)
                    evidence=cite(path,'Operating margins before identified items.',[t])
                    if q==4:
                        margin=dict(adjusted_margin=vals[-1], margin_source=evidence['source'])
            if (y,q)==(2012,4):
                ar=r[find(r,'^Adjusted Operating Revenues [|]')]
                ai=r[find(r,'^Adjusted Operating Income [|]')]
                for j,side in enumerate(('prior','current')):
                    p[side]['adjusted_margin']=100*num(cells(ai)[j])/num(cells(ar)[j])
                p['rows'] += [ar,ai]
                evidence=cite(path,'Operating income and revenue excluding identified items.',[ar,ai])
                margin=dict(adjusted_margin=100*num(cells(ai)[3])/num(cells(ar)[3]), margin_source=evidence['source'])
        if q!=4:
            continue
        if y==2010:
            path,r=exhibit(a)
            t=r[find(r,'Earnings per share, excluding significant items, totaled')]
            m=re.search(r'totaled \$(\d+\.\d+), compared with \$(\d+\.\d+)',t)
            vals=[float(x) for x in m.groups()]
            rows=[t]
        else:
            e=find(r, r'^Adjusted (Diluted )?EPS [|]')
            b=max(i for i,t in enumerate(r[:e]) if re.match('^(Reported Diluted EPS|Diluted Earnings Per Share).*?[|]',t,re.I))
            rows=r[b-1:e+1]
            vals=[num(c) for c in cells(r[e])[-2:]]
            if y<=2015:
                vals.reverse()
            assert str(y) in rows[0] or str(y)[2:] in rows[0], rows
        src=cite(path,'Issuer reconciliation of annual reported and adjusted EPS.',rows)
        basis=('special items' if y<=2014 else 'intangible amortization also removed' if y<=2024
               else 'equity income also removed')
        assert bool(margin)==(y<=2014)
        adj.append(dict(**src,**margin,fy=y,adjusted=vals[0],adjusted_prior=vals[1],basis=basis,rows=rows))
    return adj


def history(records,adj):
    years, special, provenance = {}, {}, {}
    history=[]
    for v in sorted(records,key=lambda x:x['published']):
        end=v['year']
        for y,vals in v['years'].items():
            merged=years.setdefault(y,{})
            for k,value in vals.items():
                if k not in ('subscribers','service','source','expense'):
                    merged[k]=value
                    provenance[y,k]=vals.get('source',v['source'])
        for a in adj:
            if a['published']<=v['published'] and a['basis']=='special items':
                y=a['fy']
                special[y]=(a['adjusted'],a['source'])
                special[y-1]=(a['adjusted_prior'],a['source'])
        selected = {y:dict(years[y]) for y in range(end-9,end+1)}
        eps, sources, excluded = {}, {}, {}
        # The pension recast made FY08 a loss when FY09 was already in the history. Owner decision 4 (2026-12-22):
        # a distorted year inside the history leaves a gap, as XOM, AVGO and NKE apply r2; earlier years stay as published.
        for y,fields in selected.items():
            raw=fields['eps']
            if y==2008 and raw<0:
                excluded[y]='Pension recast loss with no adjusted figure. Earlier years stay.'
            elif raw<=0:
                excluded[y]='Loss year with recurring amortization excluded from the reconciliation.'
            elif y==2017:
                evidence=next(a for a in adj if a['fy']==y and a['published']<=v['published'])
                tax=next(l for l in evidence['rows'] if l.startswith('Tax reform'))
                assert -num(cells(tax)[2])>raw/2
                excluded[y]='Tax reform benefit exceeds half the reported EPS and the reconciliation removes amortization too.'
            else:
                eps[y],sources[y]=special.get(y,(raw,provenance[y,'eps']))
        assert eps and min(eps)>=end-9
        ids={provenance[y,k] for y,fields in selected.items() for k in fields}
        ids.update(sources.values())
        ids.update(a['source'] for a in adj if a['fy'] in excluded and a['published']<=v['published'])
        assert all(SOURCES[s]['published']<=v['published'] for s in ids)
        history.append(dict(year=end,kind=v['kind'],published=v['published'],source=v['source'],
                            sources=sorted(ids),years=selected,eps_normalized=eps,eps_sources=sources,
                            excluded=excluded,rows=v.get('rows',[])))
    return history


def profiles():
    risk=[]
    for day,a,path,r in docs('10-K','13__|10-K__','2007'):
        if len(r)<900:
            continue
        y=int(day[:4])-1
        if y<=2014:
            phrase='We continue to lose access lines due to competitors (e.g., wireless, cable and VoIP providers)'
        elif y<=2016:
            phrase='an increasing number of non-traditional video providers are developing content and technologies'
        elif y==2017:
            phrase='ongoing shift from linear video to over-the-top and other on-demand services'
        elif y==2018:
            phrase='disruption of the traditional television content distribution model by OTT services'
        elif y<=2021:
            phrase='increased competition from streaming services'
        else:
            phrase='We continue to lose legacy voice and data ' + ('customers' if y==2025 else 'subscribers')
            phrase+=' due to '+('industry-wide secular declines and competitors' if y>=2024 else 'competitors')
        src=cite(path, 'Competitive risk in annual report.',[phrase])
        risk.append(dict(**src,fy=y,quote=phrase))
    assert len(risk)==20
    return risk


def events():
    events=[]
    for short,ex,words,event,note in [
        ('15-000069','',['On July 24, 2015','DIRECTV merged with and into Merger Sub'],'video',
         'AT&T expands its video business by acquiring DIRECTV.'),
        ('18-194502','',['on June 14, 2018','Corporate Merger Sub merged with and into Time Warner'],'media',
         'The Time Warner acquisition adds content production and television networks.'),
        ('21-233230','99.1',['they have closed their transaction establishing a new company named DIRECTV',
                            'a 70% interest in the common units of DIRECTV'],'venture',
         'U.S. video is now a separate venture. AT&T retains a 70% common interest in DIRECTV.'),
        ('24-228321','99.1',['reached an agreement to sell its remaining stake in DIRECTV to TPG'],'agreement',
         'AT&T has agreed to sell its remaining DIRECTV stake.'),
        ('25-000076','99.1',['Closed the sale of entire remaining 70% stake in DIRECTV to TPG on July 2'],'sold',
         'AT&T reports the sale of its remaining DIRECTV interest.'),
    ]:
        path,r=exhibit(short,ex)
        src=cite(path,'Corporate action and change in the scope of operations.',words)
        events.append(dict(**src,kind=event,quotes=words,note=note))
    path,r=exhibit('22-101751')
    words=['April 8, 2022','they have closed their transaction to combine the WarnerMedia business with Discovery',
           'shareholders of AT&T received 0.241917 shares of WBD for each share of AT&T common stock',
           'Warner Bros. Discovery to Begin Trading on the Nasdaq as “WBD” on Monday, April 11']
    # Exhibit 99.1 is the dated joint announcement. The SEC wrapper was filed April 11 after the close.
    witness=cite(path,'Filed copy of joint closing announcement.',words)
    sid='warner_close'
    SOURCES[sid]=dict(title='AT&T and Discovery closing announcement, April 8',published='2022-04-11',
                      url=SOURCES[witness['source']]['url'],supports='Original April 8 press release, eligible at next session. The linked SEC copy was filed after the April 11 close. '
                      'Distribution of 0.241917 WBD per T. Yahoo shows a 1324:1000 factor on the ex-date.')
    spin=dict(published='2022-04-11',source=sid,effective='2022-04-11',kind='spin-off',
              yahoo_factor=1.324,shares_per_T=.241917,quotes=words,verification=witness)
    events.append(dict(published=spin['published'],source=sid,kind='separation',
                       note='WarnerMedia has separated. AT&T retains an interest in DIRECTV.'))
    return sorted(events,key=lambda e:e['published']),[spin]


def guidance():
    """Numeric ranges and every change to a guide used by valuation. Preserve the issuer's scope and sign."""
    results=[]
    def add(a,year,phrase,*,revenue=None,eps=None,margin=None,note='',more=(),withdrawn=False):
        if a.startswith('07-'):
            path,= (ROOT/'eightk'/('0000732717-'+a)).glob('EX-99__*1.rows.txt')
        else:
            path,_=exhibit(a)
        quotes=[phrase,*more]
        src=cite(path,'Financial outlook and basis of comparison.',quotes)
        data=dict(**src,fy=year,quotes=quotes,note=note)
        if revenue is not None:
            data['revenue_pct']=revenue
        if margin is not None:
            data['adjusted_margin_pct']=margin
        if eps is not None:
            data['adjusted_eps']=eps
        if withdrawn:
            data['withdrawn']=True
        results.append(data)
        return data

    add('07-000068',2007,'a 2007 adjusted operating income margin range of 23 percent to 24 percent',margin=[23,24])
    add('08-000003',2008,'A 2008 adjusted consolidated operating income margin in the 25 percent to 26 percent range',
        margin=[25,26],more=['up from 23.8 percent for the full year 2007','mid-single-digit percentage growth in consolidated revenues'])
    add('08-000072',2008,'its full-year adjusted consolidated operating income margin to be approximately 23 percent',
        margin=[23,23],more=['previous outlook of approximately 24 percent'])
    add('09-000003',2009,'Continued consolidated revenue growth in the low single-digit range')
    add('10-000002',2010,'stable consolidated revenues and stable-to-improved consolidated operating income margins')
    add('10-000070',2010,'strong earnings per share growth for full-year 2010')
    add('11-000008',2011,'expects consolidated revenue growth in conjunction with an expansion')
    add('12-000011',2012,'expects continued consolidated revenue growth')
    g=add('13-000007',2013,'Consolidated revenue growth exceeding 2 percent',revenue=[2,2],
          more=['adjusted for impacts from the 2012 sale of Advertising Solutions'],
          note='Lower bound, excluding the advertising business.')
    path,r=exhibit('13-000007','99.2')
    line=r[find(r, '^Adjusted Operating Revenues [|]')]
    g.update(base_m=num(cells(line)[3]),base_source=cite(path,'Revenue base excluding Advertising Solutions.',[line])['source'],row=line)
    add('14-000004',2014,'consolidated revenue growth in the 2 to 3 percent range',revenue=[2,3])
    add('14-000012',2014,'Consolidated revenue growth of 4 percent or greater',revenue=[4,4],note='Lower bound.')
    add('14-000043',2014,'guidance for revenue growth to be in the 5 percent range',revenue=[5,5])
    add('14-000098',2014,'Consolidated revenue growth in the 5 percent range',revenue=[5,5])
    add('14-000119',2014,'full-year consolidated revenue growth in the 3 to 4 percent range',revenue=[3,4])
    add('15-000005',2015,'Continued consolidated revenue growth')
    add('15-000116',2015,'adjusted EPS in the $2.68 to $2.74 range',eps=[2.68,2.74])
    add('16-000138',2016,'Double-digit consolidated revenue growth')
    add('17-000011',2017,'Consolidated revenue growth in the low-single digits')
    add('17-000047',2017,'no longer providing consolidated revenue guidance',withdrawn=True)
    add('18-000003',2018,'Adjusted EPS in the $3.50 range',eps=[3.50,3.50])
    add('18-000055',2018,'Raising adjusted EPS to high end of the $3.50 range',eps=[3.5,3.5],note='High end in words.')
    add('19-000006',2019,'Low single-digit adjusted EPS growth')
    for a in ('19-000049','20-000006'):
        add(a,2020,'Revenue growth: of 1% to 2%',revenue=[1,2],eps=[3.6,3.7],more=['Adjusted EPS growth: $3.60 to $3.70'])
    add('20-000017',2020,'the Company has withdrawn financial guidance at this time',withdrawn=True)
    add('21-000009',2021,'Consolidated revenue growth in the 1% range',revenue=[1,1])
    add('21-000060',2021,'Consolidated revenue growth in the 2% to 3% range',revenue=[2,3],
        more=['excluding the impact of the DIRECTV/TPG transaction','Revenues to be lower by $9 billion'],
        note='Comparative growth excludes the DIRECTV deal. The separate revenue impact is a reduction of $9 billion.')['impact_m']=-9000
    add('22-000010',2022,'Consolidated revenue growth in the low-single digits range',eps=[3.10,3.15],
        more=['Adjusted EPS15 from $3.10 to $3.15'])
    add('22-000019',2022,'Adjusted EPS of $2.42 to $2.46',eps=[2.42,2.46],more=['Low single-digit total revenue growth'],
        note='Pro forma outlook following the proposed separation.')
    add('22-000019',2023,'Adjusted EPS of $2.50 to $2.60',eps=[2.50,2.60])
    add('23-000007',2023,'Adjusted EPS* of $2.35 to $2.45',eps=[2.35,2.45])
    add('24-000006',2024,'Adjusted EPS* of $2.15 to $2.25',eps=[2.15,2.25])
    add('24-000062',2024,'Adjusted EPS* of $2.20 to $2.25',eps=[2.20,2.25])
    add('24-000062',2025,'Adjusted EPS*, excluding DIRECTV, of $1.97 to $2.07 in 2025',eps=[1.97,2.07])
    add('25-000007',2025,'Adjusted EPS*, excluding DIRECTV, of $1.97 to $2.07',eps=[1.97,2.07])
    add('25-000163',2025,'Adjusted EPS* in the higher end of the $1.97 to $2.07 range',eps=[1.97,2.07],note='Higher end in words.')
    add('26-000047',2026,'Adjusted EPS* of $2.25 to $2.35 in 2026',eps=[2.25,2.35])
    add('26-000370',2026,'Adjusted EPS* in the $2.40 range in 2026',eps=[2.4,2.4])
    return results


if __name__ == '__main__':
    prints,vintages = financials()
    cal,annual=annuals()
    recasts=revisions(prints)
    adj=adjustments(prints)
    hist=history(vintages+annual+recasts,adj)
    ev,dist=events()
    risk=profiles()
    guides=guidance()
    import dividends
    div=dividends.cash(ROOT,DAYS,SOURCES,CHECK,exhibit,cite)
    data=dict(ticker='T',units='USD millions except per share and percentages. Diluted shares in millions. Wireless subscribers in thousands.',
              rule_t=cal,history_vintages=hist,prints=prints,profiles=risk,guidance=guides,
              adjustments=adj,events=ev,distributions=dist,dividends=div,sources=SOURCES)
    (RETRO/'facts/T.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'checklist.json').write_text(json.dumps(CHECK,ensure_ascii=False,indent=2)+'\n')
    print({k:len(v) for k,v in data.items() if isinstance(v,(list,dict))})
