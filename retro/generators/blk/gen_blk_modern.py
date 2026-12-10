#!/usr/bin/env python3
"""Append BlackRock's April 2025 through July 2026 interval.

Place the pinned source texts from BLK_modern_sources.json in the originals
folder using their archive basenames. Also supply the pinned FY2019–23 MD&A
extracts named BLK-FY<year>-annual.txt and the predecessor CompanyFacts file.
"""

import argparse
import bisect
import copy
import datetime as dt
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from gen_blk_0809 import RETRO, load_series, number

START = '2025-04-11'
END = '2026-07-10'
OLD_ANNUALS = {
    2019: '0001564590-20-007807', 2020: '0001564590-21-008796', 2021: '0001564590-22-007117',
    2022: '0000950170-23-004343', 2023: '0000950170-24-019271',
}
MDNA = 'https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report'
COMPANY_FACTS = ('https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/'
                 'data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json')
PREDECESSOR_DIGEST = 'a23441fcb996d7ea4f7290dced87bc7644542fa8b55977b388c20f9f2f6c3f8b'
EASTERN = ZoneInfo('America/New_York')
COMPANY_FACT_TAGS = {
    'revenue': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'op': 'OperatingIncomeLoss',
    'eps': 'EarningsPerShareDiluted', 'shares': 'WeightedAverageNumberOfDilutedSharesOutstanding',
    'tax': 'IncomeTaxExpenseBenefit', 'pretax': 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest',
}
MEASURES = {
    'revenue': 'consolidated_revenue', 'expense': 'consolidated_operating_expense', 'op': 'consolidated_operating_income',
    'assets': 'consolidated_aum_end_of_period', 'base': 'total_advisory_admin_and_securities_lending_revenue',
    'performance': 'investment_advisory_performance_fees', 'eps': 'gaap_diluted_eps',
    'shares': 'diluted_weighted_average_common_shares', 'pretax': 'consolidated_pretax_income', 'tax': 'consolidated_income_tax',
}
SOURCE_MANIFEST = Path(__file__).with_name('BLK_modern_sources.json')
NEXT_RELEASE = ('https://github.com/knightwalker96/graphrag-benchmark/blob/a39bbee243e838ae71ec1e0491dda70477e48c86/'
                'data/data/BLK/8-K_2026-07-15.txt')


def archive_facts(raw, field, start, end, accession):
    tag = COMPANY_FACT_TAGS[field]
    units = raw[tag]['units']
    row, = [value for entries in units.values() for value in entries
            if (value.get('start'), value['end'], value['accn']) == (start, end, accession)]
    return row


def annual_vintage(facts, history, year, row, pretax, tax, source):
    history[str(year)] = row
    facts['history_vintages'].append(dict(published=facts['sources'][source]['published'], source=source,
                                          year=year, tax_rate=tax / pretax, years=copy.deepcopy(history)))


def historical_annuals(facts, history, folder, archive, days):
    for year, accession in OLD_ANNUALS.items():
        rows = {field: archive_facts(archive, field, f'{year}-01-01', f'{year}-12-31', accession)
                for field in COMPANY_FACT_TAGS}
        filed = rows['revenue']['filed']
        published = days[bisect.bisect_right(days, filed)]
        source = f'BLK-annual-{year}'
        xbrl_source = f'{source}-xbrl'
        originals = (folder / f'BLK-FY{year}-annual.txt').read_text().splitlines()
        anchors = {
            'revenue': r'^total revenue\s{2,}', 'expense': r'^total expense\s{2,}',
            'op': r'^operating income\s{2,}', 'eps': r'^diluted earnings per common share\s{2,}',
            'assets': r'^ending aum\s{2,}', 'base': r'^total (?:base fees|investment advisory, administration fees and securities lending revenue)\s{2,}',
            'performance': r'^total (?:investment advisory )?performance fees\s{2,}',
        }
        evidence = {field: next(line for line in originals if re.search(pattern, line)) for field, pattern in anchors.items()}
        current = {field: number(re.split(r'\s{2,}', line)[1]) for field, line in evidence.items()}
        for field in ('revenue', 'op', 'eps'):
            assert current[field] == rows[field]['val'] / (1 if field == 'eps' else 1e6), (year, field)
        assert current['revenue'] - current['expense'] == current['op'], year
        current['fee'] = current.pop('base') + current.pop('performance')
        current.update(shares=rows['shares']['val'] / 1e6, shares_source=xbrl_source, source=source)
        original = f'https://www.sec.gov/Archives/edgar/data/1364742/{accession.replace("-", "")}/{accession}-index.htm'
        facts['sources'][source] = dict(published=published, filing_date=filed, title=f'BlackRock FY{year} Form 10-K MD&A',
                                        url=f'{MDNA}/{year}/BLK.txt', original_filing=original,
                                        supports='Original annual GAAP results, end-of-period AUM and advisory and performance fees.')
        facts['sources'][xbrl_source] = dict(published=published, filing_date=filed, title=f'BlackRock FY{year} Form 10-K XBRL facts',
                                             url=COMPANY_FACTS, original_filing=original,
                                             supports='Same-accession exact diluted shares, GAAP cross-check, and effective tax rate.')
        facts['rows'][source] = evidence
        facts['rows'][xbrl_source] = {COMPANY_FACT_TAGS[field]: json.dumps(row, sort_keys=True) for field, row in rows.items()}
        annual_vintage(facts, history, year, current, rows['pretax']['val'], rows['tax']['val'], source)


class AuditedStatement:
    def __init__(self, path, metadata, days):
        self.meta = metadata
        raw = path.read_bytes()
        assert sha256(raw).hexdigest() == self.meta['source_sha256'], path
        self.lines = [' '.join(line.split()) for line in raw.decode('utf-8').splitlines()]
        self.clock = dt.datetime.fromisoformat(self.meta['sec_acceptance_utc_from_catalog']).astimezone(EASTERN)
        self.filed = self.clock.date().isoformat()
        assert self.filed == self.meta['filing_or_release_date'], path
        self.published = (self.filed if self.filed in days and self.clock.hour < 16
                          else days[bisect.bisect_right(days, self.filed)])
        self.source = f'BLK-modern-{self.filed}'
        self.title = self.meta['source_form']
        self.evidence = {}
        self.pairs = {}
        for field, metric in MEASURES.items():
            label, a, b = [self.lines[i - 1] for i in self.meta['rows'][metric]]
            self.pairs[field] = (number(a), number(b))
            self.evidence[field] = ' | '.join((label, a, b))

    def cells(self, field, label, positions):
        parts = [self.lines[i - 1] for i in positions]
        assert re.search(label, parts[0], re.I), (label, parts)
        self.evidence[field] = ' | '.join(parts)
        return number(parts[1])

    def metadata(self):
        return dict(published=self.published, filing_date=self.filed, acceptance_time_et=self.clock.strftime('%H:%M:%S'),
                    title=f'BlackRock {self.title} filed {self.filed}', url=self.meta['pinned_original_text'],
                    original_filing=self.meta['sec_document_reference_only'], archive_metadata=self.meta['acceptance_and_filing_metadata_source'],
                    supports='Original as-published GAAP statement, consolidated AUM and advisory and performance fees.')

    def record(self, i):
        row = {field: values[i] for field, values in self.pairs.items() if field not in ('tax', 'pretax', 'base', 'performance')}
        row.update(source=self.source, fee=self.pairs['base'][i] + self.pairs['performance'][i])
        assert row['revenue'] - row['expense'] == row['op'], self.source
        return row


def append_quarter(facts, statement, period):
    year = int(period[:4])
    q = int(period[5:7]) // 3
    facts['prints'].append(dict(published=statement.published, source=statement.source, fy=year, q=q,
                               quarter=f'Q{q} {year}', current=statement.record(0), prior=statement.record(1)))
    if statement.title.startswith('8-K'):
        facts['earnings_calendar'].append(dict(published=statement.published, quarter=f'Q{q} {year}',
                                              time=statement.clock.strftime('%H:%M:%S ET'), url=statement.meta['pinned_original_text'],
                                              archive_metadata=statement.meta['acceptance_and_filing_metadata_source'],
                                              supports='Archived SEC acceptance time dates the release-week schedule.'))


def append_baseline(facts, statement, archive, days):
    first = archive_facts(archive, 'revenue', '2023-01-01', '2023-09-30', '0000950170-23-059279')
    full = archive_facts(archive, 'revenue', '2023-01-01', '2023-12-31', OLD_ANNUALS[2023])
    source = 'BLK-2023-9m-revenue-xbrl'
    facts['sources'][source] = dict(published=days[bisect.bisect_right(days, first['filed'])], filing_date=first['filed'],
                                    title='BlackRock 9M FY2023 GAAP revenue', url=COMPANY_FACTS,
                                    supports='Prior-quarter sequential comparison. Fiscal 2023 consolidated revenue minus first nine months.')
    facts['rows'][source] = {'GAAP consolidated revenue, 9M FY2023': json.dumps(first, sort_keys=True)}
    yoy = (full['val'] - first['val']) / 1e6
    current = statement.cells('Q4 2024 sequential GAAP consolidated revenue', r'^Total revenue$', (1147, 1155))
    facts['prints'].append(dict(published=statement.published, source=statement.source, fy=2024, q=4, quarter='Q4 2024',
                               current={'revenue': current, 'source': statement.source}, prior={'revenue': yoy},
                               comparison_sources=[source, 'BLK-annual-2023-xbrl']))


def add_modern_annual(facts, history, statement, year, full_year=None):
    if full_year is None:
        full_year = {key: pair[0] for key, pair in statement.pairs.items()}
    row = {field: full_year[field] for field in ('revenue', 'expense', 'op', 'assets', 'eps', 'shares')}
    row.update(source=statement.source, fee=full_year['base'] + full_year['performance'])
    row['shares_source'] = statement.source
    assert row['revenue'] - row['expense'] == row['op'], statement.source
    annual_vintage(facts, history, year, row, full_year['pretax'], full_year['tax'], statement.source)


def release_full_year(statement):
    rows = {
        'base': ('investment advisory, administration fees', (1976, 1979)),
        'performance': ('investment advisory performance fees', (1985, 1987)),
        'revenue': ('total revenue', (2017, 2019)), 'expense': ('total expense', (2103, 2105)),
        'op': ('operating income', (2111, 2113)), 'pretax': ('income before income taxes', (2153, 2155)),
        'tax': ('income tax expense', (2163, 2165)), 'shares': ('diluted.*Subco', (2227, 2229)),
        'eps': ('diluted', (2254, 2258)), 'assets': (r'AUM \(end of period\)', (2286, 2290)),
    }
    assert statement.lines[1938:1945:2] == ['Year Ended', 'December 31,', '2025', '2024']
    return {field: statement.cells(f'FY2025 {field}', label, positions)
            for field, (label, positions) in rows.items()}


def add_dividend(facts, statement, pattern):
    line = next(line for line in statement.lines if re.search(pattern, line, re.I))
    rate = number(re.search(pattern, line, re.I)[1])
    statement.evidence['declared quarterly cash dividend'] = line
    facts['dividends'].append(dict(published=statement.published, source=statement.source, quarterly=rate))


def append_facts(base, folder, companyfacts, days):
    facts = copy.deepcopy(base)
    for key in ('history_vintages', 'prints', 'dividends', 'earnings_calendar', 'tranches'):
        date_key = 'start' if key == 'tranches' else 'published'
        facts[key] = [row for row in facts[key] if row[date_key] <= '2019-04-12']
    facts['sources'] = {key: obj for key, obj in facts['sources'].items() if obj['published'] <= '2019-04-12'}
    facts['rows'] = {key: rows for key, rows in facts['rows'].items() if key in facts['sources']}
    facts['batch'] = '2008 through early 2019 and April 2025 through early July 2026 reduced-data drafts'
    facts['tranches'].append({'start': START, 'end': END, 'includes_earnings_exhibits': True,
                              'coverage': 'Begins with Q1 2025. No snapshots from the intervening archive gap. '
                                          'Ends before Q2 2026 earnings, for which the exhibit financial tables are unavailable.',
                              'first_excluded_release': {'date': '2026-07-15', 'url': NEXT_RELEASE},
                              'accounting_basis': 'GAAP figures. The company’s aggregate adjusted measures include multiple '
                                                  'adjustments. Q3 2025 share denominators retain each original vintage.',
                              'release_calendar': 'Five original archived issuer earnings exhibits with SEC acceptance times.'})
    raw = companyfacts.read_bytes()
    assert sha256(raw).hexdigest() == PREDECESSOR_DIGEST, companyfacts
    archive = json.loads(raw)['facts']['us-gaap']
    history = copy.deepcopy(facts['history_vintages'][-1]['years'])
    historical_annuals(facts, history, folder, archive, days)

    fiscal_2025_release = None
    manifest = json.loads(SOURCE_MANIFEST.read_text())
    for metadata in sorted(manifest, key=lambda source: source['filing_or_release_date']):
        date = metadata['filing_or_release_date']
        statement = AuditedStatement(folder / Path(metadata['pinned_original_text']).name, metadata, days)
        period = statement.meta['period_end']
        facts['sources'][statement.source] = statement.metadata()
        if date == '2025-04-11':
            append_baseline(facts, statement, archive, days)
        if period == '2024-12-31':
            add_dividend(facts, statement, r'approved BlackRock.s quarterly dividend of \$([\d.]+) per share')
        if date == '2026-01-15':
            add_dividend(facts, statement, r'quarterly cash dividend to \$([\d.]+) per share')
            fiscal_2025_release = release_full_year(statement)
            add_modern_annual(facts, history, statement, 2025, fiscal_2025_release)
        if statement.title == '10-K':
            if period == '2025-12-31':
                assert fiscal_2025_release == {field: pair[0] for field, pair in statement.pairs.items()}
            add_modern_annual(facts, history, statement, int(period[:4]))
        else:
            append_quarter(facts, statement, period)
        facts['rows'][statement.source] = statement.evidence
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originals', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = append_facts(json.loads(args.base_facts.read_text()), args.originals, args.companyfacts, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
