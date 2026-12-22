#!/usr/bin/env python3
"""Recover the filing-gated portion of the BlackRock FY2019 fourth-quarter window."""

import argparse
import json
from pathlib import Path
import re

from gen_blk_0809 import number
from gen_blk_2024_predecessor import cells, read_verified
from gen_blk_modern import COMPANY_FACTS, OLD_ANNUALS, PREDECESSOR_DIGEST, archive_facts

CORPUS = 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data'
RELEASE = f'{CORPUS}/8k_2020/003/BLK_0001364742_EX991_20200115_EX-99'
PNC = f'{CORPUS}/10k_data/10k_2022/004/PNC_0000713676_EX991_20191231_EX-99'
RELEASE_DIGEST = 'f5ed17233106b3476b7b536e5e30fc783f1614a98d5b39b05c0746601bd66804'
PNC_DIGEST = '5bd4759bf0c23291600e69256d7859f74860a752931c2838c3842ca20db6dadb'
CALL = ('https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/'
        '92bede825857fd49d78f740b00241d301004a8b1/article/4338041-blackrock-inc-blk-ceo-larry-fink-on-q1-2020-results-earnings-call-transcript.txt')
START = '2020-03-02'
END = '2020-04-15'
NINE_MONTH_ACCESSION = '0001564590-19-042157'


def tagged_quarter(archive, field, year, quarter, accession):
    begin, end = ('-07-01', '-09-30') if quarter == 3 else ('-10-01', '-12-31')
    return archive_facts(archive, field, f'{year}{begin}', f'{year}{end}', accession)


def quarter_rows(facts, financials, archive):
    table = re.search(r'28\. Selected Quarterly Financial Data \(unaudited\) .*?2019 1st Quarter.*?(?=29\. Subsequent Events)',
                      financials, flags=re.S)[0]
    table, _ = table.split(' (1) The first quarter of 2019', 1)
    current, prior = table.split(' 2018 Revenue ', 1)
    prior = f'Revenue {prior}'
    source = 'BLK-FY2019-quarterly-note'
    facts['sources'][source] = dict(published=START, filing_date='2020-03-02', acceptance_time_et='19:05:36',
                                    accepted_date='2020-02-28', accession='0000713676-20-000042',
                                    title='Original BlackRock FY2019 consolidated statements attached to the PNC Form 10-K',
                                    url=f'{PNC}_excerpt.txt#L87', filing_clock_archive=f'{PNC}_metadata.json',
                                    xbrl_archive=COMPANY_FACTS, supports='Selected quarterly financial data and subsequent events from BlackRock’s own statements.')
    evidence = {}
    output = []
    for year, column in ((2019, current), (2018, prior)):
        record = {}
        for field, label in (('revenue', 'Revenue'), ('op', 'Operating income'), ('eps', r'Diluted(?= \$)'), ('shares', r'Diluted(?= \d)')):
            # The label patterns for diluted EPS and shares distinguish their original unit markers.
            values, matched = cells(column, label, 4)
            if field == 'revenue':
                prior_quarter = tagged_quarter(archive, field, year, 3, NINE_MONTH_ACCESSION)
                assert prior_quarter['val'] / 1e6 == values[2], year
                annual = archive_facts(archive, field, f'{year}-01-01', f'{year}-12-31', OLD_ANNUALS[2019])
                nine_month = archive_facts(archive, field, f'{year}-01-01', f'{year}-09-30', NINE_MONTH_ACCESSION)
                assert (annual['val'] - nine_month['val']) / 1e6 == values[3], year
            else:
                tagged = tagged_quarter(archive, field, year, 4, OLD_ANNUALS[2019])
                assert tagged['val'] / (1e6 if field == 'op' else 1) == values[3], (year, field)
            record[field] = values[3] / (1e6 if field == 'shares' else 1)
            evidence[f'{year} {field}'] = matched
        record['expense'] = record['revenue'] - record['op']
        output.append(record)
    facts['rows'][source] = evidence
    return source, output


def fee_history(facts, release):
    annual = facts['rows']['BLK-2019-02-28']
    nine_month = facts['rows']['BLK-2018-11-09']
    base_row = 'advisory, administration and lending revenue'
    performance_row = 'performance fees'
    base = number(annual[base_row].split(' | ')[1]) - number(nine_month[base_row].split(' | ')[3])
    performance = number(annual[performance_row].split(' | ')[1]) - number(nine_month[performance_row].split(' | ')[3])
    base_change = re.search(r'Investment advisory, administration fees and securities lending revenue increased \$([\d,]+) million from the fourth quarter of 2018', release)
    performance_change = re.search(r'Performance fees increased \$([\d,]+) million from the fourth quarter of 2018', release)
    source = 'BLK-2020-01-15-exact-fee-changes'
    facts['sources'][source] = dict(published='2020-01-15', filing_date='2020-01-15', acceptance_time_et='10:13:54',
                                    accession='0001564590-20-001144', title='BlackRock original Q4 FY2019 Exhibit 99.1',
                                    url=f'{RELEASE}_excerpt.txt#L165', filing_clock_archive=f'{RELEASE}_metadata.json',
                                    base_year_annual=facts['sources']['BLK-2019-02-28']['url'],
                                    base_year_nine_month=facts['sources']['BLK-2018-11-09']['url'],
                                    supports='Exact year-over-year base and performance fee changes applied to the reported prior fiscal year less reported nine-month baseline.')
    facts['rows'][source] = dict(advisory_change=base_change[0], performance_change=performance_change[0],
                                 advisory_fy18_q4_m=base, performance_fy18_q4_m=performance,
                                 advisory_fy19_q4_m=base + number(base_change[1]),
                                 performance_fy19_q4_m=performance + number(performance_change[1]))
    return source, base + performance + number(base_change[1]) + number(performance_change[1]), base + performance


def extend(facts, release, financials, archive):
    annual, = [vintage for vintage in facts['history_vintages'] if vintage['year'] == 2019]
    assert annual['published'] == START
    baseline, = [row['current'] for row in facts['prints'] if row['quarter'] == 'Q4 2018']
    source, (current, prior) = quarter_rows(facts, financials, archive)
    for field in ('revenue', 'expense', 'op', 'eps', 'shares'):
        assert prior[field] == baseline[field], field
    fee_source, current['fee'], prior['fee'] = fee_history(facts, release)
    assert prior['fee'] == baseline['fee']
    current['fee_source'] = fee_source
    current['assets'] = annual['years']['2019']['assets']
    prior['assets'] = baseline['assets']
    dividend = re.search(r'On January 29, 2020, the Board of Directors approved BlackRock’s quarterly dividend of \$([\d.]+) per share', financials)
    facts['rows'][source]['dividend'] = dividend[0]
    facts['dividends'].append(dict(published=START, source=source, quarterly=number(dividend[1])))
    facts['dividends'].sort(key=lambda row: row['published'])

    q3 = [tagged_quarter(archive, 'revenue', year, 3, NINE_MONTH_ACCESSION) for year in (2019, 2018)]
    q3_source = 'BLK-FY2019-Q3-revenue-comparison'
    facts['sources'][q3_source] = dict(published='2019-11-11', filing_date=q3[0]['filed'], accession=NINE_MONTH_ACCESSION,
                                       title='BlackRock Q3 2019 original consolidated revenue and comparative', url=COMPANY_FACTS,
                                       supports='Direct as-filed Q3 2019 and Q3 2018 consolidated revenue in the same original Q3 2019 filing.')
    facts['rows'][q3_source] = {str(year): record for year, record in zip((2019, 2018), q3)}
    previous, comparative = [{'revenue': row['val'] / 1e6} for row in q3]
    prints = [dict(published='2019-11-11', source=q3_source, fy=2019, q=3, quarter='Q3 2019', current=previous, prior=comparative),
              dict(published=START, source=source, fy=2019, q=4, quarter='Q4 2019', current=current, prior=prior)]
    facts['tranches'].append(dict(start=START, end=END, quarterly_prints=prints,
                                  coverage='From the verified FY2019 original filings to the last close before the Q1 2020 earnings call.',
                                  first_excluded_earnings_call=dict(date='2020-04-16', time='07:30 ET', url=CALL)))
    facts['tranches'].sort(key=lambda row: row['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('financials', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    release = read_verified(args.release, RELEASE_DIGEST).decode()
    financials = read_verified(args.financials, PNC_DIGEST).decode()
    archive = json.loads(read_verified(args.companyfacts, PREDECESSOR_DIGEST))['facts']['us-gaap']
    result = extend(json.loads(args.base_facts.read_text()), release, financials, archive)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
