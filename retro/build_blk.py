#!/usr/bin/env python3
"""Build internal BLK r2 retrospective drafts from dated filing facts.

The reduced-data fact sheet intentionally does not claim release completeness.
Use an explicit output folder so its draft models cannot enter the staging index.
"""

import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import median

from build_acn import MONTHS, load_series, minus_years, weekly_dates
from blk_gaap_display import render_gaap_engine
import retro_tool

RETRO = Path(__file__).resolve().parent
SYMBOL = 'BLK'


def pct(current, prior):
    return (current / prior - 1) * 100


def operating_margin(record):
    return record['op'] / record['revenue'] * 100


def compare(current, prior):
    return {
        'revenue': pct(current['revenue'], prior['revenue']),
        'assets': pct(current['assets'], prior['assets']) if current.get('assets') is not None and prior.get('assets') is not None else None,
        'expense_gap': pct(current['expense'], prior['expense']) - pct(current['revenue'], prior['revenue']),
        'fee': pct(current['fee'], prior['fee']) if 'fee' in current and 'fee' in prior else None,
        'margin': (operating_margin(current) - operating_margin(prior)) * 100,
    }


def rule_t(years):
    """The observed pre-start annual changes end at the initial vintage."""
    annual = [compare(years[str(y)], years[str(y - 1)]) for y in range(2002, 2007)]
    thresholds = {}
    for key in annual[0]:
        values = [row[key] for row in annual if row[key] is not None]
        if len(values) < 2:
            raise ValueError(f'not enough pre-start annual comparisons for {key}')
        high_is_better = key != 'expense_gap'
        worst, best = (min(values), max(values)) if high_is_better else (max(values), min(values))
        typical = median(values)
        step = 10 if key == 'margin' else 1
        thresholds[key] = tuple(math.floor(value / step + 0.5) * step
                                for value in (2 * worst - typical, worst, typical, best))
    return thresholds


def market(as_of, prices, spx, eps, eps_now, current_fy):
    days = sorted(day for day in prices if day <= as_of)
    close = prices[as_of][2]
    year = [day for day in days if day > minus_years(as_of, 1)]
    common = [day for day in year if day in spx]
    returns = [math.log(prices[cur][2] / prices[prev][2]) for prev, cur in zip(common, common[1:])]
    market_returns = [math.log(spx[cur][2] / spx[prev][2]) for prev, cur in zip(common, common[1:])]
    a_mean, m_mean = sum(returns) / len(returns), sum(market_returns) / len(market_returns)
    vol = math.sqrt(sum((value - a_mean) ** 2 for value in returns) / len(returns) * 252)
    beta = (sum((a - a_mean) * (m - m_mean) for a, m in zip(returns, market_returns))
            / sum((m - m_mean) ** 2 for m in market_returns))

    history = {**eps, current_fy: eps_now}
    window = {day: prices[day][2] / history[min(int(day[:4]), current_fy)] for day in days
              if day > minus_years(as_of, 10) and int(day[:4]) >= min(eps)}
    ranked = sorted(window.values())
    positions = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    percentiles = {label: round(ranked[int(fraction * (len(ranked) - 1))], 1)
                   for label, fraction in positions.items()}
    lows = {}
    for day, pe in window.items():
        cal_year = day[:4]
        if cal_year not in lows or pe < lows[cal_year][0]:
            lows[cal_year] = (pe, day)
    duration = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(min(window))).days / 365.25
    local_low = min(year, key=lambda day: prices[day][2])
    return {
        'CURRENT_PRICE': round(close, 2), 'PE_PCTL': percentiles,
        'PE_NOW_PCTL': round(sum(value <= close / eps_now for value in ranked) / len(ranked) * 100),
        'WINDOW_LABEL': '10-yr' if duration > 9.9 else f'{duration:.1f}-yr',
        'YEARLY_MIN_PE': [(calendar_year, round(pe, 1), day) for calendar_year, (pe, day) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(prices[day][1] for day in year), 2),
        'VOL_52W_HIGH': round(max(prices[day][0] for day in year), 2),
        'REF_LOW': round(prices[local_low][2], 2), 'REF_LOW_LABEL': MONTHS[int(local_low[5:7]) - 1],
    }


def omit_operating_eps_check(engine, reason):
    """Keep the valuation engine and mark its operating EPS display as unavailable."""
    before, explanation, tail = engine.partition('# The EPS arithmetic check is display only.')
    _, dashboard, after = tail.partition('print(f"\\n  ① SIGNAL DASHBOARD")')
    share_projection = 'SHARES_FY25_B = SHARES_DIL_B * (1 - BUYBACK) ** 2\n'
    if not explanation or not dashboard or before.count(share_projection) != 1:
        raise ValueError('BLK share-check section moved in the engine template')
    note = f'print("\\n  Operating EPS cross-check: n/r. {reason}")\n\n'
    return before.replace(share_projection, '') + note + dashboard + after


def disclose_carry_forward(engine):
    heading = 'print(f"  Point-in-time: '
    eps_format = '\ndef _usd(v):\n'
    if engine.count(heading) != 1 or engine.count('RESULT = {') != 1 or engine.count(eps_format) != 1:
        raise ValueError('BLK carry-forward disclosure points moved in the engine')
    methodology_line = 'print(f"  {METHODOLOGY}")\n'
    if methodology_line not in engine:
        engine = engine.replace(heading, methodology_line + heading)
    engine = engine.replace("latest print {L['quarter']}", "operating vintage {L['quarter']}")
    engine = engine.replace(eps_format, eps_format + '    if v is None:\n        return "n/r"\n')
    return engine.replace('RESULT = {', 'summary += " " + METHODOLOGY\nRESULT = {')


def build(as_of, facts, raw, spx, engine, out):
    tranches = facts.get('tranches') or [{'start': '2008-01-04', 'end': '2009-12-31'}]
    tranche = next((row for row in tranches if row['start'] <= as_of <= row['end']), None)
    if tranche is None:
        raise ValueError(f'no sourced BLK draft tranche contains {as_of}')
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), as_of) != 1:
        raise ValueError(f'BLK share basis requires split treatment on {as_of}')
    eligible_vintages = [vintage for vintage in facts['history_vintages'] if vintage['published'] <= as_of]
    annual = eligible_vintages[-1]
    prints = [fact for fact in tranche.get('quarterly_prints', facts['prints']) if fact['published'] <= as_of]
    latest = prints[-1]
    prev = next(fact for fact in reversed(prints[:-1]) if fact['quarter'] != latest['quarter'])
    gaap_only = tranche.get('gaap_only')
    has_detailed_sources = tranche.get('includes_earnings_exhibits') or tranche.get('recovered_filing_rows') or gaap_only
    if has_detailed_sources and 4 * (latest['fy'] - prev['fy']) + latest['q'] - prev['q'] != 1:
        raise ValueError(f'no consecutive BLK quarterly comparison on {as_of}')
    current, prior = latest['current'], latest['prior']
    if tranche.get('quarterly_share_check_unavailable') and current.get('shares') is None:
        quarterly_shares_b = None
        check_missing = 'Quarterly diluted shares are unavailable in the archive.'
    else:
        quarterly_shares_b = current['shares'] / 1000
        check_missing = ''
    if annual['tax_rate'] is None:
        check_missing = 'The full-year tax rate is unavailable in the release excerpt.'
    if check_missing:
        engine = omit_operating_eps_check(engine, check_missing)
    signals = compare(current, prior)
    fiscal_year = annual['year'] + 1
    first_fy = annual['year'] - 9
    history = {int(y): values for y, values in annual['years'].items() if int(y) >= first_fy}
    eps = {y: record['eps'] for y, record in history.items()}
    revenue = {y: record['revenue'] / 1000 for y, record in history.items()}
    shares = {y: record['shares'] for y, record in history.items() if 'shares' in record}
    previous_year = history[annual['year']]
    annual_margin = operating_margin(previous_year)
    eps_now = eps[annual['year']]
    forward = round(signals['revenue'], 1)
    if 'fee' in previous_year:
        fee_other = previous_year['revenue'] - previous_year['fee']
        groups = [('Advisory/admin fees', previous_year['fee'] / 1000, None), ('Other revenue', fee_other / 1000, None)]
        groups_basis = f'FY{annual["year"]} stated line items; other is the residual'
    else:
        groups = [('Consolidated revenue', previous_year['revenue'] / 1000, None)]
        groups_basis = f'FY{annual["year"]} consolidated revenue. Annual fee breakdown n/r.'
    div_fact = tranche.get('cash_dividend')
    if div_fact is None:
        div_fact = max((fact for fact in facts['dividends'] if fact['published'] <= as_of), key=lambda fact: fact['published'])
    dividend = div_fact['quarterly'] * 4
    ids = list(dict.fromkeys([eligible_vintages[0]['source'], annual['source'], latest['source'], prev['source'], div_fact['source']]
                             + [record['source'] for record in history.values()]
                             + [record['shares_source'] for record in history.values() if 'shares_source' in record]
                             + [item['current']['fee_source'] for item in (latest, prev) if 'fee_source' in item['current']]
                             + prev.get('comparison_sources', []) + latest.get('supporting_sources', [])))
    sources = [dict(id=source_id, **facts['sources'][source_id]) for source_id in ids]
    if any(source['published'] > as_of for source in sources):
        raise ValueError(f'future financial source appeared on {as_of}')
    sources.append({'id': 'BLK-market', 'published': as_of, 'title': 'Yahoo Finance BLK and S&P 500 daily prices',
                    'url': 'https://finance.yahoo.com/quote/BLK/history/',
                    'supports': 'As-traded close, market statistics and P/E window through the as-of date'})
    latest_metrics = {
        'quarter': latest['quarter'], 'release': latest['published'],
        'sales_b': current['revenue'] / 1000, 'sales_pct': forward,
        'seq_pct': round(pct(current['revenue'], prev['current']['revenue']), 1),
        'ca_b': current['assets'] / 1000 if signals['assets'] is not None else None,
        'ca_pct': round(signals['assets'], 1) if signals['assets'] is not None else None,
        'fee_b': current['fee'] / 1000 if signals['fee'] is not None else None,
        'fee_pct': round(signals['fee'], 1) if signals['fee'] is not None else None,
        'margin': round(operating_margin(current), 2), 'margin_bp': round(signals['margin'], 1),
        'expense_pct': round(pct(current['expense'], prior['expense']), 1),
        'expense_gap_pp': round(signals['expense_gap'], 1),
        'eps_q': current['eps'], 'eps_q_prior': prior['eps'],
    }
    constants = {
        'TICKER': SYMBOL, 'COMPANY': 'BlackRock, Inc.', 'AS_OF': as_of, 'PRICE_DATE': as_of,
        'METHODOLOGY': 'house v2, retro method r2. Reduced-data draft. 10-K/10-Q filing inventory only.',
        'SOURCES': sources,
        'PIT_PROFILE': {'kind': 'DURABLE', 'risk': 2, 'theme_watch': [], 'evidence': [],
                        'why': 'The annual business overview describes diversified products and clients with recurring management fees. '
                               'The era taxonomy supplies no active disruption theme for this business.'},
        'REQUIRED_RETURN': .15, 'HORIZON_YEARS': 2,
        'RULE_T': rule_t(eligible_vintages[0]['years']),
        **market(as_of, raw, spx, eps, eps_now, fiscal_year),
        'EPS_NORM': eps, 'EPS_EXCLUDED': {}, 'REVENUE_HIST': revenue, 'SHARES_HIST': shares,
        'FY_E': f'FY{fiscal_year}E', 'FY_E_S': f'FY{fiscal_year % 100:02d}E', 'FY_H': f'FY{fiscal_year + 2}E',
        'FY_PREV': f'FY{annual["year"] % 100:02d}', 'PREV_FY_MARGIN': annual_margin,
        'CHECK_OPERATING_MARGIN': annual_margin, 'TAX_RATE': annual['tax_rate'],
        'CONS_DIVIDEND': dividend, 'VOL_DIVIDEND': dividend, 'MARGIN_SIGNAL_NAME': 'Operating margin change',
        'LATEST': latest_metrics,
        'PREV_SALES': (pct(prev['current']['revenue'], prev['prior']['revenue']), prev['quarter']),
        'EPP_TODAY_EPS': eps_now,
        'EPS_LABEL': f'FY{annual["year"]} diluted GAAP. No numerical guide observed in available filings.',
        'FWD_GUIDE': (forward, forward), 'FWD_GUIDE_LABEL': f'{latest["quarter"]} reported revenue growth',
        'FWD_BASIS_SHORT': 'quarterly revenue YoY', 'FWD_PERIOD': latest['quarter'],
        'GUIDE_TEXT': 'No numerical guide observed in the available 10-K/10-Q inventory. Earnings 8-Ks were unavailable.',
        'MARGIN_GUIDED': False, 'FY_MARGIN_BASE': annual_margin,
        'FY_REVENUE_B': previous_year['revenue'] / 1000 * (1 + forward / 100),
        'FY_REVENUE_LABEL': 'latest available reported quarter revenue growth, applied to the full year',
        'SHARES_DIL_B': quarterly_shares_b,
        'GROUPS': groups,
        'GROUPS_BASIS': groups_basis,
        'NEXT_PRINT': 'Next reported quarter',
        'SHARE_GAIN_TEXT': 'Franchise: multiple products and distribution channels as described in the annual filing.',
        'BALANCE_TEXT': (f'Assets under management ${current["assets"] / 1000:,.1f}B, operating margin {operating_margin(current):.1f}%.'
                         if signals['assets'] is not None else f'Quarterly assets under management n/r. Operating margin {operating_margin(current):.1f}%.'),
        'REVENUE_TEXT': 'As-filed financial rows. Earlier 8-K publication time and interim news remain unverified.',
        'CAPITAL_RETURN': f'Last documented quarterly cash dividend annualizes to ${dividend:.2f} per share.',
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'Disruption theme: none live', 'THEME_SIGNAL_TRIGGER': 'No live in-scope theme',
        'THEME_SUMMARY': 'no disruption theme has contemporary evidence in the available filings',
        'KEY_TRIGGER_TAIL': 'The bear needs lower assets and weaker fee revenue to reach total revenue.',
        'CATALYST_3': '(3) Numerical guide — unavailable from the collected filing inventory.',
        'CATALYST_4': '(4) Advisory and administration fees — compare the next disclosed period.',
    }
    if tranche.get('includes_earnings_exhibits'):
        constants.update(
            METHODOLOGY='house v2, retro method r2. Reduced-data draft. Archived filings and issuer earnings exhibits.',
            GUIDE_TEXT='No numerical guide observed in the available filings and earnings exhibits.',
            REVENUE_TEXT='Financial rows from contemporaneous issuer earnings exhibits or later eligible filings.',
        )
    if tranche.get('recovered_filing_rows'):
        constants.update(
            METHODOLOGY='house v2, retro method r2. Reduced-data draft. Recovered original 10-Q rows.',
            GUIDE_TEXT='No numerical guide observed in the available filings and earnings exhibits.',
            REVENUE_TEXT='GAAP rows from the archived filing facts. End-of-period AUM is independently corroborated.',
        )
    if gaap_only:
        if signals['fee'] is not None:
            raise ValueError(f'expected unavailable BLK fee comparison on {as_of}')
        missing_name = 'Quarterly AUM and advisory fees' if signals['assets'] is None else 'Quarterly advisory fees'
        missing_weight = 35 if signals['assets'] is None else 15
        disclosure = f'{missing_name} n/r ({missing_weight}% total signal weight). Each unavailable signal uses the established BASE score.'
        constants.update(
            METHODOLOGY=f'house v2, retro method r2. Reduced-data GAAP filing draft. {disclosure}',
            GUIDE_TEXT='No numerical guide observed in the available filing archive.',
            REVENUE_TEXT=disclosure,
            CATALYST_4='(4) Advisory and administration fees — quarterly comparison n/r.',
        )
        engine = render_gaap_engine(engine)
    if quarterly_shares_b is None:
        constants['METHODOLOGY'] += ' Quarterly diluted shares unavailable for the operating EPS display check.'
    if annual['tax_rate'] is None:
        constants['METHODOLOGY'] += ' Fiscal-year tax rate and annual fee split unavailable in the release excerpt.'
    if lag := tranche.get('carry_forward'):
        vintage = f'{latest["quarter"]} available {latest["published"]}'
        age = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(latest['published'])).days
        disclosure = (f'Operating inputs carried from {vintage}, {age} calendar days before as-of. '
                      f'{lag["quarter"]} earnings on {lag["release"]} date the newer event only. '
                      'Its unavailable operating metrics are n/r in this draft.')
        if headline := lag.get('headline_eps'):
            disclosure += f' Separately reported {lag["quarter"]} GAAP diluted EPS of ${headline:.2f} is shown for reference only.'
        constants.update(
            METHODOLOGY=f'{constants["METHODOLOGY"]} Filing-lag carry-forward draft. {disclosure}',
            REVENUE_TEXT=disclosure,
            GUIDE_TEXT='Quarter growth is a dated proxy from the carried operating vintage.',
            FWD_GUIDE_LABEL=f'{latest["quarter"]} carried revenue-growth observation',
            FY_REVENUE_LABEL='growth from the dated operating vintage applied to the latest sourced fiscal year',
            NEXT_PRINT='Next verified operating results',
        )
        engine = disclose_carry_forward(engine)
    destination = Path(out) / as_of
    destination.mkdir(parents=True, exist_ok=True)
    heading = '#!/usr/bin/env python3\n# Internal reduced-data draft. Generated by retro/build_blk.py.\n\n'
    values = '\n'.join(f'{name} = {value!r}' for name, value in constants.items())
    (destination / 'model.py').write_text(heading + values + '\n' + engine, encoding='utf-8')
    return latest['quarter']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dates', nargs='*')
    parser.add_argument('--weekly', nargs=2, metavar=('START', 'END'))
    parser.add_argument('--facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    facts = json.loads(args.facts.read_text())
    engine = (RETRO / 'templates' / 'blk_engine.py.tmpl').read_text()
    raw, spx = load_series(SYMBOL), load_series('^GSPC')
    dates = args.dates
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts['earnings_calendar'])
    for day in sorted(set(dates)):
        print(f'{day}  latest available filing: {build(day, facts, raw, spx, engine, args.out)}')


if __name__ == '__main__':
    main()
