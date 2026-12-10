#!/usr/bin/env python3
"""Recover the BlackRock Q3 2026 earnings-release vintage from archived citations."""

import argparse
import csv
import datetime as dt
import io
import json
from pathlib import Path
import re

from gen_blk_0809 import RETRO
from gen_blk_late_2026 import checked_text, Q3_CROSS_CHECK, Q3_CROSS_CHECK_HASH

ACCESSION = '0001193125-26-420979'
RELEASE = '2026-10-14'
SOURCE_ID = 'BLK-recovered-release-2026-10-14'
COMPARATIVE_ID = 'BLK-modern-2025-10-14'
EXHIBIT = 'https://www.sec.gov/Archives/edgar/data/2012383/000119312526420979/blk-ex99_1.htm'
CHEN_URL = (
    'https://github.com/chenyan159/investment/blob/0ad92728e0c41713b1e919d9a6f5c95d0c7b2a4b/'
    '分析报告/公司情景投资决策/备份/BLK_2026-10-28T09_46_24-07_00-72d7c89d25/'
    'BLK_经营情景市场状态投资决策_2026-10-28.md'
)
CHEN_HASH = 'f38d45d0e1ebb525a5d6abe4c23784b1276d283dc43a2851fc066ef24c75996b'
CLOCK_URL = ('https://github.com/alexhubenthal/sec-8k-product-extraction/blob/'
             'e6d710e1174d0abe34531a95f791c9e1511ba82c/output/filings_processed.csv')
CLOCK_HASH = '497cc6a6ba1306a1360f4544ce4208034a7ac8667fc10f63ad02f883cd136d18'


def recover(facts, archives):
    review = checked_text(archives / 'Q3-2026-chen-corroboration.md', CHEN_HASH).splitlines()
    independent = checked_text(archives / 'Q3-2026-shao-corroboration.html', Q3_CROSS_CHECK_HASH).splitlines()
    catalog = checked_text(archives / 'Q3-2026-release-clock.csv', CLOCK_HASH)
    record, = (row for row in csv.DictReader(io.StringIO(catalog)) if row['accession'] == ACCESSION)
    accepted = dt.datetime.fromisoformat(record['filing_time'])
    assert (record['ticker'], record['filing_type'], record['filing_date']) == ('BLK', '8-K', RELEASE)
    assert '2.02' in record['items'].split(';') and accepted.isoformat() == '2026-10-14T06:39:21-04:00'
    assert f'SEC accession **{ACCESSION}**' in review[562] and RELEASE in review[562]
    assert review[599] == f'[S1]: {EXHIBIT}'
    assert 'BLK-3Q26-Earnings-Release.pdf' in independent[24]

    shares = float(re.search(r'三季度稀释加权股数含Subco为([\d.]+)百万', review[13])[1])
    revenue, base_fee = map(float, re.search(r'\| (\d+\.\d+)／(\d+\.\d+) \|', review[52]).groups())
    performance_fee = float(re.search(r'\| (\d+\.\d+)／', review[53])[1])
    operating_income = float(re.search(r'\| (\d+\.\d+)／', review[54])[1])
    assets = float(re.search(r'AUM原表([\d,]+)百万美元', independent[24])[1].replace(',', ''))
    eps = float(re.search(r'稀释EPS([\d.]+)美元。公司第', independent[43])[1])
    revenue, operating_income = round(revenue * 1000), round(operating_income * 1000)
    expense = revenue - operating_income
    assert sum(map(int, (x.replace(',', '') for x in re.findall(r'<td>−([\d,]+)</td>', independent[35])[:5]))) == expense
    assert f'${revenue:,}m' in independent[21] and f'${operating_income:,}m' in independent[22]
    prior, = (p['current'] for p in facts['prints']
              if (p['quarter'], p['source']) == ('Q3 2025', COMPARATIVE_ID))
    assert f'上年{int(prior["revenue"]):,}m' in independent[21]
    assert facts['sources'][COMPARATIVE_ID]['published'] < RELEASE

    source = {'published': RELEASE, 'filing_date': RELEASE, 'acceptance_time_et': accepted.strftime('%H:%M:%S'),
              'title': 'BlackRock Q3 2026 earnings exhibit rows recovered from dated transcriptions', 'url': CHEN_URL,
              'independent_release_transcription': Q3_CROSS_CHECK, 'archive_metadata': CLOCK_URL,
              'original_exhibit': EXHIBIT, 'comparative_archive': facts['sources'][COMPARATIVE_ID]['url'],
              'supports': 'Release-vintage GAAP revenue, expenses, operating profit, EPS and diluted shares including Subco, '
                          'exact AUM and advisory and performance fees. Q3 2025 comparison uses its original release.'}
    facts['sources'][SOURCE_ID] = source
    facts['rows'][SOURCE_ID] = {
        'accepted': f'{accepted.isoformat()} ({ACCESSION}, filing catalog row 117)',
        'current AUM and GAAP EPS': 'Exact AUM and independent release notes, HTML lines 25 and 44',
        'current diluted shares': 'Weighted-average diluted shares including Subco, release p3 and note 3, review line 14',
        'current revenue and fees': 'Release rows cited in review lines 53–55, revenue and operating income cross-check at HTML lines 22–23',
        'current expense': 'GAAP revenue less GAAP operating income, independently matched sum of issuer expense components at HTML line 36',
        'prior': 'Prior-period rows from BlackRock October 14 2025 Exhibit 99.1, retained on their original basis',
    }
    current = {'revenue': float(revenue), 'expense': float(expense), 'op': float(operating_income), 'eps': eps,
               'shares': shares, 'fee': float(round((base_fee + performance_fee) * 1000)), 'assets': assets, 'source': SOURCE_ID}
    facts['prints'] = [p for p in facts['prints'] if p['source'] != SOURCE_ID]
    facts['prints'].append({'published': RELEASE, 'source': SOURCE_ID, 'fy': 2026, 'q': 3, 'quarter': 'Q3 2026',
                            'current': current, 'prior': prior})
    facts['prints'].sort(key=lambda row: row['published'])
    facts['earnings_calendar'] = [row for row in facts['earnings_calendar'] if row['published'] != RELEASE]
    facts['earnings_calendar'].append({'published': RELEASE, 'quarter': 'Q3 2026', 'url': CHEN_URL,
                                       'time': f'{accepted:%H:%M:%S} ET', 'archive_metadata': CLOCK_URL,
                                       'supports': 'Archived premarket acceptance time dates the release-week schedule.'})
    facts['tranches'] = [row for row in facts['tranches'] if row['start'] != RELEASE]
    facts['tranches'].append({'start': RELEASE, 'end': '2026-10-30', 'includes_earnings_exhibits': True,
                              'recovered_earnings_rows': True,
                              'archive_citation_dates': ['2026-10-18', '2026-10-28'],
                              'coverage': 'From the Q3 issuer release to the last week before the November 10-Q vintage.'})
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    facts = recover(json.loads(args.base_facts.read_text()), args.archives)
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
