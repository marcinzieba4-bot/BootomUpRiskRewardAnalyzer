"""One-at-a-time diagnostic inputs to extended_review.py. No outcomes are consulted."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs['AS_OF']
    history = builder.annual_history(facts, day)
    eps = inputs['EPS_NORM']
    holding = inputs['EPP_TODAY_EPS']
    prior = max(history)
    guide = next((x for x in reversed(facts['guides']) if x['fy'] == prior + 1), {})

    def valuation(series, anchor, years=10, restore=True):
        quotes = builder.price_basis(prices, facts, day, years, restore)
        market = builder.price_fields(day, quotes, spx, series, anchor)
        assert market['CURRENT_PRICE'] == inputs['CURRENT_PRICE']
        result = {k: market[k] for k in ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE')}
        return dict(result, EPS_NORM=series, EPP_TODAY_EPS=anchor)

    assert all(v == inputs[k] for k, v in valuation(eps, holding).items())
    yield 'pe_5y', valuation(eps, holding, 5)
    # Retain guidance where numerical. Use reported fiscal EPS if the anchor is a rollover.
    gaap = {y: r['diluted_eps'] for y, r in history.items() if r['diluted_eps'] > 0}
    has_eps = bool({'eps_growth', 'eps_range'} & guide.keys())
    yield 'reported_eps', valuation(gaap, holding if has_eps else gaap[max(gaap)])
    # Forego both forms of management guidance. Continue using the latest published normalization.
    overrides = {}
    if has_eps or 'revenue_growth' in guide:
        overrides = valuation(eps, eps[prior])
        growth = round(inputs['LATEST']['sales_pct'], 1)
        base = inputs['REVENUE_HIST'][prior]
        overrides.update(FWD_GUIDE=(growth, growth), REVENUE_BASE_B=base, FY_REVENUE_B=base * (1 + growth / 100))
    yield 'no_guide', overrides
    # Treat a historical distribution as a price adjustment as in a chart, not an actual change in units.
    yield 'chart_pe', valuation(eps, holding, restore=False)
    # From the first amortization exclusion, use management's republished adjusted basis for EPS history.
    alt = dict(eps)
    for yr, row in history.items():
        if 'eps_ex_amortization' in row:
            alt[yr] = row['eps_ex_amortization']
    yield 'exclude_amortization', valuation(alt, holding if has_eps else alt[prior]) if alt != eps else {}
