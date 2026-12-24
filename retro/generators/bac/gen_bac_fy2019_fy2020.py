"""Extend the BAC provisional model between the FY2019 and FY2020 year-end releases and the next prints."""

import argparse
from bisect import bisect_right
import csv
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from gen_bac_0809 import history, load_series, print_record
from gen_bac_1013 import baseline_columns
from gen_bac_1417 import verify_quote
from gen_bac_2021_2024 import INCOME_ROWS, read_values

FINANCE2 = 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842'
SEC_ARCHIVE = 'https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858'
FY2019 = 'BAC8K20200115'
FY2020 = 'BAC8K20210119'
EXHIBIT_PREFIX = FINANCE2 + '/data/8k_2020/004/BAC_0000070858_EX991_20200115_EX-99_'
ANCHORS = {
    '0000070858-19-000057': (2019, FY2019, '94c6ad826242fb113d4195c434f3d3ddc961f29f93627adac6703923b9a42392'),
    '0000070858-20-000071': (2020, FY2020, '1d9242d4b008e365b67a9455df6d6833a4245992337deb5d9cb773fc63a771e8'),
}


def verify_hash(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Original source hash mismatch for {path.name}')


def verify_early_exhibit(path, digest, timestamp, accession):
    verify_hash(path, digest)
    text = path.read_text(encoding='utf-8')
    verify_quote(f'"sec_accepted_date": "{timestamp}"', text, path)
    verify_quote(f'{accession}-index.htm', text, path)
    accepted = datetime.strptime(timestamp, '%Y%m%d%H%M%S')
    if accepted.hour >= 9:
        raise ValueError(f'Expected before-open acceptance in {path.name}')


def verify_next_releases(directory):
    calls = [
        ('2020-04-15', '8:30', 'e71830c1f784fc1b4418cf22e4515d1beb34f18c1556a63d51286c3eda1bd2e4'),
        ('2021-04-15', '9:00', '61a1e9fffae0335d012caebf8a5b06ca47f5fb274fc6273ad33976125b5f4ad5'),
    ]
    for day, time, digest in calls:
        path = directory / f'{day}-call.txt'
        verify_hash(path, digest)
        verify_quote(f'April 15, {day[:4]} {time} AM ET', path.read_text(encoding='utf-8'), path)


def extract_fy2019(path):
    verify_hash(path, 'd20c50fc171f7afbf29af09a53c55d7d3305ce527bf426e9738b71187d77d05a')
    text = ' '.join(path.read_text(encoding='utf-8').split())
    header = 'Bank of America Corporation and Subsidiaries Selected Financial Data (In millions, except per share data)'
    income = text.split(header, 1)[1].split('Summary Period-End Balance Sheet', 1)[0]
    columns = 'Year Ended Fourth Third Fourth December 31 Quarter Quarter Quarter Summary Income Statement 2019 2018 2019 2019 2018'
    if not income.startswith(' ' + columns):
        raise ValueError('Unexpected FY2019 exhibit statement header and column order')
    fields = {k: read_values(income, label, 5) for k, label in INCOME_ROWS.items()}
    fields['diluted_shares_thousands'] = [round(x * 1000) for x in fields['diluted_shares_thousands']]
    average = income.split('Summary Average Balance Sheet', 1)[1].split('Total earning assets', 1)[0]
    fields['loans'] = read_values(average, 'Total loans and leases', 5)
    quarterly = {k: {'values': v[-3:]} for k, v in fields.items()}
    npa = read_values(text, 'Total nonperforming loans, leases and foreclosed properties (3)', 3)
    cet1 = read_values(text, 'Common equity tier 1 capital ratio - Standardized approach', 3)
    quarterly.update(npa={'values': npa}, tier1_pct={'values': cet1})
    for rev, nii, non, prov, exp, pretax in zip(*(fields[k] for k in ('revenue', 'net_interest_income',
                                               'noninterest_income', 'provision', 'expense', 'pretax'))):
        if rev != nii + non or pretax != rev - prov - exp:
            raise ValueError('Unreconciled consolidated FY2019 GAAP statement')
    return {'quarterly': quarterly, 'annual': {k: {'values': v[:2]} for k, v in fields.items()}}


def add_fy2019(facts, directory):
    date = '2020-01-15'
    tables = extract_fy2019(directory / 'BAC-FY2019-excerpt.txt')
    filing = {'period_end': '2019-12-31', 'filed_date': date, 'published': date, 'id': FY2019, 'tables': tables}
    sources = facts['sources']
    sources[FY2019] = {'published': date, 'title': f'BAC Form 8-K Exhibit 99.1 of {date}',
                       'url': EXHIBIT_PREFIX + 'excerpt.txt', 'source_date_url': EXHIBIT_PREFIX + 'metadata.json',
                       'supports': 'Original preliminary consolidated GAAP operating, credit and capital tables; accession 0000070858-20-000003 accepted 06:46:08 Eastern'}
    prior = next(v for v in facts['history_vintages'] if v['fy_label'] == 'FY18')
    vintage = history([{'columns': baseline_columns(prior, sources)}], sources, filing)
    vintage['eps_excluded'] = {y: f'reported diluted EPS {v:+.2f}; nonpositive annual earnings are excluded'
                               for y, v in vintage['eps_normalized'].items() if v <= 0}
    vintage['eps_normalized'] = {y: v for y, v in vintage['eps_normalized'].items() if v > 0}
    del vintage['columns']
    facts['history_vintages'].append(vintage)
    p = print_record(filing, (0, 1, 2))
    p.update(source_kind='earnings exhibit', release_time='Original exhibit accepted 06:46:08 Eastern before the open',
             capital_label='Standardized common equity Tier 1 capital ratio',
             note='Operating measures and contemporaneous comparisons are from the original earnings exhibit; current-period figures are preliminary')
    facts['prints'].append(p)
    facts['release_evidence'].append({'fy': 2019, 'q': 4, 'quarter': p['quarter'], 'eps': p['eps_q'],
                                     'source': FY2019, 'source_kind': 'earnings exhibit',
                                     'published': date, 'release_date': date})
    facts['dividends'].append({'published': date, 'quarterly': p['quarterly_dividend_paid'], 'source': FY2019,
                              'note': 'The exhibit reports USD 0.18 paid per common share in Q4 FY19, annualized'})


def add_prior_revenue(facts, directory, days):
    with (directory / 'filings.tsv').open(encoding='utf-8', newline='') as f:
        index = {r['accn']: r for r in csv.DictReader(f, delimiter='\t')}
    by_release = facts.setdefault('preceding_revenue', {})
    for accn, (year, current_source, digest) in ANCHORS.items():
        filing = index[accn]
        accepted = datetime.fromisoformat(filing['acceptedAt']).astimezone(ZoneInfo('America/New_York'))
        date = filing['filed']
        if (filing['form'], filing['reportDate']) != ('10-Q', f'{year}-09-30') or accepted.date().isoformat() != date or accepted.hour < 16:
            raise ValueError(f'Unexpected archived filing date, period or time for {accn}')
        effective = days[bisect_right(days, date)]
        path = directory / (accn + '.tsv.gz')
        verify_hash(path, digest)
        with gzip.open(path, 'rt', encoding='utf-8', newline='') as f:
            observations = list(csv.DictReader(f, delimiter='\t'))
        fiscal = {}
        for y in (year, year - 1):
            matches = [int(r['val']) for r in observations if (r['taxonomy'], r['concept'], r['unit'], r['start'], r['end'])
                       == ('us-gaap', 'Revenues', 'USD', f'{y}-07-01', f'{y}-09-30')]
            amount, = matches
            if amount <= 0 or amount % 1_000_000:
                raise ValueError(f'Unexpected revenue unit or precision for {accn}')
            fiscal[y] = amount // 1_000_000
        current = next(p for p in facts['prints'] if p['source'] == current_source)
        if effective > current['published'] or fiscal[year] != current['raw']['revenue_prev_q_m']:
            raise ValueError(f'Unreconciled preceding-quarter revenue for {accn}')
        key = 'BAC10Q' + date.replace('-', '') + 'REV'
        facts['sources'][key] = {'published': effective, 'title': f'BAC Form 10-Q exact revenue facts filed {date}',
                                 'url': f'{SEC_ARCHIVE}/{year}/{path.name}', 'source_date_url': SEC_ARCHIVE + '/filings.tsv',
                                 'supports': f'Preceding-quarter GAAP revenue and same-filing year-ago revenue only; accession {accn}'}
        by_release[current_source] = {'published': effective, 'source': key, 'quarter': f'Q3 FY{year % 100:02d}',
                                      'revenue_m': fiscal[year], 'revenue_prior_m': fiscal[year - 1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'sources', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    facts = json.loads(args.base_facts.read_text(encoding='utf-8'))
    if facts.get('provisional_ranges') != [['2008-01-01', '2019-04-26'], ['2021-04-16', '2024-12-31']]:
        raise ValueError('Expected the frozen BAC fact sheet through the 2021–2024 tranche')
    verify_early_exhibit(args.sources / '20200115-metadata.json',
                         'ea9bda2f8ab75f5692ea91d751130a06b8d28a299e77433678d5bba13b4929e3',
                         '20200115064608', '0000070858-20-000003')
    verify_early_exhibit(args.sources / '20210119-metadata.json',
                         '54bcefa71d82acb3ed0ef213f8c638249d20e85d6b4a36d0afe0335ee2dfa654',
                         '20210119064543', '0000070858-21-000004')
    verify_next_releases(args.sources)
    days = sorted(load_series('BAC'))
    add_fy2019(facts, args.sources)
    add_prior_revenue(facts, args.sources, days)
    for name in ('history_vintages', 'prints', 'release_evidence', 'dividends'):
        facts[name].sort(key=lambda row: row['published'])
    facts['provisional_ranges'][1:1] = [['2020-01-15', '2020-04-14'], ['2021-01-20', '2021-04-14']]
    args.output.write_text(json.dumps(facts, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC with one original FY2019 operating and annual table and two exact Q3 revenue anchors.')


if __name__ == '__main__':
    main()
