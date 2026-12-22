#!/usr/bin/env python3
"""Regenerate the historical Verizon ledger from complete EDGAR submissions and IR dividend records.

See README.md for downloads. No current company profile, share price forecast or outcome is read.
"""

from collections import defaultdict
from datetime import datetime
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

from lxml import html

from evidence import DISTORTED, DISTRIBUTIONS, DIVIDEND_FILINGS, EVENTS, GUIDES, RECASTS, profile
from filings import catalog, read
from statements import annual, cells, find, number, statement, with_segments

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'tools'))
import edgar  # noqa: E402

MANIFEST = HERE / 'submissions.csv'
DECLARATIONS = 'https://www.verizon.com/about/investors/dividend-history'
ET = ZoneInfo('America/New_York')
EARLY = {
    '2000-09-13',
    '2001-02-01',
    '2002-02-01',
    '2003-01-29',
    '2004-01-29',
    '2005-01-27',
    '2006-01-26',
    '2006-11-17',
}
RECASTS = {
    '2009-11-02',
    '2010-09-10',
    '2010-12-29',
    '2011-01-21',
    '2016-06-28',
    '2016-07-29',
    '2018-05-01',
    '2019-06-18',
    '2019-08-08',
}
SIGNATURE = ('filed', 'accepted_utc', 'form', 'accession', 'items', 'url', 'sha256', 'role')


def selected_filings(root):
    for date, stamp, form, acc, items, path in catalog(root):
        if date > '2026-12-11':
            continue
        if form.startswith('10-K'):
            if date < '2001':
                continue
            role = 'annual'
        elif date < '2007' and date not in EARLY:
            continue
        elif form == '10-Q':
            role = 'comparison'
        elif date >= '2007' and '2.02' in items:
            role = 'release'
        elif date in EARLY:
            role = 'calibration'
        elif date in RECASTS:
            role = 'recast'
        elif date in DISTRIBUTIONS or date in EVENTS or date in GUIDES:
            role = 'event review'
        else:
            role = 'screen'
        url = f'https://www.sec.gov/Archives/edgar/data/732712/{acc.replace("-", "")}/{acc}.txt'
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        yield (date, stamp, form, acc, items, url, digest, role), path


def as_json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + '\n'


def early_annual(fy, rows):
    """Fixed-width selected data followed by the audited consolidated statements."""

    def tail(pattern, n, occurrence=0):
        line = [s for s in rows if re.match(pattern, s, re.I)][occurrence]
        return [abs(number(v)) for v in line.split() if re.fullmatch(r'\(?[0-9,.]+\)?', v)][-n:]

    sel = dict(
        revenue_m=tail(r'Operating revenues \$ [0-9]{2},[0-9]{3} \$', 5),
        operating_income_m=tail(r'Operating income [0-9]{2},[0-9]{3} ', 5),
        diluted_eps=tail(r'Per common share-diluted ', 5),
        adjusted_eps=tail(r'Diluted earnings per share-adjusted ', 3),
        depreciation_m=tail(r'Depreciation and amortization 1[23],', 3),
        interest_m=tail(r'Interest expense \(3,', 3),
        diluted_shares_m=tail(r'Weighted-average shares outstanding \(in millions\)', 3, 1),
    )
    return {
        fy - j: {key: values[j] for key, values in sel.items() if j < len(values)}
        for j in range(5)
        if fy - j >= 1997
    }


def churn(rows, day):
    """Preserve the issuer's scope. A phone, a connection and a customer are different units."""
    s = ' '.join(rows[:140])
    if day >= '2026':
        m = re.search(
            r'(?:[0-9,]+ postpaid phone net additions|postpaid phone net additions of [0-9,]+)', s, re.I
        )
        return 'Wireless', m[0].rstrip(',')
    m = re.search(
        r'(?:\d\.\d+ percent retail post-?paid(?: phone)?(?: churn)?|'
        r'(?:Consumer wireless )?retail post-?paid(?: phone)? churn3?(?:,| of| was| at) \d\.\d+ percent|'
        r'1.05 percent among the company’s retail post-paid customers)',
        s,
        re.I,
    )
    assert m, day
    return ('Consumer churn' if day >= '2025' else 'Retail churn'), m[0]


def dividend_table(root):
    table = html.parse(str(root / 'div.html'))
    rates = []
    for row in table.xpath('//tr'):
        values = [node.text_content().strip() for node in row.xpath('th|td')]
        if len(values) != 5 or not re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', values[0]):
            continue
        day = datetime.strptime(values[0], '%m/%d/%Y').date().isoformat()
        if '2007-12' <= day <= '2026-12-11':
            rates.append((day, number(values[-1])))
    return sorted(set(rates))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--refresh-manifest', action='store_true')
    parser.add_argument(
        '--reuse-text', action='store_true', help='development only, reuse scratch text conversions'
    )
    args = parser.parse_args()
    root = args.scratch
    tdays = edgar.trading_days('VZ')
    review = root / 'review'
    review.mkdir(exist_ok=True)
    inputs = list(selected_filings(root))
    if args.refresh_manifest:
        with MANIFEST.open('w') as stream:
            csv.writer(stream, lineterminator='\n').writerows([SIGNATURE] + [r for r, p in inputs])
    with MANIFEST.open() as stream:
        assert list(csv.reader(stream))[1:] == [list(r) for r, p in inputs], 'missing or revised filing'
    ledger = dict(
        _doc=(
            'Verizon. USD millions and millions of diluted shares. Dated by EDGAR acceptance; a board dividend '
            'declaration with no time of day enters the next trading session.'
        ),
        ticker='VZ',
        start='2008-01-04',
        end='2026-12-11',
        kind='DURABLE',
        sources={},
        calibration=[],
        history_vintages=[],
        prints=[],
        profiles=[],
        events=[],
        distributions=[],
        guides=[],
        dividends=[],
    )
    checklist = defaultdict(list)
    annual_history = {}
    recasts = {}
    by_q = {}
    checked = 0
    same_day = {}
    for (day, stamp, form, acc, items, url, digest, role), path in inputs:
        if role == 'screen' and acc not in DIVIDEND_FILINGS:
            continue
        published, accepted = edgar.published(stamp, tdays)
        dt = datetime.fromisoformat(stamp.replace('Z', '+00:00')).astimezone(ET)
        with path.open('rb') as stream:
            header = re.search(rb'<ACCEPTANCE-DATETIME>([0-9]+)', stream.read(4096))
        if header:
            assert header[1].decode() == dt.strftime('%Y%m%d%H%M%S'), acc
        cache = root / 'text' / (acc + '.json')
        docs = json.loads(cache.read_text()) if args.reuse_text else read(path)
        doc = list(docs.values())
        text = ' '.join(line for v in doc for line in v)
        outfile = review / (acc + '.rows.txt')
        outfile.write_text('\n'.join(line for v in doc for line in v))

        def verify(*phrases):
            for phrase in phrases:
                if phrase:
                    assert phrase in text, (day, phrase)
                    checklist[str(outfile)].append(phrase)

        def record(key, title, supports):
            assert key not in ledger['sources'], key
            ledger['sources'][key] = dict(
                published=published, title=title, accepted=accepted, url=url, supports=supports
            )
            return dict(source=key, published=published)

        def vintage(data):
            if published < ledger['start']:
                for y, r in data.items():
                    old = annual_history.setdefault(y, dict(sources=[]))
                    old.update(r)
                    old['sources'].append(source['source'])
            ledger['history_vintages'].append(dict(**source, fiscal_years=data))

        if acc in DIVIDEND_FILINGS:
            assert published == day and dt.hour * 100 + dt.minute < 1600, acc
            verify(DIVIDEND_FILINGS[acc])
            # Recorded with the declaration below, so the source sits next to the dividend it dates.
            same_day[day] = dict(
                published=published,
                title=f'Verizon 8-K filed {day}',
                accepted=accepted,
                url=url,
                supports='Board dividend declaration public before the close of the declaration day.',
            )
            if role == 'screen':
                continue
        for when, quotes in (DISTORTED['recast'], DISTORTED['release']):
            if day == when and role in ('recast', 'release'):
                verify(*quotes)
        y = int(day[:4])
        q = (int(day[5:7]) - 1) // 3
        fy = y - 1 if q == 0 else y
        quarter = f'Q{q or 4} FY{fy}'
        # Include the parent and comparative statement rows, including the
        # share denominator and adjusted EPS reconciliations, in the checklist.
        if role in ('annual', 'comparison', 'release', 'recast'):
            for table in doc:
                for i, line in enumerate(table):
                    if re.match(r'^(Total )?Operating Revenues? \|', line, re.I) and any(
                        re.match('^Operating Expenses', row, re.I) for row in table[i + 1 : i + 4]
                    ):
                        limit = next(
                            (
                                k
                                for k in range(i, min(i + 38, len(table)))
                                if re.match('^Diluted .*per.*Share', table[k], re.I)
                            ),
                            None,
                        )
                        if limit:
                            verify(*(row for row in table[i : limit + 8] if len(row) < 200 and ' | ' in row))
                            break
        if role == 'annual':
            fy = y - 1
            source = record(
                f'K{fy}',
                f'Verizon FY{fy} {form}',
                'Annual consolidated accounts, selected data where provided and business risks.',
            )
            rows = next((v for k, v in docs.items() if '13.' in k), doc[0])
            data = early_annual(fy, rows) if fy < 2002 else annual(rows, fy)
            if fy >= 2002:
                verify(
                    next(
                        s
                        for s in rows
                        if re.match(r'^(Total )?Operating Revenues? \|', s, re.I)
                        and f'{data[fy]["revenue_m"]:,}' in s
                    )
                )
            if fy == 2006:
                quote = 'Verizon owns a controlling 55% interest in Verizon Wireless and Vodafone owns the remaining 45%'
                verify(quote)
                ledger['ownership'] = dict(
                    **source,
                    quote=quote,
                    note='Wireless sales are consolidated. Vodafone owns 45% of the venture. The earnings check uses Verizon’s share of earnings.',
                )
            if fy >= 2006:
                risk = profile(y)
                verify(risk['quote'], risk['video_quote'])
                ledger['profiles'].append(dict(**source, **risk))
            vintage(data)
        elif role == 'calibration' and day not in DISTRIBUTIONS:
            source = record(
                'MERGER' if day == '2000-09-13' else f'B{fy}',
                f'Verizon {form} filed {day}',
                'Merger-era comparative figures and issuer results before special items.',
            )
            if day == '2000-09-13':
                verify(
                    'assuming dilution (in millions) 1,571 962 212 2,745', 'Interest expense 1,230 1,235 2,465'
                )
                vintage({1997: dict(diluted_shares_m=2745, interest_m=2465)})
            else:
                early = {
                    2000: (
                        '2.91 $ 2.84',
                        '14,447 13,997',
                        '63,423 59,181',
                        [(2.91, 14447, 63423), (2.84, 13997, 59181)],
                    ),
                    2001: (
                        '3.00 $ 2.91',
                        '15,408 14,447',
                        '67,190 63,423',
                        [(3.0, 15408, 67190), (2.91, 14447, 63423)],
                    ),
                    2002: (
                        '3.05 $ 3.00',
                        '15,831 15,155',
                        '67,002 67,028',
                        [(3.05, 15831, 67002), (3.0, 15155, 67028)],
                    ),
                    2003: (
                        '2.62 $ 3.05',
                        '13,813 15,834',
                        '67,752 66,681',
                        [(2.62, 13813, 67752), (3.05, 15834, 66681)],
                    ),
                    2004: (
                        '2.51 | 2.60',
                        '13,941 | 13,726',
                        '71,283 | 67,468',
                        [(2.51, 13941, 71283), (2.6, 13726, 67468)],
                    ),
                    2005: (
                        '2.56 | 2.51',
                        '14,470 | 13,739',
                        '74,910 | 70,688',
                        [(2.56, 14470, 74910), (2.51, 13739, 70688)],
                    ),
                }[fy]
                verify(*early[:3])
                vintage(
                    {
                        fy - j: dict(adjusted_eps=e, adjusted_op_m=op, adjusted_revenue_m=r)
                        for j, (e, op, r) in enumerate(early[-1])
                    }
                )
        elif role == 'release':
            assert dt.hour * 100 + dt.minute < 930, day
            source = record(
                f'Q{q or 4}_{fy}',
                f'Verizon {quarter} results (earnings release)',
                'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.',
            )
            rows = doc[1]

            def release_column(j):
                r = statement(rows, j)
                if day <= '2010-01-26':
                    k = find(rows, 'consolidated statements of income before special items')
                    r.update(statement(rows, j, start=k, adjusted=True))
                return r

            current, prior = map(release_column, (0, 1))
            verify(
                next(
                    s
                    for s in rows
                    if re.match(r'^(Total )?Operating Revenues? \|', s, re.I)
                    and f'{current["revenue_m"]:,}' in s
                )
            )
            if day >= '2007-07':
                scope, kpi = churn(rows, day)
                verify(kpi)
                entry = dict(
                    **source,
                    quarter=quarter,
                    release_time='before the open',
                    actual=current,
                    year_ago=prior,
                    metric=scope,
                    quote=kpi,
                )
                if day == '2014-01-21':
                    adjusted = [number(x) for x in cells(rows[find(rows, r'^Adjusted operating income \|')])]
                    current['adjusted_op_m'] = adjusted[7]
                    prior['adjusted_op_m'] = adjusted[3]
                ledger['prints'].append(entry)
                by_q[quarter] = entry
            if q == 0:
                actual, year_ago = map(release_column, (3, 4))
                with_segments(rows, fy, actual, year_ago)
                if fy == 2013:
                    actual['adjusted_op_m'] = sum(adjusted[4:])
                    year_ago['adjusted_op_m'] = sum(adjusted[:4])
                if fy >= 2011 and fy != 2016:
                    line = [s for s in rows if s.startswith('Adjusted EPS |')][-1]
                    verify(line)
                    a, b = [number(c) for c in cells(line)[-2:]]
                    if fy < 2015:
                        a, b = b, a
                    key = 'adjusted_eps' if fy <= 2021 else 'eps_ex_amortization'
                    actual[key], year_ago[key] = a, b
                vintage({fy: actual, fy - 1: year_ago})
        elif role == 'comparison' and day >= '2007-07':
            rows = doc[0]
            print_row = by_q[quarter]
            for j, key in enumerate(('actual', 'year_ago')):
                data = statement(rows, j)
                for k, v in data.items():
                    assert print_row[key][k] == v, (quarter, k, v, print_row[key][k])
                    checked += 1
            verify(
                next(
                    s
                    for s in rows
                    if re.match(r'^(Total )?Operating Revenues? \|', s, re.I)
                    and f'{print_row["actual"]["revenue_m"]:,}' in s
                )
            )
            source = record(
                f'R{q}_{fy}',
                f'Verizon {quarter} 10-Q',
                'Both income statement columns checked against the earnings release.',
            )
            print_row['confirmation'] = source
        elif day in RECASTS and not acc.endswith('000055'):
            source = record(
                'R' + day.replace('-', ''),
                f'Verizon {form} filed {day}',
                'Historical financial schedules and the effect of changes in segment or expense presentation.',
            )
            if day in ('2009-11-02', '2016-07-29', '2018-05-01', '2019-08-08', '2010-12-29'):
                k = y - 1
                rows = doc[-1] if day == '2019-08-08' else doc[1]
                updated = (
                    annual(rows, k)
                    if day not in ('2019-08-08', '2010-12-29')
                    else {k - j: statement(rows, j, annual=True) for j in range(3)}
                )
                if day == '2010-12-29':
                    verify('60,325 | 49,298', '42,451 | 44,323')
                    updated[k]['groups'] = [
                        ['Wireless', 60325, 49298],
                        ['Wireline', 42451, 44323],
                        ['Corporate and eliminations', 5032, 3733],
                    ]
                vintage(updated)
            if day == '2010-09-10':
                verify('Total Revenues | 60,325', 'Total Operating Revenues | 42,451')
                value = statement(doc[1], 0)
                value['groups'] = [
                    ['Wireless', 60325, None],
                    ['Wireline', 42451, None],
                    ['Corporate and eliminations', 5032, None],
                ]
                vintage({2009: value})
            if day == '2011-01-21':
                rows = doc[-1]
                verify('Adjusted Earnings Per Share* | 0.60 | 0.60 | 0.56 | 0.50 | 0.55 | 0.57 | 0.55')
                value = statement(rows, 3, start=find(rows, 'Year to Date - As Adjusted'))
                assert value['diluted_eps'] == 1.72
                vintage({2009: value})
                for n in range(3):
                    by_q[f'Q{n + 1} FY2010']['restated'] = [
                        dict(**source, actual=statement(rows, 4 + n), year_ago=statement(rows, n))
                    ]
            if day == '2016-06-28':
                rows = doc[1]
                data = statement(rows, 1)
                lines = [
                    cells(s) for s in rows if s.startswith('Total Operating Revenues |') and len(cells(s)) == 9
                ]
                groups = []
                for name, line in zip(('Wireless', 'Wireline'), lines[1:]):
                    groups.append([name, sum(number(a) for a in line[4:8]), sum(number(a) for a in line[:4])])
                assert groups == [['Wireless', 91680, 87646], ['Wireline', 32094, 32793]]
                data['groups'] = groups + [['Corporate and eliminations', 7846, 6640]]
                vintage({2015: data})
            if day == '2019-06-18':
                verify('23,733 | 89,762', '8,007 | 31,534')
                ledger.setdefault('group_changes', []).append(
                    dict(
                        **source,
                        fy=2018,
                        groups=[
                            ['Consumer', 89762, 87054],
                            ['Business', 31534, 30913],
                            ['Corporate and eliminations', 9567, 8067],
                        ],
                    )
                )
        if day in DISTRIBUTIONS:
            effective, name, quote = DISTRIBUTIONS[day]
            verify(quote)
            source = record(
                'D' + str(y),
                f'{name} distribution',
                'Completion and regular-way trading. Existing common shares continue unchanged.',
            )
            ledger['distributions'].append(dict(**source, effective=effective, name=name, quote=quote, recasts=[]))
        if day in EVENTS and EVENTS[day][0] in text:
            quote, note = EVENTS[day]
            verify(quote)
            source = record(
                'E' + day.replace('-', ''),
                f'Verizon transaction or reorganization filed {day}',
                'Change in business perimeter, ownership or segment reporting.',
            )
            role = {
                '2013-09-03': 'pending',
                '2014-02-21': 'full ownership',
                '2014-12-08': 'until report',
                '2024-09-05': 'pending',
                '2026-06-29': 'until report',
            }.get(day, 'transaction')
            ledger['events'].append(dict(**source, quote=quote, note=note, scope=role))
        if day in GUIDES and GUIDES[day][1][0] in text:
            year, quotes, fields, note = GUIDES[day]
            verify(*quotes)
            source = record(
                'G' + day.replace('-', ''),
                f'Verizon FY{year} outlook filed {day}',
                'Issuer guidance and scope of the published target.',
            )
            ledger['guides'].append(dict(**source, fy=year, quotes=quotes, note=note, **fields))
            if day == '2011-01-27':
                vintage({2010: dict(adjusted_eps=2.08)})
        if day in RECASTS and role in ('release', 'event review'):
            name, key, years, quotes = RECASTS[day]
            verify(*quotes)
            recasts[name] = dict(source=key, published=published, fiscal_years=years, quotes=list(quotes))
    for yr, row in sorted(annual_history.items()):
        dates = [ledger['sources'][s]['published'] for s in row['sources']]
        assert 1997 <= yr <= 2006 and max(dates) <= ledger['start']
        ledger['calibration'].append(dict(published=max(dates), fy=yr, **row))
    declarations = dividend_table(root)
    with (root / 'dividends.rows.txt').open('w') as stream:
        for day, amount in declarations:
            stream.write(f'{day} | {amount:g}\n')
    for day, amount in declarations:
        checklist[str(root / 'dividends.rows.txt')].append(f'{day} | {amount:g}')
        sid = 'C' + day.replace('-', '')
        timing = {}
        if day in same_day:
            enters = day
            vid = 'V' + day.replace('-', '')
            ledger['sources'][vid] = same_day[day]
            acc = same_day[day]['url'].rsplit('/', 1)[-1].removesuffix('.txt')
            timing = dict(timing_source=vid, timing_quote=DIVIDEND_FILINGS[acc])
            accepted = f'declared {day}; the same-day 8-K was {same_day[day]["accepted"]}'
        else:
            enters = next(t for t in tdays if t > day)
            accepted = f'declared {day} with no time of day; enters the next trading session ({enters})'
        ledger['sources'][sid] = dict(
            published=enters,
            title='Verizon dividend declaration ' + day,
            url=DECLARATIONS,
            supports='Board declaration date and cash amount per share.',
            declared=day,
            accepted=accepted,
        )
        ledger['dividends'].append(
            dict(published=enters, source=sid, quarterly_dividend=amount, declared=day, **timing)
        )
    assert sorted(same_day) == ['2017-03-03', '2026-01-30'], same_day
    assert sorted(recasts) == ['Frontier', 'Idearc'], sorted(recasts)
    for item in ledger['distributions']:
        if item['name'] in recasts:
            assert recasts[item['name']]['source'] in ledger['sources'], item['name']
            item['recasts'].append(recasts[item['name']])
    first, second = DISTORTED['recast'], DISTORTED['release']
    ledger['distorted_years'] = [
        dict(
            fy=DISTORTED['fy'],
            published=second[0],
            source='Q4_2010',
            evidence=['R20110121', 'Q4_2010'],
            reported_eps=DISTORTED['reported_eps'],
            quarters=DISTORTED['quarters'],
            quotes={'R20110121': first[1], 'Q4_2010': second[1]},
            note=DISTORTED['note'],
        )
    ]
    for key, count in dict(
        prints=78,
        calibration=10,
        profiles=20,
        events=len(EVENTS),
        distributions=3,
        guides=len(GUIDES),
        dividends=77,
    ).items():
        assert len(ledger[key]) == count, (key, len(ledger[key]), count)
    for k, v in ledger.items():
        if isinstance(v, list):
            v.sort(key=lambda e: e['published'])
    assert checked == 59 * 2 * 6, checked
    args.out.write_text(as_json(ledger))
    (root / 'checklist.json').write_text(as_json(dict(checklist)))
    print('Checked quarterly cells', checked, '| Verbatim checklist', sum(map(len, checklist.values())))
    print({k: len(v) for k, v in ledger.items() if isinstance(v, (dict, list))})


if __name__ == '__main__':
    main()
