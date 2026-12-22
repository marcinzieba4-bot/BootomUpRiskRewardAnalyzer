"""One-at-a-time diagnostic inputs to extended_review.py. No outcomes are consulted."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs['AS_OF']
    history = builder.annual_history(facts, day)
    eps = inputs['EPS_NORM']
    holding = inputs['EPP_TODAY_EPS']
    prior = max(history)
    guide = next((x for x in reversed(facts['guides']) if x['published'] <= day and x['fy'] == prior + 1), {})

    # A distorted year missing from the EPS history keeps its days out of the window unless a variant restores it.
    gaps = dict.fromkeys(y for y in history if y not in eps)

    # One perimeter for each P/E reading (owner decision 6); the current year follows the base anchor's year.
    anchor_year = prior + 1 if builder.usable_eps_guide(facts, day, guide) else max(eps)

    def valuation(series, anchor, years=10, restore=True, one_perimeter=True):
        quotes = builder.price_basis(prices, facts, day, years, restore)
        window = {**gaps, **series}
        rebase = builder.perimeter(facts, day, quotes, window, anchor_year) if restore and one_perimeter else {}
        market = builder.price_fields(day, quotes, spx, window, anchor, rebase)
        assert market['CURRENT_PRICE'] == inputs['CURRENT_PRICE']
        result = {k: market[k] for k in ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE')}
        return dict(result, EPS_NORM=series, EPP_TODAY_EPS=anchor)

    assert all(v == inputs[k] for k, v in valuation(eps, holding).items())
    yield 'pe_5y', valuation(eps, holding, 5)
    # Retain guidance where numerical. Use reported fiscal EPS if the anchor is a rollover.
    gaap = {y: r['diluted_eps'] for y, r in history.items() if r['diluted_eps'] > 0}
    has_eps = builder.usable_eps_guide(facts, day, guide)
    yield 'reported_eps', valuation(gaap, holding if has_eps else gaap[max(gaap)])
    # Since owner decision 6 an outlook that excludes acquisition amortization gives no EPS value. Keep the sales inputs
    # untouched while anchoring on that outlook instead of the last eligible annual EPS (the rule before the decision).
    guided = builder.guide_eps(guide)
    changed_basis = guided is not None and builder.amortization_source(facts, day)
    yield 'Amortization-excluding guidance', valuation(eps, guided) if changed_basis else {}
    yield 'Quarter growth for sales floors', builder.quarter_sales(inputs) if builder.sales_floor(guide) else {}
    # Forego both forms of management guidance. Continue using the latest published normalization.
    overrides = {}
    if has_eps or 'revenue_growth' in guide:
        overrides = valuation(eps, eps[prior])
        overrides.update(builder.quarter_sales(inputs))
    yield 'no_guide', overrides
    # Treat a historical distribution as a price adjustment as in a chart, not an actual change in units.
    yield 'chart_pe', valuation(eps, holding, restore=False)
    # The rule before owner decision 6: every pre-distribution day at the price as traded, whatever its EPS perimeter.
    quotes = builder.price_basis(prices, facts, day)
    mixed = builder.perimeter(facts, day, quotes, {**gaps, **eps}, anchor_year)
    yield 'Price as traded before distributions', valuation(eps, holding, one_perimeter=False) if mixed else {}
    # From the first amortization exclusion, use management's republished adjusted basis for EPS history.
    alt = dict(eps)
    for yr, row in history.items():
        if 'eps_ex_amortization' in row:
            alt[yr] = row['eps_ex_amortization']
    yield 'exclude_amortization', valuation(alt, guided if guided is not None else alt[prior]) if alt != eps else {}
