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


def distorted(facts, day, history):
    """Years excluded as distorted (method r2, the AAPL FY2002 test) while no full-year figure without the items is public.

    The listed special items for the year exceed its reported EPS, so reported EPS is under half the EPS without them.
    Revenue, shares and margins stay. The year's EPS leaves the history and its own days leave the P/E window.
    """
    result = {}
    for item in facts.get('distorted_years', []):
        year = item['fy']
        if item['published'] > day or year not in history or 'adjusted_eps' in history[year]:
            continue
        assert history[year]['diluted_eps'] == item['reported_eps'], year
        items = sum(q['items'] if 'items' in q else q['before_items'] - q['reported'] for q in item['quarters'])
        if items > item['reported_eps']:
            result[year] = dict(item, items=round(items, 2))
    return result


def cite(facts, sid):
    """A filing as a reader would cite it: document and date, never the ledger key."""
    source = facts['sources'][sid]
    if re.fullmatch(r'Verizon FY\d{4} outlook filed .*', source['title']):
        # An outlook is cited as the release that carries it, when there is one.
        same = [k for k, s in facts['sources'].items() if s['url'] == source['url'] and k.startswith('Q')]
        return cite(facts, same[0]) if same else f'8-K, {source["published"]}'
    title = source['title'].removeprefix('Verizon ')
    title = re.sub(r' results \(earnings release\)$', ' release', title)
    title = re.sub(r' filed \d{4}-\d{2}-\d{2}$', '', title)
    title = title.replace('transaction or reorganization', '8-K')
    if title.startswith('dividend declaration'):
        return f'dividend declared {source.get("declared", source["published"])}'
    return f'{title}, {source["published"]}'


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
    corrections = distribution_factors(facts, day)
    floor = minus_years(day, years)
    result = {}
    for d in sorted((d for d in raw if floor < d <= day), reverse=True):
        result[d] = tuple(v * factor for v in raw[d])
        if restore and d in corrections:
            factor *= corrections[d]
    return result


def distribution_factors(facts, day):
    """Yahoo's factor for each distribution public by the day, keyed by its trading date."""
    chart = retro_tool.chart(SYMBOL)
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
    return corrections


def perimeter(facts, day, prices, eps_history, anchor_year):
    """One perimeter for each P/E reading (owner decision 6, 2026-12-22; r2, "A distribution of a business").

    A day before a distribution keeps the price as traded while its year's EPS includes the distributed business. Once a
    dated recast says that year's EPS excludes it, the day uses the distribution-adjusted price. Days after the history
    use the anchor's year. Returns the divisor for each such day; volatility, beta and the range are not affected.
    """
    post = {}
    for item in facts['distributions']:
        if item['published'] > day or item['effective'] > day:
            continue
        years = {y for r in item['recasts'] if r['published'] <= day for y in r['fiscal_years'] if eps_history.get(y)}
        if years:
            post[item['effective']] = years
    if not post:
        return {}
    factors = distribution_factors(facts, day)
    last = max(eps_history)
    result = {}
    for d in prices:
        year = int(d[:4]) if int(d[:4]) <= last else anchor_year
        scale = math.prod(factors[e] for e, years in post.items() if d < e and year in years)
        if scale != 1:
            result[d] = scale
    return result


def price_fields(as_of, prices, spx, eps_history, eps_now, rebase=None):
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
            window[d] = prices[d][2] / (rebase or {}).get(d, 1) / eps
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


def filing_profile(facts, day, last, prev):
    profile = next(x for x in reversed(facts['profiles']) if x['published'] <= day)
    sid = profile['source']
    doc = f'FY{profile["fy"]} 10-K'
    quote = ('…' if profile['quote'][:1].islower() else '') + profile['quote']
    note = f'Risk factor, {doc} ({profile["published"]}): “{quote}”.'
    total = prev['revenue_m']
    mix = ', '.join(f'{n} {a / total * 100:.0f}%' for n, a, _ in prev['groups'] if n != 'Corporate and eliminations')
    reason = (
        f'Verizon bills wireless and fixed connections monthly (FY{last} revenue ${total / 1000:.1f}bn; {mix}); '
        'a rival national network is costly to build, but price competition and technology shifts can compress margins. '
    )
    live = {k for k, t in themes().items() if t['live_from'] <= day}
    # Themes reviewed for the connection business; any theme going live later needs a new review.
    reviewed = {'OFFSHORE', 'CLOUD', 'ECOMMERCE', 'ENERGY_TRANSITION', 'EV', 'CRYPTO', 'GENAI', 'GLP1', 'STREAMING'}
    if live - reviewed:
        raise ValueError(f'{day} review newly live themes')
    watch, factors = [], []
    if 'STREAMING' in live:
        video = profile['video_quote']
        assert video
        issue = (
            'Verizon names the shift away from linear video'
            if profile['substitution']
            else 'Verizon describes video carried over its networks; a risk to bundled TV is an inference'
        )
        watch.append(
            dict(
                theme='STREAMING',
                status='company evidence, no market read',
                reason=(f'{issue} ({doc}, {profile["published"]}: “{video}”). '
                        'No dated evidence shows the market repricing Verizon for it.'),
                evidence=[sid],
            )
        )
        reason += watch[0]['reason'] + ' '
        # The Claude series' theme pair: +0.20 and -0.20 at 10% each, netting to zero.
        factors = [
            (f'Streaming opportunity: more video carried on Verizon’s networks ({doc}: “{video}”)', 0.2, 0.10),
            ('Streaming risk: fewer bundled pay-TV subscribers ('
             + ('named in' if profile['substitution'] else 'an inference from') + ' the same 10-K)', -0.2, 0.10),
        ]
    why = reason + note
    return dict(kind=facts['kind'], risk=2, why=why, theme_watch=watch, evidence=[sid]), note, factors, profile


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
    text = f'{scope} {value} in {latest["quarter"]} (release, {latest["published"]})'
    sources = []
    changes = []
    yoy = ''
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
        changes.append(f'{change} vs {prior["quarter"]}')
        if lag == 4:
            yoy = f' ({change} YoY)'
    if changes:
        text += ': ' + ' and '.join(changes) + ' on the same measure.'
    else:
        text += '. The year-ago and prior-quarter releases use a different measure, so no change is shown.'
    lead = f'{scope} {value} in {latest["quarter"]}{yoy}: '
    if churn:
        test = lead + 'check whether retention improves as equipment sales and prices change.'
    else:
        test = lead + 'separate new lines from disconnects before inferring retention.'
    return text, test, sources, f'{scope} {value}'


def sales_floor(guide):
    return 'revenue_growth' in guide and any('at least' in q.lower() for q in guide['quotes'])


def amortization_source(facts, day):
    # The FY2022 outlook defines the change explicitly and prospectively.
    return next((g['source'] for g in facts['guides']
                 if g['published'] <= day and g['source'] == 'G20220125'), None)


def guide_eps(guide):
    """The EPS an outlook states: a range midpoint, or a growth range applied to its named base."""
    if 'eps_range' in guide:
        return sum(guide['eps_range']) / 2
    if 'eps_growth' in guide:
        return guide['eps_base'] * (1 + sum(guide['eps_growth']) / 200)
    return None


def usable_eps_guide(facts, day, guide):
    """Owner decision 6 (2026-12-22): from the FY2022 outlook, adjusted EPS excludes acquisition amortization, which the
    EPS history keeps (the PEP 2008 core rule and the AVGO rule). Such an outlook gives no EPS value, so the anchor and
    the P/E history stay on one basis."""
    return guide_eps(guide) is not None and not amortization_source(facts, day)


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
    return (f'{eps:.2f}',
            f"P/E {case['PE_NOW']:.1f}x, EPP ${case['epp_updated']:.2f}, "
            f"BASE ${case['SCENARIOS']['BASE'][2]:.2f}, {state} / {case['signal_short']}")


def basis_check(engine, inputs, prices, spx, amortization, floor, facts, guided_eps=None):
    """These supplemental comparisons never feed the weekly classification."""
    if not (amortization or floor):
        return []
    label, main = read_case(engine, inputs)
    if amortization:
        series = inputs['EPS_NORM']
        market = price_fields(inputs['AS_OF'], prices, spx, series, guided_eps)
        alt_eps, alt = read_case(engine, dict(inputs, **market, EPP_TODAY_EPS=guided_eps))
        return [
            f'Adjusted guidance excludes acquisition amortization ({cite(facts, amortization)}). '
            'The EPS history retains it, so the guidance gives no EPS value.',
            f'{inputs["FY_PREV"]} EPS ${label} carried forward  ·  {main}',
            f'Guidance ${alt_eps}  ·  {alt}',
            'This changes both the earnings period and the treatment of adjustments. It does not isolate amortization.',
        ]
    change = quarter_sales(inputs)
    _, alt = read_case(engine, dict(inputs, **change))
    return [
        'The issuer set a minimum sales growth rate. The estimate uses the minimum as a point.',
        f'Annual minimum {inputs["FWD_GUIDE"][0]:+g}%  ·  {main}',
        f'Latest reported quarter {change["FWD_GUIDE"][0]:+g}% YoY  ·  {alt}',
    ]


# Declarative wording for ledger notes written as instructions (display only; the numeric fields are unchanged).
GUIDE_NOTES = {
    'G20110127': ('Both ranges apply to 2010 comparable bases that exclude divested operations: '
                  'revenue $104,426m and adjusted EPS $2.08.'),
    'G20120124': 'The adjusted EPS range is stated in dollars.',
    'G20150122': 'The target is a minimum; BASE uses it as a point estimate.',
    'G20150721': 'The minimum excludes AOL revenue; BASE applies it to FY2014 revenue.',
    'G20200130': 'Growth applies to FY2019 adjusted EPS of $4.81. The revenue outlook is qualitative.',
    'G20220422': 'Management pointed to the lower end in words; the numeric range is unchanged.',
    'G20250124': 'Growth applies to FY2024 adjusted EPS of $4.59, before acquisition amortization.',
    'G20140224': 'The adjusted EBITDA margin outlook gives no operating margin.',
    'G20210721': 'The range was raised. The revenue outlook covers service revenue only, not equipment.',
    'G20211020': 'The range was raised. The revenue outlook covers service revenue only, not equipment.',
    'G20220722': 'The range was cut. The wireless and service revenue outlooks exclude equipment.',
    'G20230124': 'The revenue outlook covers wireless service revenue only, not the whole company.',
    'G20260427': 'The range was updated.',
    'G20260724': 'The range was updated. The service revenue outlook covers only part of revenue.',
    'G20261026': 'The range was raised. The service revenue outlook covers only part of revenue.',
}


def guidance(facts, day, fy, previous, latest, eps_year, eps_row, excluded):
    ref = next((x for x in reversed(facts['guides']) if x['published'] <= day and x['fy'] == fy), None)
    guide = ref or {}
    eps = eps_row.get('adjusted_eps', eps_row['diluted_eps'])
    basis = 'before special items' if 'adjusted_eps' in eps_row else 'reported'
    gap = ''.join(f', FY{y} excluded as distorted' for y in sorted(excluded))
    eps_label = f'No FY{fy} EPS guide; FY{eps_year} EPS {basis} carried forward{gap}'
    guided = usable_eps_guide(facts, day, guide)
    if guided and 'eps_range' in guide:
        low, high = guide['eps_range']
        eps = (low + high) / 2
        eps_label = f'FY{fy} adjusted EPS guidance ${low:.2f}–${high:.2f}, midpoint'
    if guided and 'eps_growth' in guide:
        low, high = guide['eps_growth']
        base = guide['eps_base']
        eps = base * (1 + (low + high) / 200)
        eps_label = f'FY{fy} adjusted EPS growth {low:+g}% to {high:+g}% on ${base:.2f}'
    if guide_eps(guide) is not None and not guided:
        eps_label = (f'FY{fy} EPS guide excludes acquisition amortization, which the history keeps, so it gives no value; '
                     f'FY{eps_year} EPS {basis} carried forward{gap}')
    growth = tuple(guide.get('revenue_growth', []))
    if growth:
        period = f'FY{fy}'
        label = f'{period} consolidated growth target'
    else:
        period = latest['quarter']
        label = f'{period} reported growth'
        growth = (round(pct(latest['actual']['revenue_m'], latest['year_ago']['revenue_m']), 1),) * 2
    revenue = guide.get('revenue_base_m', previous['revenue_m']) / 1000
    if ref:
        note = GUIDE_NOTES.get(ref['source'], ref['note'])
        kind = ' and '.join(k for k, keys in (('revenue', ('revenue_growth',)),
                                              ('adjusted EPS', ('eps_range', 'eps_growth')))
                            if any(x in guide for x in keys))
        text = f'FY{fy} {kind + " " if kind else ""}outlook ({cite(facts, ref["source"])}): “{ref["quotes"][0]}”. {note}'
    else:
        text = f'No FY{fy} outlook published.'
    if 'revenue_growth' not in guide:
        text += f' No numeric consolidated revenue outlook; BASE uses {period} revenue growth of {growth[0]:+.1f}%.'
    return dict(
        EPP_TODAY_EPS=eps,
        EPS_LABEL=eps_label,
        MULTIPLE_BASIS=(f'FY{fy} adjusted guidance' if guided else f'FY{eps_year} {basis} EPS carried forward'),
        FWD_GUIDE=growth,
        FWD_PERIOD=period,
        FWD_GUIDE_LABEL=label,
        FWD_BASIS_SHORT=label,
        GUIDE_TEXT=text,
        FY_REVENUE_B=revenue * (1 + sum(growth) / 200),
        REVENUE_BASE_B=revenue,
        FY_REVENUE_LABEL=f'{period} minimum consolidated growth' if sales_floor(guide) else label,
    ), ref


# Annual EPS steps that join two bases (display only): the later year's figure is measured differently.
SEAM_NOTES = {
    2005: 'a change of basis: FY2005 excludes directories, Verizon Dominicana and PRT, FY2004 does not',
    2010: 'a change of basis: FY2010’s $2.08 also removes businesses divested in 2010, FY2009’s $2.40 does not',
}
RELEASE_MONTH = {1: 'late April', 2: 'late July', 3: 'late October', 4: 'late January'}


def next_release(quarter):
    q, fy = int(quarter[1]), int(quarter[-4:])
    following = q % 4 + 1
    return f'Q{following} FY{fy + (q == 4)} release ({RELEASE_MONTH[following]})'


def money_bn(amount_m):
    return f'{"-" if amount_m < 0 else ""}${abs(amount_m) / 1000:.2f}bn'


def group_rows(groups, last):
    rows = []
    for name, amount, base in groups:
        if name == 'Corporate and eliminations':
            desc = f'Reconciling line, not a segment: {money_bn(amount)} in FY{last}'
            if base is not None:
                desc += f' vs {money_bn(base)} in FY{last - 1}'
        elif base is None:
            desc = f'FY{last} as recast; no FY{last - 1} figure on the same basis'
        else:
            desc = pct(amount, base)
        rows.append((name, amount / 1000, desc))
    return rows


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
    excluded = distorted(facts, as_of, history)
    eps = {y: r.get('adjusted_eps', r['diluted_eps']) for y, r in history.items() if y not in excluded}
    assert min(eps.values()) > 0
    eps_year = max(eps)  # the rollover rule's last full year is the last year in the EPS history
    revenues = {y: r['revenue_m'] / 1000 for y, r in history.items()}
    shares = {y: r['diluted_shares_m'] for y, r in history.items()}
    guide, ref = guidance(facts, as_of, fy, prev, latest, eps_year, history[eps_year], excluded)
    prices = price_basis(raw, facts, as_of)
    # An excluded year's own days leave the P/E window (labelled ex-FY).
    window_eps = {**eps, **dict.fromkeys(excluded)}
    anchor_year = fy if usable_eps_guide(facts, as_of, ref or {}) else eps_year
    rebase = perimeter(facts, as_of, prices, window_eps, anchor_year)
    market = price_fields(as_of, prices, spx, window_eps, guide['EPP_TODAY_EPS'], rebase)
    quarter = latest['quarter']
    now, prior = latest['actual'], latest['year_ago']
    values = signals(now, prior)
    previous_growth = pct(predecessor['actual']['revenue_m'], predecessor['year_ago']['revenue_m'])
    profile, risk, theme_factors, filing = filing_profile(facts, as_of, last, prev)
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

    def basis_of(year):
        return 'before special items' if 'adjusted_eps' in history[year] else 'reported'

    if excluded:
        note = ''
        for year, item in sorted(excluded.items()):
            note += (
                f'FY{year} reported EPS ${item["reported_eps"]:.2f} is excluded as distorted: the special items '
                f'Verizon listed for its four quarters total ${item["items"]:.2f} a share ('
                + '; '.join(cite(facts, s) for s in item['evidence'])
                + f'). FY{eps_year} EPS ${eps[eps_year]:.2f} {basis_of(eps_year)} stands. '
            )
    elif 'adjusted_eps' in prev:
        scope = ' and businesses divested in 2010' if last == 2010 else ''
        note = f'FY{last} EPS ${eps[last]:.2f} before special items{scope} (reported ${prev["diluted_eps"]:.2f}). '
    elif 'eps_ex_amortization' in prev:
        note = (
            f'FY{last} EPS is reported, ${eps[last]:.2f}. The company’s ${prev["eps_ex_amortization"]:.2f} '
            'also removes recurring acquisition amortization and is not used. '
        )
    else:
        note = (f'FY{last} EPS is reported, ${eps[last]:.2f}; '
                'no full-year figure before special items has been published yet. ')
    recasts_cited = []
    if distributions:
        names = [f'{x["name"]} ({x["effective"]})' for x in distributions]
        listed = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
        note += (f'Prices before the {listed} distribution{"s" if len(names) > 1 else ""} are used as traded, '
                 'without the vendor’s distribution adjustment')
        clauses = []
        for x in distributions:
            used = [r for r in x['recasts'] if r['published'] <= as_of]
            years = sorted({y for r in used for y in r['fiscal_years']
                            if any(d < x['effective'] and int(d[:4]) == y for d in rebase)})
            if years:
                span = f'FY{years[0]}' + (f'–{years[-1]}' if len(years) > 1 else '')
                clauses.append(f'{span} EPS excludes the business distributed to {x["name"]} '
                               f'({"; ".join(cite(facts, r["source"]) for r in used)})')
                recasts_cited += [r['source'] for r in used]
        if clauses:
            note += (', where the year’s EPS includes the distributed business. ' + ' and '.join(clauses)
                     + ', so those years’ days use the adjusted price: one perimeter for each P/E reading')
        note += '. '

    if not any(e['scope'] == 'full ownership' for e in events):
        note += (
            f'Verizon owns 55% of Verizon Wireless and Vodafone 45% ({cite(facts, facts["ownership"]["source"])}); '
            'wireless revenue is consolidated and EPS is Verizon’s share. '
        )
    for e in events[-2:]:
        if e['published'] <= minus_years(as_of, 2):
            continue
        if e['scope'] == 'pending' and e != events[-1]:
            continue
        if e['scope'] == 'until report' and latest['published'] > e['published']:
            continue
        note += f'{cite(facts, e["source"])}: {e["note"]} '

    margin_basis = 'before special items' if 'adjusted_op_m' in now else 'as reported'
    restated = [r['source'] for r in latest.get('restated', []) if r['published'] <= as_of]
    statement = (
        f'Operating income ${now["operating_income_m"]:,}m (margin {margin_basis}), '
        f'D&A ${now["depreciation_m"]:,}m, interest ${now["interest_m"]:,}m '
        f'({cite(facts, (restated or [latest["source"]])[-1])}).'
    )
    wireless, interpretation, wireless_sources, headline = wireless_read(public)
    amortization = amortization_source(facts, as_of) if ref and ('eps_range' in ref or 'eps_growth' in ref) else None
    source_ids = [s for r in facts['calibration'] for s in r['sources']]
    source_ids.append(facts['ownership']['source'])
    source_ids += [s for r in history.values() for s in r['sources']]
    source_ids += sources + prev_sources + [dividend['source']] + profile['evidence']
    source_ids += [dividend['timing_source']] if 'timing_source' in dividend else []
    source_ids += [s for item in excluded.values() for s in item['evidence']]
    source_ids += [x['source'] for x in distributions + events] + recasts_cited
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
    net = eps[eps_year] * shares[eps_year] / history[eps_year]['revenue_m'] * 100
    steps = {}
    for year in eps:
        if year - 1 not in eps:
            continue
        if year in SEAM_NOTES:
            steps[year] = SEAM_NOTES[year]
        elif basis_of(year) != basis_of(year - 1):
            steps[year] = f'a change of basis: FY{year} is {basis_of(year)} EPS, FY{year - 1} is {basis_of(year - 1)}'
    if ref and 'eps_range' in ref:
        eps_read = f'; adjusted EPS against FY{fy} guidance of ${ref["eps_range"][0]:.2f}–${ref["eps_range"][1]:.2f}'
    elif ref and 'eps_growth' in ref:
        low, high = ref['eps_growth']
        eps_read = f'; adjusted EPS against FY{fy} growth of {low:+g}% to {high:+g}% on ${ref["eps_base"]:.2f}'
    elif ref:
        eps_read = f'; no numeric FY{fy} EPS guide'
    else:
        eps_read = f'; no FY{fy} outlook published'
    monitor = filing['monitor']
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
        'CHECK_FY': f'FY{eps_year}',
        'CHECK_EPS': eps[eps_year],
        'CHECK_REVENUE_B': revenues[eps_year],
        'CHECK_SHARES_B': shares[eps_year] / 1000,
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
        'MARGIN_BASIS': margin_basis,
        'SHARES_DIL_B': now['diluted_shares_m'] / 1000,
        'GROUPS': group_rows(groups, last),
        'GROUPS_BASIS': f'FY{last} segment revenue weights including eliminations',
        'EPS_STEP_NOTES': steps,
        'NEXT_PRINT': next_release(quarter),
        'NEXT_PRINT_EPS': eps_read,
        'SHARE_GAIN_TEXT': (f'Franchise: {headline} in {quarter}; FY{last} revenue ${revenues[last]:.1f}bn, '
                            f'{pct(revenues[last], revenues[last - 1]):+.1f}% on FY{last - 1}'),
        'WIRELESS_READ': wireless,
        'BALANCE_TEXT': (f'Debt service only (the fact sheet has no balance-sheet data): {quarter} interest '
                         f'${now["interest_m"]:,}m, {values["interest_pct"]:.1f}% of revenue '
                         f'({values["interest_bp"]:+.1f}bp YoY)'),
        'REVENUE_TEXT': note.strip(),
        'QUARTER_TABLE': statement,
        'CAPITAL_RETURN': (f'quarterly dividend ${rate:g} declared {dividend["declared"]}, '
                           f'${rate * 4:.2f} a year'),
        'THEME_FACTORS': theme_factors,
        'THEME_SIGNAL_NAME': 'Watch bundled video' if watch else 'No disruption theme on watch',
        'THEME_SIGNAL_TRIGGER': 'Loss of paid video subscribers'
        if watch
        else 'No company-specific theme on watch',
        'THEME_SUMMARY': 'bundled video on watch without a market read'
        if watch
        else 'no disruption theme on watch',
        'CATALYST_3': '(3) ' + interpretation,
        'CATALYST_4': f'(4) FY{filing["fy"]} 10-K risk — {monitor[:1].lower()}{monitor[1:]}',
    }
    constants['BASIS_CHECK'] = basis_check(engine, constants, prices, spx, amortization,
                                           sales_floor(ref or {}), facts, guide_eps(ref or {}))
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
