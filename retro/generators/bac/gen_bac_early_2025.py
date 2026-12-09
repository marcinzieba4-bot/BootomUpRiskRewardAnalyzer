"""Build the isolated January–July 2025 BAC bridge fact sheet."""

import argparse
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from gen_bac_late import HERE, annual_vintage, baseline_columns, print_record
from build_bac import EARLY_2025_DRAFT_INTERVAL, LATER_DRAFT_INTERVAL
from build_wfc import derived

QUARTER_ROWS = {
    'revenue': 'revenue', 'provision': 'credit_loss_provision', 'expense': 'noninterest_expense',
    'pretax': 'pretax_income', 'loans': 'average_loans_and_leases', 'npa': 'nonperforming_assets',
    'eps': 'diluted_eps', 'diluted_shares_thousands': 'diluted_shares', 'tier1_pct': 'cet1_standardized_ratio',
}
ANNUAL_ROWS = {k: QUARTER_ROWS[k] for k in ('revenue', 'provision', 'expense', 'pretax', 'eps', 'diluted_shares_thousands')}
ANNUAL_ROWS.update(tax='income_tax_expense', net_interest_income='net_interest_income', noninterest_income='noninterest_income')
CAPITAL_LABEL = 'Tier 1 capital ratio (Standardized Approach)'
CET1_LABEL = 'Common Equity Tier 1 capital ratio (Standardized Approach)'


def dividends(chart_data):
    chart = chart_data['chart']['result'][0]
    offset = chart['meta']['gmtoffset']
    return {dt.datetime.fromtimestamp(v['date'] + offset, dt.timezone.utc).date().isoformat(): v['amount']
            for v in chart['events']['dividends'].values()}


def add_press_releases(facts, receipts, dividend_events):
    seeds, releases = [], []
    for r in receipts:
        period, day = r['period_end'], r['report_date']
        q = int(period[5:7]) // 3
        sid = f'BACRELEASE{day.replace("-", "")}'
        rows = r['financials']
        quarter_values = {k: rows[metric]['values'][-3:] for k, metric in QUARTER_ROWS.items()}
        cols = {k: {'values': [vals[0], vals[1], None, None, vals[-1]]} for k, vals in quarter_values.items()}
        cols['diluted_shares_thousands']['values'] = [round(v * 1000) if v is not None else None
                                                     for v in cols['diluted_shares_thousands']['values']]
        paid = [val for d, val in dividend_events.items() if f'2024-{int(period[5:7]) - 2:02d}-01' <= d <= period]
        if len(paid) != 1:
            raise ValueError(f'Could not verify quarterly cash dividend for {period}')
        cols['dividends_paid'] = {'values': [paid[0], None, None, None, None]}
        p = print_record({'id': sid, 'published': day, 'filed_date': day, 'period_end': period,
                          'tables': {'quarterly': cols}})
        source = {'title': f'BAC earnings release dated {day}', 'published': day, 'url': r['pinned_original_html'],
                  'supports': 'Exact consolidated GAAP income statement, average loans and credit quality comparative columns, and standardized CET1 ratio',
                  'report_date_evidence_url': r['pinned_archive_report_date_metadata']}
        p['release_time'] = 'Archived issuer report date predates the first covered session'
        if r['filed_acceptance_utc']:
            accepted = dt.datetime.fromisoformat(r['filed_acceptance_utc']).astimezone(ZoneInfo('America/New_York'))
            if accepted.date().isoformat() != day or accepted.time() >= dt.time(9, 30):
                raise ValueError(f'Unexpected publication time for {r["accession"]}')
            source['acceptance_evidence_url'] = r['filing_acceptance_source']
            source['supports'] += f'. Accession {r["accession"]}, accepted at {accepted:%H:%M:%S} Eastern before the open'
            p['release_time'] = 'Archived earnings release accepted before the open'
        p['capital_label'] = CET1_LABEL
        facts['sources'][sid] = source
        if capital := r.get('filed_capital'):
            cap_sid = f'BACFY24Q{q}CAP'
            facts['sources'][cap_sid] = {'title': f'BAC Q{q} FY24 filed Basel 3 capital table', 'published': capital['published'],
                                         'url': capital['source'], 'supports': capital['locator'],
                                         'acceptance_evidence_url': capital['acceptance_evidence_url']}
            p['restated'] = [{'raw': p['raw'], **derived(p['raw']), 'published': capital['published'], 'source': cap_sid,
                              'tier1': capital['ratio'], 'capital_label': CAPITAL_LABEL}]
        seeds.append(p)
        releases.append({'fy': 2024, 'q': q, 'quarter': p['quarter'], 'eps': p['eps_q'], 'source': sid,
                         'source_kind': '8-K', 'published': day, 'filed': day})
    for key, additions in [('prints', seeds), ('release_evidence', releases)]:
        facts[key] = sorted([*facts[key], *additions], key=lambda x: x['published'])
    return seeds[-1]['source']


def add_fy24_release(facts, source, q4):
    sources = facts['sources']
    baseline = next(v for v in facts['history_vintages'] if v['fy_label'] == 'FY23')
    vintages = [{**baseline, 'columns': baseline_columns(baseline, sources)}]
    rows = q4['financials']
    columns = [{k: rows[metric]['values'][i] * (1000 if k == 'diluted_shares_thousands' else 1)
                for k, metric in ANNUAL_ROWS.items()} for i in range(2)]
    annual_vintage(vintages, sources, source, q4['report_date'], columns)
    early = {k: v for k, v in vintages[-1].items() if k != 'columns'}
    facts['history_vintages'] = sorted([*facts['history_vintages'], early], key=lambda v: v['published'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('late-facts', 'prices', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    facts = json.loads(args.late_facts.read_text())
    if facts.pop('later_draft_interval', None) != list(LATER_DRAFT_INTERVAL):
        raise ValueError('The verified late BAC fact sheet is required')
    bridge = json.loads((HERE / 'quarterly_2024_early_2025_bridge.json').read_text())
    dividend_events = dividends(json.loads(args.prices.read_text()))
    source = add_press_releases(facts, bridge, dividend_events)
    add_fy24_release(facts, source, bridge[-1])
    day = '2024-12-06'
    cash = dividend_events[day]
    if cash != 0.26:
        raise ValueError('Latest regular cash dividend before the covered dates must be $0.26')
    sid = 'BACDIV20241206'
    facts['sources'][sid] = {'published': day, 'title': 'BAC Yahoo Finance historical cash dividend events',
                             'url': 'https://finance.yahoo.com/quote/BAC/history/',
                             'supports': f'${cash:.2f} per common share regular cash dividend observed by its ex-date'}
    facts['dividends'].append({'published': day, 'quarterly': cash, 'source': sid,
                               'note': f'Latest observed regular cash rate: ${cash:.2f} per common share, dated at its ex-dividend session.'})
    facts['dividends'].sort(key=lambda d: d['published'])
    facts['early_2025_draft_interval'] = list(EARLY_2025_DRAFT_INTERVAL)
    args.output.write_text(json.dumps(facts, indent=2) + '\n')


if __name__ == '__main__':
    main()
