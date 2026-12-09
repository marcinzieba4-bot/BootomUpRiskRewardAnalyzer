"""Extract evidence from the original SEC table rows retained in the filing archive.

This is a source inventory, not a retrospective fact sheet. The filing archive
records dates, but it does not preserve acceptance times or 8-K releases.
"""

import argparse
import json
from pathlib import Path
import re

FIRST = '2005-01-01'
LAST = '2009-12-31'
ROW_NAMES = {
    'net_interest_income': r'Net interest income',
    'noninterest_income': r'(?:Total )?Noninterest income(?: \(loss\))?',
    'revenue': r'Total revenue(?:, net of interest expense)?',
    'provision': r'Provision for credit losses',
    'securities_gains': r'Gains(?: \(losses\))? on sales of debt securities',
    'expense': r'(?:Total |All other )?Noninterest expense(?:, before merger and restructuring charges)?',
    'goodwill_impairment': r'Goodwill impairment',
    'merger_charges': r'Merger and restructuring charges',
    'pretax': r'(?:Income|Loss|Income \(loss\)) before income taxes',
    'tax': r'Income tax (?:expense(?: \(benefit\))?|benefit)',
    'net_income': r'Net income(?: \(loss\))?',
    'diluted_shares_thousands': r'Average diluted common shares issued and outstanding(?:\s*\(in (?:thousands|millions)\))?',
    'eps': r'Diluted earnings(?: \(loss\))?',
    'dividends_paid': r'Dividends paid',
    'loans': r'Total loans and leases',
    'npa': r'Nonperforming (?:assets(?: measured at historical cost)?|loans, leases and\s*foreclosed properties)',
    'tier1_pct': r'Tier 1(?: capital)?',
}
REQUIRED = {
    'net_interest_income', 'noninterest_income', 'revenue', 'provision',
    'expense', 'pretax', 'tax', 'net_income', 'diluted_shares_thousands',
    'eps', 'dividends_paid', 'loans', 'tier1_pct',
}


def number(cell):
    c = cell.replace(',', '').replace('%', '').replace('$', '').strip()
    if c in {'–', '—', '-'}:
        return 0
    if re.fullmatch(r'\([0-9.]+\)', c):
        c = '-' + c[1:-1]
    return float(c) if '.' in c else int(c)


def extract(path, lines, start, end):
    whole = {}
    for key, pattern in ROW_NAMES.items():
        rows = [r for r in lines[start:end] if re.fullmatch(pattern, re.sub(r'\s*\([\d, ]+\)$', '', r.split(' | ', 1)[0]), re.I) and ' | ' in r]
        if len(rows) > 1:
            raise ValueError(f'{path}: duplicate {key}: {rows!r}')
        if not rows:
            if key in REQUIRED:
                raise ValueError(f'{path}: missing {key} in rows {start + 1}–{end}')
            continue
        raw = rows[0]
        values = [number(c) for c in raw.split(' | ')[1:]]
        if key == 'diluted_shares_thousands':
            header = '\n'.join(lines[start:start + 5]).lower()
            row_label = raw.split(' | ', 1)[0].lower()
            if 'in millions' in row_label or ('in thousands' not in row_label and '\n(in millions,' in header):
                values = [v * 1000 for v in values]
        whole[key] = {'row': raw, 'values': values}
    n = len(whole['revenue']['values'])
    if any(len(r['values']) != n for r in whole.values()):
        raise ValueError(f'{path}: inconsistent number of columns')
    values = {k: v['values'] for k, v in whole.items()}
    get = lambda key: values.get(key, [0] * n)
    for i, rev in enumerate(values['revenue']):
        if values['net_interest_income'][i] + values['noninterest_income'][i] != rev:
            raise ValueError(f'{path}: revenue differs from its components in column {i}')
        expected = rev - values['provision'][i] - values['expense'][i] - get('merger_charges')[i] - get('goodwill_impairment')[i] + get('securities_gains')[i]
        if expected != values['pretax'][i]:
            raise ValueError(f'{path}: pretax differs from its components in column {i}: {expected}')
        if values['pretax'][i] - values['tax'][i] != values['net_income'][i]:
            raise ValueError(f'{path}: tax bridge differs in column {i}')
    return whole


def accession_map(directory):
    log = (directory / 'log.txt').read_text()
    return dict(re.findall(r'The file for date: (\d{4}-\d{2}-\d{2}) exists, acc no\.: (\d{10}-\d{2}-\d{6})', log))


def tables(path, kind):
    lines = path.read_text().splitlines()
    out = {}
    labels = {'quarterly': 'Selected Quarterly Financial Data'}
    if kind == '10-K':
        labels['annual'] = r'Five[- ]Year Summary of Selected Financial Data'
    for title, pattern in labels.items():
        candidates = [i for i, r in enumerate(lines) if re.fullmatch(fr'(?:Table [\w]+\s*(?:\|\s*)?)?{pattern}(?:\s*\([0-9]+\))?', r, re.I)]
        start = next((i for i in candidates if any('Income statement' in j for j in lines[i:i+10])), None)
        if start is None:
            continue
        end = next(i for i, row in enumerate(lines[start:], start) if re.match(r'^Tier 1(?: capital)?(?: \([\d, ]+\))? \| ', row, re.I)) + 1
        try:
            out[title] = extract(path, lines, start, end)
        except ValueError as exc:
            print(exc)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mirror', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--start', default=FIRST)
    p.add_argument('--end', default=LAST)
    args = p.parse_args()
    filings = []
    for kind in ('10-K', '10-Q'):
        folder = args.mirror / kind
        accessions = accession_map(folder)
        for path in sorted(folder.glob('*.rows.txt')):
            date = path.name.removeprefix('0000070858_').removesuffix('.rows.txt')
            if not args.start <= date <= args.end:
                continue
            observed = tables(path, kind)
            if not observed:
                continue
            accession = accessions.get(date)
            filings.append({'form': kind, 'filed_date': date, 'accession': accession, 'tables': observed})
    args.output.write_text(json.dumps(filings, indent=2) + '\n')
    for filing in filings:
        print(filing['form'], filing['filed_date'], filing['accession'], ', '.join(filing['tables']))


if __name__ == '__main__':
    main()
