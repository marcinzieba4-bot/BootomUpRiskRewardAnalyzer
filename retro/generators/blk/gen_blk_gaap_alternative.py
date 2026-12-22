#!/usr/bin/env python3
"""Append BlackRock's archived Q1–Q3 filing cohorts for 2019–2023."""

import argparse
import json
from pathlib import Path


SOURCE_FILE = Path(__file__).with_name('BLK_gaap_quarter_sources.json')
YAHOO = 'https://finance.yahoo.com/quote/BLK/history/'
UNITS = {'revenue': 1e6, 'expense': 1e6, 'op': 1e6, 'eps': 1, 'shares': 1e6}


def archive_current(rows, accn, filed, source):
    assert set(rows) == set(UNITS)
    assert all(row['accn'] == accn and row['filed'] == filed for row in rows.values())
    current = {name: rows[name]['val'] / divisor for name, divisor in UNITS.items()}
    assert abs(current['revenue'] - current['expense'] - current['op']) < 1e-8
    return {'source': source, **current}


def extend(facts, ledger):
    archive = ledger['companyfacts_source']
    assert len(ledger['tranches']) == 15 and ledger['eligible_week_count'] == 155
    for data in ledger['tranches']:
        year, q = (int(value) for value in data['quarter'].split('Q'))
        start, end = data['eligible_from'], data['eligible_until']
        assert all(end < span['start'] or start > span['end'] for span in facts['tranches'])
        dates = data['eligible_friday_or_exchange_week_end']
        assert start <= dates[0] <= dates[-1] <= end < data['next_earnings_release']['call_or_accepted_date']
        source = f'BLK-GAAP-{data["quarter"]}'
        facts['sources'][source] = dict(published=start, filing_date=data['filed'], accession=data['accn'],
                                        title=f'BlackRock Q{q} {year} original Form 10-Q GAAP items', url=archive,
                                        supports='Original accession-tagged consolidated quarterly revenue, operating expense and income, diluted EPS and weighted-average diluted shares.')
        facts['rows'][source] = {key: data[key] for key in ('current', 'prior')}
        current, prior = [archive_current(data[key], data['accn'], data['filed'], source) for key in ('current', 'prior')]
        assert data['quarter_fee'] is None
        latest = dict(published=start, source=source, fy=year, q=q, quarter=f'Q{q} {year}', current=current, prior=prior)
        if aum := data['known_aum']:
            aum_source = f'{source}-AUM'
            facts['sources'][aum_source] = dict(published=start, filing_date=data['filed'], accession=data['accn'],
                                                title=f'BlackRock Q{q} {year} Form 10-Q executive summary', url=aum['source'],
                                                supports='Original quarterly filing image preserves consolidated current and comparative end-of-period AUM.')
            facts['rows'][aum_source] = {key: aum[key] for key in ('current_usd_m', 'prior_usd_m')}
            current['assets'], prior['assets'] = aum['current_usd_m'], aum['prior_usd_m']
            latest['supporting_sources'] = [aum_source]

        comparison = data['preceding_revenue']
        prior_source = f'{source}-preceding-quarter'
        assert comparison['available'] < start
        facts['sources'][prior_source] = dict(published=comparison['available'], url=comparison['source'],
                                              title=f'BlackRock Q{q} {year} sequential comparison',
                                              supports=comparison['method'])
        facts['rows'][prior_source] = comparison
        pyear, pq = (year, q - 1) if q > 1 else (year - 1, 4)
        previous = dict(published=comparison['available'], source=prior_source, fy=pyear, q=pq,
                        quarter=f'Q{pq} {pyear}', current={'revenue': comparison['current'] / 1e6},
                        prior={'revenue': comparison['prior'] / 1e6})

        ex_date = data['cash_dividend_ex_date']
        div_source = f'{source}-cash-dividend'
        assert ex_date <= start and data['cash_dividend_dollars'] > 0
        facts['sources'][div_source] = dict(published=ex_date, title='BlackRock quarterly cash dividend by historical ex-date',
                                            url=YAHOO, supports='Cash dividend observed on or before the reported historical ex-date.')
        cash_dividend = dict(published=ex_date, quarterly=data['cash_dividend_dollars'], source=div_source)
        assert data['annual_history_eligible_from'] <= start
        facts['tranches'].append(dict(start=start, end=end, gaap_only=True, quarterly_prints=[previous, latest],
                                      cash_dividend=cash_dividend, first_excluded_release=data['next_earnings_release'],
                                      coverage='Original GAAP quarters from the first session after filing until the next release.'))
    facts['tranches'].sort(key=lambda span: span['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--source-ledger', type=Path, default=SOURCE_FILE)
    parser.add_argument('--out', type=Path, required=True)
    options = parser.parse_args()
    data = extend(json.loads(options.base_facts.read_text()), json.loads(options.source_ledger.read_text()))
    options.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
