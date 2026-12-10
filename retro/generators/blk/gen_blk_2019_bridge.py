#!/usr/bin/env python3
"""Append BlackRock weekly inputs through the week before Q1 2019 earnings."""

import argparse
import copy
import json
from pathlib import Path

from gen_blk_0809 import Filing, RETRO, load_series, number
from gen_blk_1013 import TRANSCRIPT_ARCHIVE, append_filing_period
from gen_blk_1417 import add_dividend_exhibits

START = '2019-01-07'
END = '2019-04-12'
ANNUALS = {'2019-02-28': (2018, '0001564590-19-005479')}
EXHIBITS = (('20190116', '003'),)
FIRST_QUARTER_CALL = (
    f'{TRANSCRIPT_ARCHIVE}/4254752-blackrock-inc-s-blk-ceo-laurence-fink-on-q1-2019-results-earnings-call-transcript.txt'
)


def append_facts(base, filings, exhibits, days):
    facts = copy.deepcopy(base)
    for key in ('history_vintages', 'prints', 'dividends', 'earnings_calendar', 'tranches'):
        date_key = 'start' if key == 'tranches' else 'published'
        facts[key] = [row for row in facts[key] if row[date_key] < '2019-01-01']
    facts['sources'] = {key: obj for key, obj in facts['sources'].items() if obj['published'] < '2019-01-01'}
    facts['rows'] = {key: rows for key, rows in facts['rows'].items() if key in facts['sources']}
    facts['batch'] = '2008 through early 2019 reduced-data draft'
    facts['tranches'].append({
        'start': START, 'end': END,
        'release_calendar': 'Contemporaneous 8-K Exhibit 99.1 acceptance timestamp for Q4 2018.',
        'coverage': 'Ends before the April 16, 2019 Q1 earnings event. The archived exhibit dates the declaration '
                    'of the dividend, and the original FY2018 10-K dates the annual and quarter financial tables.',
        'first_excluded_earnings_call': {'date': '2019-04-16', 'time': '08:30 ET', 'url': FIRST_QUARTER_CALL},
    })

    fee_source = 'BLK-2018-11-09'
    fee_rows = facts['rows'][fee_source]
    fee_fields = ('advisory, administration and lending revenue', 'performance fees')
    components = [[number(value) for value in fee_rows[field].split(' | ')[1:5]] for field in fee_fields]
    fees_9m = [sum(pair) for pair in zip(*components)]
    append_filing_period(facts, filings, days, ANNUALS, {}, fee_source, fees_9m)
    add_dividend_exhibits(facts, exhibits, days, EXHIBITS)

    filing_date = '2019-02-28'
    _, accession = ANNUALS[filing_date]
    annual = Filing(filings, filing_date, days, '10k', accession)
    recast = annual.find(r'^The Company adopted Accounting Standards Update .*on a full retrospective basis')
    facts['rows'][annual.source]['ASC 606 annual recast'] = annual.lines[recast]

    exhibit = facts['sources']['BLK-8K-2019-01-16']
    facts['earnings_calendar'].append({
        'published': exhibit['published'], 'quarter': 'Q4 2018',
        'time': f'{exhibit["acceptance_time_et"]} ET', 'url': exhibit['url'],
        'archive_metadata': exhibit['archive_metadata'],
        'supports': 'Archived SEC acceptance time dates the release-week schedule.',
    })
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('filings', type=Path)
    parser.add_argument('exhibits', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = append_facts(json.loads(args.base_facts.read_text()), args.filings, args.exhibits, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
