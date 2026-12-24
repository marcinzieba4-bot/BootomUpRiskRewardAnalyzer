#!/usr/bin/env python3
"""Append BlackRock's 2018 archive-limited tranche.

Use the FY2017 10-K and three 2018 10-Qs filed in 2018. Their quarterly
comparatives reflect each filing's own accounting presentation. The 2017 10-K
remains the annual vintage throughout this tranche and the 2018 10-K was
filed in 2019. The pinned Q4 FY2017 8-K separately dates the dividend change.
"""

import argparse
import copy
import json
from pathlib import Path

from gen_blk_0809 import Filing, RETRO, load_series, number
from gen_blk_1013 import append_filing_period, call_calendar
from gen_blk_1417 import add_dividend_exhibits

START = '2018-01-01'
END = '2018-12-31'
ANNUALS = {'2018-02-28': (2017, '0001564590-18-003744')}
QUARTERLIES = {
    '2018-05-09': (2018, 1, '0001564590-18-012320'),
    '2018-08-08': (2018, 2, '0001564590-18-020313'),
    '2018-11-09': (2018, 3, '0001564590-18-028881'),
}
EXHIBITS = (('20180112', '004'),)
CALLS = (
    ('2018-01-12', '08:30 ET', '4137235-blackrocks-blk-ceo-laurence-fink-on-q4-2017-results-earnings-call-transcript.txt'),
    ('2018-04-12', '08:30 ET', '4162649-blackrocks-blk-ceo-laurence-fink-on-q1-2018-results-earnings-call-transcript.txt'),
    ('2018-07-16', '08:30 ET', '4187516-blackrock-inc-blk-ceo-laurence-d-fink-on-q2-2018-results-earnings-call-transcript.txt'),
    ('2018-10-16', '08:30 ET', '4211974-blackrock-inc-blk-ceo-laurence-fink-on-q3-2018-results-earnings-call-transcript.txt'),
)


def append_facts(base, paths, exhibits, days):
    facts = copy.deepcopy(base)
    for key in ('history_vintages', 'prints', 'dividends', 'earnings_calendar', 'tranches'):
        date_key = 'start' if key == 'tranches' else 'published'
        facts[key] = [record for record in facts[key] if record[date_key] < START]
    facts['sources'] = {key: obj for key, obj in facts['sources'].items() if obj['published'] < START}
    facts['rows'] = {key: rows for key, rows in facts['rows'].items() if key in facts['sources']}
    facts['batch'] = '2008-2018 reduced-data draft'
    facts['tranches'].append({
        'start': START, 'end': END, 'release_calendar': 'four contemporaneous earnings-call dates',
        'accounting_basis': 'FY2017 annual report is the annual vintage. Its adjusted EPS also removes LTIP and other tax items. '
                            'Each 2018 quarterly pair uses the ASC 606 comparative printed in its own report.',
    })
    facts['earnings_calendar'].extend(call_calendar(CALLS))
    fee_source = 'BLK-2017-11-08'
    fee_rows = facts['rows'][fee_source]
    fee_fields = ('advisory, administration and lending revenue', 'performance fees')
    components = [[number(value) for value in fee_rows[field].split(' | ')[1:5]]
                  for field in fee_fields]
    fees_9m = [sum(pair) for pair in zip(*components)]
    append_filing_period(facts, paths, days, ANNUALS, QUARTERLIES, fee_source, fees_9m)
    add_dividend_exhibits(facts, exhibits, days, EXHIBITS)

    annual_date = '2018-02-28'
    _, accession = ANNUALS[annual_date]
    annual = Filing(paths, annual_date, days, '10k', accession)
    net_income_table = annual.find(r'^Net income attributable to BlackRock, Inc\., GAAP basis \|')
    audit = facts['rows'][annual.source]
    for key, pattern in (
        ('GAAP and adjusted EPS reconciliation', r'^Diluted earnings per common share, as adjusted'),
        ('adjusted EPS LTIP adjustment', r'^PNC LTIP funding obligation, net of tax \|'),
        ('adjusted EPS other tax adjustment', r'^Other income tax matters \|'),
    ):
        audit[key] = annual.lines[annual.find(pattern, net_income_table, net_income_table + 22)]
    q1_date = '2018-05-09'
    _, _, accession = QUARTERLIES[q1_date]
    q1 = Filing(paths, q1_date, days, '10q', accession)
    adoption = q1.find(r'^The Company adopted ASU 2014-09 effective January 1, 2018 on a full retrospective basis')
    facts['rows'][q1.source]['ASC 606 basis'] = q1.lines[adoption]

    # The July call describes an anticipated increase. The November filing
    # explicitly prints the rate as declared and paid, so it dates this field.
    filing_date = '2018-11-09'
    _, _, accession = QUARTERLIES[filing_date]
    quarterly = Filing(paths, filing_date, days, '10q', accession)
    rate = quarterly.values('declared quarterly dividend', r'^Cash dividends declared and paid per share \|', 0, 170, 1)[0]
    if rate != facts['dividends'][-1]['quarterly']:
        facts['dividends'].append(dict(published=quarterly.published, source=quarterly.source, quarterly=rate))
        facts['rows'][quarterly.source].update(quarterly.rows)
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
