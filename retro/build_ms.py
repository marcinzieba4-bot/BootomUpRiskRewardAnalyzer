#!/usr/bin/env python3
"""Build Morgan Stanley point-in-time models using the investment bank rules.

Run with --weekly START END, or pass one or more archived dates. The five
Rule T bands are calibrated solely on MS fiscal years 1997 through 2006.
"""
import argparse
import bisect
import json
import math
from datetime import date
from functools import lru_cache
from pathlib import Path
from statistics import median

import retro_tool
from build_acn import MONTHS, load_series, minus_years, weekly_dates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = HERE / 'facts' / 'MS.json'
ENGINE = HERE / 'templates' / 'ms_engine.py.tmpl'
OUT = ROOT / 'staging' / 'retrospective' / 'MS'
SYMBOL = 'MS'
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
        raise ValueError(f'{as_of} is not a MS trading day')
    last_year = [d for d in days if d > minus_years(as_of, 1)]
    common = [d for d in last_year if d in spx]
    returns = [math.log(prices[now][2] / prices[old][2]) for old, now in zip(common, common[1:])]
    market = [math.log(spx[now][2] / spx[old][2]) for old, now in zip(common, common[1:])]
    mean, market_mean = sum(returns) / len(returns), sum(market) / len(market)
    vol = math.sqrt(sum((x - mean) ** 2 for x in returns) / len(returns) * 252)
    beta = sum((x - mean) * (y - market_mean) for x, y in zip(returns, market)) / sum((y - market_mean) ** 2 for y in market)

    boundaries, years = zip(*ends)
    window = {}
    omitted = set()
    for d in days:
        if d <= max(boundaries[0], minus_years(as_of, 10)):
            continue
        i = bisect.bisect_left(boundaries, d)
        eps = eps_history.get(years[i]) if i < len(years) else eps_now
        if eps is not None:
            window[d] = prices[d][2] / eps
        else:
            omitted.add(years[i])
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
    label = '10-yr' if span > 9.9 else f'{span:.1f}-yr'
    return {
        'CURRENT_PRICE': round(prices[as_of][2], 2),
        'PE_PCTL': percentiles,
        'PE_NOW_PCTL': round(sum(x <= prices[as_of][2] / eps_now for x in multiples) / len(multiples) * 100),
        'WINDOW_LABEL': label + ''.join(f' ex-FY{y % 100:02d}' for y in sorted(omitted)),
        'YEARLY_MIN_PE': [(y, round(pe, 1), d) for y, (pe, d) in annual_lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3),
        'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(prices[d][1] for d in last_year), 2),
        'VOL_52W_HIGH': round(max(prices[d][0] for d in last_year), 2),
        'REF_LOW': round(prices[low_day][2], 2),
        'REF_LOW_LABEL': MONTHS[int(low_day[5:7]) - 1],
    }


def revised(print_row, as_of):
    """Overlay only the known portions of a subsequently revised quarter."""
    result = dict(print_row)
    ids = [print_row['source']]
    for revision in print_row.get('restated', []):
        if revision['published'] > as_of:
            continue
        ids.append(revision['source'])
        for key in ('actual', 'year_ago'):
            result[key] = {**result[key], **revision.get(key, {})}
        for key in ('eps_q', 'sequential_revenue_m'):
            if key in revision:
                result[key] = revision[key]
    return result, ids


def annual_history(facts, as_of):
    """Apply 10-K comparatives and event restatements only after publication."""
    history = {int(r['fiscal_end'][:4]): dict(r, sources=[r['source']]) for r in facts['calibration']}
    for vintage in facts['history_vintages']:
        if vintage['published'] > as_of:
            continue
        for year, row in vintage['fiscal_years'].items():
            old = history.get(int(year), {})
            updated = dict(old, **row, sources=old.get('sources', []) + [vintage['source']])
            # A recast total without a new segment split invalidates the old
            # split. A partially restated segment keeps the unchanged lines.
            if 'investment_management_revenue_m' in row:
                updated['groups'] = [
                    [name, row['investment_management_revenue_m'] if name == 'Investment Management' else value]
                    for name, value in old['groups']]
                updated['group_growth'] = dict(old['group_growth'])
                prior = vintage['fiscal_years'].get(str(int(year)-1), {})
                if 'investment_management_revenue_m' in prior:
                    updated['group_growth']['Investment Management'] = pct(
                        row['investment_management_revenue_m'], prior['investment_management_revenue_m'])
                else:
                    updated['group_growth'].pop('Investment Management', None)
            elif 'groups' in row:
                updated['group_growth'] = row.get('group_growth', {})
            elif updated['net_revenue_m'] != old.get('net_revenue_m'):
                updated.pop('groups', None)
                updated.pop('group_growth', None)
            if 'groups' in updated and sum(v for n, v in updated['groups']) != updated['net_revenue_m']:
                raise ValueError(f"{vintage['source']}: FY{year} segments do not reconcile")
            history[int(year)] = updated
    return history


@lru_cache(maxsize=1)
def taxonomy_themes():
    return retro_tool.load_taxonomy()['themes']


def filing_profile(facts, as_of, fy, annual):
    """Replace filing language with each 10-K. Watch-list items carry no score change."""
    doc = max((p for p in facts['profiles'] if p['published'] <= as_of), key=lambda p: p['published'])
    sid = doc['source']
    title = f"FY{sid[1:]} 10-K"
    inst, wealth, managed, _ = annual['groups']
    mix = (f"FY{fy} net revenue included ${inst[1]/1000:.2f}B in {inst[0]}, "
           f"${wealth[1]/1000:.2f}B in {wealth[0]} and ${managed[1]/1000:.2f}B in {managed[0]} before eliminations.")
    note = f"{title} ({doc['published']}, {doc['section']}) cites “{doc['quote']}”. {doc['risk']}"
    why = [mix, 'Client relationships and management fees diversify the franchise beyond trading and underwriting. '
           'That supports DURABLE and obsolescence risk 2 even though earnings are sensitive to capital markets.', note]
    live = {k for k, t in taxonomy_themes().items() if t['live_from'] <= as_of}
    outside = {'OFFSHORE': 'IT services', 'CLOUD': 'on-premise technology', 'ECOMMERCE': 'retail distribution',
               'STREAMING': 'pay TV', 'ENERGY_TRANSITION': 'fossil fuel production', 'EV': 'combustion vehicles',
               'GLP1': 'food and medical devices'}
    if live - set(outside) - {'CRYPTO', 'GENAI'}:
        raise ValueError(f'{as_of}: a newly live theme requires a filing review')
    why.append('The reporting segments have no core business in ' +
               ', '.join(f'{v} ({k})' for k, v in outside.items() if k in live) + '.')
    watches = []
    for theme in ('CRYPTO', 'GENAI'):
        if theme not in live:
            continue
        quote = doc.get('themes', {}).get(theme)
        if not quote:
            why.append(f'{theme} is live. The {title} does not identify it as a competitive threat to this franchise.')
            continue
        risk = ('Monitor whether clients bypass brokerage and custody services through digital assets.'
                if theme == 'CRYPTO' else
                'Monitor execution pricing and whether clients replace paid advice or trading services with automation.')
        reason = (f'The {title} identifies a competitive risk (“{quote}”). {risk} '
                  'The filing alone gives no market evidence of displacement.')
        watches.append(dict(theme=theme, status='live, company-acknowledged, no market read', reason=reason,
                            evidence=[sid]))
        why.append(f'{theme} watch. {reason}')
    profile = dict(kind=facts['kind'], risk=2, why=' '.join(why), theme_watch=watches,
                   evidence=list(dict.fromkeys([sid] + annual['sources'])))
    return profile, note, doc['monitor']


def build(as_of, facts, raw, spx, engine, out):
    if not facts['start'] <= as_of <= facts['end']:
        raise ValueError(f'{as_of} is outside the sourced MS batch')
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), as_of) != 1:
        raise ValueError('MS price basis needs an explicit split encoding')
    public = [e for e in facts['prints'] if e['published'] <= as_of]
    latest, latest_ids = revised(public[-1], as_of)
    predecessor, prior_ids = revised(public[-2], as_of)
    full = annual_history(facts, as_of)
    last_fy = max(full)
    fy = last_fy + 1
    # Carry one earlier endpoint for P/E dating. FY2008 ended in November,
    # FY2009 in December, with a stub month that is not another full year.
    history = {y: full[y] for y in range(fy-10, fy)}
    fiscal_ends = [(full[y]['fiscal_end'], y) for y in range(fy-11, fy)]
    eps_hist = {y: row.get('adjusted_eps', row['diluted_eps']) for y, row in history.items()}
    excluded = {y: v for y, v in eps_hist.items() if v <= 0}
    eps_hist = {y: v for y, v in eps_hist.items() if v > 0}
    # Loss years still provide actual revenue, shares, margin, tax and segment
    # weights. Only the EPS-based rules roll back to the last positive year.
    revenues = {y: row['net_revenue_m'] / 1000 for y, row in history.items()}
    shares = {y: row['diluted_shares_m'] for y, row in history.items()}
    eps_year = max(eps_hist)
    eps_row = history[eps_year]
    prev_year = history[last_fy]
    last_eps = eps_hist[eps_year]
    quarter = latest['quarter']
    values = signals(latest['actual'], latest['year_ago'])
    prior_values = signals(predecessor['actual'], predecessor['year_ago'])
    sales_growth = values['sales_pct']
    forward_label = f'{quarter} net revenue'
    forward_short = 'quarterly net revenue YoY'
    guide_text = facts['guidance_note']
    if sales_growth is None:
        sales_growth = pct(*latest['ytd_revenue_m'])
        forward_label = f'{quarter} year-to-date net revenue'
        forward_short = 'year-to-date net revenue YoY'
        current, previous = latest['ytd_revenue_m']
        guide_text += (f' The comparable quarter had nonpositive revenue. The same release compares '
                       f'year-to-date revenue of ${current:,}m with ${previous:,}m.')
    if sales_growth < -100:
        guide_text += (' Revenue turned negative. The two-year formula squares a negative growth factor, '
                       'so positive projected EPS here has limited economic meaning.')
    profile, risk_note, monitor = filing_profile(facts, as_of, last_fy, prev_year)
    watch = [t['theme'] for t in profile['theme_watch']]
    source_ids = [r['source'] for r in facts['calibration']]
    source_ids += [sid for y in range(fy-11, fy) for sid in full[y]['sources']]
    source_ids += prior_ids + latest_ids + profile['evidence']
    sources = public_sources(facts, source_ids, as_of)
    sources.append({'id': 'Y0', 'published': as_of, 'title': 'Yahoo Finance daily MS and S&P 500 prices',
                    'url': 'https://finance.yahoo.com/quote/MS/history', 'supports': 'Prices and market statistics through this date'})
    groups = prev_year['groups']
    group_growth = prev_year['group_growth']
    pretax_margin = (prev_year['pretax_income_m'] + prev_year.get('integration_m', 0)) / prev_year['net_revenue_m'] * 100
    tax_rate = prev_year['tax_expense_m'] / prev_year['pretax_income_m']
    cap = latest['actual']['shareholders_equity_m']
    annual_dividend = latest['quarterly_dividend'] * 4
    annual_growth = round(sales_growth, 1)
    methodology = 'house v2 (EPP-distance adjustment), 6-section format; retro method r2; Morgan Stanley rule T'
    eps_basis = 'reported diluted EPS, continuing operations where separately stated'
    if 'adjusted_eps' in eps_row:
        eps_basis = (f"diluted EPS excluding {eps_row['adjustment']} "
                     f"(reported basis ${eps_row['diluted_eps']:.2f})")
    filing_note = 'Current and comparative quarters use the release and subsequent dated revisions where available.'
    row = latest['actual']
    statement = (f"Quarterly figures in USD millions · compensation {row['compensation_m']:,.0f} · "
                 f"expenses {row['operating_expenses_m']:,.0f} · income taxes {row['tax_expense_m']:,.0f} · "
                 f"assets {row['total_assets_m']:,.0f} · shareholders’ equity {row['shareholders_equity_m']:,.0f}")
    if len(latest_ids) > 1:
        filing_note += ' Updated through ' + facts['sources'][latest_ids[-1]]['published'] + '.'
    if excluded:
        filing_note += ' P/E and EPS growth exclude ' + ', '.join(
            f'FY{y} at −${abs(v):.2f}' for y, v in excluded.items()) + '. Revenue and share histories retain these years.'
    if eps_year != last_fy:
        filing_note += f' The bridge uses FY{last_fy} operations. FY{eps_year} supplies the positive EPS anchor.'
    if 'comparison' in prev_year:
        filing_note += ' Segment growth compares with the ' + prev_year['comparison'] + '.'
    if 'integration_m' in prev_year:
        filing_note += (f" The annual pre-tax margin excludes ${prev_year['integration_m']}m of integration expenses. "
                        "The tax rate and quarterly signals use reported figures.")
    if 'stub_dividend' in latest:
        filing_note += (f" The annual dividend uses the regular ${latest['quarterly_dividend']:.2f} quarterly rate. "
                        f"The ${latest['stub_dividend']:.6f} December transition payment is separate.")
    if 'DOJ14' in prev_year['sources'] and 'K2014' not in prev_year['sources']:
        filing_note += ' The settlement revised annual EPS. Exact revised operating figures remain unavailable.'
    if 'NOV26' in latest_ids:
        filing_note += ' The carried-interest recast updates earnings. Shares and leverage use the last published counts and balance sheet.'
    for row in history.values():
        if 'note' in row:
            filing_note += ' ' + row['note']
    thresholds = rule_t(facts['calibration'])
    constants = {
        'TICKER': SYMBOL,
        'COMPANY': 'Morgan Stanley',
        'EXCHANGE': 'NYSE',
        'AS_OF': as_of,
        'PRICE_DATE': as_of,
        'METHODOLOGY': methodology,
        'SOURCES': sources,
        'PIT_PROFILE': profile,
        'FILING_RISK': risk_note,
        'REQUIRED_RETURN': 0.15,
        'HORIZON_YEARS': 2,
        **price_fields(as_of, raw, spx, fiscal_ends, eps_hist, last_eps),
        'EPS_NORM': eps_hist,
        'EPS_EXCLUDED': excluded,
        'REVENUE_HIST': revenues,
        'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E',
        'FY_E_S': f'FY{fy % 100:02d}E',
        'FY_H': f'FY{fy + 2}E',
        'FY_PREV': f'FY{last_fy}',
        'PREV_FY_MARGIN': pretax_margin,
        'CHECK_PRETAX_MARGIN': pretax_margin,
        'TAX_RATE': tax_rate,
        'CONS_DIVIDEND': annual_dividend,
        'VOL_DIVIDEND': annual_dividend,
        'RULE_T': thresholds,
        'LATEST': dict(values, quarter=quarter, release=latest['published'], sales_b=latest['actual']['net_revenue_m'] / 1000,
                       net_revenue_m=latest['actual']['net_revenue_m'], eps_q=latest['eps_q'], eps_q_prior=latest['year_ago']['diluted_eps'],
                       seq_pct=pct(latest['actual']['net_revenue_m'], latest['sequential_revenue_m'])),
        'PREV_SALES': (prior_values['sales_pct'], predecessor['quarter']),
        'EPP_TODAY_EPS': last_eps,
        'EPS_LABEL': f'No numeric EPS guide. FY{eps_year} {eps_basis}.',
        'FWD_GUIDE': (annual_growth, annual_growth),
        'FWD_GUIDE_LABEL': forward_label,
        'FWD_PERIOD': quarter,
        'FWD_BASIS_SHORT': forward_short,
        'GUIDE_TEXT': guide_text,
        'MARGIN_GUIDED': False,
        'FY_MARGIN_BASE': pretax_margin,
        'FY_REVENUE_B': revenues[last_fy] * (1 + annual_growth / 100),
        'FY_REVENUE_LABEL': f'{forward_label} YoY, no numerical fiscal-year guide in available filings',
        'SHARES_DIL_B': latest['actual']['diluted_shares_m'] / 1000,
        'GROUPS': [(name, amount / 1000, group_growth.get(name)) for name, amount in groups],
        'GROUPS_BASIS': f'FY{last_fy} segment revenue weights',
        'NEXT_PRINT': 'Next earnings report',
        'SHARE_GAIN_TEXT': 'Franchise: investment banking, trading and wealth management',
        'BALANCE_TEXT': f'Shareholders’ equity ${cap / 1000:.2f}B, assets-to-equity {values["leverage"]:.1f}x',
        'REVENUE_TEXT': filing_note,
        'QUARTER_TABLE': statement,
        'CAPITAL_RETURN': f'Annualized regular dividend ${annual_dividend:.2f} per share',
        'THEME_FACTORS': [],
        'THEME_SIGNAL_NAME': 'Watch ' + ' and '.join(watch) if watch else 'No disruption theme on watch',
        'THEME_SIGNAL_TRIGGER': 'New channels erode fee income' if watch else 'No company-specific theme on watch',
        'THEME_SUMMARY': (' and '.join(watch) + ' on watch, no identified market repricing'
                          if watch else 'no disruption theme on watch'),
        'CATALYST_3': f'  (3) {monitor}',
        'CATALYST_4': '  (4) Balance sheet leverage — assets relative to shareholders’ equity',
    }
    head = f'#!/usr/bin/env python3\n# Generated from dated Morgan Stanley facts, as of {as_of}.\n\n'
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
    args = parser.parse_args()
    facts = json.loads(args.facts.read_text(encoding='utf-8'))
    out = args.out or OUT
    retro_tool.chart = lru_cache(None)(retro_tool.chart)
    raw, spx = load_series(SYMBOL), load_series('^GSPC')
    engine = ENGINE.read_text(encoding='utf-8')
    dates = args.dates or []
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts['prints'])
    for as_of in sorted(set(dates)):
        quarter = build(as_of, facts, raw, spx, engine, out)
        print(f'{as_of} | {quarter}')


if __name__ == '__main__':
    main()
