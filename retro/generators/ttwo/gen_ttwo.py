#!/usr/bin/env python3
"""Regenerate TTWO.json and a verbatim checklist from local EDGAR documents.

See README.md here for download and replay commands. Dollars and shares are
in millions except per-share amounts. No market data except trading dates.
"""
import copy
import datetime as dt
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RETRO = HERE.parents[1]
sys.path.insert(0, str(RETRO / "tools"))
import edgar

ROOT = Path(sys.argv[1]).resolve()
ROWS = edgar.load_rows(ROOT)
cache = json.loads((RETRO / ".cache/TTWO.json").read_bytes())['chart']['result'][0]
days = sorted({dt.datetime.fromtimestamp(t, edgar.ET).date().isoformat()
               for t, c in zip(cache['timestamp'], cache['indicators']['quote'][0]['close']) if c})
sources, checklist, evidence = {}, defaultdict(list), {}


def number(s):
    s = s.replace('$', '').replace(',', '').strip()
    if s in ('—', '-', '–'):
        return 0.
    return -float(s[1:-1]) if s.startswith('(') and s.endswith(')') else float(s)


class Doc:
    def __init__(self, path):
        self.path = path
        date, acc, n, _ = path.name.split('_', 3)
        row = next(r for r in ROWS if r[3] == acc)
        _, time, form, _, _, self.items, _ = row
        self.date, self.form, self.acc = date, form, acc
        self.pub, filed = edgar.published(time, days)
        self.id = 'T' + acc[10:].replace('-', '') + ('X' + n if n != '0' else '')
        name = path.with_suffix('.meta').read_text()
        url = f'https://www.sec.gov/Archives/edgar/data/946581/{acc.replace("-", "")}/'
        url += f'{acc}.txt' if name.startswith('seq') else name
        self.src = dict(published=self.pub, title=f'Take-Two {form} {acc}' + (' exhibit' if n != '0' else ''),
                        filed=filed, url=url, supports='Take-Two financial statements and disclosures')
        self.lines = path.read_text().splitlines()
        self.rows = evidence.setdefault(self.id, {})
        self.src = sources.get(self.id, self.src)

    def record(self, i, snippet=None):
        value = snippet or self.lines[i].strip()
        assert value and value in self.lines[i], (self.date, i + 1, value)
        if value not in checklist[str(self.path)]:
            checklist[str(self.path)].append(value)
        key = str(i+1)
        if key in self.rows and value not in self.rows[key]:
            # Two excerpts can use different parts of the same original line.
            self.rows[key] = self.lines[i].strip()
        else:
            self.rows.setdefault(key,value)
        sources[self.id] = self.src
        return value

    def find(self, regex, a=0, b=None, last=False):
        hits = [i for i in range(a, b or len(self.lines)) if re.search(regex, self.lines[i], re.I)]
        if not hits:
            raise ValueError(f'{self.path.name}: no {regex} at {a}..{b}')
        return hits[-1] if last else hits[0]

    def quote(self, regex):
        i = self.find(regex)
        return self.record(i, re.search(regex, self.lines[i], re.I)[0])

    def values(self, i, divisor=1):
        return [round(number(x) / divisor, 8) for x in self.record(i).split(' | ')[1:]]


def get(date, part=0, acc=None, form=None):
    paths = sorted((ROOT / 'rows').glob(f"{date}_{acc or '*'}_{part}_*.rows.txt"))
    if form:
        allowed = {r[3] for r in ROWS if r[2] == form}
        paths = [p for p in paths if p.name.split('_')[1] in allowed]
    assert len(paths) == 1, (date, part, paths)
    return Doc(paths[0])


def statement(d, annual=False):
    """Read the consolidated statement, skipping recs, outlook tables and MD&A percentages."""
    old = annual and d.date < '2016'
    div = 1 if d.date >= ('2023' if annual else '2022-08') else 1000
    start = next(i for i, line in enumerate(d.lines)
                 if re.match(r'^(?:total )?net revenue \| [\d,]+', line, re.I) and not re.search('[%$—]', line)
                 and any(re.match('^selling and marketing [|]', v, re.I) for v in d.lines[i:i+17]))
    sr = d.lines
    end = min(start + (65 if old else 39), len(sr))
    def row(pattern, after=0, last=False):
        return d.find('^(?:' + pattern + r') \| ', start + after, end, last)
    op = row(r'[^|]+from (?:continuing )?operations')
    pos = dict(revenue=start, gross=row('gross profit.*?'), marketing=row('selling and marketing'),
               research=row('research and development'), operating=op)
    # Continuing EPS is its own row under 'Diluted'. Otherwise the combined
    # loss row and corresponding basic share count have the same denominator.
    cont = [i for i in range(op, end) if sr[i].startswith('Continuing operations |')]
    if cont:
        eps = cont[1] if len(cont)>1 else cont[0]
    else:
        eps = row(r'(?:(?:basic and )?diluted(?: .*?per share.*)?)', op-start)
    # The GAAP EPS table nets participating awards from weighted-average
    # common shares. Do not select the later non-GAAP reconciliation.
    sh_pattern = r'^(?:total )?weighted average (?:common )?shares outstanding[— -]+(?:diluted|basic(?: and diluted)*) \|'
    if d.form == '10-Q' and any(re.search(sh_pattern, line, re.I) for line in sr):
        sh = d.find(sh_pattern, last=True)
    elif annual and not old:
        # Last diluted row in the EPS note is net of participating shares.
        sh = d.find(r'^weighted average common shares outstanding[— -]+(?:diluted|basic) \|', last=True)
    else:
        choices = [i for i in range(eps+1, end) if re.match(
            r'^(?:diluted|basic and diluted|basic|basic and diluted weighted average shares outstanding|weighted average shares outstanding[^|]*diluted) \|', sr[i], re.I)]
        sh = next((i for i in choices if 'diluted' in sr[i].lower() and abs(number(sr[i].split(' | ')[1])) > 35), choices[0])
    if d.form.startswith('8-K'):
        common = next((i for i in range(sh+1,min(sh+32,len(sr))) if re.search(
            r'^weighted average common shares outstanding[— -]+diluted \|',sr[i], re.I)), None)
        if common:
            d.record(sh)
            sh = common
    pos['shares'] = sh
    net = next(i for i in range(op+1, eps) if re.match(r'^net (?:income|loss|\(loss\)|\(income\))[^|]*? \|', sr[i], re.I)
               and not re.search('per share|from continuing|applicable to', sr[i], re.I))
    pos['net'] = net
    # A 10-Q can include more trailing periods in its notes than its statement.
    ncols = 2 if d.form == '10-Q' else None
    data = {k: d.values(i, div)[:ncols] for k, i in pos.items()}
    data['eps'] = d.values(eps)[:ncols]
    n = len(data['revenue'])
    assert all(len(v) == n for v in data.values()), (d.date, data)
    if not old:
        expense = d.values(row('total operating expenses'), div)
        assert all(abs(g - x - o) < .16 for g, x, o in zip(data['gross'], expense, data['operating'])), d.date
    impairment = next((i for i in range(start,op) if sr[i].startswith('Goodwill impairment |')), None)
    if impairment is not None:
        data['goodwill_impairment'] = d.values(impairment,div)[:ncols]
    results = [{k: v[i] for k, v in data.items()} for i in range(n)]
    for x in results:
        assert x['shares'] > 35 and abs(x['eps']) < 60 and x['revenue'] > 20, (d.date, x)
        assert abs(x['net'] / x['shares'] - x['eps']) < .65, (d.date, x)
    return results


def calibration(k7):
    """Use FY98–07 annual changes for all five lines, keeping the filing evidence."""
    raw = {}
    fields = 'revenue gross marketing research operating'.split()
    for when, years, nums, units in [
        ('2000-01-27', (1999, 1998, 1997), [1522, 1525, 1529, 1531, 1537], 1e6),
        ('2002-02-12', (2001, 2000, 1999), [2579, 2583, 2588, 2591, 2598], 1000),
        ('2004-02-12', (2003, 2002, 2001), [3032, 3041, 3044, 3046, 3051], 1000)]:
        d = get(when)
        d.src['supports'] = 'Annual consolidated statement for Rule T'
        vals = {k: re.findall(r'\(?\d[\d,]*\)?', d.record(i-1))[-3:] for k, i in zip(fields, nums)}
        for j, year in enumerate(years):
            raw[year] = {k: number(v[j]) / units for k, v in vals.items()}
            raw[year]['sources'] = [d.id]
    k6 = get('2007-02-28')
    k6.src['supports'] = 'FY2002 restated EPS, shares, net income and components of operations'
    base = {k: k6.values(i-1, 1 if k == 'eps' else 1000)[-1]
            for k, i in zip(fields + ['net', 'eps', 'shares'], (453, 486, 487, 489, 492, 456, 459, 462))}
    base['sources'] = [k6.id]
    raw[2002] = base
    for j, row in enumerate(k7):
        raw[2007-j] = row
    assert min(raw) == 1997 and len(raw) == 11
    return dict(sorted(raw.items()))


def rule_t_changes(cal):
    """Each FY1998-2007 change from the latest filing by 2007-12-20 that reports both years (the AAPL and LOW rule).

    Restatements and reclassifications move single years between filings, so a change never pairs two vintages."""
    fields = 'revenue gross marketing research operating'.split()
    changes = {}

    # Each statement lists the latest of three years first: the change is the middle column against the last.
    for when, now, nums, units in [
            ('2000-01-27', 1998, [1522, 1525, 1529, 1531, 1537], 1e6),   # FY1999 10-K
            ('2001-01-29', 1999, [1346, 1349, 1353, 1355, 1362], 1000),  # FY2000 10-K
            ('2002-02-12', 2000, [2579, 2583, 2588, 2591, 2598], 1000),  # FY2001 10-K
            ('2002-12-23', 2001, [549, 555, 557, 559, 563], 1000),       # FY2002 10-K
            ('2004-02-12', 2002, [3032, 3041, 3044, 3046, 3051], 1000)]: # FY2003 10-K
        d = get(when)
        d.src['supports'] = 'Annual consolidated statement for Rule T'
        vals = {k: re.findall(r'\(?\d[\d,]*\)?', d.record(i-1))[-3:] for k, i in zip(fields, nums)}
        changes[now] = dict(prior={k: number(v[2]) / units for k, v in vals.items()},
                            current={k: number(v[1]) / units for k, v in vals.items()}, sources=[d.id])
    # FY2006 10-K: FY2002 and FY2003, both restated (selected data and the restatement table).
    k6 = get('2007-02-28')
    restated = {}
    for year, revenue_col, other_col in ((2003, -2, 2), (2002, -1, -1)):
        row = {'revenue': k6.values(452, 1000)[revenue_col]}
        for k, i in zip(fields[1:], (486, 487, 489, 492)):
            row[k] = k6.values(i-1, 1000)[other_col]
        restated[year] = row
    assert all(abs(restated[2002][k] - cal[2002][k]) < 1e-9 for k in fields), restated
    assert all(abs(restated[2003][k] - cal[2003][k]) < 1e-9 for k in fields), restated
    changes[2003] = dict(prior=restated[2002], current=restated[2003], sources=[k6.id])
    # FY2007 10-K: FY2003-FY2007.
    for year in range(2004, 2008):
        k7 = [x for s in (cal[year]['sources'], cal[year-1]['sources']) for x in s]
        assert len(set(k7)) == 1
        changes[year] = dict(prior={k: cal[year-1][k] for k in fields}, current={k: cal[year][k] for k in fields},
                             sources=cal[year]['sources'])
    assert sorted(changes) == list(range(1998, 2008))
    return {str(y): changes[y] for y in sorted(changes)}


def releases():
    for date, _, form, acc, _, items, _ in ROWS:
        if not ('2007-09-01' <= date <= '2026-12-11' and form.startswith('8-K')):
            continue
        if '2.02' not in items and date != '2023-02-06':
            continue
        if form == '8-K/A' or date == '2009-12-03':
            continue
        d = get(date, 2 if date == '2011-05-24' else 1, acc)
        if date == '2008-09-04':
            op = get('2008-09-05', form='10-Q')
        elif date == '2009-12-17':
            op = get('2009-12-18', 1)
        else:
            op = d
        yield d, op


def reports():
    for date, _, form, acc, *_ in ROWS:
        if form in ('10-K', '10-KT') and '2007-12-01' <= date <= '2026-12-11':
            yield get(date, 0, acc)

def band(s, loss=False):
    """Issuer dollar ranges use both ($n) and $(n), and intermix billions and millions."""
    scale = 1000 if 'billion' in s.lower() else 1
    parts = re.search(r'(\(?\$?\(?[0-9][0-9,.]*\)?) to (\(?\$?\(?[0-9][0-9,.]*\)?)', s, re.I)
    assert parts, s
    def read(v):
        x = float(re.sub('[^0-9.]', '', v.rstrip('.,')))
        return round(x * scale * (-1 if loss or '(' in v else 1), 6)
    return sorted(map(read, parts.groups()))


def guidance(d):
    """Numeric outlook. An issuer performance metric is never a GAAP revenue or EPS input."""
    g = dict(source=d.id, published=d.pub, basis='GAAP')
    if d.date <= '2009-03-10':
        for key, pattern in [('quarter', r'^\w+ quarter ending .*? \| \$'), ('annual', r'^fiscal year ending .*? \| \$')]:
            fields = d.record(d.find(pattern)).split(' | ')
            g[key] = band(fields[1])
            g[key + '_non_gaap_eps'] = band(fields[2])
        d.quote(r'Non-GAAP EPS estimates[^.]{1,155}')
    elif d.date < '2017':
        i = d.find(r'^(?:non-gaap )?(?:net )?revenue \| \$.* to .*\$')
        d.record(i-1)
        fields = d.record(i).split(' | ')
        if fields[0].lower().startswith('non-gaap'):
            g['basis'] = 'Non-GAAP'
        g['quarter'], g['annual'] = band(fields[1]), band(fields[-1])
        if d.date == '2009-12-21':
            # The table reprints the December 17 ranges, which include distribution like the year-ago quarter,
            # beside the updated continuing-operations ranges. Compare like with like; show the update separately.
            assert len(fields) == 5, fields
            g['annual'] = band(fields[3])
            g['continuing'] = dict(quarter=band(fields[2]), annual=band(fields[4]))
        if d.date < '2016-08':
            fields = d.record(i+1).split(' | ')
            assert fields[0].lower().startswith('non-gaap'), (d.date, fields)
            g['annual_non_gaap_eps'] = band(fields[-1])
            if d.date == '2009-12-21':
                g['annual_non_gaap_eps'] = band(fields[3])
                g['continuing']['annual_non_gaap_eps'] = band(fields[4])
            d.record(d.find('stock-based compensation', i, i+10))
        else:
            eps = d.record(d.find(r'^(GAAP )?net income per diluted share \|')).split(' | ')
            bk = d.record(d.find(r'^bookings \| \$')).split(' | ')
            g.update(annual_eps=band(eps[2]), quarter_eps=band(eps[1]),
                     operational='Bookings', annual_operational=band(bk[2]), quarter_operational=band(bk[1]))
    else:
        def find_pair(pattern):
            matches = [i for i, line in enumerate(d.lines) if len(line) < 225 and re.search(pattern, line, re.I)]
            assert len(matches) == 2, (d.date, pattern, matches)
            return matches if d.date < '2021-05' else matches[::-1]
        rev = find_pair(r'^(?:total )?net revenue \| \$?[\d,]+ to ')
        if d.date < '2023-08':
            eps = find_pair(r'GAAP (?:diluted )?net .*?per share is expected to range')
            bk = find_pair(r'\(operational metric\) are expected to range')
        else:
            eps = find_pair(r'^(?:diluted )?net .*?per share \| .* to ')
            bk = find_pair(r'^net bookings \| \$.* to ')
        for key, index, ei, bi in zip(('quarter', 'annual'), rev, eps, bk):
            g[key] = band(d.record(index).split(' | ')[1])
            es = d.record(ei)
            g[key + '_eps'] = band(es, 'net loss per share' in es.lower())
            s = d.record(bi)
            g[key + '_operational'] = band(s)
            g['operational'] = 'Net Sales' if 'net sales' in s.lower() else ('Net Bookings' if 'net bookings' in s.lower() else 'Bookings')
            if key == 'annual':
                for offset, what in ((1, 'cost'), (2, 'operating expenses')):
                    line = d.record(index+offset)
                    assert line.lower().startswith(what), (d.date, line)
                    g[what.replace(' ', '_')] = band(line.split(' | ')[1])
        assert g['annual'][0] > g['quarter'][1], d.date
    return g


def geography(d, now, prior):
    """Latest mix. Early statements give only rounded percentages."""
    if d.form == '10-Q':
        a, b = d.values(d.find(r'^North America \|'), 1000)[:2]
        return {'North America': [a,b], 'Outside North America': [round(now-a,3), round(prior-b,3)]}
    loc = d.find(r'^(North America|United States) \|')
    result = {}
    for i in [loc, d.find(r'^International \|')]:
        fields = d.record(i).split(' | ')
        if '%' in fields[1]:
            nums = [round(base * float(s.rstrip('%'))/100, 6) for base, s in zip((now,prior),fields[1:3])]
        else:
            divisor = 1 if d.date >= '2022-08' else 1000
            nums = [number(fields[j]) / divisor for j in (1,3)]
        result[fields[0]] = nums
    for j, base in enumerate((now,prior)):
        assert abs(sum(v[j] for v in result.values())-base)<.11, (d.date,result,now,prior)
    return result


def product(d):
    """Use the first quarter-specific revenue drivers in the issuer's own words."""
    for pattern in [r'(?:strongest|largest|primary|biggest|top) contributors? to (?:Non-GAAP |GAAP )?net revenue (?:were|was|in|for|during|and)',
                    r'(?:sales were led by|sales were driven by|revenue was driven by|strong performance of Red Dead Redemption)',
                    r'(?:largest contributors? to (?:net )?(?:bookings|sales)|sales were|net revenue (?:was|for) )']:
        for i, line in enumerate(d.lines[:65]):
            match = re.search(pattern, line, re.I)
            if not match or 'net revenue in fiscal year' in match.string.lower():
                continue
            phrase = re.split(r'\. (?=[A-Z])', line[match.start():])[0].rstrip('.')
            if len(phrase)>255:
                phrase = phrase[:255].rsplit(',' if ',' in phrase[:255] else ' ', 1)[0]
            if len(phrase) < 24 or 'www.' in phrase:
                continue
            return d.record(i, phrase)
    return None


def operational(d):
    if d.date < '2012-10':
        return None
    if d.date < '2016-08':
        fields = d.values(d.find(r'^non-gaap net revenues? \| [\d,]+'), 1000)
        return dict(label='Non-GAAP revenue', current=fields[0], prior=fields[1],
                    **({'annual':fields[2]} if d.date[5:7] == '05' else {}))
    if d.date in ('2016-08-04', '2017-02-07', '2017-05-23'):
        line = d.record(d.find(r'total bookings.* million, as compared to \$'))
        nums = re.findall(r'\$(\d+\.\d+) million', line)
        return dict(label='Bookings', current=float(nums[0]), prior=float(nums[1]))
    i = d.find(r'^total (?:net )?(?:bookings|sales) \| [\d,]+')
    parts = d.record(i).split(' | ')
    k = 1 if d.date >= '2022-08' else 1000
    return dict(label=parts[0][6:].title(), current=number(parts[1])/k,
                prior=number(parts[3 if '%' in parts[2] else 2])/k)


def recurrent(d):
    """Share of GAAP revenue from recurrent consumer spending."""
    if d.date < '2016-08':
        return None
    if d.date >= '2026-08':
        i = d.find(r'^Recurrent consumer spending \|')
        return int(d.record(i).split(' | ')[2].rstrip('%'))
    pattern = r'(\d+)% of total (?:GAAP )?net revenue'
    i = d.find(pattern)
    if d.date == '2021-11-03':
        d.record(i-2)  # text split by page break
    else:
        assert 'recurrent consumer spending' in d.lines[i].lower()
    return int(re.search(pattern, d.record(i), re.I)[1])


def quarter_label(y, q):
    return f'Q{q} FY{y}'


def quarters():
    # Chronological release grid. The October 2010 and December 2010
    # reporting periods overlap. Do not treat them as adjacent quarters.
    grid = [(y,q) for y in range(2007,2028) for q in range(1,5)
            if (2007,3) <= (y,q) <= (2027,2) and (y!=2011 or q>2)]
    out, guides = [], []
    for (year, q), (d, op) in zip(grid, releases(), strict=True):
        assert abs(int(d.date[:4])-year) <= 1
        cols = statement(op)
        a,b = cols[:2]
        if d.date=='2008-09-04':
            op.src['supports'] = 'Q3 statement and geographic revenue, absent in original earnings exhibit'
        elif d.date=='2009-12-17':
            op.src['supports'] = 'Q4 and FY statement, tables omitted from original earnings exhibit'
        d.src['supports'] = 'Quarterly announcement, product drivers, GAAP results and financial outlook'
        assert d.pub == op.pub, (d.date, op.pub)
        label = 'Three months to October 2010' if (year,q)==(2010,4) else quarter_label(year,q)
        mix = geography(op, a['revenue'], b['revenue'])
        p = dict(published=d.pub, source=d.id, sources=list(dict.fromkeys([d.id, op.id])), quarter=label,
                 fy=year, q=q, actual=a, year_ago=b, geography=mix, quote=product(d), metric=operational(d), recurrent_pct=recurrent(d))
        if p['recurrent_pct'] is not None:
            d.src['supports'] += ', recurrent spending share of GAAP revenue'
        if d.date == '2017-05-23':
            change = get('2017-05-23',1,'0001104659-17-034639')
            change.src['supports'] = 'Corrected Q4 release, recurrent spending share of GAAP revenue'
            p['correction'] = dict(source=change.id,published=change.pub,recurrent_pct=recurrent(change))
            assert p['recurrent_pct']==26 and p['correction']['recurrent_pct']==24
        if q==4:
            assert len(cols)==4
            p.update(twelve_months=cols[2], prior_twelve=cols[3])
        if d.date > '2007-09-30':
            guides.append(guidance(d))
        out.append(p)
    return out, guides


def reconcile(prints):
    """Check every interim statement. Store the delta from the first disclosure."""
    filings = [r for r in ROWS if r[2]=='10-Q' and '2007-09-01' <= r[0] <= '2026-12-11']
    interim = [p for p in prints if p['q']!=4]
    for row,p in zip(filings,interim,strict=True):
        d = get(row[0],0,row[3])
        assert abs((dt.date.fromisoformat(d.pub)-dt.date.fromisoformat(p['published'])).days)<14
        cols = statement(d)
        if d.id not in p['sources']:
            d.src['supports'] = f"{p['quarter']} comparative statement and diluted common shares"
        update = dict(published=d.pub, source=d.id)
        for key,x in zip(('actual','year_ago'),cols,strict=True):
            original = p[key]
            assert x.keys()==original.keys(),(d.date,x,original)
            delta = {k:v for k,v in x.items() if v != original[k]}
            if 'marketing' in delta:
                # The release transposed prior-period G&A and selling expense.
                assert p['quarter']=='Q1 FY2021' and key=='year_ago'
                assert original['marketing']==74.833 and delta['marketing']==91.821
                d.record(d.find(r'^General and administrative [|] 102,173 [|] 74,833'))
                release = get('2020-08-03',1)
                release.record(release.find(r'^General and administrative [|] 102,173 [|] 91,821'))
                d.src['supports'] += ', prior-year selling expense corrected against the release'
            assert delta.keys() <= {'marketing','shares'}, (d.date,key,delta)
            if delta:
                update[key]=delta
        p['filed_comparison']=update


def profile(d):
    y = int(d.date[:4])
    risk = d.quote(r'We are dependent on the future success of our Grand Theft Auto [^.]+\.')
    cash = d.values(d.find(r'^Cash and cash equivalents \|'), 1000 if y < 2023 else 1)[0]
    dividend = d.quote(r'We have never declared or paid cash dividends\.')
    gcc = None
    if y <= 2009:
        mix = d.quote(r'Grand Theft Auto titles accounted for [\d.]+%')
        gcc = float(re.search(r'[\d.]+(?=%)', mix)[0])
    elif y >= 2012:
        mix = d.quote(r'(?:Sales of )?Grand Theft Auto products (?:contributed|generated) (?:approximately )?[\d.]+% of (?:the Company.s|our) net revenue for the fiscal year ended March 31, \d{4}')
        gcc = float(re.search(r'[\d.]+(?=%)',mix)[0])
    elif y == 2010:
        mix = d.quote(r'Net revenue increased [^.]+\.\d million for the five months ended March 31, 2010[^.]+')
    else:
        mix = d.quote(r'Our fiscal year ended March 31, 2011 net revenue was led by [^.]+')
    extra = {}
    if y >= 2024:
        extra['ai'] = d.quote(r'The development[^.]{0,90}artificial intelligence \(“AI”\)[^.]+\.')
    if y < 2009:
        extra['industry'] = d.quote('The video game industry is cyclical')
    return dict(published=d.pub, source=d.id, fiscal_year=y, risk=risk, franchise_share=gcc,
                concentration=mix, cash=cash, dividend=0, policy=dividend, **extra)


def annual_history(prints):
    """Rebuild each vintage in filing order. Later columns overwrite only on publication."""
    profiles, annuals = [], []
    for d in reports():
        year = int(d.date[:4])
        d.src['supports'] = 'Annual consolidated data, diluted shares, risks to titles, cash and dividend policy'
        profiles.append(profile(d))
        cols = statement(d, True)
        if year == 2007:
            cal = calibration([dict(x,sources=[d.id]) for x in cols])
            history = {2002: cal[2002]}
            assert d.values(d.find(r'^Net revenue \| 277,340 \| 205,436 \| 206,415 \| 292,600'), 1000)[0] > 0
        rows = {year-i: dict(row,sources=[d.id]) for i,row in enumerate(cols)}
        if 2010 in rows:
            stub = rows.pop(2010)
            assert stub['revenue']==359.231 and stub['eps']<0
        if year == 2010:
            d.quote('For the transition period from November 1, 2009 to March 31, 2010.')
            d.src['supports'] = 'Transition period, recomputed continuing operations, title concentration and dividend policy'
        if year == 2011:
            # First publication of a comparative March twelve months. Never use
            # the five-month 10-KT as a comparable fiscal year.
            rows[2010] = dict(prints[year]['prior_twelve'], sources=[prints[year]['source']])
        if year == 2019:
            d.quote(r'using a modified retrospective method. Therefore, prior periods were not restated.')
            d.quote(r'\$107.1 million tax benefit from changes in valuation allowance')
        if year == 2018:
            d.quote(r'\$18.1 million related to the one-time transition tax')
        if year == 2016:
            d.quote(r'Business reorganization \| 71,285')
        if year != 2010:
            p = prints[year]
            assert p['published']<=d.pub
            prev = dict(p['twelve_months'],sources=[p['sources'][-1]])
            assert prev['revenue'] == rows[year]['revenue'] and prev['eps'] == rows[year]['eps'], (year,prev,rows[year])
            if year == 2011:
                history[2010] = rows[2010]
            if year > 2007 and p['published'] < d.pub:
                history.update({year:prev,year-1:dict(p['prior_twelve'],sources=[p['sources'][-1]])})
                annuals.append(dict(published=p['published'], source=p['sources'][-1], basis='Q4 release',
                                    fiscal_years={k:v for k,v in sorted(history.items()) if k>year-10}))
        history.update(rows)
        annuals.append(dict(published=d.pub, source=d.id, basis=d.form,
                            fiscal_years={k:v for k,v in sorted(history.items()) if k>year-10},
                            **({'stub':stub} if year==2010 else {})))
    return annuals, profiles, cal


def guide_ledger(prints, initial):
    # Dollar-level outlook converted against the year-ago release. Calendar
    # changes and deferral accounting cannot be inferred before disclosure.
    k7 = get('2007-12-20')
    q7 = k7.values(k7.find(r'^Net revenue \| 277,340 \| 205,436'), 1000)
    k11 = get('2011-05-25')
    q11 = k11.values(k11.find(r'^Net revenue \| 375,390 \| 244,972'), 1000)
    quarters = {(p['fy'],p['q']):p for p in prints}
    result = []
    for p,g in zip(prints[1:], initial, strict=True):
        year, q = p['fy'] + int(p['q']==4), p['q']%4+1
        if p['quarter'].startswith('Three'):
            q=3
        g.update(fy=year, next_quarter=quarter_label(year,q))
        key = (year-1,q)
        if year==2008 and q<=2:
            first = get('2007-03-12') if q==1 else get('2007-06-12',1)
            base = first.values(first.find(r'^Net revenue \| [0-9]'),1000)[0]
            first.src['supports'] = 'Year-ago quarter for the FY2008 dollar outlook'
            assert base==q7[q-1]
            g.update(base=base, base_source=first.id)
        elif year==2011:
            g['note'] = 'Calendar change. No matching prior quarter in the statements then available. Use the reported quarterly growth rate.'
        elif year==2012 and q<=2:
            g.update(base=q11[q-1], base_source=k11.id)
        else:
            prior = quarters[key]
            base = prior['actual']['revenue']
            if g['basis']=='Non-GAAP':
                if prior['metric']:
                    assert prior['metric']['label']=='Non-GAAP revenue'
                    base=prior['metric']['current']
                else:
                    g['note'] = 'First deferral-adjusted outlook comparisons use the year-ago reported quarter before separate reporting began.'
            g.update(base=base,base_source=prior['sources'][-1])
        if year == 2010 and q>1:
            g['note'] = 'Distribution is discontinued. The forward comparison retains the consolidated year-ago release. Latest quarter comparisons use the recast figures.'
        if year==2018 and q==4:
            g['note'] = 'Annual range uses the more precise dollar amounts in the outlook table.'
        if year==2023 and q==1:
            g['note'] = 'Standalone outlook before the proposed combination.'
        if year==2023 and q>1:
            g['note'] = 'Includes Zynga from acquisition against a standalone prior-year quarter.'
        if year==2024 and q==1:
            g['note'] = 'Year-ago comparison includes just 39 days of Zynga.'
            g['scope_source']=quarters[(2023,1)]['source']
        result.append(g)
    # Intervening filings do not create an earnings week.
    for date, part, reason in [
        ('2009-07-13',1,'BioShock 2 moved out of the fourth quarter.'),
        ('2009-12-03',1,'Preliminary estimates for the completed fourth quarter.'),
        ('2009-12-21',2,'The sale of the Jack of All Games distribution business removes distribution from the updated guidance. The year-ago quarter includes distribution, so BASE keeps the December 17 range, which the same table reprints.')]:
        d=get(date,part)
        h=guidance(d)
        prev=max((x for x in result if x['published']<=d.pub), key=lambda x:x['published'])
        new={**prev,**h,'note':reason}
        result.append(new)
        d.src['supports']='Revised quarterly and full-year revenue and adjusted EPS'
    d=get('2012-01-17',1)
    d.src['supports']='Max Payne 3 delay and the company’s estimated effect on full-year revenue'
    s=d.quote(r'This brief delay has the effect of moving the initial release of Max Payne 3.*?net revenue by \$210 – 230 million')
    drop=[int(x) for x in re.findall(r'\b\d{3}\b',s)]
    assert drop==[210,230]
    prior=next(g for g in result if g['fy']==2012 and g['next_quarter']=='Q3 FY2012')
    new=copy.deepcopy(prior)
    new.pop('annual_non_gaap_eps')
    # No figure is derived from a published amount (the AAPL rule): the November range stays, with the stated cut.
    new.update(published=d.pub, source=d.id, initial_source=prior['source'], cut=drop,
               note='Max Payne 3 moved to May 2012. The company expects this to reduce FY2012 net revenue by $210-230 million and gave no new full-year range. The next-quarter guide is unchanged.')
    result.append(new)
    for g in result:
        for key in ('source','base_source','initial_source','scope_source'):
            if key in g:
                assert sources[g[key]]['published'] <= g['published'],g
    return sorted(result,key=lambda x:x['published'])


def actions():
    """Company notices. Only the guidance ledger changes a numerical outlook."""
    items = [
        ('2008-02-25',1,'bid',r'unsolicited proposal from Electronic Arts Inc.*?\$26.00 per share in cash',
         'The board rejected a cash proposal. A takeover premium can affect the price.'),
        ('2008-03-13',1,'bid',r'Electronic Arts announced today.*?\$26 per share in cash',
         'A conditional tender offer can affect the price. The scenarios still value the standalone business.'),
        ('2008-04-21',3,'bid',r'EA has reduced its previous offer of \$26 per share of common stock to \$25.74 per share in cash',
         'The tender price changed. Valuation still uses standalone results.'),
        ('2008-09-05',0,'bid',r'In August 2008 the Offer expired and EA signed a confidentiality agreement',
         'The tender has expired. Strategic talks need not lead to a deal.'),
        ('2008-09-22',0,'rights',r'redemption payment of \$0.0001 per Right',
         'The shareholder rights redemption is a one-time payment outside the annual dividend.'),
        ('2009-07-13',1,'schedule',r'movement of the launch of BioShock 2 from the fourth quarter of fiscal 2009 to fiscal 2010',
         'Development time affects the timing of revenue.'),
        ('2009-12-03',1,'preview',r'preliminary forecast for the fiscal first quarter is for a non-GAAP net loss per share.*?million in revenue',
         'Preliminary Q1 outlook. Rollover waits for the full Q4 statement.'),
        ('2009-12-21',2,'deal',r'updating its first quarter and fiscal year 2010 guidance to exclude Jack of All Games’ business',
         'The proposed disposal changes the scope of reported sales.'),
        ('2010-03-03',1,'deal',r'completed the previously announced sale of its Jack of All Games distribution business to SYNNEX Corporation',
         'Continuing operations now exclude distribution.'),
        ('2010-10-25',0,'calendar',r'approved a change in the Company’s fiscal year end from October 31 to March 31',
         'The October result will overlap the new reporting calendar.'),
        ('2013-02-05',1,'schedule',r'plans to launch Grand Theft Auto V worldwide on September 17, 2013',
         'The title schedule matters for the timing of sales.'),
        ('2013-09-18',1,'schedule',r'Grand Theft Auto V® Retail Sales Exceed \$800 Million Worldwide During First Day of Launch',
         'Retail sell-through is distinct from recognized publisher revenue.'),
        ('2013-09-20',1,'schedule',r'Grand Theft Auto V® Worldwide Sales Surpass \$1 Billion In First Three Days',
         'Retail sell-through is distinct from recognized publisher revenue.'),
        ('2016-08-02',1,'basis',r'The Company will discontinue reporting Non-GAAP net revenue',
         'The accounting change affects comparisons of the operating metric.'),
        ('2018-08-02',1,'basis',r'Financial data for periods prior to April 1, 2018 has not been restated',
         'Topic 606 affects reported revenue comparisons with the prior fiscal year.'),
        ('2020-11-10',3,'deal',r'reached an agreement with the Board of Codemasters for the recommended acquisition',
         'No acquired results enter the statements on announcement.'),
        ('2021-01-13',1,'deal',r'offer to acquire Codemasters Group Holdings PLC, Take-Two has, with the consent of the Panel, lapsed its offer',
         'The proposed purchase fell through.'),
        ('2022-01-10',7,'deal',r'Take-Two to acquire all the outstanding shares of Zynga',
         'Pending combination. Pro forma results stay outside reported history.'),
        ('2022-05-26',0,'deal',r'On May 23, 2022, Take-Two.*?completed the transactions contemplated by the Agreement and Plan of Merger',
         'The Zynga combination closed. The pre-deal guide remains standalone until updated.'),
        ('2022-08-08',1,'deal',r'The Company completed its combination with Zynga on May 23, 2022; first quarter results include Zynga for 39 days of the quarter',
         'Acquired mobile sales and added shares affect comparisons.'),
        ('2024-03-28',1,'deal',r'Take-Two Interactive Software, Inc. to Acquire The Gearbox',
         'Proposed acquisition. The valuation retains reported figures.'),
        ('2024-06-11',0,'deal',r'completed the previously announced acquisition of The Gearbox Entertainment Company, Inc. and the Company issued 2,830,084',
         'The company used shares in the purchase.'),
        ('2025-05-02',1,'schedule',r'Grand Theft Auto VI, which was expected to launch in Fall of 2025, is now planned for release on May 26, 2026',
         'Launch timing has moved. The notice gives no new numerical revenue range.'),
        ('2025-05-22',0,'equity',r'Company has agreed to sell 4,750,000 shares',
         'Future dilution depends on the shares actually issued.'),
        ('2025-11-06',1,'schedule',r'Grand Theft Auto VI now launching November 19, 2026',
         'The company revised its release calendar.'),
        ('2026-11-09',1,'schedule',r'The launch of Grand Theft Auto VI is ten days away',
         'The timing of revenue recognition remains a risk.'),
        ('2026-11-20',1,'schedule',r'Grand Theft Auto VI day one retail sales\* reached \$3.79 billion',
         'This is estimated retail sell-through. The publisher’s revenue outlook remains separate.'),
    ]
    notices=[]
    for date, part, kind, pattern, read in items:
        d=get(date,part,form='10-Q' if date == '2008-09-05' else None)
        q=d.quote(pattern)
        if d.id not in {x['source'] for x in notices}:
            d.src['supports'] += f', {kind} notice'
        notices.append(dict(source=d.id,published=d.pub,kind=kind,quote=q,reading=read))
    return notices


def main():
    prints, guides = quarters()
    reconcile(prints)
    annuals, profiles, cal = annual_history({x['fy']:x for x in prints if x['q']==4})
    outlook = guide_ledger(prints,guides)
    events = actions()
    k5 = get('2006-01-31')
    k5.quote(r'Diluted \| 0.53 \| 0.95 \| 1.51 \| 1.21 \| \(0.13\)')
    k5.src['supports']='FY2001 loss before the initial positive valuation history'
    k6 = get('2007-02-28')
    k6.quote('In April 2005, we effected a three-for-two stock split in the form of a stock dividend.')
    k6.src['supports']+=', April 2005 stock split'
    for date, phrase in [
        ('2008-12-17',r'Fiscal 2008 results include \$40.4 million in stock-based compensation expense[^;]+; [^.]+.*?reorganization costs .*?per share\)'),
        ('2018-08-02',r'On April 1, 2018, the Company adopted FASB ASU 2014-09 .*?Customers[.]'),
        ('2008-02-25',r'UNSOLICITED PROPOSAL AS INADEQUATE'),
        ('2022-05-16',r'Net Bookings on a standalone basis'),
        ('2022-08-08',r'Company updates outlook to include combination with Zynga'),
        ('2016-08-02',r'previously reported Non-GAAP net revenue, which was adjusted for the net effect from deferral in net revenue')]:
        get(date,1).quote(phrase)
    changes = rule_t_changes(cal)
    summary = sorted(sources, key=lambda x:(sources[x]['published'],x))
    ledger = {k:dict(published=sources[k]['published'],rows=dict(sorted(evidence[k].items(),key=lambda x:int(x[0])))) for k in summary}
    assert len(ledger)==len(checklist)
    assert all(ledger[k]['rows'] for k in ledger)
    stamp=max(sources[r]['published'] for row in changes.values() for r in row['sources'])
    sheet = dict(ticker='TTWO', company='Take-Two Interactive Software, Inc.', exchange='NASDAQ',
                 units='USD millions and millions of diluted shares, EPS in dollars. Continuing EPS when separately stated.',
                 start='2008-01-01', end='2026-12-11',
                 sources={k:sources[k] for k in summary},
                 calibration=dict(published=stamp, changes=changes, evidence=k5.id),
                 prints=prints, guides=outlook, profiles=profiles, history_vintages=annuals, events=events,
                 evidence=ledger)
    out = Path(sys.argv[2]) if len(sys.argv)>2 else RETRO / 'facts' / 'TTWO.json'
    out.write_text(json.dumps(sheet, indent=1, ensure_ascii=False)+'\n')
    (ROOT / 'checklist.json').write_text(json.dumps(checklist, ensure_ascii=False, indent=1)+'\n')
    print(len(sources),'sources,',len(prints),'prints,',len(outlook),'outlooks,',len(profiles),'profiles,',
          len(annuals),'annual vintages,',len(events),'notices,',sum(map(len,checklist.values())),'evidence strings')


if __name__ == '__main__':
    main()
