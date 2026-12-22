#!/usr/bin/env python3
"""Recover BlackRock Q4 FY2023 from an independently archived original earnings exhibit."""

import argparse
import copy
import json
from pathlib import Path
import re

from gen_blk_0809 import number
from gen_blk_2024_predecessor import read_verified
from gen_blk_modern import COMPANY_FACTS, PREDECESSOR_DIGEST, archive_facts


RELEASE = ('https://github.com/dholdaway/AI-Web-Scraper/blob/9d4bfeff24174d1776d2dafe28e134f316fef3a3/'
           'ollama_crawler/cve_results/CVE-2024-51304/secondary_content/blk_secondary.txt')
RELEASE_DIGEST = 'b79e189d7b30ec75a8ca9db4bf0457cf94c4555b9c9e2e8b578159605cca5118'
CALLS = ('https://github.com/Ngafney/garda-spring26/blob/c207d258165d9626cf027b34e41d6ebb62761430/'
         'amir/transcripts/blackrock')
RELEASE_DATE = '2024-01-12'
Q3_ACCESSION = '0000950170-23-059279'
TABLE = {
    'assets': ('AUM', 559, (561, 565, 569, 573)),
    'revenue': ('Revenue', 737, (739, 743, 747, 751)),
    'op': ('Operating income', 787, (789, 793, 797, 801)),
    'eps': ('Diluted EPS', 924, (926, 930, 934, 938)),
    'shares': ('Weighted-average diluted shares', 980, (982, 986, 990, 994)),
}


def extract_release(path):
    lines = [' '.join(line.split()) for line in read_verified(path, RELEASE_DIGEST).decode().splitlines()]
    assert [lines[i - 1] for i in (519, 522, 525, 531, 539, 542, 545, 548, 714)] == [
        'Q4', 'Q4', 'Full Year', 'Q4', '2023', '2022', '2023', '2022', 'GAAP basis:'
    ]
    assert 'New York, January 12, 2024' in lines[464]
    rows = {}
    evidence = {}
    for field, (label, anchor, positions) in TABLE.items():
        assert lines[anchor - 1] == label, (field, lines[anchor - 1])
        printed = [lines[i - 1] for i in positions]
        rows[field] = [number(value) for value in printed]
        evidence[field] = {'line': anchor, 'columns': list(positions), 'printed': printed}
    columns = [dict(zip(rows, column)) for column in zip(*rows.values())]
    for row in columns:
        row['expense'] = row['revenue'] - row['op']
    dividend = re.search(r'quarterly cash dividend to \$([\d.]+) per share approved by Board of Directors', lines[474])
    evidence['dividend'] = dividend[0]
    return columns, evidence, number(dividend[1])


def extend(facts, release, archive):
    (current, prior, annual, annual_prior), evidence, dividend = extract_release(release)
    source = 'BLK-FY2023-Q4-original-release-archive'
    facts['sources'][source] = dict(published=RELEASE_DATE, title='BlackRock original Q4 FY2023 Exhibit 99.1 summary',
                                    url=f'{RELEASE}#L462', call_archive=f'{CALLS}/2023/Q4/BLK_2024-01-12_Q4.txt',
                                    supports='Dated consolidated quarterly and full-year GAAP results, diluted shares, firmwide AUM, and dividend announcement.')
    facts['rows'][source] = evidence
    facts['dividends'].append(dict(published=RELEASE_DATE, source=source, quarterly=dividend))
    facts['dividends'].sort(key=lambda row: row['published'])

    prior_vintage, = [v for v in facts['history_vintages'] if v['year'] == 2022]
    audited_vintage, = [v for v in facts['history_vintages'] if v['year'] == 2023]
    for printed, filed in ((annual, audited_vintage['years']['2023']), (annual_prior, prior_vintage['years']['2022'])):
        assert all(printed[field] == filed[field] for field in ('assets', 'revenue', 'op', 'expense', 'eps'))
        assert printed['shares'] == round(filed['shares'], 1)
    history = copy.deepcopy(prior_vintage['years'])
    history['2023'] = dict(annual, source=source, shares_source=source)
    facts['history_vintages'].append(dict(published=RELEASE_DATE, source=source, year=2023, tax_rate=None, years=history))
    facts['history_vintages'].sort(key=lambda row: row['published'])

    q3, year_ago = [archive_facts(archive, 'revenue', f'{y}-07-01', f'{y}-09-30', Q3_ACCESSION)
                    for y in (2023, 2022)]
    assert q3['filed'] == year_ago['filed'] == '2023-11-06'
    q3_source = 'BLK-FY2023-Q3-original-revenue-comparison'
    q3_visible = '2023-11-07'
    facts['sources'][q3_source] = dict(published=q3_visible, accession=Q3_ACCESSION, filing_date=q3['filed'],
                                       title='BlackRock original Q3 FY2023 reported revenues', url=COMPANY_FACTS,
                                       supports='Consolidated current and year-ago revenue in the original Q3 filing.')
    facts['rows'][q3_source] = {'2023': q3, '2022': year_ago}
    prints = [dict(published=q3_visible, source=q3_source, quarter='Q3 2023', fy=2023, q=3,
                   current={'revenue': q3['val'] / 1e6}, prior={'revenue': year_ago['val'] / 1e6}),
              dict(published=RELEASE_DATE, source=source, quarter='Q4 2023', fy=2023, q=4, current=current, prior=prior)]
    facts['tranches'].append(dict(start='2024-01-16', end='2024-04-11', gaap_only=True,
                                  includes_earnings_exhibits=True, quarterly_prints=prints,
                                  coverage='First ISO week after the Q4 2023 release to the last close before Q1 2024 earnings.',
                                  first_excluded_earnings_call=dict(date='2024-04-12', time='08:30 ET',
                                                                   url=f'{CALLS}/2024/Q1/BLK_2024-04-12_Q1.txt')))
    facts['tranches'].sort(key=lambda row: row['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    archive = json.loads(read_verified(args.companyfacts, PREDECESSOR_DIGEST))['facts']['us-gaap']
    result = extend(json.loads(args.base_facts.read_text()), args.release, archive)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
