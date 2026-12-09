#!/usr/bin/env python3
"""Extract the reduced-data BLK 2008-2009 facts from local 10-K/10-Q rows.

Input files are the original HTML documents as mirrored in the pinned public
archive in each source record, converted with retro/tools/html2rows.py. Filing
acceptance and earnings 8-K exhibits are unavailable in that archive. Each
fact is admitted on the first trading day strictly after its filing date.

Use the dated files named in ANNUALS and QUARTERLIES and place the converted
rows in a scratch directory:
    python3 -I retro/tools/html2rows.py 0001364742_<DATE>.html > 0001364742_<DATE>.rows.txt
    python3 retro/generators/blk/gen_blk_0809.py <rows-directory>

The 2007 annual report supplies pre-2008 Rule T inputs. The 2008 and 2009
annual reports supply Q4 tables. Q4 advisory fees are the annual total less the
nine-month value, retaining the precision of the coarser of those reports.
"""

import argparse
import bisect
import json
from pathlib import Path
import re
import sys

RETRO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RETRO))
from build_acn import load_series

MIRROR = 'https://github.com/mrafayaleem/equity-portfolio-prediction/blob/99c174c9aa57664f99d25ab067eeb605cf04dc76'
CIK = '0001364742'
ANNUALS = {
    '2007-03-13': (2006, None),
    '2008-02-28': (2007, '0001193125-08-041884'),
    '2009-03-02': (2008, '0001193125-09-041298'),
}
QUARTERLIES = {
    '2007-08-10': (2007, 2, None),
    '2007-11-08': (2007, 3, None),
    '2008-05-09': (2008, 1, '0001193125-08-109678'),
    '2008-08-08': (2008, 2, '0001193125-08-171608'),
    '2008-11-07': (2008, 3, '0001193125-08-230033'),
    '2009-05-08': (2009, 1, '0001193125-09-105532'),
    '2009-08-07': (2009, 2, '0001193125-09-168969'),
    '2009-11-06': (2009, 3, '0001193125-09-227485'),
}


# Pinned Reuters archive of issuer Business Wire headlines and timestamps.
# Only the dates below are used to choose the weekly model date. The headline
# archive cannot date features from the body of an unretrieved release.
REUTERS_ARCHIVE = 'https://github.com/mike0sv/Reuters-full-data-set/blob/f364f74ff3ac1652f16ac9127405684d000230b7/data'
RELEASES = (
    ('2008-01-17', 'Q4 2007', '07:00 EST', '125290+17-Jan-2008'),
    ('2008-04-16', 'Q1 2008', '07:00 EDT', '117599+16-Apr-2008'),
    ('2008-07-17', 'Q2 2008', '07:08 EDT', '105717+17-Jul-2008'),
    ('2008-10-21', 'Q3 2008', '07:00 EDT', '123696+21-Oct-2008'),
    ('2009-01-21', 'Q4 2008', '07:00 EST', '128221+21-Jan-2009'),
    ('2009-04-21', 'Q1 2009', '07:40 EDT', '117451+21-Apr-2009'),
    ('2009-07-21', 'Q2 2009', '07:30 EDT', '105722+21-Jul-2009'),
    ('2009-10-20', 'Q3 2009', '07:30 EDT', '114204+20-Oct-2009'),
)


def release_calendar(releases=RELEASES):
    events = []
    for date, quarter, timestamp, wire_id in releases:
        day = date.replace('-', '')
        events.append({'published': date, 'quarter': quarter, 'time': timestamp,
                       'url': f'https://www.reuters.com/article/pressRelease/idUS{wire_id}+BW{day}',
                       'archive_url': f'{REUTERS_ARCHIVE}/{day}.pkl',
                       'supports': 'Earnings release timestamp for weekly schedule only'})
    return events


def number(cell):
    cell = cell.strip().replace(',', '').replace('$', '')
    if cell in {'—', '–', '-'}:
        return 0
    if cell.startswith('(') and cell.endswith(')'):
        return -float(cell[1:-1])
    return float(cell)


class Filing:
    def __init__(self, path, date, days, form, accession):
        self.path = path / f'{CIK}_{date}.rows.txt'
        self.lines = self.path.read_text().splitlines()
        self.published = days[bisect.bisect_right(days, date)]
        self.date = date
        self.source = f'BLK-{date}'
        mirror_url = f'{MIRROR}/data/scraped_{form}/{CIK}/{CIK}_{date}.html'
        self.metadata = {'published': self.published, 'filing_date': date,
                         'title': f'BlackRock Form {form.upper().replace("10", "10-")}, filed {date}',
                         'url': mirror_url, 'supports': 'As-filed financial rows, as detailed in the fact sheet'}
        if accession:
            self.metadata['original_filing'] = (f'https://www.sec.gov/Archives/edgar/data/{int(CIK)}/'
                                                f'{accession.replace("-", "")}/{accession}-index.htm')
        self.rows = {}

    def find(self, pattern, start=0, stop=None):
        for index in range(start, min(stop or len(self.lines), len(self.lines))):
            if re.search(pattern, self.lines[index], flags=re.I):
                return index
        raise ValueError(f'{self.path.name}: missing {pattern} from line {start + 1} to {stop}')

    def values(self, name, pattern, start, stop=None, count=None):
        line = self.lines[self.find(pattern, start, stop)]
        fields = line.split(' | ')[1:]
        if count is not None:
            assert len(fields) >= count, (name, line)
            fields = fields[:count]
        self.rows[name] = line
        return [number(field) for field in fields]


def annual_report(filing, year):
    cover = filing.find(rf'^For the fiscal year ended December 31, {year}$', stop=15)
    filing.rows['fiscal period'] = filing.lines[cover]
    start = filing.find(r'^Item 6\. \| SELECTED FINANCIAL DATA$')
    count = 5
    dollars = 1 if year == 2008 else 1000
    rev = filing.values('annual revenue', r'^Total revenue \|', start, start + 35, count)
    expense = filing.values('annual expense', r'^Total expenses? \|', start, start + 35, count)
    op = filing.values('annual operating income', r'^Operating income \|', start, start + 35, count)
    fee = filing.values('annual advisory fees', r'^Investment advisory and administration fees:? \|', start, start + 35, count)
    eps = filing.values('annual EPS', r'^Diluted earnings \|', start, start + 44, count)
    aum = filing.values('annual assets under management', r'^Total assets under management \|', start, start + 95, count)
    shares = filing.values('annual diluted shares', r'^Diluted weighted average shares outstanding', start, start + 200, 3)
    taxes = filing.values('annual tax', r'^Income tax(?:es| expense) \|', start, start + 34, 1)[0]
    pretax = filing.values('annual pre-tax income', r'^Income before income taxes and (?:non-controlling|minority) interest', start, start + 34, 1)[0]
    returned = {}
    for i, fy in enumerate(range(year, year - count, -1)):
        returned[fy] = dict(revenue=rev[i] / dollars, expense=expense[i] / dollars, op=op[i] / dollars,
                            fee=fee[i] / dollars, eps=eps[i], assets=aum[i], source=filing.source)
        if i < len(shares):
            returned[fy]['shares'] = shares[i] / 1e6
    if year == 2006:
        start = filing.find(r'^Selected GAAP Financial Results$')
        revenue = filing.values('FY01-06 revenue', r'^Revenue \|', start, start + 10, 6)[-1] / 1000
        operating_income = filing.values('FY01-06 operating income', r'^Operating income \|', start, start + 10, 6)[-1] / 1000
        earnings = filing.values('FY01-06 EPS', r'^Diluted earnings per share \|', start, start + 10, 6)[-1]
        assets_start = filing.find(r'^By Asset Class$', 0, start)
        assets = filing.values('FY01-06 assets under management', r'^Total \|', assets_start, start, 6)[-1]
        returned[2001] = dict(revenue=revenue, expense=revenue-operating_income, op=operating_income,
                              eps=earnings, assets=assets, source=filing.source)
    return returned, taxes / pretax


def quarterly_report(filing, year, quarter):
    quarter_end = ('March 31', 'June 30', 'September 30')[quarter - 1]
    cover = filing.find(rf'^For the quarterly period ended {quarter_end}, {year}$', stop=15)
    filing.rows['fiscal period'] = filing.lines[cover]
    start = filing.find(r'^Total revenue \|')
    dollars = 1 if year == 2009 else 1000
    count = 2 if quarter == 1 else 4
    rev = filing.values('quarterly revenue', r'^Total revenue \|', start, start + 1, count)
    exp = filing.values('quarterly expense', r'^Total expenses? \|', start, start + 22, count)
    op = filing.values('quarterly operating income', r'^Operating income \|', start, start + 26, count)
    shares_start = filing.find(r'^Weighted-average (common )?shares outstanding', start, start + 55)
    eps = filing.values('quarterly EPS', r'^Diluted \|', start, shares_start, count)
    shares = filing.values('quarterly diluted shares', r'^Diluted \|', shares_start, shares_start + 6, count)
    aum = filing.values('quarterly assets under management', r'^Assets under management(?: \(\$ in millions\))? \| [\d,]+ \|',
                        shares_start, None, 2)
    if year > 2007:
        fee = filing.values('quarterly advisory fees', r'^Investment advisory and administration(?: base and performance)? fees \|',
                            max(0, start - 20), start, count)
    else:
        fee = filing.values('quarterly advisory fees', r'^Total investment advisory and administration fees \|', shares_start, None, 2)
        if quarter == 3:
            nine_month_table = filing.find(r'^Operating results for the nine months ended September 30, 2007 as compared with', shares_start)
            fee += filing.values('nine-month advisory fees', r'^Total investment advisory and administration fees \|',
                                  nine_month_table, nine_month_table + 22, 2)
    return [dict(revenue=rev[i] / dollars, expense=exp[i] / dollars, op=op[i] / dollars, fee=fee[i] / dollars,
                 eps=eps[i], shares=shares[i] / 1e6, assets=aum[i], source=filing.source) for i in range(2)], [value / dollars for value in fee]


def fourth_quarter(filing, year, annual, nine_months):
    start = filing.find(r'^[0-9]+\. \| Selected Quarterly Financial Data')
    dollars = 1 if year == 2008 else 1000
    out = []
    for i, fy in enumerate((year, year - 1)):
        start = filing.find(rf'^{fy}$', start, start + 35)
        rev = filing.values(f'Q4 FY{fy} revenue', r'^Revenue \|', start, start + 5, 4)[-1] / dollars
        op = filing.values(f'Q4 FY{fy} operating income', r'^Operating income \|', start, start + 7, 4)[-1] / dollars
        sh = filing.find(r'^Weighted-average shares outstanding:', start, start + 13)
        eps = filing.values(f'Q4 FY{fy} EPS', r'^Diluted \|', start, sh, 4)[-1]
        shares = filing.values(f'Q4 FY{fy} diluted shares', r'^Diluted \|', sh, sh + 5, 4)[-1] / 1e6
        fee = annual[fy]['fee'] - nine_months[i + 2]
        out.append(dict(revenue=rev, op=op, expense=rev-op, assets=annual[fy]['assets'], fee=round(fee, 0 if year == 2008 else 3), eps=eps,
                        shares=shares, source=filing.source,
                        fee_source=QUARTERLY_SOURCES[(year, 3)]))
    return out


QUARTERLY_SOURCES = {(fy, quarter): f'BLK-{day}' for day, (fy, quarter, _) in QUARTERLIES.items()}


def build_facts(paths, days):
    filings = {}
    vintages = []
    prints = []
    nine_months = {}
    dividends = []
    years = {}
    for date in sorted(set(ANNUALS) | set(QUARTERLIES)):
        if date in ANNUALS:
            year, accession = ANNUALS[date]
            filing = Filing(paths, date, days, '10k', accession)
            annual, tax = annual_report(filing, year)
            declaration_pattern = r'Board of Directors approved .*quarterly dividend (?:to|of) \$([0-9.]+)'
            dividend_row = filing.lines[filing.find(declaration_pattern)]
            quarterly = number(re.search(declaration_pattern, dividend_row, re.I)[1])
            filing.rows['declared quarterly dividend'] = dividend_row
            if not dividends or dividends[-1]['quarterly'] != quarterly:
                dividends.append({'published': filing.published, 'source': filing.source, 'quarterly': quarterly})
            for y, annual_fact in annual.items():
                old = years.get(y, {})
                years[y] = {**old, **annual_fact}
                if 'shares' in old and 'shares' not in annual_fact:
                    years[y]['shares_source'] = old.get('shares_source', old['source'])
                elif 'shares' in annual_fact:
                    years[y]['shares_source'] = annual_fact['source']
            vintages.append({'published': filing.published, 'source': filing.source, 'year': year,
                             'tax_rate': tax, 'years': {y: dict(fact) for y, fact in sorted(years.items())}})
            if year in nine_months:
                current, prior = fourth_quarter(filing, year, annual, nine_months[year])
                prints.append({'published': filing.published, 'source': filing.source, 'fy': year, 'q': 4,
                               'quarter': f'Q4 {year}', 'current': current, 'prior': prior})
        else:
            year, quarter, accession = QUARTERLIES[date]
            filing = Filing(paths, date, days, '10q', accession)
            (current, prior), cumulative = quarterly_report(filing, year, quarter)
            prints.append({'published': filing.published, 'source': filing.source, 'fy': year, 'q': quarter,
                           'quarter': f'Q{quarter} {year}', 'current': current, 'prior': prior})
            if quarter == 3:
                nine_months[year] = cumulative
        filings[filing.source] = filing
    return {
        'ticker': 'BLK', 'batch': '2008-2009 reduced data (draft)',
        'publication_rule': 'First trading day strictly after filing. The 8-K release inventory is unavailable.',
        'earnings_calendar': release_calendar(),
        'sources': {key: obj.metadata for key, obj in filings.items()},
        'history_vintages': vintages, 'prints': prints, 'dividends': dividends,
        'rows': {key: obj.rows for key, obj in filings.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('filings', type=Path)
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = build_facts(args.filings, sorted(load_series('BLK')))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
