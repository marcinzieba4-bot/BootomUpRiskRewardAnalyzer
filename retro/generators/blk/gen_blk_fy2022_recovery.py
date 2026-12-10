#!/usr/bin/env python3
"""Recover BlackRock Q4 FY2022 after the original annual filing is eligible."""

import argparse
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from gen_blk_2024_predecessor import read_verified
from gen_blk_fy2020_21_recovery import FLOW_TAGS, q4_flows, tagged
from gen_blk_modern import COMPANY_FACTS, OLD_ANNUALS, PREDECESSOR_DIGEST


CALL = ('https://github.com/Pzlipzli/Conference_Call_Analysis/blob/8af140503edfd1e2f6facaf726a1bf724c8a8900/'
        'bloomberg_dataset/BLK/BLK_23_04_14_1930.txt')
Q3_ACCESSION = '0000950170-22-022155'
DIVIDEND_DATE = '2023-03-06'


def add_dividend(facts, prices):
    chart, = json.loads(prices.read_text())['chart']['result']
    zone = ZoneInfo(chart['meta']['exchangeTimezoneName'])
    events = chart['events']['dividends'].values()
    event, = [e for e in events if dt.datetime.fromtimestamp(e['date'], zone).date().isoformat() == DIVIDEND_DATE]
    assert chart['meta']['symbol'] == 'BLK' and event['amount'] == 5.0
    source = 'BLK-market-ex-dividend-2023-03-06'
    facts['sources'][source] = dict(published=DIVIDEND_DATE, title='BLK original March 2023 ex-dividend market event',
                                    url='https://query1.finance.yahoo.com/v8/finance/chart/BLK',
                                    supports='The $5.00 quarterly cash dividend is eligible from the observed ex-dividend date.')
    facts['rows'][source] = event
    facts['dividends'].append(dict(published=DIVIDEND_DATE, source=source, quarterly=event['amount']))
    facts['dividends'].sort(key=lambda row: row['published'])


def extend(facts, archive, prices):
    annual, = [v for v in facts['history_vintages'] if v['year'] == 2022]
    baseline, = [row['current'] for span in facts['tranches'] for row in span.get('quarterly_prints', [])
                 if row['quarter'] == 'Q4 2021']
    history = annual['years']
    start = annual['published']
    fy_accession = OLD_ANNUALS[2022]
    current, current_rows = q4_flows(archive, 2022, fy_accession, Q3_ACCESSION)
    prior, prior_rows = q4_flows(archive, 2021, fy_accession, Q3_ACCESSION)
    assert all(prior[field] == baseline[field] for field in FLOW_TAGS)
    assert all(row['fiscal_year']['filed'] == '2023-02-24' for row in current_rows.values())
    assert all(row['fiscal_year']['val'] / 1e6 == history['2022'][field] for field, row in current_rows.items())
    current.update(assets=history['2022']['assets'], eps=None)
    prior.update(assets=history['2021']['assets'], eps=baseline['eps'])
    source = 'BLK-FY2022-Q4-annual-minus-nine-months'
    facts['sources'][source] = dict(published=start, accession=fy_accession, filing_date='2023-02-24',
                                    quarter_accession=Q3_ACCESSION, title='BlackRock FY2022 fourth-quarter GAAP reconciliation',
                                    url=COMPANY_FACTS, annual_aum=facts['sources'][annual['source']]['url'],
                                    prior_quarter_eps=facts['sources'][baseline['fee_source']]['url'],
                                    supports='Original consolidated annual and nine-month operating flow rows, year-end AUM and the reported prior-year fourth-quarter EPS.')
    facts['rows'][source] = {'2022': current_rows, '2021': prior_rows}

    q3, year_ago = [tagged(archive, FLOW_TAGS['revenue'], f'{y}-07-01', f'{y}-09-30', Q3_ACCESSION) for y in (2022, 2021)]
    assert q3['filed'] == year_ago['filed'] == '2022-11-04'
    q3_visible, q3_source = '2022-11-07', 'BLK-FY2022-Q3-original-revenue-comparison'
    facts['sources'][q3_source] = dict(published=q3_visible, accession=Q3_ACCESSION, filing_date=q3['filed'],
                                       title='BlackRock original Q3 FY2022 consolidated revenues', url=COMPANY_FACTS,
                                       supports='Reported current and year-ago third-quarter consolidated revenues.')
    facts['rows'][q3_source] = {'2022': q3, '2021': year_ago}
    prints = [dict(published=q3_visible, source=q3_source, quarter='Q3 2022', fy=2022, q=3,
                   current={'revenue': q3['val'] / 1e6}, prior={'revenue': year_ago['val'] / 1e6}),
              dict(published=start, source=source, quarter='Q4 2022', fy=2022, q=4, current=current, prior=prior)]
    facts['tranches'].append(dict(start=start, end='2023-04-13', gaap_only=True, quarterly_prints=prints,
                                  quarterly_share_check_unavailable=True, quarterly_eps_unavailable=True,
                                  coverage='Original FY2022 dated accounts through the last close before Q1 2023 results.',
                                  first_excluded_earnings_call=dict(date='2023-04-14', url=CALL)))
    facts['tranches'].sort(key=lambda row: row['start'])
    add_dividend(facts, prices)
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('market_cache', type=Path)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    archive = json.loads(read_verified(args.companyfacts, PREDECESSOR_DIGEST))['facts']['us-gaap']
    result = extend(json.loads(args.base_facts.read_text()), archive, args.market_cache)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
