#!/usr/bin/env python3
"""Build Goldman Sachs point-in-time models from its own dated source ledger.

A limited-filing ledger needs --provisional and --out to keep research validation
apart from the staged series. The default destination is staging/retrospective/GS.
"""
import argparse
import bisect
import json
import math
from datetime import date
from pathlib import Path
from statistics import median

import retro_tool
from build_acn import MONTHS, load_series, minus_years, weekly_dates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = HERE / 'facts' / 'GS.json'
ENGINE = HERE / 'templates' / 'gs_engine.py.tmpl'
OUT = ROOT / 'staging' / 'retrospective' / 'GS'
SYMBOL = 'GS'
RULES = {
    'sales_pct': (1, False),
    'comp_bp': (10, True),
    'expense_gap_pp': (1, True),
    'leverage_change': (0.1, True),
    'pretax_margin_bp': (10, False),
}


def pct(now, prior):
    return (now / prior - 1) * 100 if prior > 0 else None


def signals(now, prior):
    sales = now['net_revenue_m']
    prior_sales = prior['net_revenue_m']
    sales_yoy = pct(sales, prior_sales)
    expense_yoy = pct(now['operating_expenses_m'], prior['operating_expenses_m'])
    comparable_sales = sales > 0 and prior_sales > 0
    leverage = now['total_assets_m'] / now['shareholders_equity_m']
    old_leverage = prior['total_assets_m'] / prior['shareholders_equity_m']
    return {
        'sales_pct': sales_yoy,
        'expense_pct': expense_yoy,
        'comp_bp': (now['compensation_m'] / sales - prior['compensation_m'] / prior_sales) * 10000 if comparable_sales else None,
        'expense_gap_pp': expense_yoy - sales_yoy if expense_yoy is not None and sales_yoy is not None else None,
        'leverage': leverage,
        'leverage_change': leverage - old_leverage,
        'pretax_margin_bp': (now['pretax_income_m'] / sales - prior['pretax_income_m'] / prior_sales) * 10000 if comparable_sales else None,
        'comp_share': now['compensation_m'] / sales * 100 if sales > 0 else None,
        'pretax_margin': now['pretax_income_m'] / sales * 100 if sales > 0 else None,
    }


def rule_t(calibration):
    ordered = sorted(calibration, key=lambda row: row['fiscal_end'])
    values = [signals(now, prior) for prior, now in zip(ordered, ordered[1:])]
    result = {}
    for key, (unit, lower) in RULES.items():
        observations = [x[key] for x in values if x[key] is not None]
        if len(observations) < 2:
            raise ValueError(f'Rule T requires two measurements of {key}')
        best, worst = (min(observations), max(observations)) if lower else (max(observations), min(observations))
        mid = median(observations)
        result[key] = tuple(round(math.floor(x / unit + 0.5) * unit, 4) for x in (2 * worst - mid, worst, mid, best))
    return result


def public_sources(facts, ids, as_of):
    sources = [dict(id=source_id, **facts['sources'][source_id]) for source_id in dict.fromkeys(ids)]
    for source in sources:
        if source['published'] > as_of:
            raise ValueError(f"{source['id']} was published after {as_of}")
    return sources


def price_fields(as_of, prices, spx, ends, eps_history, eps_now):
    days = sorted(d for d in prices if d <= as_of)
    if as_of not in prices:
        raise ValueError(f'{as_of} is not a GS trading day')
    last_year = [d for d in days if d > minus_years(as_of, 1)]
    common = [d for d in last_year if d in spx]
    returns = [math.log(prices[now][2] / prices[old][2]) for old, now in zip(common, common[1:])]
    market = [math.log(spx[now][2] / spx[old][2]) for old, now in zip(common, common[1:])]
    mean, market_mean = sum(returns) / len(returns), sum(market) / len(market)
    vol = math.sqrt(sum((x - mean) ** 2 for x in returns) / len(returns) * 252)
    beta = sum((x - mean) * (y - market_mean) for x, y in zip(returns, market)) / sum((y - market_mean) ** 2 for y in market)

    boundaries, years = zip(*ends)
    window = {}
    for d in days:
        if d <= max(boundaries[0], minus_years(as_of, 10)):
            continue
        i = bisect.bisect_left(boundaries, d)
        eps = eps_history.get(years[i]) if i < len(years) else eps_now
        if eps is not None:
            window[d] = prices[d][2] / eps
    multiples = sorted(window.values())
    percentiles = {
        name: round(multiples[int(level * (len(multiples) - 1))], 1)
        for name, level in {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}.items()
    }
    low_day = min(last_year, key=lambda d: prices[d][2])
    annual_lows = {}
    for d, pe in window.items():
        if d[:4] not in annual_lows or pe < annual_lows[d[:4]][0]:
            annual_lows[d[:4]] = (pe, d)
    span = (date.fromisoformat(as_of) - date.fromisoformat(next(iter(window)))).days / 365.25
    return {
        'CURRENT_PRICE': round(prices[as_of][2], 2),
        'PE_PCTL': percentiles,
        'PE_NOW_PCTL': round(sum(x <= prices[as_of][2] / eps_now for x in multiples) / len(multiples) * 100),
        'WINDOW_LABEL': '10-yr' if span > 9.9 else f'{span:.1f}-yr',
        'YEARLY_MIN_PE': [(y, round(pe, 1), d) for y, (pe, d) in annual_lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3),
        'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(prices[d][1] for d in last_year), 2),
        'VOL_52W_HIGH': round(max(prices[d][0] for d in last_year), 2),
        'REF_LOW': round(prices[low_day][2], 2),
        'REF_LOW_LABEL': MONTHS[int(low_day[5:7]) - 1],
    }


def build(as_of, facts, raw, spx, engine, out):
    if facts['coverage'] != 'complete' and Path(out).resolve().is_relative_to(ROOT):
        raise ValueError('Provisional models must be written outside the repository')
    if not facts['start'] <= as_of <= facts['end']:
        raise ValueError(f'{as_of} is outside the sourced GS batch')
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), as_of) != 1:
        raise ValueError('GS price basis needs an explicit split encoding')
    public = [e for e in facts['prints'] if e['published'] <= as_of]
    latest = public[-1]
    predecessor = public[-2]
    vintages = [v for v in facts['history_vintages'] if v['published'] <= as_of]
    history = vintages[-1]['fiscal_years']
    # The first fiscal year provides the previous period's endpoint for the P/E window.
    fiscal_ends = sorted((row['fiscal_end'], int(year)) for year, row in history.items())
    eligible = {int(y): row for y, row in history.items() if row['eps_eligible']}
    eps_hist = {y: row['diluted_eps'] for y, row in eligible.items()}
    revenues = {y: row['net_revenue_m'] / 1000 for y, row in eligible.items()}
    shares = {y: row['diluted_shares_m'] for y, row in eligible.items()}
    last_year = max(eligible)
    prev_year = eligible[last_year]
    last_eps = eps_hist[last_year]
    fy = max(int(y) for y in history) + 1
    quarter = latest['quarter']
    values = signals(latest['actual'], latest['year_ago'])
    prior_values = signals(predecessor['actual'], predecessor['year_ago'])
    sales_growth = values['sales_pct']
    forward_label = f'{quarter} net revenue'
    forward_short = 'quarterly net revenue YoY'
    guide_text = facts['guidance_note']
    if sales_growth is None:
        comparison = latest.get('ytd_revenue_m')
        sales_growth = pct(*comparison) if comparison else None
        if sales_growth is None:
            raise ValueError(f'{as_of}: no comparable quarter or fiscal year-to-date revenue')
        # Same-release year-to-date fallback for a nonpositive quarterly denominator (build_rcl.py).
        forward_label = f'{quarter} year-to-date net revenue'
        forward_short = 'year-to-date net revenue YoY'
        guide_text += ' The comparable quarter had nonpositive revenue, so the same filing’s year-to-date revenue growth is used.'
        engine = engine.replace("{L['sales_pct']:+.1f}% YoY in", "{_now(L['sales_pct'], '%')} YoY in", 1)
    dividends = [d for d in facts['dividends'] if d['published'] <= as_of]
    latest_dividend = dividends[-1]
    thresholds = rule_t(facts['calibration'])
    source_ids = [r['source'] for r in history.values()] + [r['source'] for r in facts['calibration']]
    source_ids += [latest['source'], latest['balance_comparison_source'], predecessor['source'], latest_dividend['source']]
    source_ids += latest.get('supporting_sources', []) + facts.get('business_sources', [])
    release_notes = []
    for notice in facts.get('precise_eps_disclosures', []):
        if notice['published'] <= as_of and notice['fiscal_year'] > last_year:
            source_ids.append(notice['source'])
            evidence_label = notice.get('evidence_label', 'Issuer release first states')
            release_notes.append(
                f"{evidence_label} Q4 FY{notice['fiscal_year'] % 100:02d} GAAP diluted EPS "
                f"${notice['quarter_eps']:.2f} and full-year ${notice['annual_eps']:.2f}. "
                'The model uses the latest complete dated financial statement bundle.'
            )
    sources = public_sources(facts, source_ids, as_of)
    sources.append({'id': 'Y0', 'published': as_of, 'title': 'Yahoo Finance daily GS and S&P 500 prices',
                    'url': 'https://finance.yahoo.com/quote/GS/history', 'supports': 'Prices and market statistics through this date'})
    groups = prev_year['groups']
    tax_rate = prev_year['tax_expense_m'] / prev_year['pretax_income_m']
    cap = latest['actual']['shareholders_equity_m']
    annual_dividend = latest_dividend['quarterly_rate'] * 4
    annual_growth = round(sales_growth, 1)
    methodology = 'house v2 (EPP-distance adjustment), 6-section format; retro method r2; Goldman Sachs rule T'
    if as_of >= facts.get('archived_coverage_from', '9999'):
        methodology += '; reduced archive-filing coverage; earlier 8-K fields unverified'
    if as_of >= facts.get('companyfacts_coverage_from', '9999'):
        methodology += '; matched original-accession CompanyFacts and dated release extracts'
    filing_note = facts['filing_note']
    if as_of >= facts.get('companyfacts_coverage_from', '9999'):
        filing_note += ' Comparable net revenue is after the separately filed provision for credit losses.'
    if release_notes:
        filing_note += ' ' + ' '.join(release_notes)
    constants = {
        'TICKER': SYMBOL,
        'COMPANY': 'The Goldman Sachs Group, Inc.',
        'EXCHANGE': 'NYSE',
        'AS_OF': as_of,
        'PRICE_DATE': as_of,
        'METHODOLOGY': methodology,
        'SOURCES': sources,
        'PIT_PROFILE': {'kind': facts['kind'], 'risk': 2, 'why': facts['profile'], 'theme_watch': [], 'evidence': []},
        'REQUIRED_RETURN': 0.15,
        'HORIZON_YEARS': 2,
        **price_fields(as_of, raw, spx, fiscal_ends, eps_hist, last_eps),
        'EPS_NORM': eps_hist,
        'EPS_FIRST_EXCLUDED': 'FY99 was a partial post-conversion corporate year',
        'EPS_EXCLUDED': {},
        'REVENUE_HIST': revenues,
        'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E',
        'FY_E_S': f'FY{fy % 100:02d}E',
        'FY_H': f'FY{fy + 2}E',
        'FY_PREV': f'FY{last_year}',
        'PREV_FY_MARGIN': prev_year['pretax_income_m'] / prev_year['net_revenue_m'] * 100,
        'CHECK_PRETAX_MARGIN': prev_year['pretax_income_m'] / prev_year['net_revenue_m'] * 100,
        'TAX_RATE': tax_rate,
        'CONS_DIVIDEND': annual_dividend,
        'VOL_DIVIDEND': annual_dividend,
        'RULE_T': thresholds,
        'LATEST': dict(values, quarter=quarter, release=latest['published'], sales_b=latest['actual']['net_revenue_m'] / 1000,
                       eps_q=latest['actual']['diluted_eps'], eps_q_prior=latest['year_ago']['diluted_eps'],
                       seq_pct=pct(latest['actual']['net_revenue_m'], predecessor['actual']['net_revenue_m'])),
        'PREV_SALES': (prior_values['sales_pct'], predecessor['quarter']),
        'EPP_TODAY_EPS': last_eps,
        'EPS_LABEL': f'No numeric EPS guide in the available filing set. FY{last_year % 100:02d} GAAP diluted EPS.',
        'FWD_GUIDE': (annual_growth, annual_growth),
        'FWD_GUIDE_LABEL': forward_label,
        'FWD_PERIOD': quarter,
        'FWD_BASIS_SHORT': forward_short,
        'GUIDE_TEXT': guide_text,
        'MARGIN_GUIDED': False,
        'FY_MARGIN_BASE': prev_year['pretax_income_m'] / prev_year['net_revenue_m'] * 100,
        'FY_REVENUE_B': revenues[last_year] * (1 + annual_growth / 100),
        'FY_REVENUE_LABEL': f'{forward_label} YoY, no numerical fiscal-year guide in available filings',
        'SHARES_DIL_B': latest['actual']['diluted_shares_m'] / 1000,
        'GROUPS': [(name, amount / 1000, prev_year.get('group_growth', {}).get(name)) for name, amount in groups],
        'GROUPS_BASIS': f'FY{last_year} reported revenue components',
        'NEXT_PRINT': 'Next earnings report',
        'SHARE_GAIN_TEXT': 'Franchise: investment banking, trading and asset management',
        'BALANCE_TEXT': f'Shareholders’ equity ${cap / 1000:.2f}B, assets-to-equity {values["leverage"]:.1f}x',
        'REVENUE_TEXT': filing_note + (f" Share count: {latest['actual']['diluted_shares_basis']}." if 'diluted_shares_basis' in latest['actual'] else ''),
        'CAPITAL_RETURN': f'Annualized regular dividend ${annual_dividend:.2f} per share',
        'THEME_FACTORS': [],
        'THEME_SIGNAL_NAME': 'Disruption theme: none live',
        'THEME_SIGNAL_TRIGGER': 'No dated disruption theme',
        'THEME_SUMMARY': 'no disruption theme has dated evidence',
        'KEY_TRIGGER_TAIL': 'Watch net revenue and pre-tax income in the next report.',
        'CATALYST_3': '  (3) Net revenue — next quarterly comparison',
        'CATALYST_4': '  (4) Balance sheet leverage — assets relative to shareholders’ equity',
    }
    head = f'#!/usr/bin/env python3\n# Generated from dated Goldman Sachs facts, as of {as_of}.\n\n'
    head += ''.join(f'{key} = {value!r}\n' for key, value in constants.items())
    folder = Path(out) / as_of
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'model.py').write_text(head + '\n' + engine, encoding='utf-8')
    return quarter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dates', nargs='*')
    parser.add_argument('--weekly', nargs=2, metavar=('START', 'END'))
    parser.add_argument('--facts', type=Path, default=FACTS)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--provisional', action='store_true')
    args = parser.parse_args()
    facts = json.loads(args.facts.read_text(encoding='utf-8'))
    out = args.out or OUT
    if facts['coverage'] != 'complete':
        if not (args.provisional and args.out) or out.resolve().is_relative_to(ROOT):
            parser.error('Limited filing coverage requires --provisional and --out outside the repository')
    raw, spx = load_series(SYMBOL), load_series('^GSPC')
    engine = ENGINE.read_text(encoding='utf-8')
    dates = args.dates or []
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts.get('earnings_calendar', facts['prints']))
    for as_of in sorted(set(dates)):
        quarter = build(as_of, facts, raw, spx, engine, out)
        print(f'{as_of} | {quarter}')


if __name__ == '__main__':
    main()
