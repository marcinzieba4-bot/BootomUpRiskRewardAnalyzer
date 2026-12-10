"""Build filing-gated BAC facts with tagged GAAP rows and an unavailable credit signal."""

import argparse
from bisect import bisect_right
import csv
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from build_bac import load_series, operating_signals  # noqa: E402

ARCHIVE = ('https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/'
           'obs/sec/0000070858')
INDEX_HASH = '9db0456712f0110be1a348aa39f22a20315973108be62bdd024a4ae4990d6f7e'
RECEIPTS = (
    ('2019-03-31', '0000070858-19-000026', '2019-07-16', 'a9ed62ad95599488865854f0d535d0765321f2e73cbec2706a9d163b6f624734'),
    ('2019-06-30', '0000070858-19-000042', '2019-10-15', 'f3a3f8aa4d49485476fd433db9250ba1c52f6cfeeaf8d650be67433e401cab6d'),
    ('2019-09-30', '0000070858-19-000057', '2020-01-10', '94c6ad826242fb113d4195c434f3d3ddc961f29f93627adac6703923b9a42392'),
    ('2020-03-31', '0000070858-20-000023', '2020-07-15', '4d1a5dd0663f1d8f0118adba4c8b1691f25e0dfc64e12be7a197ffbbb260d0a3'),
    ('2020-06-30', '0000070858-20-000040', '2020-10-13', 'abff56ffa3d43bf305fb64d49163505af26175262eacf9bdf1b4db8c897ae42f'),
    ('2020-09-30', '0000070858-20-000071', '2021-01-15', '1d9242d4b008e365b67a9455df6d6833a4245992337deb5d9cb773fc63a771e8'),
)
MILLION = 1_000_000
INCOME_TAGS = {
    'revenue': 'Revenues',
    'net_interest_income': 'InterestIncomeExpenseNet',
    'noninterest_income': 'NoninterestIncome',
    'expense': 'NoninterestExpense',
    'pretax': 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest',
}
PROVISION = 'ProvisionForLoanLeaseAndOtherLosses'
EASTERN = ZoneInfo('America/New_York')


def read_verified(path, expected):
    blob = path.read_bytes()
    if sha256(blob).hexdigest() != expected:
        raise ValueError(f'Unexpected archived bytes for {path.name}')
    return blob


def tsv_rows(blob):
    return list(csv.DictReader(io.StringIO(blob.decode()), delimiter='\t'))


def measure(rows, tag, unit, start, end):
    matches = [r for r in rows if (r['taxonomy'], r['concept'], r['unit'], r['start'], r['end'])
               == ('us-gaap', tag, unit, start, end)]
    match, = matches
    return Decimal(match['val'])


def statement(rows, year, quarter, tags_provision):
    start = f'{year}-{("01-01", "04-01", "07-01")[quarter - 1]}'
    end = f'{year}-{("03-31", "06-30", "09-30")[quarter - 1]}'
    statement = {}
    for field, tag in INCOME_TAGS.items():
        value = measure(rows, tag, 'USD', start, end)
        if value % MILLION:
            raise ValueError(f'Unexpected {end} {tag} reporting precision')
        statement[field] = int(value / MILLION)
    if statement['revenue'] != statement['net_interest_income'] + statement['noninterest_income']:
        raise ValueError(f'Consolidated net revenue does not reconcile for {end}')
    provision = statement['revenue'] - statement['expense'] - statement['pretax']
    if tags_provision and measure(rows, PROVISION, 'USD', start, end) != provision * MILLION:
        raise ValueError(f'Consolidated provision does not reconcile for {end}')
    if provision <= 0:
        raise ValueError(f'Unexpected consolidated provision for {end}')
    return dict(**statement, provision=provision,
                eps=float(measure(rows, 'EarningsPerShareDiluted', 'USD/shares', start, end)),
                shares=float(measure(rows, 'WeightedAverageNumberOfDilutedSharesOutstanding', 'shares', start, end) / MILLION))


def append_quarter(facts, receipt, filing, directory, trading_days):
    period_end, accession, end, digest = receipt
    accepted = datetime.fromisoformat(filing['acceptedAt']).astimezone(EASTERN)
    if filing['reportDate'] != period_end or filing['form'] != '10-Q' or accepted.hour < 16:
        raise ValueError(f'Unexpected original filing receipt for {accession}')
    start = trading_days[bisect_right(trading_days, accepted.date().isoformat())]
    if not start <= end or any(lo <= start <= hi or lo <= end <= hi for lo, hi in facts['provisional_ranges']):
        raise ValueError(f'Overlapping or empty reduced-data window for {accession}')
    year, quarter = int(period_end[:4]), int(period_end[5:7]) // 3
    filename = f'{accession}.tsv.gz'
    rows = tsv_rows(gzip.decompress(read_verified(directory / filename, digest)))
    if any(row['filed'] not in ('', filing['filed']) or row['form'] not in ('', '10-Q') for row in rows):
        raise ValueError(f'Unexpected source vintage for {accession}')
    current = statement(rows, year, quarter, year == 2019)
    prior = statement(rows, year - 1, quarter, year == 2019)
    prev_year, prev_quarter = (year, quarter - 1) if quarter > 1 else (year - 1, 4)
    previous, = [p for p in facts['prints'] if (p['fy'], p['q']) == (prev_year, prev_quarter)
                 and p['published'] <= start]
    raw = {key + '_m': current[key] for key in ('revenue', 'provision', 'expense', 'pretax')}
    raw.update({key + '_prior_m': prior[key] for key in ('revenue', 'provision', 'expense', 'pretax')})
    raw['revenue_prev_q_m'] = previous['raw']['revenue_m']
    source = f'BAC10Q{filing["filed"].replace("-", "")}XBRL'
    support = ('reported consolidated provision checked by the GAAP income statement identity' if year == 2019 else
               'consolidated provision derived exactly as net revenue less noninterest expense and pretax income')
    facts['sources'][source] = {
        'published': start, 'title': f'BAC original Form 10-Q tagged facts filed {filing["filed"]}',
        'url': f'{ARCHIVE}/{year}/{filename}', 'source_date_url': f'{ARCHIVE}/filings.tsv',
        'supports': f'Accession {accession}, accepted {accepted.isoformat()}; original consolidated GAAP operating rows, {support}',
    }
    name = f'Q{quarter} FY{year % 100:02d}'
    facts['prints'].append(dict(quarter=name, q=quarter, fy=year, published=start, release=filing['filed'],
                                release_time='Original filing available before the open after its archived post-close acceptance',
                                source=source, source_kind='original 10-Q tags', credit_unavailable=True, raw=raw,
                                **operating_signals(raw), sales_b=current['revenue'] / 1000, npa_b=None, npa_pct=None,
                                loans_pct=None, npa_gap_pp=None, eps_q=current['eps'], eps_q_prior=prior['eps'],
                                diluted_shares_m=current['shares'], tier1=None, sales_note=f'{name} GAAP net revenue',
                                credit_note=support, eps_note='GAAP diluted EPS from original tagged quarter',
                                shares_note='Original GAAP weighted-average diluted shares', next_print='Next quarterly release',
                                note='Comparable nonperforming-assets, average-loan and capital-ratio rows are unavailable in the archival tags'))
    facts['credit_unavailable_ranges'].append([start, end])
    declarations = [(r['end'], Decimal(r['val'])) for r in rows if (r['taxonomy'], r['concept'], r['unit'], r['start'])
                    == ('us-gaap', 'CommonStockDividendsPerShareDeclared', 'USD/shares', '') and r['end'] <= period_end]
    declaration, amount = max(declarations)
    facts['dividends'].append(dict(published=start, source=source, quarterly=float(amount), credit_unavailable=True,
                                   note=f'The original tagged 10-Q records the last eligible declared cash dividend of ${amount:.2f} on {declaration}'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'sources', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    facts = json.loads(args.base_facts.read_text())
    if 'credit_unavailable_ranges' in facts:
        raise ValueError('Start from the frozen BAC fact sheet through the FY2019 and FY2020 bridges')
    facts['credit_unavailable_ranges'] = []
    index = {r['accn']: r for r in tsv_rows(read_verified(args.sources / 'filings.tsv', INDEX_HASH))}
    trading_days = sorted(load_series('BAC'))
    for receipt in RECEIPTS:
        append_quarter(facts, receipt, index[receipt[1]], args.sources, trading_days)
    facts['prints'].sort(key=lambda row: row['published'])
    facts['dividends'].sort(key=lambda row: row['published'])
    args.output.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
