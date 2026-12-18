#!/usr/bin/env python3
"""Recover the final two quarterly 10-Q availability windows of BlackRock's predecessor."""

import argparse
from bisect import bisect_right
import csv
import datetime as dt
from hashlib import sha256
import json
from pathlib import Path
import re

from gen_blk_0809 import load_series, number
from gen_blk_late_2024 import CATALOG
from gen_blk_modern import COMPANY_FACTS, EASTERN, OLD_ANNUALS, PREDECESSOR_DIGEST, archive_facts

ARCHIVE = 'https://github.com/shreya-b7/earnings-nlp/blob/566861047ea17d9d4f743fb60695b5bb606d5937/mda_texts.csv'
ARCHIVE_DIGEST = '2f0eacf7751793182c1ddf7b17cbb3f04d1505ab62aa99f0558eb6a9540dade1'
SUBMISSIONS = ('https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/'
               'data/release_v1/identity/source_submissions_new/CIK0001364742.json')
SUBMISSIONS_DIGEST = '86e7a9cef80695045c996c3df157bb31acface084c307d338538f2ad1d7ae68c'
QUARTERS = (
    (1, '2024-01-01', '2024-03-31', '0000950170-24-054148', '2024-05-07', 'march 31,',
     '2024-07-12', '2024-07-15', '0000950170-24-083381', '2024-07-15T10:44:03Z'),
    (2, '2024-04-01', '2024-06-30', '0000950170-24-091706', '2024-08-06', 'june 30,',
     '2024-10-10', '2024-10-11', '0000950170-24-114208', '2024-10-11T10:24:41Z'),
)
CELL = r'(?:\$ )?([\d,.]+)'
INCOME_ROWS = {
    'base': r'total investment advisory, administration fees and securities lending revenue',
    'performance': r'investment advisory performance fees',
    'revenue': r'total revenue',
    'expense': r'total expense',
    'op': r'operating income',
    'pretax': r'income before income taxes',
    'tax': r'income tax expense',
}


def read_verified(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    return raw


def cells(text, label, count):
    match, = re.finditer(r'(?<!\S)' + label + ' ' + ' '.join([CELL] * count), text)
    return tuple(number(value) for value in match.groups()), match[0]


def quarter_record(facts, row, archive, clock, days, quarter, begin, period, accession, month):
    assert row['doc_url'].split('/')[-2] == accession, row['doc_url']
    columns = 2 if quarter == 1 else 4
    statement = row['mda_text'].split('condensed consolidated statements of income (unaudited) three months ended ', 1)[1]
    statement = statement.split(' see accompanying notes to condensed consolidated financial statements.', 1)[0]
    header = f'{month} (in millions, except per share data) 2024 2023'
    if quarter == 2:
        header = f'six months ended {month} {month} (in millions, except per share data) 2024 2023 2024 2023'
    assert statement.startswith(header), header
    assert clock['reportDate'] == period and clock['form'] == '10-Q' and clock['accessionNumber'] == accession

    facts_pair, evidence = {}, {}
    for field, label in INCOME_ROWS.items():
        facts_pair[field], evidence[field] = cells(statement, label, columns)
    eps, shares = statement.split(' weighted-average common shares outstanding: ')
    facts_pair['eps'], evidence['eps'] = cells(eps, r'diluted', columns)
    facts_pair['shares'], evidence['shares'] = cells(shares, r'diluted', columns)
    facts_pair['assets'], evidence['assets'] = cells(row['mda_text'], r'assets under management \(end of period\)', columns)
    if quarter == 2:
        assert facts_pair['assets'][:2] == facts_pair['assets'][2:], period
    for rev, exp, op in zip(facts_pair['revenue'], facts_pair['expense'], facts_pair['op']):
        assert rev - exp == op, period

    source = f'BLK-predecessor-{period}-10q'
    filed = row['filing_date']
    accepted = dt.datetime.fromisoformat(clock['acceptanceDateTime']).astimezone(EASTERN)
    assert filed == accepted.date().isoformat() == clock['filingDate'], filed
    published = days[bisect_right(days, filed)]
    output = []
    for index, year in enumerate((2024, 2023)):
        record = {field: facts_pair[field][index] for field in ('revenue', 'expense', 'op', 'assets', 'eps')}
        for field in ('revenue', 'op', 'eps', 'shares', 'tax', 'pretax'):
            tagged = archive_facts(archive, field, f'{year}{begin[4:]}', f'{year}{period[4:]}', accession)
            actual = tagged['val'] / (1 if field == 'eps' else 1e6)
            stated = facts_pair[field][index]
            assert (round(actual, 1) if field == 'shares' else actual) == stated, (period, field, stated)
            if field == 'shares':
                record['shares'] = actual
        record['fee'] = facts_pair['base'][index] + facts_pair['performance'][index]
        output.append(record)
    facts['sources'][source] = dict(published=published, filing_date=filed, acceptance_time_et=accepted.strftime('%H:%M:%S'),
                                    title=f'BlackRock predecessor Q{quarter} 2024 Form 10-Q', url=ARCHIVE,
                                    original_filing=row['doc_url'], accession=accession,
                                    filing_clock_archive=SUBMISSIONS, comparison_archive=COMPANY_FACTS,
                                    supports='Original consolidated AUM and advisory and performance fees, with same-accession GAAP XBRL checks.')
    facts['rows'][source] = evidence
    return dict(published=published, source=source, fy=2024, q=quarter, quarter=f'Q{quarter} 2024', current=output[0], prior=output[1])


def add_revenue_baseline(facts, archive):
    source = 'BLK-predecessor-Q4-2023-comparative-revenue'
    nine_month_accession = '0000950170-23-059279'
    filed = facts['sources']['BLK-annual-2023-xbrl']['filing_date']
    published = facts['sources']['BLK-annual-2023-xbrl']['published']
    revenues, evidence = [], {}
    for year in (2023, 2022):
        annual = archive_facts(archive, 'revenue', f'{year}-01-01', f'{year}-12-31', OLD_ANNUALS[2023])
        nine_month = archive_facts(archive, 'revenue', f'{year}-01-01', f'{year}-09-30', nine_month_accession)
        assert nine_month['filed'] <= annual['filed'] == filed
        revenues.append({'revenue': (annual['val'] - nine_month['val']) / 1e6})
        evidence[str(year)] = dict(fiscal_year=annual, nine_months=nine_month, fourth_quarter_m=revenues[-1]['revenue'])
    facts['sources'][source] = dict(published=published, filing_date=filed, title='BlackRock Q4 2023 and Q4 2022 consolidated revenue',
                                    url=COMPANY_FACTS, supports='Derived fourth-quarter revenue only, reported full year less same-basis first nine months.')
    facts['rows'][source] = evidence
    return dict(published=published, source=source, fy=2023, q=4, quarter='Q4 2023', current=revenues[0], prior=revenues[1])


def extend(facts, documents, archive, submission_data, days):
    catalog = submission_data['filings']['recent']
    clocks = {entry['accessionNumber']: entry for entry in (dict(zip(catalog, values)) for values in zip(*catalog.values()))}
    extracts = {row['filing_date']: row for row in documents if row['ticker'] == 'BLK'}
    previous = add_revenue_baseline(facts, archive)
    for quarter, begin, period, accession, date, month, end, excluded, release_accession, release_time in QUARTERS:
        current = quarter_record(facts, extracts[date], archive, clocks[accession], days, quarter, begin, period, accession, month)
        facts['tranches'].append(dict(start=current['published'], end=end, quarterly_prints=[previous, current],
                                      coverage='From the trading session after the original predecessor 10-Q through the last close before the next quarterly earnings release.',
                                      first_excluded_release=dict(date=excluded, accession=release_accession, acceptance=release_time,
                                                                  url=SUBMISSIONS if quarter == 1 else CATALOG)))
        previous = current
    facts['tranches'].sort(key=lambda row: row['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('documents', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('submissions', type=Path)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    read_verified(args.documents, ARCHIVE_DIGEST)
    csv.field_size_limit(16 * 1024 * 1024)
    archive = json.loads(read_verified(args.companyfacts, PREDECESSOR_DIGEST))['facts']['us-gaap']
    submissions = json.loads(read_verified(args.submissions, SUBMISSIONS_DIGEST))
    with args.documents.open(newline='') as stream:
        result = extend(json.loads(args.base_facts.read_text()), csv.DictReader(stream), archive, submissions,
                        sorted(load_series('BLK')))
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
