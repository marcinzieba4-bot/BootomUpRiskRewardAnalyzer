"""One input at a time for retro/tools/extended_review.py. No outcome inputs."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs['AS_OF']
    annual = facts['history_vintages'][-1]
    eps, anchor = inputs['EPS_NORM'], inputs['EPP_TODAY_EPS']
    fy = annual['year'] + 1

    def valuation(series, today, window=10):
        subset = {d: x for d, x in prices.items() if builder.minus_years(day, window) < d <= day}
        values = builder.market(day, subset, spx, series, today, fy, inputs.get('CURRENT_USABLE', True))
        result = {k: values[k] for k in ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE')}
        return dict(result, EPS_NORM=series, EPP_TODAY_EPS=today)

    if any(v != inputs[k] for k, v in valuation(eps, anchor).items()):
        raise ValueError(f'{day} could not replay the staged P/E series')
    yield 'pe_5y', valuation(eps, anchor, 5)
    # Retain GAAP earnings even when flagged as distorted. Losses still have no P/E.
    gaap = {int(y): row['eps'] for y, row in annual['years'].items() if row['eps'] > 0}
    has_guide = inputs['EPS_LABEL'].endswith('guidance midpoint')
    yield 'gaap_positive', valuation(gaap, anchor if has_guide else gaap[max(gaap)])
    yield 'last_usable_eps', valuation(eps, eps[max(eps)])
    # Keep the guided earnings anchor and change operating assumptions separately.
    yield 'reported_growth', dict(FWD_GUIDE=(inputs['LATEST']['sales_pct'],)*2)
    yield 'no_margin_guide', dict(MARGIN_GUIDED=False, FY_MARGIN_BASE=inputs['PREV_FY_MARGIN'])
    # Keep GAAP guidance, mix, expense gaps and margins. Only the 20% dashboard
    # observation changes. No paired bookings in this release leaves r2 intact.
    latest = inputs['LATEST']
    override = {}
    if latest['bookings']:
        growth = round(builder.pct(*latest['bookings']), 1)
        override = dict(LATEST=dict(latest, sales_pct=growth))
    yield 'Bookings growth signal', override
