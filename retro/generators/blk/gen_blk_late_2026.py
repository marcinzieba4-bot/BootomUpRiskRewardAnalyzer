#!/usr/bin/env python3
"""Append BlackRock weekly inputs after the Q2 and Q3 2026 10-Q filings.

Supply the pinned filing catalog and the two accessions' decompressed filing,
numeric and dimension TSVs. Supply the pinned AUM transcription and checks
in the proofs directory under the same input directory.
"""

import argparse
import bisect
import copy
import csv
import datetime as dt
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import re

from gen_blk_0809 import RETRO, load_series
from gen_blk_modern import EASTERN

FINANCE = 'https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs'
CATALOG = f'{FINANCE}/sec/0002012383/filings.tsv'
CATALOG_HASH = '223e2d95947d2792556b8518680514aab11c6a861369b9fb7ea5b361174490d1'
CORRECTIONS = ('https://github.com/onato/stock-research/blob/7eaa5d0be1191c6890564487442697718e16cd0c/'
               'research/BLK/Reports/BLK_Corrections.jsonl')
CORRECTIONS_HASH = '564ceff38c4df0fd42cf09274c7266c9a6b218b1fd870815c7fbd5af66b87c9e'
Q2_CROSS_CHECK = ('https://github.com/chrehor36/long-term-business-analysis/blob/e856e5f1be1b2ede609a8e1687ffe95f49f64dd9/'
                  'Test%20Runs/2026-09-19%20Run%20-%20BLK%20BlackRock.md')
Q2_CROSS_CHECK_HASH = '7e743822b53155f82afc1c47add3731dca6f795c8b5974f750183ba6dae37a3f'
Q3_CROSS_CHECK = ('https://github.com/shaoxyz/financial-reports-for-kids/blob/10137eddf28f87253f9cc84a2b39bb4271d75829/'
                  'outputs/financial-reports/2026-10-18-BlackRock.html')
Q3_CROSS_CHECK_HASH = 'a6d11e7a3b3268bb02867404d4daac0d079f585b6bdf77d89e9d1fcadda82031'
ACCESSIONS = {
    2: ('0001193125-26-337177', '04-01', '06-30',
        '2b6007188f3e8faf12cf9e9783287b06264dfd471c328ced8fe28369adb55d3a',
        '10ebc4b15adc2746c9439fce8bfe49540a0e3c0f73ce3d0e9683b66f6b35c398'),
    3: ('0001193125-26-447043', '07-01', '09-30',
        'fdb0cf4de39bad763d8395c86e90f351d62e13ec192ac2b8ecdfe7b7f1fb9ba9',
        '0281cdd1a6efa47d9b7b92c8d3d5dd008c7151de5c51a1d230fd6145867d06a2'),
}
STATEMENT_FIELDS = {
    'revenue': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'expense': 'OperatingExpenses',
    'op': 'OperatingIncomeLoss', 'eps': 'EarningsPerShareDiluted', 'shares': 'WeightedAverageNumberOfDilutedSharesOutstanding',
}


def checked_text(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw.decode('utf-8')


def checked_tsv(path, digest):
    return list(csv.DictReader(io.StringIO(checked_text(path, digest)), delimiter='\t'))


def statement_rows(rows, year, start, end):
    result = {}
    evidence = {}
    for field, tag in STATEMENT_FIELDS.items():
        match, = [row for row in rows if (row['taxonomy'], row['concept'], row['start'], row['end']) ==
                  ('us-gaap', tag, f'{year}-{start}', f'{year}-{end}')]
        result[field] = float(Decimal(match['val']) / (1 if field == 'eps' else 1_000_000))
        evidence[tag] = match
    assert result['revenue'] - result['expense'] == result['op']
    return result, evidence


def fee_rows(rows, dimensions, year, end):
    selected = {}
    for dimension in ('InvestmentAdvice', 'InvestmentPerformance'):
        key, = [row['dimhash'] for row in dimensions if row['segments'] == f'ProductOrService={dimension};']
        match, = [row for row in rows if (row['tag'], row['ddate'], row['qtrs'], row['uom'], row['dimh'], row['iprx']) ==
                  (STATEMENT_FIELDS['revenue'], (f'{year}-{end}').replace('-', ''), '1', 'USD', key, '0')]
        selected[dimension] = match
    fee = sum(Decimal(row['value']) for row in selected.values()) / 1_000_000
    return float(fee), selected


def aum_rows(corrections, quarter, year):
    labels = ('kpis:AUM', 'kpis:AUMLongTerm', 'kpis:AUMCashManagement')
    period = f'Q{quarter} {year}'
    group = {key: next(row for row in corrections if (row['period'], row['target']) == (period, key)) for key in labels}
    assert sum(group[key]['new_value'] for key in labels[1:]) == group[labels[0]]['new_value']
    assert all(row['source'].startswith(f'BLK_Quarterly_Q{quarter}-2026.txt:') for row in group.values())
    return group[labels[0]]['new_value'], group


def append_quarter(facts, folder, filing, quarter, start, end, num_hash, dim_hash, corrections, cross_check, days):
    accession = filing['accn']
    statement = checked_tsv(folder / f'{accession}.tsv', filing['sha256'])
    numbers = checked_tsv(folder / f'{accession}-num.tsv', num_hash)
    dimensions = checked_tsv(folder / f'{accession}-dim.tsv', dim_hash)
    accepted = dt.datetime.fromisoformat(filing['acceptedAt']).astimezone(EASTERN)
    filed = filing['filed']
    assert accepted.date().isoformat() == filed
    published = filed if filed in days and accepted.hour < 16 else days[bisect.bisect_right(days, filed)]
    source = f'BLK-recovered-{filed}'
    facts['sources'][source] = {
        'published': published, 'filing_date': filed, 'acceptance_time_et': accepted.strftime('%H:%M:%S'),
        'title': f'BlackRock Q{quarter} 2026 Form 10-Q filing facts',
        'url': f'{FINANCE}/sec/0002012383/2026/{accession}.tsv.gz',
        'archive_metadata': CATALOG,
        'original_filing': f'https://www.sec.gov/Archives/edgar/data/2012383/{accession.replace("-", "")}/{filing["primaryDoc"]}',
        'dimension_archive': f'{FINANCE}/fsn/0002012383/{accession}/dim.tsv.gz',
        'numeric_archive': f'{FINANCE}/fsn/0002012383/{accession}/num.tsv.gz',
        'aum_transcription': CORRECTIONS,
        'supports': 'Original accession-specific GAAP and fee facts and independently corroborated AUM from 10-Q MD&A.',
    }
    records, rows = [], {}
    for year in (2026, 2025):
        result, core = statement_rows(statement, year, start, end)
        fee, tagged_fees = fee_rows(numbers, dimensions, year, end)
        aum, transcribed = aum_rows(corrections, quarter, year)
        if year == 2026:
            assert f'{int(aum):,}' in cross_check, quarter
        result.update(source=source, fee=fee, assets=aum)
        records.append(result)
        for label, row in {**core, **tagged_fees, **transcribed}.items():
            rows[f'Q{quarter} {year} {label}'] = json.dumps(row, sort_keys=True)
    facts['rows'][source] = rows
    facts['prints'].append(dict(published=published, source=source, fy=2026, q=quarter,
                               quarter=f'Q{quarter} 2026', current=records[0], prior=records[1]))
    return published


def append_facts(base, folder, days):
    facts = copy.deepcopy(base)
    facts['prints'] = [row for row in facts['prints'] if not row['source'].startswith('BLK-recovered-')]
    facts['tranches'] = [row for row in facts['tranches'] if not row.get('recovered_filing_rows')]
    proofs = folder / 'proofs'
    corrections = [json.loads(row) for row in checked_text(proofs / 'BLK_Corrections.jsonl', CORRECTIONS_HASH).splitlines()]
    q2 = checked_text(proofs / 'BLK-Q2-2026-review.md', Q2_CROSS_CHECK_HASH)
    q3 = checked_text(proofs / 'BLK-Q3-2026-review.html', Q3_CROSS_CHECK_HASH)
    assert '0001193125-26-337177' in q2 and 'blk-20260630.htm' in q2
    assert re.search(r'15,488,263.*?15,344,624', q3, re.S)
    catalog = {row['accn']: row for row in checked_tsv(folder / 'filings.tsv', CATALOG_HASH)}
    for quarter, (accession, start, end, num_hash, dim_hash) in ACCESSIONS.items():
        date = append_quarter(facts, folder, catalog[accession], quarter, start, end, num_hash, dim_hash,
                              corrections, q2 if quarter == 2 else q3, days)
        facts['tranches'].append({
            'start': date, 'end': '2026-10-09' if quarter == 2 else '2026-12-08', 'recovered_filing_rows': True,
            'coverage': ('From the Q2 10-Q to the last week before October earnings.' if quarter == 2 else
                         'From the Q3 10-Q through the December 9 cutoff. December 4 is the last full week. '
                         'December 8 is the last available close in the in-progress ISO week.'),
            'aum_corroboration': Q2_CROSS_CHECK if quarter == 2 else Q3_CROSS_CHECK,
        })
    facts['batch'] = 'BlackRock archive-limited weekly intervals through December 2026'
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = append_facts(json.loads(args.base_facts.read_text()), args.archives, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
