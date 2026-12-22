#!/usr/bin/env python3
"""Check staged VZ input literals against dated statements without running the builder, engine or outcomes."""

from collections import defaultdict
from math import isclose
from pathlib import Path
import json
import sys

RETRO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RETRO))
from tools.check_financial_vintages import constants, disclosed, require  # noqa: E402

BANDS = dict(
    sales_pct=(-4, 1, 6, 27),
    da_bp=(410, 200, -20, -310),
    interest_bp=(220, 90, -40, -80),
    dilution_pct=(8, 4, 1, -1),
    margin_bp=(-660, -340, -10, 680),
)


def weekly(facts, g):
    d = g['AS_OF']

    def equal(value, want, field):
        require(isclose(value, want, abs_tol=1e-8), f'{d} {field} expected {want} got {value}')

    def known(key):
        return disclosed(facts[key], d)

    ids = {s['id'] for s in g['SOURCES']}
    require(all(s['published'] <= d for s in g['SOURCES']), f'{d} source not yet available')
    require(g['RULE_T'] == BANDS, f'{d} thresholds')
    rows = defaultdict(dict)
    for statement in known('history_vintages'):
        for year, data in statement['fiscal_years'].items():
            rows[int(year)].update(data)
    last = max(rows)
    # A distorted year (listed items above reported EPS) leaves the EPS history until a figure without them is public.
    excluded = set()
    for item in known('distorted_years'):
        items = sum(q['items'] if 'items' in q else q['before_items'] - q['reported'] for q in item['quarters'])
        if 'adjusted_eps' not in rows[item['fy']] and items > rows[item['fy']]['diluted_eps']:
            excluded.add(item['fy'])
    require(g['FY_E'] == f'FY{last + 1}E' and len(g['EPS_NORM']) == 10 - len(excluded), f'{d} fiscal rollover')
    require(not excluded & set(g['EPS_NORM']), f'{d} distorted year kept')
    require(all(f'ex-FY{y % 100:02d}' in g['WINDOW_LABEL'] for y in excluded), f'{d} distorted days kept')
    for year in range(last - 9, last + 1):
        a = rows[year]
        equal(g['REVENUE_HIST'][year] * 1000, a['revenue_m'], f'{year} sales')
        equal(g['SHARES_HIST'][year], a['diluted_shares_m'], f'{year} diluted shares')
        if year in excluded:
            continue
        equal(g['EPS_NORM'][year], a.get('adjusted_eps', a['diluted_eps']), f'{year} EPS')
        if year >= 2022:
            equal(g['EPS_NORM'][year], a['diluted_eps'], f'{year} GAAP')
    groups = g['GROUPS']
    equal(sum(amt for name, amt, prior in groups) * 1000, rows[last]['revenue_m'], 'segment sum')
    require(groups[0][0] == ('Wireless' if d < '2019-06-19' else 'Consumer'), f'{d} segment reorganization')
    require(('E20140221' in ids) == (d >= '2014-02-21'), f'{d} wireless close')
    require(('E20260120' in ids) == (d >= '2026-01-20'), f'{d} Frontier close')
    for name, first in [('FairPoint', '2008-04-01'), ('Frontier', '2010-07-02')]:
        if d < first:
            require(name not in g['REVENUE_TEXT'], f'{d} premature distribution reference')
    r = known('prints')[-1]
    require(r['source'] in ids and r['quarter'] == g['LATEST']['quarter'], f'{d} print')
    require(known('profiles')[-1]['source'] in g['PIT_PROFILE']['evidence'], f'{d} Item 1A')
    for new in disclosed(r.get('restated', []), d):
        require(new['source'] in ids, f'{d} missing revision')
        r = new
    a, b = r['actual'], r['year_ago']
    latest = g['LATEST']
    equal(latest['sales_b'] * 1000, a['revenue_m'], 'quarter sales')
    equal(g['SHARES_DIL_B'] * 1000, a['diluted_shares_m'], 'quarter diluted shares')

    def share(row, field):
        if field == 'margin':
            return row.get('adjusted_op_m', row['operating_income_m']) / row.get(
                'adjusted_revenue_m', row['revenue_m']
            )
        return row[field] / row['revenue_m']

    for key, field in [('da_bp', 'depreciation_m'), ('interest_bp', 'interest_m'), ('margin_bp', 'margin')]:
        equal(latest[key], 10000 * (share(a, field) - share(b, field)), key)
    for key, field in [('sales_pct', 'revenue_m'), ('dilution_pct', 'diluted_shares_m')]:
        equal(latest[key], 100 * (a[field] - b[field]) / b[field], key)
    outlook = [x for x in known('guides') if x['fy'] == last + 1]
    guide = outlook[-1] if outlook else {}
    if guide:
        require(guide['source'] in ids, f'{d} outlook')
    anchor = g['EPS_NORM'][max(g['EPS_NORM'])]
    has_eps = 'eps_range' in guide or 'eps_growth' in guide
    # Owner decision 6: from the FY2022 outlook adjusted EPS excludes acquisition amortization, which the history keeps,
    # so such an outlook gives no EPS value and the last annual EPS is carried forward.
    ex_amortization = any(x['source'] == 'G20220125' for x in known('guides'))
    guided = has_eps and not ex_amortization
    if guided and 'eps_range' in guide:
        anchor = sum(guide['eps_range']) / 2
    if guided and 'eps_growth' in guide:
        anchor = guide['eps_base'] * (1 + sum(guide['eps_growth']) / 200)
    equal(g['EPP_TODAY_EPS'], anchor, 'EPS anchor')
    fiscal = f'FY{last + 1} ' if guided else f'FY{max(g["EPS_NORM"])} '
    require(g['MULTIPLE_BASIS'].startswith(fiscal), f'{d} wrong P/E year')
    require(('carried forward' in g['MULTIPLE_BASIS']) == (not guided), f'{d} P/E basis')
    check = g['BASIS_CHECK']
    if has_eps and ex_amortization:
        require('G20220125' in ids and len(check) == 4 and 'amortization' in check[0], f'{d} basis change')
        require(check[1].startswith(f'FY{last} EPS ${g["EPS_NORM"][last]:.2f} carried forward'),
                f'{d} annual EPS comparison')
        require(check[2].startswith('Guidance $'), f'{d} guidance alternative')
    elif last == 2014:
        require(len(check) == 3 and 'minimum' in check[0], f'{d} missing sales floor')
        require(check[2].startswith(f'Latest reported quarter {round(latest["sales_pct"], 1):+g}% YoY'),
                f'{d} quarter alternative')
    else:
        require(not check, f'{d} unexpected guidance test')
    read = g['WIRELESS_READ']
    # Quarterly restatements replace financial statements. Operating quotes stay as released.
    prints = known('prints')
    operating = prints[-1]
    require(f'in {operating["quarter"]} (release, {operating["published"]})' in read, f'{d} missing operating source')
    for lag, prior in enumerate(reversed(prints[:-1]), 1):
        matched = (lag in (1, 4) and prior['metric'] == operating['metric']
                   and ('phone' in prior['quote']) == ('phone' in operating['quote']))
        require((f'vs {prior["quarter"]}' in read) == matched, f'{d} churn scope')
        if matched:
            require(prior['source'] in ids, f'{d} missing churn comparison source')
    target = guide.get('revenue_growth', [round(latest['sales_pct'], 1)] * 2)
    require(list(g['FWD_GUIDE']) == target, f'{d} sales guide')
    equal(
        g['FY_REVENUE_B'] * 1000,
        guide.get('revenue_base_m', rows[last]['revenue_m']) * (1 + sum(target) / 200),
        'sales bridge',
    )
    div = known('dividends')[-1]
    require(div['source'] in ids, f'{d} cash source')
    # A declaration with no time of day enters the next session unless a same-day 8-K before the close carries it.
    require(div['declared'] < d or div.get('timing_source') in ids, f'{d} same-day declaration')
    require(div['declared'] in g['CAPITAL_RETURN'], f'{d} declaration date')
    for k in ('CONS_DIVIDEND', 'VOL_DIVIDEND'):
        equal(g[k], 4 * div['quarterly_dividend'], k)


def main():
    facts = json.loads((RETRO / 'facts/VZ.json').read_bytes())
    # Pin both sides of releases, distributions, and changes of reporting basis.
    checks = {
        '2008-03-28': ('CURRENT_PRICE', 35.85),
        '2008-04-04': ('CURRENT_PRICE', 37.34),
        '2010-07-02': ('CURRENT_PRICE', 26.81),
        '2011-01-26': ('EPP_TODAY_EPS', 2.40),
        '2011-02-04': ('EPP_TODAY_EPS', 2.08 * 1.065),
        '2014-02-21': ('SHARES_DIL_B', 2.875),
        '2014-04-25': ('SHARES_DIL_B', 3.430),
        '2018-01-19': (2016, 3.21),
        '2018-01-24': (2016, 3.87),
        # Owner decision 6: the FY2021 outlook sets the anchor; outlooks that exclude acquisition amortization do not.
        '2022-01-21': ('EPP_TODAY_EPS', 5.375),
        '2022-01-26': ('EPP_TODAY_EPS', 5.39),
        '2022-07-22': ('EPP_TODAY_EPS', 5.39),
        '2023-01-25': (2022, 5.06),
        '2026-12-11': ('EPP_TODAY_EPS', 4.06),
    }
    examples = {
        '2015-02-06': ('BASIS_CHECK', ('BASE $52.91, RICH', 'BASE $55.89, RICH')),
        # Owner decision 6: days before a distribution whose EPS excludes the business use the adjusted price.
        '2008-01-04': ('REVENUE_TEXT', ('FY2005–2006 EPS excludes the business distributed to Idearc',)),
        '2011-03-04': ('REVENUE_TEXT', ('FY2005–2006 EPS excludes the business distributed to Idearc',
                                        'FY2010 EPS excludes the business distributed to Frontier')),
        '2018-04-25': ('WIRELESS_READ', ('phone churn 0.80%', 'different measure')),
        '2024-01-24': ('WIRELESS_READ', ('1.18%', '+4 bp vs Q4 FY2022', '+3 bp vs Q3 FY2023')),
        '2026-12-11': ('WIRELESS_READ', ('406,000', '+222,000 vs Q2 FY2026')),
    }
    folder = RETRO.parent / 'staging/retrospective/VZ'
    models = sorted(folder.glob('????-??-??/model.py'))
    require(len(models) == 989, 'expected 989 weekly VZ models')
    for file in models:
        d = file.parent.name
        g = constants(file.read_text())
        require(d == g['AS_OF'], f'{d} wrong model')
        weekly(facts, g)
        if d == '2024-01-24':
            require('EPP $30.25' in g['BASIS_CHECK'][1] and 'RICH / AVOID' in g['BASIS_CHECK'][1]
                    and 'EPP $46.00' in g['BASIS_CHECK'][2] and 'CHEAP / WATCHLIST' in g['BASIS_CHECK'][2],
                    'FY2023 impairment check')
        if d in examples:
            name, tokens = examples.pop(d)
            require(all(token in str(g[name]) for token in tokens), f'{d} {name} example')
        if d in checks:
            key, want = checks.pop(d)
            value = (g['EPS_NORM'] if isinstance(key, int) else g)[key]
            require(isclose(value, want), f'{d} {key} {value} differs from {want}')
    require(not checks and not examples, f'missing dates {checks} {examples}')
    print(f'VZ passed {len(models)} weekly statement, guidance, ownership and cash checks')


if __name__ == '__main__':
    main()
