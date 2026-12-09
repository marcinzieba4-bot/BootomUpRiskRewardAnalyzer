"""Build internal draft facts from selected tables in mirrored original filings.

This draft is not eligible for the retrospective archive. Release exhibits, exact
acceptance times, dividend declarations, management guidance, and EPS
normalization checks are pending. It processes no files published after 2009.
"""

from bisect import bisect_right
import argparse
import json
from pathlib import Path
import sys

RETRO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RETRO))
from build_acn import load_series
from build_wfc import derived, rule_t_value, RULE_T_KEYS
from extract_releases import releases

MIRROR = 'https://github.com/mrafayaleem/equity-portfolio-prediction/blob/99c174c9aa57664f99d25ab067eeb605cf04dc76'


def pct(a, b):
    return round((b / a - 1) * 100, 1)


def column(table, n):
    vals = {k: v['values'][n] for k, v in table.items()}
    # The table's pre-restructuring expense and separately reported charges
    # reconcile to GAAP pretax only when both are included.
    vals['expense'] += vals.get('merger_charges', 0) + vals.get('goodwill_impairment', 0)
    return vals


def history(vintages, sources, filing):
    date = filing['published']
    table = filing['tables']['annual']
    fy = int(filing['filed_date'][:4]) - 1
    historic = {y: x for v in vintages for y, x in v['columns'].items()}
    historic.update({fy - i: (column(table, i), filing['id']) for i in range(len(table['eps']['values']))})
    vals = {y: x for y, x in sorted(historic.items()) if fy - 9 <= y <= fy}
    current, _ = vals[fy]
    prior, _ = vals[fy - 1]
    source_ids = list(dict.fromkeys([filing['id'], *(s for _, s in vals.values())]))
    margin = round(current['pretax'] / current['revenue'] * 100, 2)
    return {
        'columns': vals,
        'published': date,
        'sources': source_ids,
        'fy_label': f'FY{fy % 100:02d}',
        'eps_normalized': {str(y): x['eps'] for y,(x, _) in vals.items()},
        'eps_published': {str(y): sources[s]['published'] for y,(_, s) in vals.items()},
        'diluted_shares_m': {str(y): x['diluted_shares_thousands'] / 1000 for y,(x, _) in vals.items()},
        'shares_published': {str(y): sources[s]['published'] for y,(_, s) in vals.items()},
        'revenue_usd_b': {str(y): x['revenue'] / 1000 for y,(x, _) in vals.items()},
        'prev_fy_sales_growth': pct(prior['revenue'], current['revenue']),
        'prev_fy_op_margin': margin, 'prev_fy_op_margin_note': 'income before income taxes / total revenue',
        'prev_fy_pretax_margin': margin, 'prev_fy_pretax_margin_note': 'income before income taxes / total revenue',
        'prev_fy_credit_cost': round(current['provision'] / current['revenue'] * 100, 2),
        'tax_rate': round(current['tax'] / current['pretax'], 4),
        'tax_note': 'income tax expense / income before income taxes',
        'groups': [[label, current[key] / 1000, pct(prior[key], current[key])] for label,key in
                   [('Net interest income','net_interest_income'), ('Noninterest income','noninterest_income')]],
        'groups_basis': f'FY{fy % 100:02d} income statement revenue components',
        'margin_signal_name': 'Pre-tax margin change',
        'normalization': 'Reported GAAP diluted EPS; one-off normalization review pending.',
        'pe_window_start': f'{min(vals)}-01-01',
        'company': 'Bank of America Corporation', 'exchange': 'NYSE',
        'business_line': 'bank holding company',
        'kind': 'DURABLE',
        'why': 'Draft bank franchise classification. Issuer and theme evidence reviews are pending.',
    }


def print_record(filing, comparison_columns=(0, 1, 4)):
    if reporting_period := filing.get('period_end'):
        fy = int(reporting_period[:4])
        q = {'03': 1, '06': 2, '09': 3, '12': 4}[reporting_period[5:7]]
    elif filing['form'] == '10-K':
        fy = int(filing['filed_date'][:4]) - 1
        q = 4
    else:
        fy = int(filing['filed_date'][:4])
        q = {'05': 1, '08': 2, '11': 3}[filing['filed_date'][5:7]]
    table = filing['tables']['quarterly']
    latest, prev, year_ago = [column(table, n) for n in comparison_columns]
    raw = {}
    for key in ('revenue', 'provision', 'expense', 'pretax', 'npa', 'loans'):
        raw[f'{key}_m'] = latest[key]
        raw[f'{key}_prior_m'] = year_ago[key]
    raw['revenue_prev_q_m'] = prev['revenue']
    name = f'Q{q} FY{fy % 100:02d}'
    return {
        'quarter': name, 'q': q, 'fy': fy,
        'release': filing['filed_date'], 'published': filing['published'],
        'release_time': 'Conservatively treated as available before the open on the session after the filing date',
        'source': filing['id'], 'raw': raw, **derived(raw),
        'sales_b': latest['revenue'] / 1000, 'npa_b': latest['npa'] / 1000,
        'eps_q': latest['eps'], 'eps_q_prior': year_ago['eps'],
        'diluted_shares_m': latest['diluted_shares_thousands'] / 1000,
        'tier1': latest['tier1_pct'],
        'sales_note': f'{name} GAAP net revenue',
        'credit_note': 'Reported provision for credit losses',
        'eps_note': 'GAAP diluted EPS, normalization review pending',
        'shares_note': 'GAAP weighted-average diluted shares',
        'next_print': 'Release calendar unavailable in the draft source set',
        'quarterly_dividend_paid': latest['dividends_paid'],
    }


def thresholds(rule_t_vintage):
    cols = rule_t_vintage['columns']
    out = {}
    for signal, (unit, lower) in RULE_T_KEYS.items():
        raw = {}
        for year in sorted(cols):
            if year - 1 not in cols:
                continue
            before, after = cols[year-1][0], cols[year][0]
            keys = ('revenue', 'provision', 'expense', 'pretax', 'npa', 'loans')
            if signal == 'npa_gap' and ('npa' not in before or 'npa' not in after):
                continue
            raw[str(year)] = {f'{k}_m': [before[k], after[k]] for k in keys if k in before and k in after}
        values = {year: rule_t_value(signal, r) for year,r in raw.items()}
        import math, statistics
        worst, best = (max(values.values()), min(values.values())) if lower else (min(values.values()), max(values.values()))
        midpoint = statistics.median(values.values())
        selected = {name: math.floor(number/unit + .5)*unit for name,number in zip(
            ('BEAR','BASE','BULL','XBULL'), (2*worst-midpoint, worst, midpoint, best))}
        out[signal] = dict(unit=unit, lower_is_better=lower, raw=raw, values=values, thresholds=selected)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--financial-rows', type=Path, required=True)
    parser.add_argument('--corpus', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    docs = json.loads(args.financial_rows.read_text(encoding='utf-8'))
    days = sorted(load_series('BAC'))
    sources, vintages, prints = {}, [], []
    for k, filing in enumerate(sorted(docs, key=lambda x:x['filed_date']), 1):
        d = filing['filed_date']
        if d < '2005-01-01':
            continue
        form = filing['form']
        mirror_dir = 'scraped_10k' if form == '10-K' else 'scraped_10q'
        accession = filing['accession']
        filing['published'] = days[bisect_right(days, d)]
        filing['id'] = f'BAC{k}'
        sources[filing['id']] = {
            'published': filing['published'], 'title': f'BAC Form {form} filed {d}',
            'url': f'{MIRROR}/data/{mirror_dir}/0000070858/0000070858_{d}.html',
            'supports': f'Original filing document; selected financial data; accession {accession or "unverified"}',
        }
        if form == '10-K' and 'annual' in filing['tables']:
            vintages.append(history(vintages, sources, filing))
        if (d >= '2007-05-01' and 'quarterly' in filing['tables']):
            prints.append(print_record(filing))
    if len(vintages) != 5 or len(prints) != 11:
        raise ValueError(f'Expected five annual vintages and 11 quarterly tables; found {len(vintages)} and {len(prints)}')
    initial_vintage = [v for v in vintages if v['published'] < '2008-01-01'][-1]
    earnings, dividends = releases(args.corpus, days, sources)
    early_dividend = next(p for p in prints if p['quarter'] == 'Q2 FY07')
    old_dividend = {'published': early_dividend['published'], 'quarterly': .64,
                    'note': '2007 Q2 10-Q reports that the board increased the regular quarterly rate to $0.64 in July.',
                    'source': early_dividend['source']}
    result = {'draft': True, 'sources': sources, 'history_vintages': [{k:v for k,v in x.items() if k != 'columns'} for x in vintages],
              'prints': prints, 'release_evidence': earnings, 'rule_t': thresholds(initial_vintage), 'splits': [],
              'dividends': [old_dividend, *dividends]}
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(len(vintages), 'annual vintages,', len(prints), 'quarterly tables available from', prints[0]['quarter'], 'to', prints[-1]['quarter'])
    print({k:v['thresholds'] for k,v in result['rule_t'].items()})


if __name__ == '__main__':
    main()
