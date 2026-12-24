"""Extend provisional BAC facts through 2017 with archived filings and dated releases."""

import argparse
import csv
import json
from pathlib import Path
import re

from gen_bac_0809 import load_series
from gen_bac_1013 import extend_filings

START = '2014-01-01'
END = '2017-12-31'
EXHIBIT_REPO = 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/'

# Literal excerpts of management's reported quarter EPS, confirmed in the
# pinned calls. These dates establish public presentation, not SEC timestamps.
CALL_EPS = {
    '2014-01-15': (0.29, 'We earned $3.4 billion, or $0.29 per diluted share, this quarter'),
    '2014-04-16': (-0.05, 'We did record a loss of $276 million, or $0.05 per diluted share this quarter'),
    '2014-07-16': (0.19, 'We recorded earnings of $2.3 billion or $0.19 per diluted share this quarter'),
    '2014-10-15': (-0.01, 'that resulted in a loss of a penny per share'),
    '2015-01-15': (0.25, 'we recorded $3.1 billion of earnings or $0.25 per diluted share'),
    '2015-04-15': (0.27, 'we recorded $3.4 billion of earnings in the first quarter or $0.27 per diluted share'),
    '2015-07-15': (0.45, 'We recorded $5.3 billion of earnings in the second quarter or $0.45 per diluted share'),
    '2015-10-14': (0.37, 'we reported $4.5 billion in after tax earnings or $0.37 per diluted share'),
    '2016-01-19': (0.28, 'we reported $3.3 billion in earnings or $0.28 per diluted share'),
    '2016-04-14': (0.21, 'we reported $2.7 billion in earnings this quarter, or $0.21 per diluted share'),
    '2016-07-18': (0.36, 'We reported solid earnings of $4.2 billion after tax, or $0.36 per diluted share'),
    '2016-10-17': (0.41, 'We reported earnings of $5 billion or $0.41 per diluted share'),
    '2017-01-13': (0.40, 'reported earnings of $4.7 billion after-tax at $0.40 per diluted share'),
    '2017-04-18': (0.41, 'Our earnings per share were $0.41 per share; on a diluted basis'),
    '2017-07-18': (0.46, 'we earned $5.3 billion or $0.46 per diluted share'),
    '2017-10-13': (0.48, 'We earned $5.6 billion or diluted EPS of $0.48 per share this quarter'),
}

# The Jan 2016 exhibit excerpt carries dated acceptance metadata but does not
# retain the issuer's EPS table. Retain the exact January call EPS only there.
EXHIBITS = {
    '2015-01-15': ('data/8k_2015/005/BAC_0000070858_EX991_20150115_EX-99',
                   '20150115070130', '0001628280-15-000120', 0.36,
                   'Bank of America Reports Fourth-quarter 2014 Net Income of $3.1 Billion, or $0.25 per Diluted Share',
                   'Full-year 2014 Net Income of $4.8 Billion, or $0.36 per Diluted Share'),
    '2016-01-19': ('data/8k_2016/005/BAC_0000070858_EX991_20160119_EX-99',
                   '20160119065137', '0000070858-16-000118', None, None, None),
    '2017-01-13': ('data/8k_2017/005/BAC_0000070858_EX991_20170113_EX-99',
                   '20170113064706', '0000070858-17-000004', 1.50,
                   'EPS increased 48% to $0.40',
                   'Diluted earnings 1.50 1.31 0.40 0.41 0.27'),
}


def compact(text):
    return ' '.join(text.split())


def verify_quote(quote, text, path):
    if quote.casefold() not in compact(text).casefold():
        raise ValueError(f'Could not verify quoted earnings evidence in {path}: {quote}')


def add_earnings(facts, calendar, call_dir, exhibit_dir, trading_days):
    sources, evidence = facts['sources'], []
    for date, (eps, quote) in CALL_EPS.items():
        entry = calendar[date]
        if date not in trading_days or entry['call_time_et'] >= '16:00':
            raise ValueError(f'Call date or hour needs a new cutoff rule for {date}')
        call_path = call_dir / f'{date}.txt'
        call = call_path.read_text(encoding='utf-8')
        verify_quote(entry['transcript_header'], call, call_path)
        verify_quote(quote, call, call_path)
        key = 'BACCALL' + date.replace('-', '')
        source_kind = 'earnings call'
        sources[key] = {'published': date, 'title': f'BAC earnings call of {date}', 'url': entry['pinned_source'],
                        'supports': f"Reported diluted EPS in management remarks; call began {entry['call_time_et']} Eastern"}
        annual = None
        if date in EXHIBITS:
            stem, stamp, accession, annual, headline, annual_row = EXHIBITS[date]
            filename = stem.rsplit('/', 1)[1]
            meta = (exhibit_dir / (filename + '_metadata.json')).read_text(encoding='utf-8')
            if f'"sec_accepted_date": "{stamp}"' not in meta or accession + '.txt' not in meta:
                raise ValueError(f'Could not verify original 8-K metadata for {date}')
            if headline:
                exhibit_path = exhibit_dir / (filename + '_excerpt.txt')
                exhibit = exhibit_path.read_text(encoding='utf-8')
                verify_quote(headline, exhibit, exhibit_path)
                verify_quote(annual_row, exhibit, exhibit_path)
                key = 'BAC8K' + date.replace('-', '')
                source_kind = '8-K'
                sources[key] = {'published': date, 'title': f'BAC Form 8-K earnings exhibit of {date}',
                                'url': EXHIBIT_REPO + stem + '_excerpt.txt',
                                'supports': f'Original quarterly and annual EPS; accession {accession}; accept time {stamp[8:10]}:{stamp[10:12]}:{stamp[12:14]} Eastern'}
                quote = headline + '. ' + annual_row
            else:
                sources[key]['supports'] += f'; SEC submission metadata independently gives accession {accession}'
        fy, q = int(entry['fiscal_year']), int(entry['quarter'])
        release = {'fy': fy, 'q': q, 'quarter': f'Q{q} FY{fy % 100:02d}', 'eps': eps, 'source': key,
                   'source_kind': source_kind, 'published': date, 'filed': date, 'row': quote}
        if annual is not None:
            release['annual_eps'] = annual
        evidence.append(release)
    facts['release_evidence'].extend(evidence)


def add_dividends(facts, call_dir, mirror):
    date = '2014-10-15'
    call_path = call_dir / f'{date}.txt'
    verify_quote('we increased our quarterly common dividend to $0.05 a share during the quarter',
                 call_path.read_text(encoding='utf-8'), call_path)
    facts['dividends'].append({'published': date, 'quarterly': 0.05, 'source': 'BACCALL20141015',
                              'note': 'Management confirmed the increased quarterly rate of $0.05 on the earnings call.'})
    for date, rate in [('2016-08-01', 0.075), ('2017-07-31', 0.12)]:
        rows = mirror / '10-Q' / f'0000070858_{date}.rows.txt'
        verify_quote(f'declared a quarterly common stock dividend of ${rate:g} per share',
                     rows.read_text(encoding='utf-8'), rows)
        key = 'BAC10Q' + date.replace('-', '')
        facts['dividends'].append({'published': facts['sources'][key]['published'], 'quarterly': rate, 'source': key,
                                  'note': f'Board declared ${rate:g} per share; the rate is available from the archived filing date.'})


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'financial-rows', 'filing-manifest', 'call-calendar', 'call-dir', 'exhibit-dir', 'mirror', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    return p.parse_args()


def main():
    a = arguments()
    facts = json.loads(a.base_facts.read_text(encoding='utf-8'))
    financials = json.loads(a.financial_rows.read_text(encoding='utf-8'))
    with a.filing_manifest.open(encoding='utf-8', newline='') as f:
        manifest = {r['filing_date']: r for r in csv.DictReader(f) if r['ticker'] == 'BAC'}
    with a.call_calendar.open(encoding='utf-8', newline='') as f:
        calendar = {r['call_date']: r for r in csv.DictReader(f) if r['ticker'] == 'BAC' and START <= r['call_date'] <= END}
    days = sorted(load_series('BAC'))
    extend_filings(facts, financials, manifest, days, fiscal_base='FY12', start=START, end=END)
    add_earnings(facts, calendar, a.call_dir, a.exhibit_dir, days)
    add_dividends(facts, a.call_dir, a.mirror)
    a.output.write_text(json.dumps(facts, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC with four annual vintages, 16 quarterly tables, 16 dated earnings observations, and three dividends.')


if __name__ == '__main__':
    main()
