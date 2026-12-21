"""One-at-a-time inputs for extended_review. All comparisons use the as-of vintage."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs['AS_OF']
    guide = facts['guides'][-1]
    eps = inputs['EPS_NORM']
    latest = max(inputs['REVENUE_HIST'])

    def reprice(series, anchor):
        data = builder.price_fields(day, series, spx, eps, guide['fy'], anchor, inputs['MARCH_YEAR_END'])
        return {k: data[k] for k in ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE', 'PE_OBSERVATIONS', 'WINDOW_LABEL')}

    cutoff = builder.minus_years(day, 5)
    short = {d: px for d, px in prices.items() if d > cutoff}
    yield 'Five-year P/E', reprice(short, inputs['EPP_TODAY_EPS'])

    # Remove the positive annual outlook, including its effect on the current
    # fiscal year of the P/E series. All closed years retain reported EPS.
    actual = eps[max(eps)]
    yield 'Last positive actual EPS', dict(EPP_TODAY_EPS=actual, **reprice(prices, actual))

    # Repeat the last reported GAAP sales growth in place of the outlook.
    growth = round(inputs['LATEST']['sales_pct'], 1)
    yield 'Reported quarter growth', dict(FWD_GUIDE=(growth, growth))

    # Use the year instead of the quarter, provided a matching prior exists.
    # Exclude the overlapping fiscal transition and the distribution sale.
    # Skip a notice that cuts the year without a new range: its annual range
    # is the earlier one, and no replacement figure is derived.
    base = None
    if guide['fy'] == latest+1 and guide['fy'] != 2010 and 'cut' not in guide:
        if guide['basis'] == 'GAAP':
            base = inputs['REVENUE_HIST'][latest]*1000
        else:
            for p in facts['prints']:
                if p['fy'] == latest and p['q'] == 4 and p['metric'] and p['metric']['label'] == 'Non-GAAP revenue':
                    base = p['metric'].get('annual')
    yield 'Full-year revenue growth', (dict(FWD_GUIDE=tuple(round(builder.pct(x, base), 1)
                                                           for x in guide['annual'])) if base else {})

    # No operating margin guide. Only test an inferred operating margin
    # where both it and the preceding full-year result are positive.
    changes = {}
    if 'operating_expenses' in guide and inputs['PREV_FY_MARGIN'] > 0:
        costs = sum(guide['cost']) + sum(guide['operating_expenses'])
        margin = 100 * (1 - costs / sum(guide['annual']))
        if margin > 0:
            changes = dict(MARGIN_GUIDED=True, FY_MARGIN_BASE=margin)
    yield 'Implied operating margin step', changes
