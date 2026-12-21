#!/usr/bin/env python3
"""Read Electronic Arts financial statements directly from EDGAR rows. See README.md."""
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RETRO = HERE.parents[1]
sys.path.insert(0, str(RETRO / "tools"))
import edgar

DATA = Path(sys.argv[1]).resolve()
ROWS = edgar.load_rows(DATA)
CAL = json.loads((RETRO / '.cache' / 'SPY.json').read_text())['chart']['result'][0]
DAYS = sorted(datetime.fromtimestamp(t, edgar.ET).date().isoformat()
              for t in CAL['timestamp'])
SOURCES, CHECK = {}, defaultdict(list)


class Document:
    def __init__(self, row, sid, title, supports, pattern):
        day, acceptance, form, acc, _, items, _ = row
        path = DATA / edgar.sub(form) / acc
        self.path, = path.glob(pattern)
        self.lines = self.path.read_text(errors='replace').splitlines()
        self.id = sid
        self.published, filed = edgar.published(acceptance, DAYS)
        filename = self.path.name.split('__')[-1].replace('.rows.txt', '.htm')
        self.url = f"https://www.sec.gov/Archives/edgar/data/712515/{acc.replace('-', '')}/{filename}"
        self.day = day
        SOURCES[sid] = dict(title=title, published=self.published, filed=filed, url=self.url, supports=supports)

    def verify(self, line):
        assert line and any(line in x for x in self.lines), (self.id, line)
        if line not in CHECK[str(self.path)]:
            CHECK[str(self.path)].append(line)
        return line

    def find(self, pattern):
        return self.verify(next(x for x in self.lines if re.search(pattern, x, re.I)))

    def fact(self, **kw):
        return dict(source=self.id, published=self.published, **kw)


def nums(line):
    values = []
    for v in line.replace('$ ( | ', '(').split('|')[1:]:
        v = v.strip().replace('$', '').replace(',', '').strip()
        if re.fullmatch(r'\([a-z]\)', v):
            continue
        if v in ('—', '–', '-'):
            values.append(0)
        elif re.fullmatch(r'\(?\d+\.?\d*\)?', v):
            values.append(float(v.strip('()')) * (-1 if '(' in v else 1))
        else:
            raise ValueError((line, v))
    return values


def statement(doc, year, quarterly):
    lines = doc.lines
    if quarterly:
        i = next(i for i, x in enumerate(lines) if re.search('statements? of operations$', x, re.I))
    elif year <= 2002:
        i = next(i for i, x in enumerate(lines) if re.match(r'^\s*Net revenues\s+\$[ $,\d]+$', x))
    else:
        n = 5 if year <= 2020 else 3
        i = next(i for i, x in enumerate(lines)
                 if re.match(r'^Net revenue( \(a\))? \|', x) and len(x.split('|')) == n+1 and
                 any(y.startswith("Gross profit |") for y in lines[i:i+7]))
    block = [x.strip() for x in lines[i:i+46]]
    def field(name, occurrence=0):
        if not any(re.match(name + (r" \|" if year > 2002 else r"\s{2,}"), x, re.I) for x in block): raise ValueError("Missing: "+name)
        line = [x for x in block if re.match(name + (r' \|' if year > 2002 else r'\s{2,}'), x, re.I)][occurrence]
        doc.verify(line)
        if year <= 2002:
            vals = [float(v[0].strip('()').replace(',', '')) * (-1 if '(' in v[0] else 1)
                    for v in re.finditer(r'\(?[\d,]+\)?', line)]
        else:
            vals = nums(line)
        if year <= 2004:
            vals = [v / 1000 for v in vals]
        return vals

    fields = dict(revenue=field(r'(?:Total )?Net revenues?(?: \(a\))?'),
                  gross=field('Gross profit'),
                  op=field(r'Operating (?:income|loss)(?: \((?:loss|income)\))?'))
    if year <= 2007 or quarterly:
        fields.update(rd=field('Research and development'), marketing=field('Marketing and sales'))
    if year >= 2006:
        fields.update(pretax=field(r'(?:Income|Loss).*before.*income taxes.*?'),
                      tax=field(r'(?:Provision|Benefit).*income taxes'),
                      net=field(r'Net (?:income|loss)(?: \((?:loss|income)\))?'),
                      eps=field('(?:Basic and )?(?:Diluted|Diulted)', 1 if year <= 2007 and not quarterly else 0),
                      shares=field('(?:Basic and )?(?:Diluted|Diulted)', 2 if year <= 2007 and not quarterly else 1))
    count = len(fields['revenue'])
    assert all(len(v) == count for v in fields.values()), (doc.id, fields)
    if not quarterly:
        assert count == (5 if year <= 2020 else 3), (doc.id, fields)
    records = [{k: values[j] for k, values in fields.items()} for j in range(count)]
    for x in records:
        if 'eps' in x:
            assert x['shares'] > 0 and abs(x['net'] / x['shares'] - x['eps']) < 0.045, (doc.id, x)
        assert x['revenue'] >= x['gross'] >= x['op'], (doc.id, x)
    return records


def annual_data():
    annual, profiles = {}, []
    for row in ROWS:
        day, _, form = row[:3]
        if form != '10-K' or day < '2001':
            continue
        y = int(day[:4])
        support = 'Annual net revenue, gross profit and operating results'
        if y >= 2006:
            support += ', net income, diluted EPS and shares'
        if y <= 2007:
            support += ', development and marketing costs for the pre-series calibration'
        if y >= 2007:
            support += ', fiscal calendar and competitive risks'
        doc = Document(row, f'K{y}', f'Electronic Arts FY{y} Form 10-K', support + '.',
                       '10-K__*.rows.txt' if y >= 2003 else '10-K__*10k.txt')
        rows = statement(doc, y, False)
        annual[y] = (doc, {y-i: dict(source=doc.id, **v) for i, v in enumerate(rows)})
        if y >= 2007:
            cycle = doc.verify('seasonal and cyclical nature of our business and operating results')
            competition = doc.find(r'^(Our industry is cyclical|The console segment of the entertainment software industry is cyclical|'
                                   r'Video game consoles have historically had|Historically, new video game console systems|'
                                   r'Our business is intensely competitive|The market for interactive entertainment is intensely competitive)')
            risk = competition.split('. ')[0].rstrip('.') + '.'
            doc.verify(risk)
            calendar = doc.find('Saturday nearest March 31').split('Saturday nearest March 31.')[0] + 'Saturday nearest March 31.'
            doc.verify(calendar)
            development = None
            if y >= 2025:
                development = doc.verify('We are integrating artificial intelligence tools and technologies into our business and development processes.')
            franchise = doc.verify('Madden NFL')
            SOURCES[doc.id]['supports'] += " Sports franchise."
            profiles.append(doc.fact(fy=y, quote=risk, cycle_quote=cycle, calendar=calendar, franchise=franchise, development_quote=development))
    return annual, profiles


def release_rows():
    for row in ROWS:
        day, _, form, acc, _, items, _ = row
        if day < '2007-02' or form not in ('8-K', '10-Q'):
            continue
        if '2.02' not in items and not (form == '10-Q' and day >= '2026-08'):
            continue
        if day in ('2007-10-12', '2010-01-11', '2013-03-18', '2018-08-30', '2025-01-22'):
            continue
        yield row


def releases():
    docs = []
    for j, entry in enumerate(release_rows()):
        y, q = divmod(j + 2, 4)
        year, q = 2007+y, q+1
        day, _, form, acc, *_ = entry
        quarter = f"Q{q} FY{year}"
        assert int(day[:4]) == (year - int(q <= 2)), (day, quarter)
        if not (DATA / edgar.sub(form) / acc).exists():
            raise FileNotFoundError(acc)
        doc = Document(entry, f"Q{q}-{year}", f"Electronic Arts {quarter} results ({form})",
                       'Net revenue and costs, earnings, diluted EPS and shares for the quarter and year-earlier comparison.'
                       + (' Full-year actuals.' if q == 4 else ''),
                       'EX-99.1__*.rows.txt' if form == '8-K' else '10-Q__*.rows.txt')
        rows = statement(doc, year, True)
        assert len(rows) == (2 if q == 1 else 4)
        docs.append((doc, year, q, rows))
    return docs


def amounts(line, revenue=False):
    """First newly issued range. Ignore comparisons and explanations that follow it."""
    s = re.split(r' as compared| prior | versus | above | and non-GAAP| – |, (?:approximately|down|up)|\. [A-Z]', line)[0]
    parts = re.findall(r'(?:\(\$|\$\(|\$)([\d,]+(?:\.\d+)?)\)?(?: (million|billion))?', s)
    assert 1 <= len(parts) <= 2, (line, parts)
    if revenue:
        assert parts[-1][1] in ('million', 'billion'), parts
        values = [round(float(v.replace(',', '')) * (1000 if (unit or parts[-1][1]) == 'billion' else 1))
                  for v, unit in parts]
    else:
        values = [float(v) for v, _ in parts]
        if 'break-even and' in s:
            values.insert(0, 0)
        if re.search(r'diluted loss per share|GAAP loss per share', s) and 'to diluted earnings' not in s:
            values = [-x for x in values]
        elif 'loss per share of' in s or '($' in s or '$(' in s:
            values[0] *= -1
    return [min(values), max(values)]


def annual_margin(doc, sales):
    def band(row):
        first, *rest = row.split(' | ')[1:]
        text = first
        if rest and rest[0] in ('to', '–'):
            text += ' to ' + rest[1]
        parts = [float(x.strip('%').replace(',', '')) for x in text.split(' to ')]
        return [min(parts), max(parts)]

    if doc.day < '2016-08':
        return {}
    lines = doc.lines
    start = next(i for i, x in enumerate(lines) if re.search('GAAP *Guidance', x, re.I)
                 and any(re.match(r'^(Total )?Net revenue \|', z, re.I) and band(z) == sales
                         for z in lines[i+1:i+8]))
    block = lines[start:start+16]
    rev, cost, opex = [next(x for x in block if re.match(pat + r' \|', x, re.I))
                       for pat in [r'(?:Total )?Net revenue', 'Cost of (?:revenue|goods sold)', 'Operating expense']]
    assert band(doc.verify(rev)) == sales, (doc.id, rev, sales)
    values = dict(cost=band(doc.verify(cost)), opex=band(doc.verify(opex)))
    margin = [x for x in block if x.startswith('Operating margin |')]
    if margin:
        values['margin'] = band(doc.verify(margin[0]))
    return values


def guidance(doc, year, quarter):
    """Preserve distinct quarter and FY targets including those beyond the current year."""
    fy = year + (quarter == 4)
    if doc.day < '2007-11-01' or doc.day > '2025-07-29':
        return []
    lines = doc.lines
    indices = [i for i, x in enumerate(lines)
               if re.match(r'^[^A-Za-z]*(?:GAAP )?net revenue (?:is|are) expected to', x, re.I)]
    expected = 1 if doc.day in ('2008-05-13', '2008-07-29', '2008-10-30', '2009-05-05',
                                '2009-08-04', '2009-11-09', '2012-02-01') else 2
    if doc.day in ('2010-02-08', '2010-11-02'):
        expected = 3
    assert len(indices) == expected, (doc.day, indices)
    out = []
    for i in indices:
        sales = amounts(doc.verify(lines[i]), True)
        heading = next(x for x in reversed(lines[max(0, i-10):i])
                       if re.match(r'^(?:Fiscal |First |Second |Third |Fourth |Q[1-4]).*(?:Expectations|Ending)', x, re.I))
        doc.verify(heading)
        q_match = re.search(r'(First|Second|Third|Fourth) Quarter|Q([1-4])', heading, re.I)
        q = ('first second third fourth'.split().index(q_match[1].lower()) + 1 if q_match and q_match[1]
             else int(q_match[2]) if q_match else 0)
        y = fy + int((doc.day == '2009-02-03' and i == indices[-1]) or
                     (doc.day == '2010-02-08' and i != indices[0]))
        assert (y == fy and (not q or q == quarter % 4 + 1) or
                doc.day in ('2009-02-03', '2010-02-08', '2010-11-02')), (doc.id, y, q, heading)
        assert bool(q) == (min(sales) < 2800), (doc.id, sales, heading)
        g = doc.fact(fy=y, q=q, revenue=sales)
        if not q:
            eps = next(x for x in lines[i+1:i+7] if re.match(
                r'^[^A-Za-z]*(?:GAAP )?(?:Diluted|basic loss|loss per share|earnings per share)', x, re.I))
            g['eps'] = amounts(doc.verify(eps))
            g.update(annual_margin(doc, sales))
            if y == 2020:
                g['note'] = 'The fiscal-year guide includes a tax benefit. No separate EPS excluding it is given.'
                # The per-share benefit the outlook itself states, for the one-off-benefit test on the guided year.
                if doc.day == '2020-01-30':
                    doc.verify('Includes the impact of one-time tax benefits recognized in the fiscal quarters ended '
                               'June 30 and September 30, 2019.')
                    g['tax_source'] = 'Q2-2020'
                    g['one_off_eps'] = 5.74     # verified in histories(): "$1.705 billion, or $5.74 of earnings per share"
                else:
                    assert 'tax benefit' in eps
                    m = re.search(r'tax benefit of approximately \$([\d.]+) per share|'
                                  r'approximately \$([\d.]+) of which is related', eps)
                    g['one_off_eps'] = float(m[1] or m[2])
        out.append(g)
    SOURCES[doc.id]['supports'] += ' Business outlook in GAAP dollars, with fiscal periods shown separately.'
    return out


def detail(doc, year, quarter, rows):
    """Use only the release's contemporaneous GAAP mix for the bridge."""
    def pair(line):
        return nums(doc.find(line))[:2]
    revenue = [x['revenue'] for x in rows[:2]]
    if doc.day < '2012-07':
        parts = {}
        for label in ('North America', 'Europe', 'Asia'):
            line = doc.find(r'^' + label + r' \| [\d,]+ \|')
            series = nums(' | '.join(line.split(' | ')[:6]))
            parts[label] = [series[4], series[0]]
    elif doc.day < '2018-05':
        parts = {'Product': pair(r'^Product \|'), 'Service and other': pair(r'^Service and other \|')}
    elif doc.day < '2020-07':
        parts = {'Digital': pair(r'^Digital net revenue \|'),
                 'Packaged goods and other': pair(r'^Packaged goods and other net revenue \|')}
    else:
        parts = {'Full game': pair(r'^Full game \|'),
                 'Live services and other': pair(r'^Live services and other \|')}
    assert [sum(v[i] for v in parts.values()) for i in range(2)] == revenue, (doc.id, parts, revenue)
    bookings = pair(r'^(?:Total )?Net bookings \|') if doc.day >= '2017-10-31' else None
    SOURCES[doc.id]['supports'] += ' Geographic or product mix.' + (' Net bookings.' if bookings else '')
    if doc.day < '2009-11':
        liquid = nums(doc.find(r'^Cash, cash equivalents and short-term investments \|'))[0]
    else:
        liquid = nums(doc.find(r'^Cash and cash equivalents \|'))[0] + nums(doc.find(r'^Short-term investments \|'))[0]
    current_liab = nums(doc.find(r'^Total current liabilities \|'))[0]
    SOURCES[doc.id]['supports'] += ' Cash including short-term investments and current liabilities.'
    return dict(mix=parts, bookings=bookings, liquid=liquid, current_liab=current_liab)



def other(day, sid, title, support, pattern='EX-99.1__*.rows.txt'):
    row, = [r for r in ROWS if r[0] == day and r[2] == '8-K']
    return Document(row, sid, title + ' (8-K)', support, pattern)


def between_prints():
    changes, notes = [], []
    w = other('2008-12-09', 'W08', 'FY2009 outlook update', 'Below the prior range, no replacement levels.')
    w.verify('expects net revenue and earnings per share for fiscal year 2009 to be below the financial guidance')
    notes.append(w.fact(note="Management expects a miss on net revenue and EPS but gave no replacement range."))
    w = other('2010-01-11', 'Update10', 'FY2010 guidance cut', 'Revised full-year sales and diluted loss. The quarter is preliminary.')
    line = w.find('^GAAP net revenue is expected to be .* for fiscal year 2010')
    revenue = amounts(line, True)
    eps = amounts(line[line.index('GAAP diluted loss'):])
    assert revenue == [3600, 3675] and eps == [-2.24, -1.94]
    changes.append(w.fact(fy=2010, q=0, revenue=revenue, eps=eps))
    notes.append(w.fact(note="The fiscal-year range was cut. The quarter just ended is a preliminary estimate."))
    w = other('2011-07-12', 'Update11', 'PopCap acquisition and outlook', 'Revised full-year GAAP revenue and EPS.')
    revenue = amounts(w.find('^.*[|] GAAP net revenue is expected to be approximately .* billion as compared'), True)
    eps = amounts(w.find('^.*[|] GAAP diluted earnings per share is expected to be a loss'))
    assert revenue == [3725, 3950] and eps == [-.04, .26]
    changes.append(w.fact(fy=2012, q=0, revenue=revenue, eps=eps))
    notes.append(w.fact(note="EA updated the fiscal-year outlook with its PopCap announcement. The preliminary quarter is not an earnings print."))
    w = other('2013-03-18', 'W13', 'Business outlook', 'Current quarter at or slightly below the low end.')
    w.verify('at the low end of, or slightly below previously issued guidance')
    notes.append(w.fact(note="The quarter may come in at the low end or slightly below. No new numeric range."))
    w = other('2018-08-30', 'Bookings18', 'Battlefield V launch change', 'Revision to net bookings only. Quarter reaffirmed.')
    w.verify('updating fiscal year 2019 net bookings guidance from $5.55 billion to $5.20 billion')
    w.verify('EA is reaffirming its second quarter operating guidance')
    notes.append(w.fact(note="EA cut its bookings target to $5.20B and reaffirmed the quarter. No revised annual GAAP figure yet."))
    w = other('2025-01-22', 'Bookings25', 'Preliminary results and bookings outlook', 'Preliminary quarter and annual bookings revision.')
    w.verify('an updated range of $7.000 billion to $7.150 billion for fiscal year 2025')
    w.verify('For its third fiscal quarter, EA now expects GAAP net revenue to be approximately $1.883 billion')
    notes.append(w.fact(note="The annual bookings target fell to $7.000B–$7.150B. The GAAP estimate for the quarter just ended is preliminary."))
    return changes, notes


def merger():
    w = other('2025-09-29', 'M1', 'Acquisition by investor consortium',
              'Definitive agreement and consideration per common share.')
    w.verify('EA stockholders will receive $210 per share in cash.')
    status = [w.fact(price=210, note="EA signed a definitive cash acquisition agreement. Closing remains conditional.")]
    w = other('2025-12-23', 'Vote', 'Special meeting', 'Approval of the merger agreement.', '8-K__*.rows.txt')
    w.find('^Proposal 1 .*Merger.*was approved by the votes')
    status.append(w.fact(note='Shareholders approved the merger agreement. Closing remains conditional.'))
    w = other('2026-02-10', 'M3', 'Merger review', 'US waiting period ended, other approvals outstanding.', '8-K__*.rows.txt')
    w.verify('The expiration of the HSR Act waiting period satisfies certain conditions to the closing of the Merger.')
    status.append(w.fact(note='The US antitrust waiting period has expired. Other regulatory clearances remain outstanding.'))
    w = other('2026-07-30', 'Clearance', 'Merger update', 'Approvals obtained, customary conditions remain.', '8-K__*.rows.txt')
    w.verify('all regulatory approvals required to complete the Merger have been obtained')
    w.verify('Completion of the Merger remains subject to the satisfaction or waiver of the remaining customary closing conditions')
    status.append(w.fact(note='Regulatory approvals are in hand. Customary closing conditions remain.'))
    return status


def validate_quarters(docs):
    reports = [r for r in ROWS if r[2] == '10-Q' and '2007-07' <= r[0] < '2026-08']
    expected = [r for r in docs if r[0].day >= '2007-07' and r[2] != 4 and r[0].day < '2026-08']
    assert len(expected) == len(reports) == 57
    verified = {}
    for entry, (release, year, q, rows) in zip(reports, expected):
        filing = Document(entry, f"F{q}-{year}", f"Electronic Arts Q{q} FY{year} Form 10-Q",
                          "Condensed consolidated statements of operations for both quarters.", '10-Q__*.rows.txt')
        assert filing.published >= release.published
        assert statement(filing, year, True) == rows, (year, q)
        verified[year, q] = filing
    return verified


def histories(annual, docs, verified):
    """Update only the fiscal years reprinted. Keep revenue and shares for EPS gaps."""
    release = {y: (doc, vals) for doc, y, q, vals in docs if q == 4}
    extra = {doc.id: doc for doc, _, _, _ in docs}
    tax = verified[2012, 3]
    tax.verify('reduction in income tax expense for the three and nine months ended December 31, 2011 of approximately $3 million and $58 million')
    SOURCES[tax.id]['supports'] += " Deferred-tax valuation allowance release."
    release[2013][0].verify("Acquisition-related contingent consideration | 1 | 3 | (64) | 11")
    release[2013][0].verify("Gain on strategic investments | 25 | — | 39 | —")
    release[2014][0].verify("College football settlement expenses | 8 | — | 48 | —")
    extra["Q2-2020"].verify("EA has recognized an income tax benefit of $1.705 billion, or $5.74 of earnings per share")
    # The same statement gives the Q3 FY2020 outlook's one_off_eps (5.74); see guidance().
    release[2020][0].verify("Includes the impact of one-time tax benefits recognized during the fiscal year.")
    annual[2020][0].verify("Excluding the one-time tax benefit, diluted earnings per share would have been $4.33")
    SOURCES['K2020']['supports'] += " Diluted EPS excluding the one-time tax benefit."
    SOURCES['Q2-2020']['supports'] += " Cumulative tax benefit recognized."
    SOURCES['Q4-2013']['supports'] += " Contingent consideration and strategic investment gains."
    SOURCES['Q4-2014']['supports'] += " College football settlement expense."
    gaps = {
        2012: (tax.id, "The acquisition-related valuation allowance release of $58M exceeds half of $76M net income."),
        2013: ('Q4-2013', "The $64M contingent consideration credit and $39M strategic gain exceed half of $98M net income."),
        2014: ('Q4-2014', "The $48M college football settlement charge exceeds $8M net income."),
        2020: ('Q2-2020', "The $1.705B tax benefit already recognized exceeds half of $3.039B net income.")
    }
    vintages = []
    supplied = {}
    def snapshot(doc, y):
        years = {yr: supplied[yr] for yr in range(max(y-9, 2002), y+1)}
        eps, excluded, adjustments = {}, {}, {}
        sources = []
        for yr, record in years.items():
            value = record['eps']
            if value <= 0:
                excluded[yr] = 'GAAP loss'
            elif yr == 2020 and doc.published >= annual[2020][0].published:
                eps[yr] = 4.33
                adjustments[yr] = 'GAAP $10.30, company EPS $4.33 excluding the one-time tax benefit.'
                sources.append('K2020')
            elif yr in gaps:
                key, reason = gaps[yr]
                sources.append(key)
                excluded[yr] = reason
            else:
                eps[yr] = value
        assert eps and min(eps.values()) > 0
        assert all(SOURCES[s]['published'] <= doc.published for s in sources)
        return doc.fact(year=y, years=years, eps_normalized=eps, excluded=excluded,
                        adjustments=adjustments, supporting_sources=sources)
    for y in range(2006, 2027):
        doc, years = annual[y]
        if y >= 2008:
            earnings, rows = release[y]
            assert earnings.published <= doc.published
            for dt, row in enumerate(rows[2:]):
                supplied[y-dt] = dict(source=earnings.id, **row)
            vintages.append(snapshot(earnings, y))
        supplied.update(years)
        if y >= 2007:
            vintages.append(snapshot(doc, y))
    return vintages


def filings_review():
    """Screen every additional 8-K and 8-K/A, including exhibits, before accepting a new release batch."""
    review = []
    for day, accepted, form, acc, primary, items, _ in ROWS:
        if not (form.startswith('8-K') and '2007-07' <= day <= '2026-08-04'):
            continue
        folder = DATA / 'eightk' / acc
        files = sorted(folder.glob('8-K*.rows.txt')) + sorted(folder.glob('EX-99*.rows.txt'))
        assert files, (day, acc)
        if form == '8-K' and '2.02' in items:
            continue
        hits = {}
        for file in files:
            hits[file.name] = [x for x in file.read_text().splitlines() if re.search(
                r'guidance|outlook|financial forecasts|net bookings|net revenue|earnings per share|restatement|ticker symbol|dividend', x, re.I)]
        review.append(dict(day=day, accession=acc, items=items, hits=hits))
    (DATA / 'review.json').write_text(json.dumps(review, indent=2))
    print(len(review), 'additional filings screened')


def main():
    filings_review()
    annual, profiles = annual_data()
    docs = releases()
    assert len(docs) == 79
    verified = validate_quarters(docs)
    vintages = histories(annual, docs, verified)
    initial = annual[2007][0]
    initial.verify('We have not paid any cash dividends')
    initial.verify('Our common stock is traded on the NASDAQ Global Select Market under the symbol “ERTS”')
    SOURCES[initial.id]['supports'] += " Initial listing symbol and dividend history."
    annual[2004][0].verify("two-for-one stock split of our Class A common stock which was distributed on November 17, 2003")
    SOURCES['K2004']['supports'] += ' Two-for-one stock split and restated per-share data.'
    annual[2005][0].verify("Diluted | 1.59 | 1.87 | 1.08 | 0.35 | (0.04)")
    SOURCES['K2005']['supports'] += ' FY2001 loss before the start of the P/E window.'
    t = initial.fact(pairs={})
    for year in range(1998, 2008):
        doc, values = annual[min(year+3, 2007)]
        t['pairs'][year] = dict(source=doc.id, current=values[year], prior=values[year-1])
    change = other('2011-12-15', 'Symbol', 'NASDAQ ticker change', 'New trading symbol and effective date.')
    change.verify('Electronic Arts To Change NASDAQ Ticker Symbol To “EA” Effective December 20, 2011')
    listings = [initial.fact(symbol='ERTS', effective=initial.published),
                change.fact(symbol='EA', effective='2011-12-20')]
    dividends = [initial.fact(quarterly=0)]
    guides, notes = between_prints()
    prints = []
    standards = []
    for doc, year, q, rows in docs:
        if doc.id == 'Q4-2018':
            doc.verify('Topic 606 significantly changes how EA recognizes and reports revenue')
            doc.verify('The business outlook for fiscal year 2019 has been prepared in accordance with Topic 606.')
            standards.append(doc.fact(fy=2019, note="The FY2019 outlook is on Topic 606, which 'significantly changes "
                                                     "how EA recognizes and reports revenue'; FY2018 is on the old standard."))
            SOURCES[doc.id]['supports'] += ' Adoption of Topic 606 for the FY2019 outlook.'
        if doc.id == 'Q1-2019':
            doc.verify('Financial data for periods prior to April 1, 2018 has not been restated.')
            standards.append(doc.fact(fy=2019, note="FY2019 is on Topic 606 and 'Financial data for periods prior to "
                                                     "April 1, 2018 has not been restated', so year-on-year comparisons "
                                                     "span two revenue standards."))
            SOURCES[doc.id]['supports'] += ' Topic 606 adoption without restatement of prior periods.'
        quarter = f'Q{q} FY{year}'
        prints.append(doc.fact(quarter=quarter, fy=year, q=q, current=rows[0], prior=rows[1],
                               **detail(doc, year, q, rows)))
        guides.extend(guidance(doc, year, q))
        if doc.id == 'Q2-2026':
            doc.verify('will no longer provide forward-looking guidance.')
            guides.append(doc.fact(fy=year, q=0, withdrawn=True))
            SOURCES[doc.id]['supports'] += ' Guidance discontinued.'
        if '2020-11' <= doc.day <= '2026-06':
            line = doc.find(r'cash dividend of .*payable on .*close of business')
            amount = re.search(r'dividend of \$(0\.\d+)', line)[1]
            record = re.search(r'close of business on ([A-Z][a-z]+ \d+, 20\d\d)', line)[1]
            payable = re.search(r'payable on ([A-Z][a-z]+ \d+, 20\d\d)', line)[1]
            dividends.append(doc.fact(quarterly=float(amount), record=record, payable=payable))
            SOURCES[doc.id]['supports'] += ' Quarterly cash dividend.'
    assert len(dividends) == 24
    guides.sort(key=lambda g: g['published'])
    cases = merger()
    evidence = []
    # Keep full verification rows outside the generated model. Each row is attached
    # to its own primary document in the sheet, including the 10-Q cross-checks.
    for sid, source in SOURCES.items():
        name = source['url'].split('/')[-1]
        acc = source['url'].split('/')[-2]
        paths = [k for k in CHECK if Path(k).parent.name.replace('-', '') == acc and
                 Path(k).name.split('__')[-1].replace('.rows.txt', '.htm') == name]
        assert len(paths) == 1, (sid, paths)
        evidence.append(dict(source=sid, published=source['published'], rows=CHECK[paths[0]]))
    facts = dict(_doc='Electronic Arts consolidated GAAP data. USD millions, shares in millions, diluted EPS and quarterly dividends in USD. Guidance uses 0 for fiscal year and 1 to 4 for quarter.',
                 sources=SOURCES, rule_t=t, listings=listings, profiles=profiles, history_vintages=vintages,
                 prints=prints, guides=guides, updates=notes, dividends=dividends, merger=cases, evidence=evidence,
                 standards=standards)
    target = Path(sys.argv[2]) if len(sys.argv)>2 else RETRO / 'facts' / 'EA.json'
    target.write_text(json.dumps(facts, ensure_ascii=False, indent=2)+'\n')
    (DATA / 'checklist.json').write_text(json.dumps(CHECK, indent=2))
    for k, v in facts.items():
        if isinstance(v, (list, dict)):
            print(k, len(v))


if __name__ == '__main__':
    main()
