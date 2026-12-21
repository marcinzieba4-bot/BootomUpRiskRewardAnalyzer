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

    # Method r3 takes the full-year guide for BASE where a full year on its measure precedes it. Restore r2's
    # next-quarter input on those dates; elsewhere the model already uses it.
    yield 'Quarter revenue guide (r2)', (dict(FWD_GUIDE=tuple(inputs['QUARTER_GUIDE_PCT']))
                                         if inputs['BASE_FROM_ANNUAL'] else {})

    # No operating margin guide. Only test an inferred operating margin
    # where both it and the preceding full-year result are positive.
    changes = {}
    if 'operating_expenses' in guide and inputs['PREV_FY_MARGIN'] > 0:
        costs = sum(guide['cost']) + sum(guide['operating_expenses'])
        margin = 100 * (1 - costs / sum(guide['annual']))
        if margin > 0:
            changes = dict(MARGIN_GUIDED=True, FY_MARGIN_BASE=margin)
    yield 'Implied operating margin step', changes
