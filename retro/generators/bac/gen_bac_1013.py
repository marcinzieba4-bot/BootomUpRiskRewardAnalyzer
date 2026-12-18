"""Extend the frozen provisional BAC facts with 2010–2013 archive evidence."""

import argparse
from bisect import bisect_right
import csv
import json
import re
from pathlib import Path

from gen_bac_0809 import MIRROR, history, load_series, print_record
from extract_releases import releases

PERIODS = {
    '20100120071340': (2009, 4), '20100416070826': (2010, 1),
    '20100716082639': (2010, 2), '20101019070729': (2010, 3),
    '20110121073501': (2010, 4), '20110415071452': (2011, 1),
    '20110719071104': (2011, 2), '20111018070444': (2011, 3),
    '20120419070257': (2012, 1), '20120718070230': (2012, 2),
    '20121017070215': (2012, 3), '20130117070509': (2012, 4),
    '20130417070201': (2013, 1),
}


def baseline_columns(vintage, sources):
    """Restore the original FY2008 vintage's historical values and source dates."""
    ids_by_day = {sources[source]['published']: source for source in vintage['sources']}
    if len(ids_by_day) != len(vintage['sources']):
        raise ValueError('The baseline contains ambiguous annual source dates')
    columns = {}
    earnings = vintage['eps_normalized'].copy()
    for year, note in vintage.get('eps_excluded', {}).items():
        match = re.fullmatch(r'reported diluted EPS ([+-]\d+\.\d+); nonpositive annual earnings are excluded', note)
        if not match:
            raise ValueError(f'Could not recover excluded reported EPS for {year}')
        earnings[year] = float(match[1])
    for year, eps in earnings.items():
        if vintage['eps_published'][year] != vintage['shares_published'][year]:
            raise ValueError(f'Baseline EPS and shares have different source dates in {year}')
        values = {'eps': eps, 'revenue': round(vintage['revenue_usd_b'][year] * 1000),
                  'diluted_shares_thousands': round(vintage['diluted_shares_m'][year] * 1000)}
        columns[int(year)] = (values, ids_by_day[vintage['eps_published'][year]])
    return columns


def extend_filings(base, docs, manifest, days, *, fiscal_base, start, end, expected_filings=16):
    if not base.get('draft') or base['history_vintages'][-1]['fy_label'] != fiscal_base:
        raise ValueError(f'The frozen provisional BAC fact sheet through {fiscal_base} is required')
    if len(docs) != expected_filings:
        raise ValueError(f'This tranche requires {expected_filings} distinct annual and quarterly documents')
    sources = base['sources']
    latest = base['history_vintages'][-1]
    vintages = [{'columns': baseline_columns(latest, sources)}]
    prints = []
    dates = set()
    for filing in sorted(docs, key=lambda x: x['filed_date']):
        date, form = filing['filed_date'], filing['form']
        if not start <= date <= end or date in dates:
            raise ValueError(f'Duplicate or out-of-period archive filing {date}')
        dates.add(date)
        verified = manifest[date]
        if not filing['accession'] or (form, filing['accession']) != (verified['form'], verified['accession']):
            raise ValueError(f'Could not reconcile archived accession for {date}')
        folder = 'scraped_10k' if form == '10-K' else 'scraped_10q'
        accession = filing['accession']
        filing['published'] = days[bisect_right(days, date)]
        filing['period_end'] = verified['period_end']
        filing['id'] = 'BAC' + form.replace('-', '') + date.replace('-', '')
        sources[filing['id']] = {
            'published': filing['published'], 'title': f'BAC Form {form} filed {date}',
            'url': f'{MIRROR}/data/{folder}/0000070858/0000070858_{date}.html',
            'supports': f'Original filing document; selected financial data; accession {accession}',
        }
        if form == '10-K':
            vintage = history(vintages, sources, filing)
            excluded = {y: f'reported diluted EPS {v:+.2f}; nonpositive annual earnings are excluded'
                        for y, v in vintage['eps_normalized'].items() if v <= 0}
            vintage['eps_excluded'] = excluded
            vintage['eps_normalized'] = {y: v for y, v in vintage['eps_normalized'].items() if y not in excluded}
            vintages.append(vintage)
        prints.append(print_record(filing))
    base['history_vintages'].extend({k: v for k, v in x.items() if k != 'columns'} for x in vintages[1:])
    base['prints'].extend(prints)
    return base


def extend(base, docs, manifest, corpus):
    days = sorted(load_series('BAC'))
    extend_filings(base, docs, manifest, days, fiscal_base='FY08', start='2010-01-01', end='2013-12-31')
    earnings, _ = releases(corpus, days, base['sources'], periods=PERIODS, dividend_events={})
    base['release_evidence'].extend(earnings)
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-facts', type=Path, required=True)
    parser.add_argument('--financial-rows', type=Path, required=True)
    parser.add_argument('--filing-manifest', type=Path, required=True)
    parser.add_argument('--corpus', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    base = json.loads(args.base_facts.read_text(encoding='utf-8'))
    rows = json.loads(args.financial_rows.read_text(encoding='utf-8'))
    with args.filing_manifest.open(encoding='utf-8', newline='') as f:
        manifest = {r['filing_date']: r for r in csv.DictReader(f) if r['ticker'] == 'BAC'}
    result = extend(base, rows, manifest, args.corpus)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC with four annual vintages, 16 quarterly tables, and', len(PERIODS), '8-K earnings releases.')


if __name__ == '__main__':
    main()
