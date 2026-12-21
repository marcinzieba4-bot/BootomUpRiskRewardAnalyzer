#!/usr/bin/env python3
"""Build Verizon point-in-time models using the telecommunications rules.

Run with --weekly START END, or pass one or more archived dates. The five
Rule T bands are calibrated solely on VZ fiscal years 1997 through 2006.
"""

import argparse
import json
import math
import re
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from statistics import median

import retro_tool
from build_acn import MONTHS, load_series, minus_years, weekly_dates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = HERE / 'facts' / 'VZ.json'
ENGINE = HERE / 'templates' / 'vz_engine.py.tmpl'
OUT = ROOT / 'staging' / 'retrospective' / 'VZ'
SYMBOL = 'VZ'
RULES = {  # unit, smaller-is-better
    'sales_pct': (1, False),
    'da_bp': (10, True),
    'interest_bp': (10, True),
    'dilution_pct': (1, True),
    'margin_bp': (10, False),
}


def pct(now, prior):
    return (now / prior - 1) * 100 if prior and prior > 0 else None


def operating_margin(row):
    return (
        100
        * row.get('adjusted_op_m', row['operating_income_m'])
        / row.get('adjusted_revenue_m', row['revenue_m'])
    )


def signals(now, prior):
    def ratio(row, key):
        return row[key] / row['revenue_m'] * 100

    return dict(
        sales_pct=pct(now['revenue_m'], prior['revenue_m']),
        da_bp=(ratio(now, 'depreciation_m') - ratio(prior, 'depreciation_m')) * 100,
        interest_bp=(ratio(now, 'interest_m') - ratio(prior, 'interest_m')) * 100,
        dilution_pct=pct(now['diluted_shares_m'], prior['diluted_shares_m']),
        margin_bp=(operating_margin(now) - operating_margin(prior)) * 100,
        margin=operating_margin(now),
        da_pct=ratio(now, 'depreciation_m'),
        interest_pct=ratio(now, 'interest_m'),
    )


def calibration_samples(facts):
    """Use the newest table comparing both years for each signal, before the first week."""
    samples = {k: {} for k in RULES}
    cal = {r['fy']: r for r in facts['calibration'] if r['published'] <= facts['start']}
    assert sorted(cal) == list(range(1997, 2007))
    for year in range(1998, 2007):
        a, b = cal[year], cal[year - 1]
        # FY1997 has only a combined, condensed statement for interest and shares.
        for key in ('interest_m', 'diluted_shares_m'):
            if year == 1998:
                if key == 'interest_m':
                    samples['interest_bp'][year] = 10000 * (a[key] / a['revenue_m'] - b[key] / b['revenue_m'])
                else:
                    samples['dilution_pct'][year] = pct(a[key], b[key])
        adjusted = False
        for item in facts['history_vintages']:
            if item['published'] > facts['start']:
                continue
            table = item['fiscal_years']
            c, p = table.get(str(year), {}), table.get(str(year - 1), {})
            pair = c.keys() & p.keys()
            if 'revenue_m' in pair:
                samples['sales_pct'][year] = pct(c['revenue_m'], p['revenue_m'])
                for field, signal in [('depreciation_m', 'da_bp'), ('interest_m', 'interest_bp')]:
                    if field in pair:
                        samples[signal][year] = 10000 * (c[field] / c['revenue_m'] - p[field] / p['revenue_m'])
            if 'diluted_shares_m' in pair:
                samples['dilution_pct'][year] = pct(c['diluted_shares_m'], p['diluted_shares_m'])
            if 'adjusted_op_m' in pair:
                adjusted = True
                samples['margin_bp'][year] = 10000 * (
                    c['adjusted_op_m'] / c['adjusted_revenue_m'] - p['adjusted_op_m'] / p['adjusted_revenue_m']
                )
            elif not adjusted and 'operating_income_m' in pair:
                samples['margin_bp'][year] = 100 * (operating_margin(c) - operating_margin(p))
    return samples


def rule_t(facts):
    result = {}
    for key, measurements in calibration_samples(facts).items():
        unit, lower = RULES[key]
        observations = list(measurements.values())
        assert len(observations) == (8 if key == 'da_bp' else 9)
        best, worst = (min(observations), max(observations)) if lower else (max(observations), min(observations))
        mid = median(observations)
        result[key] = tuple(math.floor(x / unit + 0.5) * unit for x in (2 * worst - mid, worst, mid, best))
    return result


def annual_history(facts, day):
    """Sparse vintages replace each republished field, preserving the last separate adjustment."""
    full = {}
    for vintage in facts['history_vintages']:
        if vintage['published'] > day:
            continue
        for year, data in vintage['fiscal_years'].items():
            row = full.setdefault(int(year), {'sources': []})
            row.update(data)
            row['sources'].append(vintage['source'])
    for item in facts['group_changes']:
        if item['published'] <= day:
            full[item['fy']]['groups'] = item['groups']
            full[item['fy']]['sources'].append(item['source'])
    last = max(full)
    return {y: full[y] for y in range(last - 9, last + 1)}


def revised(row, day):
    result = dict(row)
    ids = [row['source']]
    if row.get('confirmation', {}).get('published', '9999') <= day:
        ids.append(row['confirmation']['source'])
    for change in row.get('restated', []):
        if change['published'] <= day:
            ids.append(change['source'])
            result.update(actual=change['actual'], year_ago=change['year_ago'])
    return result, ids


def price_basis(raw, facts, day, years=10, restore=True):
    """Convert raw prices to the as-of share basis, then undo past distribution factors.

    Split_factor is solely the mechanical unit conversion of the downloaded prices.
    The actual stock split in the pre-history stays on the post-split EPS basis.
    """
    chart = retro_tool.chart(SYMBOL)
    factor = retro_tool.split_factor(chart, day)
    past = {r['effective'] for r in facts['distributions'] if r['published'] <= day and r['effective'] <= day}
    corrections = {}
    for item in chart.get('events', {}).get('splits', {}).values():
        date_key = (
            datetime.fromtimestamp(item['date'] + chart['meta']['gmtoffset'], timezone.utc).date().isoformat()
        )
        if date_key in past:
            corrections[date_key] = item['numerator'] / item['denominator']
    if past != corrections.keys():
        raise ValueError(f'{day} missing distribution factors')
    floor = minus_years(day, years)
    result = {}
    for d in sorted((d for d in raw if floor < d <= day), reverse=True):
        result[d] = tuple(v * factor for v in raw[d])
        if restore and d in corrections:
            factor *= corrections[d]
    return result


def price_fields(as_of, prices, spx, eps_history, eps_now):
    days = sorted(d for d in prices if d <= as_of)
    if as_of not in prices:
        raise ValueError(f'{as_of} is not a VZ trading day')
    last_year = [d for d in days if d > minus_years(as_of, 1)]
    common = [d for d in last_year if d in spx]
    returns = [math.log(prices[now][2] / prices[old][2]) for old, now in zip(common, common[1:])]
    market = [math.log(spx[now][2] / spx[old][2]) for old, now in zip(common, common[1:])]
    mean, market_mean = sum(returns) / len(returns), sum(market) / len(market)
    vol = math.sqrt(sum((x - mean) ** 2 for x in returns) / len(returns) * 252)
    beta = sum((x - mean) * (y - market_mean) for x, y in zip(returns, market)) / sum(
        (y - market_mean) ** 2 for y in market
    )

    window = {}
    omitted = set()
    for d in days:
        year = int(d[:4])
        eps = eps_history.get(year) if year <= max(eps_history) else eps_now
        if eps is not None and eps > 0:
            window[d] = prices[d][2] / eps
        else:
            omitted.add(year)
    multiples = sorted(window.values())
    percentiles = {
        name: round(multiples[int(level * (len(multiples) - 1))], 1)
        for name, level in {
            'p5': 0.05,
            'p10': 0.1,
            'p25': 0.25,
            'median': 0.5,
            'p75': 0.75,
            'p90': 0.9,
            'max': 1,
        }.items()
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


@lru_cache(maxsize=1)
def themes():
    return retro_tool.load_taxonomy()['themes']


def filing_profile(facts, day):
    profile = next(x for x in reversed(facts['profiles']) if x['published'] <= day)
    sid = profile['source']
    note = (
        f'FY{profile["fy"]} 10-K, Item 1A ({profile["published"]}) — “{profile["quote"]}”. {profile["monitor"]}'
    )
    reason = (
        'Wireless and fixed connections support repeat billings. High network replacement costs constrain entry. '
        'Price pressure and technology changes can erode margins even while customers continue buying access. '
    )
    live = {k for k, t in themes().items() if t['live_from'] <= day}
    others = {
        'OFFSHORE': 'IT outsourcing',
        'CLOUD': 'replacement of on-premise systems',
        'ECOMMERCE': 'retail distribution',
        'ENERGY_TRANSITION': 'fossil fuel demand',
        'EV': 'vehicle propulsion',
        'CRYPTO': 'payment networks',
        'GENAI': 'replacement of software or information services',
        'GLP1': 'food and medical devices',
    }
    if live - set(others) - {'STREAMING'}:
        raise ValueError(f'{day} review newly live themes')
    reason += (
        'The core connection business falls outside '
        + ', '.join(f'{v} ({k})' for k, v in others.items() if k in live)
        + '. '
    )
    watch = []
    if 'STREAMING' in live:
        quote = profile['video_quote']
        assert quote
        issue = (
            'Verizon identifies migration away from linear video'
            if profile['substitution']
            else 'Verizon discusses delivery over the network. The risk to bundled video is an inference'
        )
        watch.append(
            dict(
                theme='STREAMING',
                status='company evidence, no market read',
                reason=(
                    f'{issue} (“{quote}”). Track loss of video subscriptions against broadband demand. '
                    'No cited evidence establishes repricing of the whole carrier.'
                ),
                evidence=[sid],
            )
        )
        reason += watch[0]['reason'] + ' '
    return dict(kind=facts['kind'], risk=2, why=reason + note, theme_watch=watch, evidence=[sid]), note


def wireless_read(public):
    """Use only the original operating excerpt from each release. Avoid scope splices."""
    def measure(row):
        quote = row['quote']
        if row['metric'] == 'Wireless':
            return 'Postpaid phone net additions', int(re.search(r'\d[\d,]*', quote)[0].replace(',', ''))
        level = round(float(re.search(r'(\d+\.\d+) percent', quote)[1]) * 100)
        if row['metric'] == 'Consumer churn':
            return 'Consumer wireless retail postpaid churn', level
        if row['metric'] != 'Retail churn':
            raise ValueError(f'Unrecognized wireless disclosure in {row["quarter"]}')
        return ('Retail postpaid phone churn' if 'phone' in quote else 'Retail postpaid churn'), level

    latest = public[-1]
    scope, current = measure(latest)
    churn = latest['metric'] != 'Wireless'
    value = f'{current / 100:.2f}%' if churn else f'{current:,}'
    text = [f'{scope} {value} in {latest["quarter"]} [{latest["source"]}].']
    sources = []
    changes = []
    for lag in (4, 1):
        if len(public) <= lag:
            continue
        prior = public[-1 - lag]
        other, old = measure(prior)
        if other != scope:
            continue
        sources.append(prior['source'])
        delta = current - old
        change = f'{delta:+d} bp' if churn else f'{delta:+,d}'
        changes.append(f'{change} vs {prior["quarter"]} [{prior["source"]}]')
    if changes:
        text.append(', '.join(changes) + '.')
    else:
        text.append('The selected excerpts change scope. No comparable change is shown.')
    if churn:
        test = f'Check whether retention improves from {value} churn as equipment sales and prices change.'
    else:
        test = f'Separate new lines from disconnects behind {value} net additions before inferring retention.'
    return ' '.join(text), test, sources, f'{scope} {value}'


def sales_floor(guide):
    return 'revenue_growth' in guide and any('at least' in q.lower() for q in guide['quotes'])


def amortization_source(facts, day):
    # The FY2022 outlook defines the change explicitly and prospectively.
    return next((g['source'] for g in facts['guides']
                 if g['published'] <= day and g['source'] == 'G20220125'), None)


def quarter_sales(inputs):
    growth = round(inputs['LATEST']['sales_pct'], 1)
    sales = inputs['REVENUE_HIST'][max(inputs['REVENUE_HIST'])]
    return dict(FWD_GUIDE=(growth, growth), REVENUE_BASE_B=sales, FY_REVENUE_B=sales * (1 + growth / 100))


@lru_cache(maxsize=1)
def valuation_code(engine):
    core, sep, _ = engine.partition('# ── OUTPUT')
    if not sep:
        raise ValueError('Missing VZ report boundary')
    return compile(core, str(ENGINE), 'exec')


def read_case(engine, inputs):
    """Reprice a supplementary case with the identical rules, using a fresh namespace."""
    case = inputs.copy()
    exec(valuation_code(engine), case)
    state = retro_tool.price_state(case['ratio_b'], round(case['epp_gap_pct'], 1), case['adj_gap'],
                                   round(case['cons_total_ret'], 1), case['_verdict'])
    eps = case['EPP_TODAY_EPS']
    return (f"{eps:.5f}".rstrip('0') if round(eps, 2) != round(eps, 5) else f'{eps:.2f}',
            f"P/E {case['PE_NOW']:.1f}x, EPP ${case['epp_updated']:.2f}, "
            f"BASE ${case['SCENARIOS']['BASE'][2]:.2f}, {state} / {case['signal_short']}")


def basis_check(engine, inputs, prices, spx, amortization, floor):
    """These supplemental comparisons never feed the weekly classification."""
    if not (amortization or floor):
        return []
    label, main = read_case(engine, inputs)
    if amortization:
        series = inputs['EPS_NORM']
        anchor = series[max(series)]
        market = price_fields(inputs['AS_OF'], prices, spx, series, anchor)
        alt_eps, alt = read_case(engine, dict(inputs, **market, EPP_TODAY_EPS=anchor))
        return [
            f'Adjusted guidance excludes acquisition amortization [{amortization}]. The last annual EPS retains it.',
            f'Guidance ${label}  ·  {main}',
            f'{inputs["FY_PREV"]} EPS ${alt_eps} carried forward  ·  {alt}',
            'This changes both the earnings period and the treatment of adjustments. It does not isolate amortization.',
        ]
    change = quarter_sales(inputs)
    _, alt = read_case(engine, dict(inputs, **change))
    return [
        'The issuer set a minimum sales growth rate. The estimate uses the minimum as a point.',
        f'Annual minimum {inputs["FWD_GUIDE"][0]:+g}%  ·  {main}',
        f'Latest reported quarter {change["FWD_GUIDE"][0]:+g}% YoY  ·  {alt}',
    ]


def guidance(facts, day, fy, previous, latest):
    ref = next((x for x in reversed(facts['guides']) if x['published'] <= day and x['fy'] == fy), None)
    guide = ref or {}
    eps = previous.get('adjusted_eps', previous['diluted_eps'])
    basis = 'before special items' if 'adjusted_eps' in previous else 'reported'
    eps_label = f'No numerical full-year EPS guide. FY{fy - 1} {basis}, ${eps:.2f}.'
    if 'eps_range' in guide:
        low, high = guide['eps_range']
        eps = (low + high) / 2
        eps_label = f'FY{fy} adjusted EPS guidance ${low:.2f}–${high:.2f} midpoint.'
    if 'eps_growth' in guide:
        low, high = guide['eps_growth']
        base = guide['eps_base']
        eps = base * (1 + (low + high) / 200)
        eps_label = f'FY{fy} adjusted EPS growth {low:+g}% to {high:+g}% on ${base:.2f}.'
    growth = tuple(guide.get('revenue_growth', []))
    if growth:
        period = f'FY{fy}'
        label = f'{period} consolidated growth target'
    else:
        period = latest['quarter']
        label = f'{period} reported growth'
        growth = (round(pct(latest['actual']['revenue_m'], latest['year_ago']['revenue_m']), 1),) * 2
    revenue = guide.get('revenue_base_m', previous['revenue_m']) / 1000
    note = guide.get('note', '') + ' '
    if 'revenue_growth' not in guide:
        note += 'No numeric consolidated sales outlook in use. BASE carries quarterly revenue growth. '
    note += 'No numeric operating-margin guide. The forward step is zero.'
    return dict(
        EPP_TODAY_EPS=eps,
        EPS_LABEL=eps_label,
        MULTIPLE_BASIS=(f'FY{fy} adjusted guidance' if 'eps_range' in guide or 'eps_growth' in guide
                        else f'FY{fy - 1} {basis} EPS carried forward'),
        FWD_GUIDE=growth,
        FWD_PERIOD=period,
        FWD_GUIDE_LABEL=label,
        FWD_BASIS_SHORT=label,
        GUIDE_TEXT=note.strip(),
        FY_REVENUE_B=revenue * (1 + sum(growth) / 200),
        REVENUE_BASE_B=revenue,
        FY_REVENUE_LABEL=f'{period} minimum consolidated growth' if sales_floor(guide) else label,
    ), ref


def build(as_of, facts, raw, spx, engine, out):
    if not facts['start'] <= as_of <= facts['end']:
        raise ValueError('Date outside the sourced VZ history')
    public = [p for p in facts['prints'] if p['published'] <= as_of]
    latest, sources = revised(public[-1], as_of)
    predecessor, prev_sources = revised(public[-2], as_of)
    if latest['published'] == as_of and latest['release_time'] != 'before the open':
        raise ValueError('Cannot use this same-day release')
    history = annual_history(facts, as_of)
    last = max(history)
    fy = last + 1
    prev = history[last]
    eps = {y: r.get('adjusted_eps', r['diluted_eps']) for y, r in history.items()}
    assert min(eps.values()) > 0
    revenues = {y: r['revenue_m'] / 1000 for y, r in history.items()}
    shares = {y: r['diluted_shares_m'] for y, r in history.items()}
    guide, ref = guidance(facts, as_of, fy, prev, latest)
    prices = price_basis(raw, facts, as_of)
    market = price_fields(as_of, prices, spx, eps, guide['EPP_TODAY_EPS'])
    quarter = latest['quarter']
    now, prior = latest['actual'], latest['year_ago']
    values = signals(now, prior)
    previous_growth = pct(predecessor['actual']['revenue_m'], predecessor['year_ago']['revenue_m'])
    profile, risk = filing_profile(facts, as_of)
    watch = bool(profile['theme_watch'])
    distributions = [
        d for d in facts['distributions'] if d['published'] <= as_of and min(prices) < d['effective'] <= as_of
    ]
    dividend = next(d for d in reversed(facts['dividends']) if d['published'] <= as_of)
    rate = dividend['quarterly_dividend']
    events = [d for d in facts['events'] if d['published'] <= as_of]
    groups = prev['groups']
    if sum(g[1] for g in groups) != prev['revenue_m']:
        raise ValueError(f'{as_of} segment earnings tables need review')
    note = 'Diluted EPS uses the latest published figure before special items where eligible. '
    if 'adjusted_eps' in prev:
        note += f'FY{last} reported EPS ${prev["diluted_eps"]:.2f}, adjusted ${eps[last]:.2f}. '
    elif 'eps_ex_amortization' in prev:
        note += (
            f'FY{last} retains reported EPS ${eps[last]:.2f}. The issuer’s ${prev["eps_ex_amortization"]:.2f} '
            'also removes recurring acquisition amortization. Forward adjusted guidance uses its stated basis. '
        )
    else:
        note += f'FY{last} uses reported EPS ${eps[last]:.2f} pending a separate eligible full-year figure. '
    if distributions:
        note += 'Pre-distribution prices retain ' + ', '.join(x['name'] for x in distributions) + ' as traded. '
    if not any(e['scope'] == 'full ownership' for e in events):
        note += facts['ownership']['note'] + ' '
    for e in events[-2:]:
        if e['published'] <= minus_years(as_of, 2):
            continue
        if e['scope'] == 'pending' and e != events[-1]:
            continue
        if e['scope'] == 'until report' and latest['published'] > e['published']:
            continue
        note += f'Update available {e["published"]}. {e["note"]} '

    basis = 'excludes special items' if 'adjusted_op_m' in now else 'uses the reported figure'
    statement = (
        f'{quarter} operating margin {basis}. Operating income ${now["operating_income_m"]:,}m, '
        f'depreciation and amortization ${now["depreciation_m"]:,}m, interest ${now["interest_m"]:,}m. '
        f'[{latest["source"]}]'
    )
    wireless, interpretation, wireless_sources, headline = wireless_read(public)
    amortization = amortization_source(facts, as_of) if ref and ('eps_range' in ref or 'eps_growth' in ref) else None
    source_ids = [s for r in facts['calibration'] for s in r['sources']]
    source_ids.append(facts['ownership']['source'])
    source_ids += [s for r in history.values() for s in r['sources']]
    source_ids += sources + prev_sources + [dividend['source']] + profile['evidence']
    source_ids += [x['source'] for x in distributions + events]
    source_ids += wireless_sources
    if amortization:
        source_ids.append(amortization)
    if ref:
        source_ids.append(ref['source'])
    sources = [dict(id=s, **facts['sources'][s]) for s in dict.fromkeys(source_ids)]
    if not all(s['published'] <= as_of for s in sources):
        raise ValueError('Future source in VZ inputs')
    sources.append(
        dict(
            id='Y0',
            published=as_of,
            title='Yahoo Finance daily VZ and S&P 500 prices',
            url='https://finance.yahoo.com/quote/VZ/history',
            supports='Closing price, high and low, realized volatility, beta and historical P/E through the valuation date.',
        )
    )
    op = operating_margin(prev)
    net = eps[last] * shares[last] / prev['revenue_m'] * 100
    constants = {
        'TICKER': SYMBOL,
        'COMPANY': 'Verizon Communications Inc.',
        'EXCHANGE': 'NYSE',
        'AS_OF': as_of,
        'PRICE_DATE': as_of,
        'METHODOLOGY': 'house v2 (EPP-distance adjustment), 6-section format, retro method r2, Verizon rule T',
        'SOURCES': sources,
        'PIT_PROFILE': profile,
        'FILING_RISK': risk,
        'REQUIRED_RETURN': 0.15,
        'HORIZON_YEARS': 2,
        **market,
        'EPS_NORM': eps,
        'REVENUE_HIST': revenues,
        'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E',
        'FY_E_S': f'FY{fy % 100:02d}E',
        'FY_H': f'FY{fy + 2}E',
        'FY_PREV': f'FY{last}',
        'PREV_FY_MARGIN': op,
        'CHECK_NET_MARGIN': net,
        'CONS_DIVIDEND': rate * 4,
        'VOL_DIVIDEND': rate * 4,
        'RULE_T': rule_t(facts),
        'LATEST': dict(
            values,
            quarter=quarter,
            release=latest['published'],
            sales_b=now['revenue_m'] / 1000,
            eps_q=now['diluted_eps'],
            eps_q_prior=prior['diluted_eps'],
            seq_pct=pct(now['revenue_m'], predecessor['actual']['revenue_m']),
        ),
        'PREV_SALES': (previous_growth, predecessor['quarter']),
        **guide,
        'MARGIN_GUIDED': False,
        'FY_MARGIN_BASE': op,
        'SHARES_DIL_B': now['diluted_shares_m'] / 1000,
        'GROUPS': [
            (name, amount / 1000, pct(amount, base) if name != 'Corporate and eliminations' else None)
            for name, amount, base in groups
        ],
        'GROUPS_BASIS': f'FY{last} segment revenue weights including eliminations',
        'NEXT_PRINT': 'Next quarterly release',
        'SHARE_GAIN_TEXT': 'Fixed franchise score. ' + headline,
        'WIRELESS_READ': wireless,
        'BALANCE_TEXT': f'Quarterly interest expense ${now["interest_m"]:,}m, {values["interest_pct"]:.1f}% of sales',
        'REVENUE_TEXT': note.strip(),
        'QUARTER_TABLE': statement,
        'CAPITAL_RETURN': f'Quarterly dividend ${rate:g} declared {dividend["published"]}, ${rate * 4:g} annualized',
        'THEME_FACTORS': [],
        'THEME_SIGNAL_NAME': 'Watch bundled video' if watch else 'No disruption theme on watch',
        'THEME_SIGNAL_TRIGGER': 'Loss of paid video subscribers'
        if watch
        else 'No company-specific theme on watch',
        'THEME_SUMMARY': 'bundled video on watch without a market read'
        if watch
        else 'no disruption theme on watch',
        'CATALYST_3': '(3) ' + interpretation,
        'CATALYST_4': '(4) '
        + next(x['monitor'] for x in reversed(facts['profiles']) if x['published'] <= as_of),
    }
    constants['BASIS_CHECK'] = basis_check(engine, constants, prices, spx, amortization, sales_floor(ref or {}))
    head = f'#!/usr/bin/env python3\n# Generated from dated Verizon facts, as of {as_of}.\n\n'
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
