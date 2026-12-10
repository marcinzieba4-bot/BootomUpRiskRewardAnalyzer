"""Append the separate 2025–2026 BAC tranche to the frozen early-2019 draft."""

import argparse
import datetime as dt
from decimal import Decimal
from pathlib import Path
import json
from zoneinfo import ZoneInfo

from gen_bac_0809 import history, print_record
from gen_bac_1013 import baseline_columns
from build_bac import LATER_DRAFT_INTERVAL

HERE = Path(__file__).resolve().parent
ANNUAL = {
    'eps': ('diluted_eps', 1),
    'diluted_shares_thousands': ('diluted_shares', 1000),
    'net_interest_income': ('net_interest_income', 1_000_000),
    'noninterest_income': ('noninterest_income', 1_000_000),
    'revenue': ('revenue', 1_000_000),
    'provision': ('credit_loss_provision', 1_000_000),
    'expense': ('noninterest_expense', 1_000_000),
    'pretax': ('pretax_income', 1_000_000),
    'tax': ('tax_expense', 1_000_000),
}
RELEASE_ARCHIVE = 'https://github.com/changshoufeng0609-cmd/nocap/blob/4ec265664eaaac0a74efcb1d5f8e6407878260e0/data/snapshot/pr_facts/BAC'
DRAFT_INTERVAL = list(LATER_DRAFT_INTERVAL)
DIVIDENDS = {
    '2025-06-06': 0.26,
    '2025-09-05': 0.28,
    '2026-09-04': 0.32,
}


def exhibit_sources(facts, exhibits):
    for r in exhibits:
        day = r['publication_date']
        sid = f'BAC8K{day.replace("-", "")}EX993'
        et = dt.datetime.fromisoformat(r['accepted_at']).astimezone(ZoneInfo('America/New_York'))
        if et.date().isoformat() != day or et.time() >= dt.time(9, 30):
            raise ValueError(f'Exhibit {r["accession"]} has an unexpected publication timestamp')
        source = {
            'title': f'BAC 8-K Exhibit 99.3 dated {day}', 'published': day, 'url': r['archive'],
            'supports': f'Issuer supplement and same-table comparatives, accession {r["accession"]}, accepted at {et:%H:%M:%S} Eastern before the open',
            'acceptance_evidence_url': f'{RELEASE_ARCHIVE}/{r["accession"]}.jsonl',
        }
        if 'npa_archive' in r:
            source['asset_quality_table_url'] = r['npa_archive']
            source['supports'] += '. Asset-quality rows also come from the accession-matched table capture'
        facts['sources'][sid] = source
        yield sid, r


def add_quarters(facts, exhibits):
    for sid, r in exhibits:
        fy, q = r['fiscal_year'], r['quarter']
        quarter_end = f'{fy}-{("03-31", "06-30", "09-30", "12-31")[q - 1]}'
        vals = r['rows']
        rows = {k: vals[k][-5:] for k in ('revenue', 'provision', 'expense', 'pretax', 'npa', 'eps', 'dividends_paid')}
        # The average balances table has three period columns. The print helper
        # consumes current, preceding, and year-ago cells at indexes 0, 1, and 4.
        rows['loans'] = [*vals['loans'][:2], None, None, vals['loans'][-1]]
        rows['tier1_pct'] = [*vals['tier1'][:2], None, None, vals['tier1'][-1]]
        rows['diluted_shares_thousands'] = [round(v * 1000) for v in vals['diluted_shares'][-5:]]
        day = r['publication_date']
        p = print_record({'id': sid, 'published': day, 'filed_date': day, 'period_end': quarter_end,
                          'tables': {'quarterly': {k: {'values': x} for k, x in rows.items()}}})
        p['release_time'] = 'Archived earnings exhibit accepted before the open'
        p['capital_label'] = 'Tier 1 capital ratio (Standardized Approach)'
        p['sales_note'] = f'{p["quarter"]} GAAP net revenue and same-exhibit comparatives'
        if fy == 2025 and q == 4:
            p['note'] = 'This exhibit recasts 2025 and 2024 for changes in tax equity accounting'
        facts['prints'].append(p)
        facts['release_evidence'].append({'fy': fy, 'q': q, 'quarter': p['quarter'], 'eps': p['eps_q'],
                                          'source': sid, 'source_kind': '8-K', 'published': day, 'filed': day})


def annual_columns(r):
    return {key: float(Decimal(r[tag]['raw_value']) / unit) for key, (tag, unit) in ANNUAL.items()}


def annual_vintage(vintages, sources, sid, filed, columns):
    table = {k: {'values': [c[k] for c in columns]} for k in ANNUAL}
    v = history(vintages, sources, {'id': sid, 'published': sources[sid]['published'], 'filed_date': filed,
                                    'tables': {'annual': table}})
    v['eps_excluded'] = {y: f'reported diluted EPS {eps:+.2f}; nonpositive annual earnings are excluded'
                         for y, eps in v['eps_normalized'].items() if eps <= 0}
    v['eps_normalized'] = {y: eps for y, eps in v['eps_normalized'].items() if eps > 0}
    vintages.append(v)


def add_annuals(facts, annuals, exhibits):
    source_map = facts['sources']
    base = facts['history_vintages'][-1]
    vintages = [{**base, 'columns': baseline_columns(base, source_map)}]
    for entry in annuals:
        fy, filed, day = entry['fiscal_year'], entry['filing_date'], entry['published']
        sid = f'BAC10K{filed.replace("-", "")}'
        reported, comparable = [annual_columns(entry[k]) for k in ('reported', 'same_filing_comparative')]
        if fy == 2025:
            exhibit_sid, exhibit = next((s, r) for s, r in exhibits if (r['fiscal_year'], r['quarter']) == (2025, 4))
            rows = exhibit['rows']
            mappings = {**{k: k for k in ANNUAL if k != 'diluted_shares_thousands'}, 'diluted_shares_thousands': 'diluted_shares'}
            exhibit_annuals = [{k: rows[row][i] * (1000 if k == 'diluted_shares_thousands' else 1)
                                for k, row in mappings.items()} for i in range(2)]
            annual_vintage(vintages, source_map, exhibit_sid, exhibit['publication_date'], exhibit_annuals)
            if exhibit_annuals != [reported, comparable]:
                raise ValueError('FY2025 release and later 10-K annual columns disagree')
        source_map[sid] = {
            'published': day, 'title': f'BAC FY{fy} Form 10-K filed {filed}', 'url': entry['sources']['fsn_numeric'],
            'supports': f'Consolidated income statements and same-filing comparative columns. Accession {entry["accession"]} accepted {entry["accepted_et"]}, effective next session',
            'presentation_evidence_url': entry['sources']['fsn_presentation'],
            'acceptance_evidence_url': entry['sources']['fsn_header'],
        }
        cols = [reported, comparable]
        if fy == 2025:
            cols.append(annual_columns(entry['second_comparative']))
        annual_vintage(vintages, source_map, sid, filed, cols)
    facts['history_vintages'].extend({k: v for k, v in x.items() if k != 'columns'} for x in vintages[1:])


def add_dividends(facts, prices):
    chart = prices['chart']['result'][0]
    offset = chart['meta']['gmtoffset']
    events = {dt.datetime.fromtimestamp(v['date'] + offset, dt.timezone.utc).date().isoformat(): v['amount']
              for v in chart['events']['dividends'].values()}
    observed = sorted((day, amount) for day, amount in events.items() if min(DIVIDENDS) <= day <= DRAFT_INTERVAL[-1])
    changes = {day: amount for i, (day, amount) in enumerate(observed) if i == 0 or amount != observed[i - 1][1]}
    if changes != DIVIDENDS:
        raise ValueError('Yahoo dividend events disagree with the archive tranche ledger')
    for day, amount in changes.items():
        sid = f'BACDIV{day.replace("-", "")}'
        facts['sources'][sid] = {'published': day, 'title': 'BAC Yahoo Finance historical cash dividend events',
                                 'url': 'https://finance.yahoo.com/quote/BAC/history/',
                                 'supports': f'${amount:.2f} per common share regular cash dividend observed by its ex-date'}
        facts['dividends'].append({'published': day, 'quarterly': amount, 'source': sid,
                                   'note': f'Latest observed regular cash rate: ${amount:.2f} per common share, dated at its ex-dividend session.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'prices', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    facts = json.loads(args.base_facts.read_text())
    if facts.get('provisional_through') != '2019-04-26' or facts['history_vintages'][-1]['fy_label'] != 'FY18' or 'later_draft_interval' in facts:
        raise ValueError('The frozen early-2019 BAC fact sheet is required')
    annuals = json.loads((HERE / 'annual_2019_2025.json').read_text())['years']
    exhibits = list(exhibit_sources(facts, json.loads((HERE / 'quarterly_2025_2026.json').read_text())))
    add_quarters(facts, exhibits)
    add_annuals(facts, annuals, exhibits)
    add_dividends(facts, json.loads(args.prices.read_text()))
    facts['later_draft_interval'] = DRAFT_INTERVAL
    args.output.write_text(json.dumps(facts, indent=2) + '\n')


if __name__ == '__main__':
    main()
