#!/usr/bin/env python3
"""Offline accounting checks on MS, BRK.B and MRSH. No model execution or labels.

Run from any directory with python3 retro/tools/check_financial_vintages.py
or pass one symbol. replay_staged.py tests the builders with future data
removed. Here we separately read the staged literals, reconcile the dated
statements, and pin the disclosures on both sides of the filing dates.
"""
import argparse
import ast
from datetime import date, timedelta
import json
from math import isclose
from pathlib import Path

RETRO = Path(__file__).resolve().parents[1]
TICKERS = ('MS', 'BRK.B', 'MRSH')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def constants(model):
    # A model's header must consist of literal inputs. Do not import the model.
    header, sep, _ = model.partition('\nimport math\n')
    require(sep, 'missing engine')
    env = {}
    for node in ast.parse(header).body:
        require(isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name), 'nonliteral input header')
        key = node.targets[0].id
        require(key not in env, f'duplicate input {key}')
        env[key] = ast.literal_eval(node.value)
    return env


def disclosed(rows, day):
    return [r for r in rows if r['published'] <= day]


def statement(facts, ticker, day):
    vintages = disclosed(facts['history_vintages'], day)
    if ticker == 'MS':
        # The MS sheet has sparse updates. Carry only the fields that were
        # not replaced, including the first calibration years in the window.
        rows = {int(r['fiscal_end'][:4]): dict(r) for r in facts['calibration']}
        for vintage in vintages:
            for year, row in vintage['fiscal_years'].items():
                rows.setdefault(int(year), {}).update(row)
        return {y: r for y, r in rows.items() if y > max(rows) - 10}
    key = 'years' if ticker == 'MRSH' else 'fiscal_years'
    return {int(y): r for y, r in vintages[-1][key].items()}


def annual(facts, ticker, d, g):
    rows = statement(facts, ticker, d)
    last = max(rows)
    rev, shares, eps = g['REVENUE_HIST'], g['SHARES_HIST'], g['EPS_NORM']
    require(rows.keys() == rev.keys() == shares.keys(), 'missing fiscal revenue or shares')
    require(g['FY_E'] == f'FY{last + 1}E', 'fiscal rollover')
    require(isclose(sum(amount for _, amount, _ in g['GROUPS']), rev[last], abs_tol=1e-8),
            'segment total differs from consolidated revenue')
    require(isclose(g['FY_REVENUE_B'], rev[last] * (1 + g['FWD_GUIDE'][0] / 100)),
            'projection uses stale fiscal revenue')
    require(eps and min(eps.values()) > 0 and g['EPP_TODAY_EPS'] == eps[max(eps)], 'EPS anchor')
    if ticker == 'MRSH':
        v = disclosed(facts['history_vintages'], d)[-1]
        require(eps == {int(y): e for y, e in v['eps_normalized'].items()}, 'normalized EPS')
    for y, row in rows.items():
        revenue = row['net_revenue_m'] if ticker == 'MS' else row['revenue']
        count = row['diluted_shares_m'] if ticker == 'MS' else row['shares']
        if ticker == 'BRK.B':
            # 50-for-1 Class B split at the 2010-01-21 open.
            ratio = 30 if d < '2010-01-21' else 1500
            count = count * ratio / 1e9
            if y in (2017, 2022):
                require(y not in eps, f'FY{y} exclusion')
            else:
                require(isclose(eps[y] * ratio, row['eps']), f'FY{y} Class A/B conversion')
        elif ticker == 'MS':
            expected = row.get('adjusted_eps', row['diluted_eps'])
            require(eps.get(y) == (expected if expected > 0 else None), f'FY{y} EPS selection')
        require(isclose(rev[y] * 1000, revenue) and isclose(shares[y], count),
                f'FY{y} revenue or diluted shares')
    if ticker == 'MS':
        require(isclose(g['TAX_RATE'], rows[last]['tax_expense_m'] / rows[last]['pretax_income_m']),
                'effective tax rate uses wrong year')


def compare_signals(ticker, latest, current, prior):
    """Independently recompute the five inputs from the two statement columns."""
    def delta(a, b):
        return 100 * (a / b - 1) if b > 0 else None

    def growth(field):
        return delta(current[field], prior[field])

    def spread(num, den):
        if min(current[den], prior[den]) <= 0:
            return None
        return 10000 * (current[num] / current[den] - prior[num] / prior[den])

    if ticker == 'MS':
        sales = growth('net_revenue_m')
        cost = growth('operating_expenses_m')
        leverage = [r['total_assets_m'] / r['shareholders_equity_m'] for r in (current, prior)]
        expected = dict(sales_pct=sales, leverage_change=leverage[0] - leverage[1],
                        expense_gap_pp=cost - sales if None not in (sales, cost) else None,
                        comp_bp=spread('compensation_m', 'net_revenue_m'),
                        pretax_margin_bp=spread('pretax_income_m', 'net_revenue_m'))
    elif ticker == 'BRK.B':
        expected = dict(sales_pct=growth('revenue'), premium_pct=growth('premiums'),
                        ii_pct=growth('ii'), uw_bp=spread('uw', 'premiums'),
                        margin_bp=spread('net', 'revenue'))
    else:
        sales = growth('revenue')
        gap = delta(current['revenue'] - current['op'], prior['revenue'] - prior['op']) - sales
        expected = dict(sales_pct=sales, risk_pct=growth('risk'), consulting_pct=growth('consulting'),
                        expense_gap_pp=gap, margin_bp=spread('op', 'revenue'))
    for name, value in expected.items():
        actual = latest[name]
        # MRSH serializes these five observations to one decimal place.
        tol = .05000001 if ticker == 'MRSH' else 1e-8
        matches = actual is None if value is None else actual is not None and isclose(actual, value, abs_tol=tol)
        require(matches, f'{name} expected {value}, got {actual}')


def quarter(facts, ticker, d, g):
    release = disclosed(facts['prints'], d)[-1]
    latest = g['LATEST']
    require((latest['quarter'], latest['release']) == (release['quarter'], release['published']),
            'wrong active quarter')
    field = 'current' if ticker == 'MRSH' else 'actual'
    comparison = 'prior' if ticker == 'MRSH' else 'year_ago'
    prior = release[comparison].copy()
    current = release[field].copy()
    reported_eps = release.get('eps_q')
    for update in disclosed(release.get('restated', []), d):
        current.update(update.get(field, {}))
        prior.update(update.get(comparison, {}))
        reported_eps = update.get('eps_q', reported_eps)
    compare_signals(ticker, latest, current, prior)
    sales = current['net_revenue_m' if ticker == 'MS' else 'revenue']
    require(isclose(sales, latest['sales_b'] * 1000), 'quarterly revenue')
    if ticker == 'MRSH':
        require(round(current['op'] / sales * 100, 2) == latest['margin'], 'operating margin')
    if ticker in ('MRSH', 'MS'):
        require(reported_eps == latest['eps_q'], 'quarterly EPS')
    return release['quarter']


def boundaries(ticker, d, g):
    eps, current = g['EPS_NORM'], g['LATEST']
    if ticker == 'MS':
        # FY2009 Q4 release, FY2012 Q4 release and revised FY2012 10-K.
        if '2010-01-20' <= d < '2011-01-15':
            require(g['REVENUE_HIST'][2009] == 23.358 and 2009 not in eps, 'FY2009 loss')
        if '2013-01-18' <= d < '2013-02-27':
            require(g['REVENUE_HIST'][2012] == 26.112 and 2012 not in eps, 'initial FY2012 loss')
        if '2013-02-27' <= d <= '2014-01-10':
            require(eps[2012] == .02, 'revised continuing EPS')
        if '2010-02-26' <= d <= '2011-01-14':
            require(g['REVENUE_HIST'][2008] == 22.111, 'FY2008 comparative')
    elif ticker == 'BRK.B':
        if '2023-02-27' <= d <= '2024-02-23':
            # Item 5 of the Q1 2023 10-Q first recast the two annual figures.
            revised = d >= '2023-05-08'
            require(isclose(eps[2021] * 1500, 59554 if revised else 59460), 'FY2021 recast')
            require(g['REVENUE_HIST'][2022] == (302.020 if revised else 302.089), 'FY2022 recast')
        if d in ('2010-01-15', '2010-01-22'):
            require(g['CURRENT_PRICE'] == (3247 if d == '2010-01-15' else 70.10), 'split close')
    else:
        require(g['LISTED_SYMBOL'] == ('MMC' if d < '2026-01-15' else 'MRSH'), 'listing')
        if d < '2008-02-13':
            require(g['CONS_DIVIDEND'] == (.76 if d < '2008-01-18' else .80), 'January 2008 dividend')
        if '2026-07-01' <= d <= '2026-07-22':
            require(g['CONS_DIVIDEND'] == (3.60 if d < '2026-07-09' else 3.96), 'July 2026 dividend')
        if current['quarter'] == 'Q4 FY2010':
            prior = 2563 if d >= '2011-02-28' else 2564
            require(current['sales_pct'] == round((2785 / prior - 1) * 100, 1), 'Q4 FY2010 comparator')
        if current['quarter'] == 'Q4 FY2009':
            # FY2009 10-K quarterly results, filed 2010-02-26, $m.
            op, per_share = (-10, .01) if d >= '2010-02-26' else (15, .03)
            require(current['margin'] == round(100 * op / 2732, 2)
                    and current['eps_q'] == per_share, 'Q4 FY2009 operating margin or EPS')


def check(ticker):
    facts = json.loads((RETRO / 'facts' / (ticker + '.json')).read_text(encoding='utf-8'))
    series = RETRO.parent / 'staging' / 'retrospective' / ticker
    engine = (RETRO / 'templates' / (ticker.lower().replace('.', '') + '_engine.py.tmpl')).read_text(encoding='utf-8')
    models = sorted(series.glob('????-??-??/model.py'))
    if ticker == 'MS':
        # FY2009 10-K p. 37. The FY2008 comparative is no longer the
        # segment base once the loss year is restored, so inspect it here.
        row = statement(facts, ticker, '2010-02-26')[2008]
        groups = dict(row['groups'])
        require(groups['Asset Management'] == 548 and sum(groups.values()) == 22111,
                'MS FY2008 comparative and eliminations')
    elif ticker == 'BRK.B':
        require(facts['profiles'][0]['float_b'] == 50.9, 'FY2006 consolidated insurance float')
        require(statement(facts, ticker, '2023-05-08')[2022]['eps'] == -15494, 'FY2022 loss recast')
        for year, row in facts['operating_earnings'].items():
            require(row['net'] - row['investment_gains'] - row['other_exclusions']
                    == row['operating_earnings'], f'FY{year} operating earnings')
            require(all(facts['sources'][key]['published'] <= row['published'] for key in row['sources']),
                    f'FY{year} operating earnings disclosure date')
    first = date(2008, 1, 4)
    require(len(models) == 989, f'{ticker} calendar length')
    rules = None
    profiles, prints = set(), set()
    for i, path in enumerate(models):
        d = path.parent.name
        try:
            require(date.fromisoformat(d).isocalendar()[:2] == (first + timedelta(weeks=i)).isocalendar()[:2],
                    'missing or duplicated ISO week')
            model = path.read_text(encoding='utf-8')
            require(model.rstrip().endswith(engine.rstrip()), 'engine differs from frozen template')
            g = constants(model)
            require(g['AS_OF'] == g['PRICE_DATE'] == d and g['TICKER'] == ticker, 'identity')
            if rules is None:
                rules = g['RULE_T']
            require(rules == g['RULE_T'], 'signal calibration drift')
            ids = set()
            for s in g['SOURCES']:
                key = s['id']
                require(s.get('supports') and s.get('url'), f'incomplete citation {key}')
                require(key not in ids and s['published'] <= d, f'source {key}')
                if key not in ('Market', 'Y0'):
                    require(s == dict(id=key, **facts['sources'][key]), f'source metadata {key}')
                ids.add(key)
            profile = g['PIT_PROFILE']
            require(profile['evidence'] and set(profile['evidence']) <= ids, 'missing profile evidence')
            profiles.add(profile['why'])
            filing = disclosed(facts['profiles'], d)[-1]
            require(filing['source'] in profile['evidence'], 'stale filing profile')
            prints.add(quarter(facts, ticker, d, g))
            if ticker == 'MRSH':
                declaration = disclosed(facts['dividends'], d)[-1]
                require(declaration['source'] in ids and
                        isclose(g['CONS_DIVIDEND'], 4 * declaration['quarterly']), 'dividend declaration')
            annual(facts, ticker, d, g)
            boundaries(ticker, d, g)
        except (ValueError, KeyError, TypeError, IndexError) as err:
            raise ValueError(f'{ticker} {d}: {err}') from err
    print(f'{ticker}: {len(models)} reconciled, {len(prints)} quarters, {len(profiles)} profile rationales')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', nargs='?', choices=TICKERS)
    args = parser.parse_args()
    for symbol in (args.ticker,) if args.ticker else TICKERS:
        check(symbol)
