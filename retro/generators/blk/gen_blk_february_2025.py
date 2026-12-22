#!/usr/bin/env python3
"""Reconcile Q4 2024 and 2023 using the February 2025 and November 2024 filings."""

import argparse
import calendar
import datetime as dt
from decimal import Decimal
import json
from pathlib import Path
import re

from gen_blk_0809 import RETRO
from gen_blk_late_2026 import CATALOG, CATALOG_HASH, FINANCE, checked_text, checked_tsv
from gen_blk_modern import EASTERN

ADMITTED = '2025-02-25'
SOURCE_ID = 'BLK-Q4-2024-reconciled-2025-02-25'
ANNUAL = '0000950170-25-026584'
NINE_MONTH = '0000950170-24-122256'
EPS_EXCERPT = ('https://github.com/ssadh123/timmermann_lab/blob/dbe7c77454de078ec61253f4c85e163b407b49b9/'
               'bloomberg-logic/snippets/0000950170-25-005629.txt')
EPS_HASH = '7f190455d31422ae8fb08cd719893ee5cb5c0099fafad1014617a1c1d02accfc'
ANNUAL_HASH = 'd497223edc9dd25cbed2b59043ed5bc41addc83ed252d04c7701856c3785d83f'
NINE_MONTH_HASH = '1b7487025620f179260e5637cd73242ac2b8585406e50823bd6f3f4379a80138'
APRIL_HASH = '13b51b9a88e316ca1d3f1ea3837dbdc0274b7cad24e9705bdd5bf7af9be7cb84'
FLOWS = {
    'revenue': ('Total revenue', 10880, (10882, 10884), 570, (576, 578)),
    'expense': ('Total expense', 10956, (10958, 10960), 654, (660, 662)),
    'op': ('Operating income', 10964, (10966, 10968), 664, (670, 672)),
    'base': ('Total investment advisory, administration fees', 10840, (10842, 10844), 518, (526, 528)),
    'performance': ('Investment advisory performance fees', 10848, (10850, 10852), 530, (536, 538)),
}


def cells(lines, label, label_line, value_lines):
    assert lines[label_line - 1].strip().startswith(label), (label, label_line)
    return tuple(int(lines[i - 1].replace(',', '')) for i in value_lines)


def share_counts(rows, end):
    counts = {}
    for year in (2024, 2023):
        row, = (r for r in rows if (r['taxonomy'], r['concept'], r['start'], r['end']) ==
                ('us-gaap', 'WeightedAverageNumberOfDilutedSharesOutstanding', f'{year}-01-01', f'{year}-{end}'))
        counts[year] = Decimal(row['val'])
    return counts


def recover(facts, archives):
    annual = checked_text(archives / 'FY2024-10-K.txt', ANNUAL_HASH).splitlines()
    nine = checked_text(archives / 'Q3-2024-10-Q.txt', NINE_MONTH_HASH).splitlines()
    excerpt = checked_text(archives / 'Q4-2024-release-excerpt.txt', EPS_HASH)
    assert 'January 15, 2025 BlackRock, Inc.' in excerpt
    eps = re.search(r'Diluted EPS \$ ([\d.]+) \$ ([\d.]+) \$ 42.01 \$ 36.51', excerpt).groups()
    assets = cells(annual, 'Assets under management (end of period)', 4114, (4118, 4122))
    catalog = {row['accn']: row for row in checked_tsv(archives / 'filings.tsv', CATALOG_HASH)}
    assert catalog[ANNUAL]['filed'] == ADMITTED and catalog[NINE_MONTH]['filed'] == '2024-11-06'
    accepted = dt.datetime.fromisoformat(catalog[ANNUAL]['acceptedAt']).astimezone(EASTERN)
    assert accepted.time() < dt.time(16) and accepted.date().isoformat() == ADMITTED
    annual_shares = share_counts(checked_tsv(archives / 'FY2024-tagged.tsv', catalog[ANNUAL]['sha256']), '12-31')
    nine_shares = share_counts(checked_tsv(archives / 'Q3-2024-tagged.tsv', catalog[NINE_MONTH]['sha256']), '09-30')
    flow_values = {}
    evidence = {}
    for metric, (label, annual_label, annual_cells, nine_label, nine_cells) in FLOWS.items():
        full_year = cells(annual, label, annual_label, annual_cells)
        first_nine = cells(nine, label, nine_label, nine_cells)
        flow_values[metric] = tuple(x - y for x, y in zip(full_year, first_nine))
        evidence[metric] = f'10-K lines {annual_cells}: {full_year} less 10-Q lines {nine_cells}: {first_nine}'

    records = []
    for index, year in enumerate((2024, 2023)):
        calendar_days = 365 + calendar.isleap(year)
        quarter_days = 92
        weighted_shares = ((annual_shares[year] * calendar_days - nine_shares[year] * (calendar_days - quarter_days))
                           / quarter_days)
        shares = (weighted_shares / 1_000_000).quantize(Decimal('0.1'))
        row = {metric: float(flow_values[metric][index]) for metric in ('revenue', 'expense', 'op')}
        row.update(assets=float(assets[index]), eps=float(eps[index]), shares=float(shares), source=SOURCE_ID,
                   fee=float(flow_values['base'][index] + flow_values['performance'][index]))
        assert row['revenue'] - row['expense'] == row['op']
        records.append(row)
        evidence[f'{year} weighted shares'] = (f'({annual_shares[year]} × {calendar_days} - {nine_shares[year]} × '
                                                f'{calendar_days - quarter_days}) ÷ {quarter_days} = {weighted_shares}; '
                                                f'rounded to {shares} million.')

    # The later issuer release verifies the reconstruction and never supplies a model input.
    later = checked_text(archives / 'Q1-2025-release-cross-check-only.txt', APRIL_HASH).splitlines()
    assert flow_values['base'][0] == int(later[1083 - 1].replace(',', ''))
    assert flow_values['performance'][0] == int(later[1099 - 1].replace(',', ''))
    for metric, line in {'revenue': 1155, 'expense': 1261, 'op': 1275, 'assets': 1563, 'shares': 6095, 'eps': 6109}.items():
        assert records[0][metric] == float(later[line - 1].replace(',', '')), (metric, line)

    source = {'published': ADMITTED, 'filing_date': ADMITTED, 'acceptance_time_et': accepted.strftime('%H:%M:%S'),
              'title': 'BlackRock Q4 2024 reconciled from 2024 10-K, Q3 10-Q and released EPS',
              'url': facts['sources']['BLK-modern-2025-02-25']['url'],
              'prior_nine_month_statement': facts['sources']['BLK-modern-2024-11-06']['url'],
              'annual_shares_archive': f'{FINANCE}/sec/0002012383/2025/{ANNUAL}.tsv.gz',
              'nine_month_shares_archive': f'{FINANCE}/sec/0002012383/2024/{NINE_MONTH}.tsv.gz',
              'original_eps_excerpt': EPS_EXCERPT, 'archive_metadata': CATALOG,
              'supports': 'Q4 flows equal annual less nine-month statements. Diluted weighted shares are day-weighted '
                          'reconstructions at the issuer’s published precision. Quarter-end AUM and EPS are directly reported.'}
    facts['sources'][SOURCE_ID] = source
    evidence['AUM'] = f'End-of-period 10-K AUM lines 4118, 4122: {assets}'
    evidence['EPS'] = f'January 15 2025 original EX99.1 excerpt: {eps}'
    facts['rows'][SOURCE_ID] = evidence
    facts['prints'] = [p for p in facts['prints'] if p['source'] != SOURCE_ID]
    facts['prints'].append({'published': ADMITTED, 'source': SOURCE_ID, 'fy': 2024, 'q': 4, 'quarter': 'Q4 2024',
                            'current': records[0], 'prior': records[1]})
    facts['prints'].sort(key=lambda row: row['published'])
    facts['tranches'] = [row for row in facts['tranches'] if row['start'] != ADMITTED]
    facts['tranches'].append({'start': ADMITTED, 'end': '2025-04-04', 'reconciled_quarter_flows': True,
                              'coverage': 'From FY2024 Form 10-K to the last ISO week before the Q1 release week.'})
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
