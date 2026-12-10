"""Extend provisional BAC facts with the four 2018 filing and earnings vintages."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from gen_bac_0809 import load_series
from gen_bac_1013 import extend_filings
from gen_bac_1417 import verify_quote

START = '2018-01-01'
END = '2018-12-31'
Q4_2017 = {
    'published': '2018-01-17', 'source': 'BAC8K20180117',
    'url': 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2018/005/BAC_0000070858_EX991_20180117_EX-99_excerpt.txt',
    'sha256': '33635172d8bd33ef6e80324a83677ce4d18d67cf9464ff6eebb2e9a10f4d8211',
    'row': 'Diluted earnings 1.56 1.49 0.20 0.46 0.39',
}
CALLS = {
    '2018-04-16': (1, 0.62, 'Bank of America reported net income of $6.9 billion, or $0.62 per diluted share'),
    '2018-07-16': (2, 0.63, 'Bank of America reported net income of $6.8 billion or $0.63 per diluted share'),
    '2018-10-15': (3, 0.66, 'Bank of America reported net income of $7.2 billion or $0.66 per diluted share'),
}


def add_earnings(facts, calendar, call_dir, exhibit, days):
    q4 = Q4_2017
    if hashlib.sha256(exhibit.read_bytes()).hexdigest() != q4['sha256']:
        raise ValueError('FY2017 exhibit does not match the pinned original excerpt')
    text = exhibit.read_text(encoding='utf-8')
    verify_quote(q4['row'], text, exhibit)
    verify_quote('Q4-17 Net Income of $2.4 Billion, EPS $0.20', text, exhibit)
    date, key = q4['published'], q4['source']
    facts['sources'][key] = {'published': date, 'title': 'BAC Form 8-K earnings exhibit of 2018-01-17', 'url': q4['url'],
                             'supports': 'Reported quarterly and annual EPS; accession 0000070858-18-000002; accepted 06:55:00 Eastern'}
    facts['release_evidence'].append({'fy': 2017, 'q': 4, 'quarter': 'Q4 FY17', 'eps': 0.20, 'annual_eps': 1.56,
                                     'source': key, 'source_kind': '8-K', 'published': date, 'filed': date, 'row': q4['row']})
    for date, (quarter, eps, quote) in CALLS.items():
        item = calendar[date]
        if date not in days or item['call_time_et'] >= '16:00':
            raise ValueError(f'Call date or hour needs a new cutoff rule for {date}')
        call_file = call_dir / f'{date}.txt'
        call = call_file.read_text(encoding='utf-8')
        verify_quote(item['transcript_header'], call, call_file)
        verify_quote(quote, call, call_file)
        key = 'BACCALL' + date.replace('-', '')
        facts['sources'][key] = {'published': date, 'title': f'BAC earnings call of {date}', 'url': item['pinned_source'],
                                 'supports': f"Reported diluted EPS in management remarks; call began {item['call_time_et']} Eastern"}
        facts['release_evidence'].append({'fy': 2018, 'q': quarter, 'quarter': f'Q{quarter} FY18', 'eps': eps, 'source': key,
                                         'source_kind': 'earnings call', 'published': date, 'filed': date, 'row': quote})


def add_filing_events(facts, mirror):
    q1_path = mirror / '10-Q' / '0000070858_2018-04-30.rows.txt'
    q1 = q1_path.read_text(encoding='utf-8')
    verify_quote('Effective January 1, 2018, the Corporation adopted the following new accounting standards on a prospective basis',
                 q1, q1_path)
    verify_quote('Effective January 1, 2018, the Corporation adopted the following new accounting standards on a retrospective basis',
                 q1, q1_path)
    q1_print = next(p for p in facts['prints'] if p['quarter'] == 'Q1 FY18')
    q1_print['note'] = ('This 10-Q reports prospective January 2018 adoptions including revenue recognition and hedge accounting, '
                        'and retrospective pension and cash-flow presentation changes; comparatives are as printed')

    q2_path = mirror / '10-Q' / '0000070858_2018-07-30.rows.txt'
    q2 = q2_path.read_text(encoding='utf-8')
    verify_quote('declared a quarterly common stock dividend of $0.15 per share', q2, q2_path)
    verify_quote('on June 28, 2018, the Board authorized the repurchase of approximately $20.6 billion in common stock', q2, q2_path)
    q2_print = next(p for p in facts['prints'] if p['quarter'] == 'Q2 FY18')
    q2_print['note'] = 'This 10-Q records the Board’s $20.6 billion CCAR-linked repurchase authorization, rather than actual repurchases'
    key = 'BAC10Q20180730'
    facts['dividends'].append({'published': facts['sources'][key]['published'], 'quarterly': 0.15, 'source': key,
                              'note': 'The archived 10-Q documents the Board’s declaration of $0.15 per common share.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'financial-rows', 'filing-manifest', 'call-calendar', 'call-dir', 'exhibit', 'mirror', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    a = parser.parse_args()
    facts = json.loads(a.base_facts.read_text(encoding='utf-8'))
    financials = json.loads(a.financial_rows.read_text(encoding='utf-8'))
    with a.filing_manifest.open(encoding='utf-8', newline='') as f:
        manifest = {r['filing_date']: r for r in csv.DictReader(f) if r['ticker'] == 'BAC'}
    with a.call_calendar.open(encoding='utf-8', newline='') as f:
        calendar = {r['call_date']: r for r in csv.DictReader(f) if r['ticker'] == 'BAC' and START <= r['call_date'] <= END}
    days = sorted(load_series('BAC'))
    extend_filings(facts, financials, manifest, days, fiscal_base='FY16', start=START, end=END, expected_filings=4)
    add_earnings(facts, calendar, a.call_dir, a.exhibit, days)
    add_filing_events(facts, a.mirror)
    a.output.write_text(json.dumps(facts, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC with one annual vintage, four quarterly tables, four dated earnings observations, and one dividend.')


if __name__ == '__main__':
    main()
