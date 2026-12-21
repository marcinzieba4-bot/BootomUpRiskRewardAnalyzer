"""Issuer-specific tests for retro/tools/extended_review.py. Dated inputs only."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs['AS_OF']
    h = builder.last(facts['history_vintages'], day)
    fields = ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE', 'EPS_NORM', 'EPP_TODAY_EPS')

    def recompute(sample=prices, **options):
        market = builder.price_fields(day, sample, spx, facts['fx'], h, **options)
        return {k: market[k] for k in fields}

    yield 'Five-year P/E', recompute({d: p for d, p in prices.items() if d > builder.minus_years(day, 5)})
    yield 'Current exchange rate throughout P/E history', recompute(fixed_fx=True)
    yield 'Issuer-adjusted EPS throughout', recompute(adjusted=True)
    guides = [g for g in facts['alternate_guides'] if g['published'] <= day and g['fy'] == h['fy'] + 1]
    # Compare against the same adjusted history. Before the issuer printed its
    # adjusted EPS, the alternative divides adjusted profit by diluted shares.
    yield 'Issuer-adjusted EPS plus point guidance', recompute(
        adjusted=True, guide=guides[-1]['eps'] if guides else None)
    # Exposure to a burst of sales growth from consolidation or weak comparables.
    ytd = facts['prints'][-1]
    if ytd['q'] == 4:
        sales = builder.pct(h['current']['revenue'], h['prior']['revenue'])
    else:
        sales = builder.pct(ytd['ytd']['revenue'], ytd['prior_ytd']['revenue'])
    yield 'Cumulative revenue growth instead of latest quarter', {'FWD_GUIDE': (sales, sales)}
