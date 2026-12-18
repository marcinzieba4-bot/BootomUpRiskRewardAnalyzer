#!/usr/bin/env python3
"""Recover the filing-gated fourth-quarter windows for BlackRock FY2020 and FY2021."""

import argparse
import datetime as dt
import json
from pathlib import Path
import re

from gen_blk_0809 import number
from gen_blk_2024_predecessor import read_verified
from gen_blk_fy2019_recovery import CORPUS
from gen_blk_modern import COMPANY_FACTS, COMPANY_FACT_TAGS, OLD_ANNUALS, PREDECESSOR_DIGEST


FLOW_TAGS = {
    'revenue': COMPANY_FACT_TAGS['revenue'],
    'op': COMPANY_FACT_TAGS['op'],
    'expense': 'OperatingExpenses',
}
PNC = f'{CORPUS}/10k_data/10k_2020/004/PNC_0000713676_EX991_20201231_EX-99'
RELEASES = {
    2020: {
        'quarter_accession': '0001564590-20-051202', 'quarter_visible': '2020-11-06',
        'release': '20210114', 'release_accession': '0001564590-21-001137',
        'excerpt_sha': 'e6f28db5c2f8b903b96c6b600332f04cf490933be4882c51bb1ada08dd6b5b38',
        'clock_sha': 'e0206d71951c0be0b005297338eb2e63a4ae3d4e8d9dbb6f5df4188efa1024fa',
        'end': '2021-04-14',
        'next_call': '4419244-blackrock-inc-blk-ceo-laurence-fink-on-q1-2021-results-earnings-call-transcript.txt',
    },
    2021: {
        'quarter_accession': '0001564590-21-054838', 'quarter_visible': '2021-11-08',
        'release': '20220114', 'release_accession': '0001564590-22-001270',
        'excerpt_sha': 'b48d12a8a29a432f928921f1657f89c74ecfbf284db83888e71051d1edf7062e',
        'clock_sha': '0bb8a914d73bc6968f3ff87bb01fa2155f99d52d57a9d83d4d59d3e2ac0aab3c',
        'end': '2022-04-12',
        'next_call': '4501204-blackrock-inc-blk-ceo-laurence-fink-on-q1-2022-results-earnings-call-transcript.txt',
    },
}


def tagged(archive, tag, start, end, accession):
    row, = [r for r in archive[tag]['units']['USD']
            if (r.get('start'), r['end'], r['accn']) == (start, end, accession)]
    return row


def q4_flows(archive, year, fy_accession, quarter_accession):
    flows = {}
    evidence = {}
    for field, tag in FLOW_TAGS.items():
        fiscal = tagged(archive, tag, f'{year}-01-01', f'{year}-12-31', fy_accession)
        nine = tagged(archive, tag, f'{year}-01-01', f'{year}-09-30', quarter_accession)
        flows[field] = (fiscal['val'] - nine['val']) / 1e6
        evidence[field] = {'fiscal_year': fiscal, 'nine_months': nine}
    assert flows['revenue'] - flows['expense'] == flows['op'], (year, flows)
    return flows, evidence


def archive_clock(path, digest, accession):
    # Unescaped Windows paths occur elsewhere in the archive's metadata.
    metadata = read_verified(path, digest).decode()
    assert f'/{accession}-index.htm' in metadata
    timestamp = re.search(r'"sec_accepted_date": "(\d{14})"', metadata)[1]
    return dt.datetime.strptime(timestamp, '%Y%m%d%H%M%S')


def original_release(facts, folder, year, cfg, earlier_source, earlier_fees):
    release = cfg['release']
    excerpt = read_verified(folder / f'BLK-release-{release}.txt', cfg['excerpt_sha']).decode()
    accepted = archive_clock(folder / f'BLK-release-{release}-metadata.json', cfg['clock_sha'], cfg['release_accession'])
    assert accepted.strftime('%Y%m%d') == release and accepted.hour < 16
    prefix = f'{CORPUS}/8k_{accepted.year}/003/BLK_0001364742_EX991_{release}_EX-99'
    labels = ('Investment advisory, administration fees and securities lending revenue', 'Performance fees')
    changes = [re.search(rf'{label} (increased|decreased) \$([\d,]+) million from the fourth quarter of {year - 1}',
                         excerpt) for label in labels]
    fees = [old + number(change[2]) * (-1 if change[1] == 'decreased' else 1)
            for old, change in zip(earlier_fees, changes)]
    eps = re.search(rf'Fourth Quarter {year} Diluted EPS of \$([\d.]+), or \$[\d.]+ as adjusted', excerpt)
    source = f'BLK-FY{year}-Q4-release-excerpt'
    facts['sources'][source] = dict(published=accepted.date().isoformat(), accession=cfg['release_accession'],
                                    acceptance_time_et=accepted.strftime('%H:%M:%S'),
                                    title=f'BlackRock original Q4 FY{year} Exhibit 99.1 excerpt',
                                    url=f'{prefix}_excerpt.txt', filing_clock_archive=f'{prefix}_metadata.json',
                                    prior_fee_reference=facts['sources'][earlier_source]['url'],
                                    supports='Published GAAP diluted EPS and exact Q4 fee changes from the preceding year.')
    facts['rows'][source] = dict(diluted_eps=eps[0], advisory_change=changes[0][0], performance_change=changes[1][0],
                                 prior_reported_fees_m=earlier_fees, current_reconciled_fees_m=fees)
    if year == 2021:
        dividend = re.search(r'quarterly cash dividend to \$([\d.]+) per share approved by Board of Directors', excerpt)
        facts['rows'][source]['dividend'] = dividend[0]
        facts['dividends'].append(dict(published=accepted.date().isoformat(), source=source, quarterly=number(dividend[1])))
    return source, fees, number(eps[1])


def add_fy2020_dividend(facts, folder):
    excerpt = read_verified(folder / 'PNC-BLK-FY2020-exhibit.txt',
                            '2673161b7042109bf7ef6758afec7228138fb1359356ecd7cfcd5a910b9b0a09').decode()
    accession = '0000713676-21-000025'
    accepted = archive_clock(folder / 'PNC-BLK-FY2020-metadata.json',
                             'bc4d68006bfc79b1302fa8d957e2d7818c3a9617d445faf6b4bac5dcebfbd53f', accession)
    assert accepted == dt.datetime(2021, 2, 26, 13, 29, 49)
    dividend = re.search(r'On January 21, 2021, the Board of Directors approved BlackRock’s quarterly dividend of \$([\d.]+) per share',
                         excerpt)
    source = 'BLK-original-2020-PNC-dividend'
    facts['sources'][source] = dict(published=accepted.date().isoformat(), accession=accession,
                                    acceptance_time_et=accepted.strftime('%H:%M:%S'),
                                    title='Original BlackRock FY2020 consolidated statements attached to the PNC Form 10-K',
                                    url=f'{PNC}_excerpt.txt#L83', filing_clock_archive=f'{PNC}_metadata.json',
                                    supports='BlackRock quarterly dividend, disclosed in the attached subsequent events note.')
    facts['rows'][source] = {'dividend': dividend[0]}
    facts['dividends'].append(dict(published=accepted.date().isoformat(), source=source, quarterly=number(dividend[1])))


def extend(facts, folder, archive):
    baseline, = [row['current'] for span in facts['tranches'] for row in span.get('quarterly_prints', [])
                 if row['quarter'] == 'Q4 2019']
    earlier = baseline['fee_source']
    earlier_fees = [facts['rows'][earlier][f'{key}_fy19_q4_m'] for key in ('advisory', 'performance')]
    earlier_eps = baseline['eps']
    earlier_flows = {field: baseline[field] for field in FLOW_TAGS}
    add_fy2020_dividend(facts, folder)
    for year, cfg in RELEASES.items():
        annual, = [v for v in facts['history_vintages'] if v['year'] == year]
        history = annual['years']
        start = annual['published']
        fy_accession, q3_accession = OLD_ANNUALS[year], cfg['quarter_accession']
        fee_source, fees, eps = original_release(facts, folder, year, cfg, earlier, earlier_fees)
        source = f'BLK-FY{year}-Q4-annual-minus-nine-months'
        facts['sources'][source] = dict(published=start, accession=fy_accession, quarter_accession=q3_accession,
                                        title=f'BlackRock FY{year} GAAP fourth-quarter reconciliation', url=COMPANY_FACTS,
                                        annual_aum=facts['sources'][annual['source']]['url'],
                                        quarter_eps=facts['sources'][fee_source]['url'],
                                        supports='Original consolidated annual and nine-month operating flow rows, year-end AUM and reported fourth-quarter GAAP EPS.')
        current, current_rows = q4_flows(archive, year, fy_accession, q3_accession)
        prior, prior_rows = q4_flows(archive, year - 1, fy_accession, q3_accession)
        assert prior == earlier_flows, (year, prior, earlier_flows)
        for field in FLOW_TAGS:
            assert current_rows[field]['fiscal_year']['val'] / 1e6 == history[str(year)][field], (year, field)
        earlier_flows = current.copy()
        current.update(assets=history[str(year)]['assets'], eps=eps, fee=sum(fees), fee_source=fee_source)
        prior.update(assets=history[str(year - 1)]['assets'], eps=earlier_eps, fee=sum(earlier_fees))
        facts['rows'][source] = {str(year): current_rows, str(year - 1): prior_rows}

        q3, q3_prior = [tagged(archive, FLOW_TAGS['revenue'], f'{y}-07-01', f'{y}-09-30', q3_accession)
                        for y in (year, year - 1)]
        q3_visible = cfg['quarter_visible']
        q3_source = f'BLK-FY{year}-Q3-revenue-comparison'
        facts['sources'][q3_source] = dict(published=q3_visible, filing_date=q3['filed'], accession=q3_accession,
                                           title=f'BlackRock Q3 {year} original consolidated revenue and comparative',
                                           url=COMPANY_FACTS, supports='Reported Q3 consolidated revenue on the same form.')
        facts['rows'][q3_source] = {str(year): q3, str(year - 1): q3_prior}
        prints = [dict(published=q3_visible, source=q3_source, fy=year, q=3, quarter=f'Q3 {year}',
                       current={'revenue': q3['val'] / 1e6}, prior={'revenue': q3_prior['val'] / 1e6}),
                  dict(published=start, source=source, fy=year, q=4, quarter=f'Q4 {year}', current=current, prior=prior)]
        call = ('https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/'
                f'92bede825857fd49d78f740b00241d301004a8b1/article/{cfg["next_call"]}')
        next_release = dt.date.fromisoformat(cfg['end']) + dt.timedelta(days=1)
        facts['tranches'].append(dict(start=start, end=cfg['end'], quarterly_prints=prints, includes_earnings_exhibits=True,
                                      quarterly_share_check_unavailable=True,
                                      coverage='Fourth-quarter model begins with the eligible annual accounts. The share-dependent display is unavailable.',
                                      first_excluded_earnings_call=dict(date=next_release.isoformat(), time='08:30 ET', url=call)))
        earlier, earlier_fees, earlier_eps = fee_source, fees, eps

    facts['dividends'].sort(key=lambda row: row['published'])
    facts['tranches'].sort(key=lambda row: row['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originals', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    archive = json.loads(read_verified(args.companyfacts, PREDECESSOR_DIGEST))['facts']['us-gaap']
    result = extend(json.loads(args.base_facts.read_text()), args.originals, archive)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
