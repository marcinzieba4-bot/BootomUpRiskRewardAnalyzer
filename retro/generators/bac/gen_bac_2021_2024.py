"""Extend the frozen BAC draft with the original 2020 Q4 to 2024 Q3 exhibits."""

import argparse
from bisect import bisect_right
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from gen_bac_0809 import RETRO, history, load_series, print_record
from gen_bac_1013 import baseline_columns

START = '2021-04-16'
END = '2024-12-31'
ARCHIVE = 'https://github.com/nssy2000/ARP_Citibank_NS/blob/b611fee18b1bb35bd87d164abf1d731df36f4ff6'
PROVENANCE = ARCHIVE + '/data/backfill_provenance.csv'
QUARTERS = ('First', 'Second', 'Third', 'Fourth')
PERIOD_END = ('03-31', '06-30', '09-30', '12-31')
INCOME_ROWS = {
    'net_interest_income': 'Net interest income',
    'noninterest_income': 'Noninterest income',
    'revenue': 'Total revenue, net of interest expense',
    'provision': 'Provision for credit losses',
    'expense': 'Noninterest expense',
    'pretax': 'Income before income taxes',
    'tax': 'Income tax expense',
    'diluted_shares_thousands': 'Average diluted common shares issued and outstanding',
    'eps': 'Diluted earnings',
    'dividends_paid': 'Dividends paid',
}
NUMBER = r'\(?-?\d[\d,]*(?:\.\d+)?\)?'


def read_values(text, label, count):
    match, = re.findall(r'(?<!\w)' + re.escape(label) + r'\s+((?:\$?\s*' + NUMBER + r'\s*%?\s*)+)', text)
    tokens = re.findall(NUMBER, match)
    if len(tokens) != count:
        raise ValueError(f'Expected {count} columns for {label}, found {tokens}')
    return [float(s.replace(',', '').replace('(', '-').replace(')', '')) for s in tokens]


def extract(path, year, quarter, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Original exhibit hash mismatch for {path.name}')
    rows_path = path.with_suffix('.rows.txt')
    # Regenerate parsed text from the verified original.
    subprocess.run([sys.executable, '-I', str(RETRO / 'tools' / 'html2rows.py'), str(path)],
                   check=True, stdout=subprocess.DEVNULL)
    lines = rows_path.read_text(encoding='utf-8').splitlines()
    exhibit_stem = PERIOD_END[quarter - 1].replace('-', '') + str(year) + 'ex991'
    if exhibit_stem not in lines[0].lower():
        raise ValueError(f'Unexpected exhibit heading for {path.name}')
    selected, = (line for line in lines if 'Selected Financial Data' in line and 'Summary Average Balance Sheet' in line)
    income = selected.split('Summary Period-End Balance Sheet', 1)[0]
    avg = selected.split('Summary Average Balance Sheet', 1)[1]
    end = avg.index('Total earning assets')
    previous = f'{QUARTERS[(quarter - 2) % 4]} Quarter {year - (quarter == 1)}'
    current = f'{QUARTERS[quarter - 1]} Quarter'
    period_order = f'{current} {year} {previous} {current} {year - 1}Summary Income Statement'
    if period_order not in income or '(In millions, except per share data)' not in income:
        raise ValueError(f'Unexpected column order or units for {path.name}')
    if quarter != 1 and f'{period_order} {year} {year - 1} Net interest income' not in income:
        raise ValueError(f'Unexpected year-to-date column order for {path.name}')
    count = 3 if quarter == 1 else 5
    fields = {k: read_values(income, label, count) for k, label in INCOME_ROWS.items()}
    fields['diluted_shares_thousands'] = [round(x * 1000) for x in fields['diluted_shares_thousands']]
    fields['loans'] = read_values(avg[:end], 'Total loans and leases', count)
    labels = re.findall(r'Total nonperforming loans, leases and foreclosed properties \(\d+\)', selected)
    label, = labels
    npa = read_values(selected, label, 3)
    capital, = (line for line in lines if 'Common equity tier 1 capital ratio - Standardized approach' in line)
    cet1 = read_values(capital, 'Common equity tier 1 capital ratio - Standardized approach', 3)
    reconciled = ('revenue', 'net_interest_income', 'noninterest_income', 'provision', 'expense', 'pretax')
    for rev, nii, non, prov, exp, pretax in zip(*(fields[k] for k in reconciled)):
        if rev != nii + non or pretax != rev - prov - exp:
            raise ValueError(f'Unreconciled consolidated GAAP statement for {path.name}')
    quarterly = {k: {'values': v[-3:]} for k, v in fields.items()}
    quarterly.update(npa={'values': npa}, tier1_pct={'values': cet1})
    result = {'quarterly': quarterly}
    if quarter == 4:
        result['annual'] = {k: {'values': v[:2]} for k, v in fields.items()}
    return result


def extend(facts, manifest, directory, days):
    required = [(2020, 4), *((y, q) for y in range(2021, 2025) for q in range(1, 5) if (y, q) != (2024, 4))]
    if [(int(r['year']), int(r['quarter'])) for r in manifest] != required:
        raise ValueError('Expected the chronological 2020 Q4 to 2024 Q3 original release set')
    if facts.get('provisional_through') != '2019-04-26' or facts['history_vintages'][-1]['fy_label'] != 'FY18':
        raise ValueError('The frozen BAC fact sheet through the early-2019 bridge is required')
    sources = facts['sources']
    vintages = [{'columns': baseline_columns(facts['history_vintages'][-1], sources)}]
    dividend = facts['dividends'][-1]['quarterly']
    for release in manifest:
        year, quarter = int(release['year']), int(release['quarter'])
        date = release['release_date']
        published = days[bisect_right(days, date)]
        if date not in days or not '2021-01-19' <= date <= END:
            raise ValueError(f'Unexpected release date {date}')
        key = 'BAC8K' + date.replace('-', '')
        tables = extract(directory / release['filename'], year, quarter, release['sha256'])
        filing = {'period_end': f'{year}-{PERIOD_END[quarter - 1]}', 'filed_date': date,
                  'published': published, 'id': key, 'tables': tables}
        sources[key] = {'published': published, 'title': f'BAC Form 8-K Exhibit 99.1 of {date}',
                        'url': release['url'], 'source_date_url': PROVENANCE,
                        'supports': f"Original preliminary consolidated GAAP operating, credit and capital tables; accession {release['accession']}; report dated {date}, used from the following session"}
        filing_print = print_record(filing, (0, 1, 2))
        filing_print.update(source_kind='earnings exhibit', capital_label='Standardized common equity Tier 1 capital ratio',
                            release_time='Conservatively treated as available before the open on the session after the exhibit date',
                            note='Operating measures and contemporaneous comparisons are from the original earnings exhibit; current-period figures are preliminary')
        facts['prints'].append(filing_print)
        facts['release_evidence'].append({'fy': year, 'q': quarter, 'quarter': filing_print['quarter'],
                                         'eps': filing_print['eps_q'], 'source': key, 'source_kind': 'earnings exhibit',
                                         'published': published, 'release_date': date})
        if quarter == 4:
            vintages.append(history(vintages, sources, filing))
        paid = filing_print['quarterly_dividend_paid']
        if paid != dividend:
            note = f"The exhibit reports USD {paid:.2f} paid per common share in {filing_print['quarter']}, annualized"
            facts['dividends'].append({'published': published, 'quarterly': paid, 'source': key, 'note': note})
            dividend = paid
    facts['history_vintages'].extend({k: v for k, v in x.items() if k != 'columns'} for x in vintages[1:])
    facts['provisional_ranges'] = [['2008-01-01', facts['provisional_through']], [START, END]]
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'manifest', 'exhibits', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    a = parser.parse_args()
    facts = json.loads(a.base_facts.read_text(encoding='utf-8'))
    with a.manifest.open(encoding='utf-8', newline='') as f:
        extend(facts, list(csv.DictReader(f)), a.exhibits, sorted(load_series('BAC')))
    a.output.write_text(json.dumps(facts, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC with 16 original operating tables and four annual statement vintages.')


if __name__ == '__main__':
    main()
