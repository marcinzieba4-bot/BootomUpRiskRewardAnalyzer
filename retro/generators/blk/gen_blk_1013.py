#!/usr/bin/env python3
"""Append BlackRock's 2010–2013 archive-limited tranche to the dated fact sheet.

Input rows are 10-K/10-Q copies from the pinned archive in gen_blk_0809.py.
Only filings received by the end of 2013 enter this tranche. Preserve earlier
facts exactly. The 10-K can first update overlapping annual records on its own
conservative publication date. All fees are as filed, including securities
lending where reported.
"""

import argparse
import copy
import json
from pathlib import Path
import re

from gen_blk_0809 import Filing, RETRO, load_series, number, release_calendar

START = '2010-01-01'
ANNUALS = {
    '2010-03-10': (2009, '0001193125-10-052764'),
    '2011-02-28': (2010, '0001193125-11-050218'),
    '2012-02-28': (2011, '0001193125-12-085869'),
    '2013-03-01': (2012, '0001193125-13-084957'),
}
QUARTERLIES = {
    '2010-05-10': (2010, 1, '0001193125-10-114324'),
    '2010-08-06': (2010, 2, '0001193125-10-181206'),
    '2010-11-08': (2010, 3, '0001193125-10-250991'),
    '2011-05-09': (2011, 1, '0001193125-11-132329'),
    '2011-08-08': (2011, 2, '0001193125-11-214280'),
    '2011-11-09': (2011, 3, '0001193125-11-302591'),
    '2012-05-09': (2012, 1, '0001193125-12-221839'),
    '2012-08-08': (2012, 2, '0001193125-12-343728'),
    '2012-11-08': (2012, 3, '0001193125-12-460708'),
    '2013-05-09': (2013, 1, '0001193125-13-210506'),
    '2013-08-08': (2013, 2, '0001193125-13-326890'),
    '2013-11-08': (2013, 3, '0001193125-13-434891'),
}
FEES = r'^(?:Total )?Investment advisory, administration fees and securities lending revenue \|'
DIVIDEND = r'Board of Directors approved .*quarterly dividend (?:to|of) \$([0-9.]+)'
RELEASES = (
    ('2010-01-27', 'Q4 2009', '06:00 UTC (archive label)', '105240+27-Jan-2010'),
    ('2010-04-26', 'Q1 2010', '07:00 UTC (archive label)', '99690+26-Apr-2010'),
)

TRANSCRIPT_ARCHIVE = (
    'https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/'
    'blob/92bede825857fd49d78f740b00241d301004a8b1/article'
)
CALLS = (
    ('2010-07-21', '09:00 ET', '215825-blackrock-inc-q2-2010-earnings-call-transcript.txt'),
    ('2010-10-20', '09:00 ET', '231191-blackrock-inc-management-discusses-q3-2010-earnings-call-transcript.txt'),
    ('2011-01-25', '09:00 ET', '248506-blackrocks-ceo-discusses-q4-2010-results-earnings-call-transcript.txt'),
    ('2011-04-21', '09:00 ET', '264850-blackrocks-ceo-discusses-q1-2011-results-earnings-call-transcript.txt'),
    ('2011-07-20', '09:00 ET', '280521-blackrocks-ceo-discusses-q2-2011-results-earnings-call-transcript.txt'),
    ('2011-10-19', '09:00 ET', '300603-blackrocks-ceo-discusses-q3-2011-results-earnings-call-transcript.txt'),
    ('2012-01-19', '09:00 ET', '320671-blackrocks-ceo-discusses-q4-2011-results-earnings-call-transcript.txt'),
    ('2012-04-18', '09:00 ET', '507881-blackrocks-ceo-discusses-q1-2012-results-earnings-call-transcript.txt'),
    ('2012-07-18', '09:00 ET', '730571-blackrock-management-discusses-q2-2012-results-earnings-call-transcript.txt'),
    ('2012-10-17', '09:00 ET', '930241-blackrock-management-discusses-q3-2012-results-earnings-call-transcript.txt'),
    ('2013-01-17', '09:00 ET', '1118491-blackrock-management-discusses-q4-2012-results-earnings-call-transcript.txt'),
    ('2013-04-16', '08:30 ET', '1345931-blackrock-management-discusses-q1-2013-results-earnings-call-transcript.txt'),
    ('2013-07-18', '09:00 ET', '1556832-blackrock-inc-blk-ceo-discusses-q2-2013-results-earnings-call-transcript.txt'),
    ('2013-10-16', '08:30 ET', '1748542-blackrock-management-discusses-q3-2013-results-earnings-call-transcript.txt'),
)


def call_calendar(calls):
    events = []
    for date, time, filename in calls:
        quarter, year = re.search(r'q([1-4])-(20[0-9]{2})', filename).groups()
        events.append({'published': date, 'quarter': f'Q{quarter} {year}', 'time': time,
                       'url': f'{TRANSCRIPT_ARCHIVE}/{filename}',
                       'supports': 'Earnings-call time for the weekly schedule. First-public release time remains unverified.'})
    return events



def combined_fees(filing, start, stop, count):
    base = filing.values('advisory, administration and lending revenue', FEES, start, stop, count)
    performance = filing.values('performance fees', r'^Investment advisory performance fees \|', start, stop, count)
    return [a + b for a, b in zip(base, performance)]


def annual_report(filing, year):
    cover = filing.find(rf'^For the fiscal year ended December 31, {year}', stop=20)
    filing.rows['fiscal period'] = filing.lines[cover]
    selected = filing.find(r'^Item 6\. (?:\| )?SELECTED FINANCIAL DATA$')
    count = 5
    revenue = filing.values('annual revenue', r'^Total revenue \|', selected, selected + 32, count)
    expenses = filing.values('annual operating expenses', r'^Total expenses? \|', selected, selected + 32, count)
    op = filing.values('annual operating income', r'^Operating income \|', selected, selected + 32, count)
    eps = filing.values('annual diluted EPS', r'^Diluted earnings \|', selected, selected + 32, count)
    assets_table = filing.find(r'^Assets under management:', selected, selected + 75)
    assets = filing.values('annual AUM', r'^Total \|', assets_table, assets_table + 32, count)
    pretax = filing.values('annual pre-tax income', r'^Income before income taxes \|', selected, selected + 28, 1)[0]
    tax = filing.values('annual income tax expense', r'^Income tax expense(?:\(\d+\))? \|', selected, selected + 28, 1)[0]
    shares = filing.values('annual weighted diluted shares', r'^Diluted weighted[- ]average common shares outstanding',
                           assets_table, assets_table + 100, 3)
    statements = filing.find(r'^Consolidated Statements of Income$', selected)
    fees = combined_fees(filing, statements, statements + 75, 3)
    result = {}
    for i, fy in enumerate(range(year, year - count, -1)):
        row = dict(revenue=revenue[i], expense=expenses[i], op=op[i], eps=eps[i], assets=assets[i], source=filing.source)
        if i < len(fees):
            row['fee'] = fees[i]
        if i < len(shares):
            row.update(shares=shares[i] / 1e6, shares_source=filing.source)
        result[str(fy)] = row
    return result, tax / pretax


def quarter_record(filing, year, quarter):
    quarter_end = ('March 31', 'June 30', 'September 30')[quarter - 1]
    cover = filing.find(rf'^For the quarterly period ended {quarter_end}, {year}$', stop=15)
    filing.rows['fiscal period'] = filing.lines[cover]
    start = filing.find(r'^Total revenue \|')
    count = 2 if quarter == 1 else 4
    revenue = filing.values('quarterly revenue', r'^Total revenue \|', start, start + 1, count)
    expenses = filing.values('quarterly operating expenses', r'^Total expenses? \|', start, start + 22, count)
    op = filing.values('quarterly operating income', r'^Operating income \|', start, start + 25, count)
    shares_header = filing.find(r'^Weighted-average (?:common )?shares outstanding', start, start + 55)
    eps = filing.values('quarterly diluted EPS', r'^Diluted \|', start, shares_header, count)
    shares = filing.values('quarterly weighted diluted shares', r'^Diluted \|', shares_header, shares_header + 7, count)
    assets = filing.values('quarterly AUM', r'^Assets under management(?: \(end of period\))? \| \$?[\d,]+ \|',
                           shares_header, None, 2)
    fees = combined_fees(filing, start - 22, start, count)
    records = [dict(revenue=revenue[i], expense=expenses[i], op=op[i], fee=fees[i], eps=eps[i],
                    shares=shares[i] / 1e6, assets=assets[i], source=filing.source) for i in range(2)]
    return records, fees


def fourth_quarter(filing, year, annual, fees_9m, fee_source):
    start = filing.find(r'^[0-9]+\.\s+Selected Quarterly Financial Data')
    result = []
    for i, fy in enumerate((year, year - 1)):
        start = filing.find(rf'\b{fy}(?:\(\d+\))?(?:\s*\| 1st Quarter\b|$)', start, start + 35)
        revenue = filing.values(f'Q4 FY{fy} revenue', r'^Revenue \|', start, start + 7, 4)[-1]
        op = filing.values(f'Q4 FY{fy} operating income', r'^Operating income \|', start, start + 7, 4)[-1]
        shares_header = filing.find(r'^Weighted-average common shares outstanding:', start, start + 16)
        eps = filing.values(f'Q4 FY{fy} diluted EPS', r'^Diluted \|', start, shares_header, 4)[-1]
        shares = filing.values(f'Q4 FY{fy} weighted diluted shares', r'^Diluted \|', shares_header, shares_header + 6, 4)[-1]
        year_record = annual[str(fy)]
        fee = year_record['fee'] - fees_9m[i + 2]
        result.append(dict(revenue=revenue, expense=revenue-op, op=op, fee=fee, eps=eps,
                           shares=shares/1e6, assets=year_record['assets'], source=filing.source, fee_source=fee_source))
    return result


def append_facts(base, paths, days):
    facts = copy.deepcopy(base)
    for key in ('history_vintages', 'prints', 'dividends', 'earnings_calendar'):
        facts[key] = [record for record in facts[key] if record['published'] < START]
    facts['sources'] = {key: obj for key, obj in facts['sources'].items() if obj['published'] < START}
    facts['rows'] = {key: rows for key, rows in facts['rows'].items() if key in facts['sources']}
    facts['batch'] = '2008-2013 reduced-data draft'
    facts['earnings_calendar'].extend(release_calendar(RELEASES) + call_calendar(CALLS))
    facts['tranches'] = [
        {'start': '2008-01-04', 'end': '2009-12-31', 'release_calendar': 'verified Business Wire release metadata'},
        {'start': '2010-01-04', 'end': '2013-12-31', 'release_calendar': 'two verified Business Wire timestamps and fourteen contemporaneous earnings-call dates'},
    ]
    fee_source = 'BLK-2009-11-06'
    fees_9m = [number(value) for value in facts['rows'][fee_source]['quarterly advisory fees'].split(' | ')[1:5]]
    return append_filing_period(facts, paths, days, ANNUALS, QUARTERLIES, fee_source, fees_9m)


def append_filing_period(facts, paths, days, annuals, quarterlies, fee_source, fees_9m):
    """Append dated 10-K/10-Q extracts to an already prepared fact sheet."""
    years = copy.deepcopy(facts['history_vintages'][-1]['years'])
    for date in sorted(set(annuals) | set(quarterlies)):
        if date in annuals:
            year, accession = annuals[date]
            filing = Filing(paths, date, days, '10k', accession)
            annual, tax = annual_report(filing, year)
            for fy, financials in annual.items():
                years[fy] = {**years.get(fy, {}), **financials}
            facts['history_vintages'].append(dict(published=filing.published, source=filing.source, year=year, tax_rate=tax,
                                                  years=copy.deepcopy(years)))
            q = 4
            quarterly = fourth_quarter(filing, year, annual, fees_9m, fee_source)
            dividend_line = filing.lines[filing.find(DIVIDEND)]
            quarterly_dividend = number(re.search(DIVIDEND, dividend_line, re.I)[1])
            filing.rows['declared quarterly dividend'] = dividend_line
            if facts['dividends'][-1]['quarterly'] != quarterly_dividend:
                facts['dividends'].append(dict(published=filing.published, source=filing.source, quarterly=quarterly_dividend))
        else:
            year, q, accession = quarterlies[date]
            filing = Filing(paths, date, days, '10q', accession)
            quarterly, fees = quarter_record(filing, year, q)
            if q == 3:
                fee_source, fees_9m = filing.source, fees
        current, prior = quarterly
        facts['prints'].append(dict(published=filing.published, source=filing.source, fy=year, q=q,
                                    quarter=f'Q{q} {year}', current=current, prior=prior))
        facts['sources'][filing.source] = filing.metadata
        facts['rows'][filing.source] = filing.rows
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('filings', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = append_facts(json.loads(args.base_facts.read_text()), args.filings, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
