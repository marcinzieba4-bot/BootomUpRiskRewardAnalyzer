#!/usr/bin/env python3
"""Build an Electronic Arts point-in-time retrospective.

    python3 retro/build_ea.py --weekly 2008-01-01 2009-12-31
    python3 retro/build_ea.py 2026-01-16

EA is the series and price key. Reports show the listing on the as-of date.
The latest earnings release supplies reported quarterly comparisons. A
fourth-quarter release extends the annual history. Annual filings replace the relevant financials from their eligibility dates.
See retro/generators/ea/README.md for the accounting choices.
"""

import argparse
import datetime as dt
from functools import lru_cache
import json
import math
from pathlib import Path
from statistics import median

import anchor_cap
from build_acn import MONTHS, load_series, minus_years, weekly_dates
import retro_tool

RETRO = Path(__file__).resolve().parent
SYMBOL = "EA"
FACTS = RETRO / "facts" / "EA.json"
ENGINE = RETRO / "templates" / "ea_engine.py.tmpl"
OUT = RETRO.parent / "staging" / "retrospective" / SYMBOL


def pct(current, prior):
    return (current / prior - 1) * 100


def operating_margin(row):
    return row["op"] / row["revenue"] * 100


def compare(row, prior):
    sales = pct(row['revenue'], prior['revenue'])
    return dict(revenue=sales, gross=10000*(row['gross']/row['revenue'] - prior['gross']/prior['revenue']),
                rd=pct(row['rd'], prior['rd'])-sales, marketing=pct(row['marketing'], prior['marketing'])-sales,
                margin=100*(operating_margin(row)-operating_margin(prior)))


def rule_t(calibration):
    annual = [compare(row['current'], row['prior']) for row in calibration['pairs'].values()]
    assert len(annual) == 10
    bands = {}
    for key in annual[0]:
        vals = [row[key] for row in annual]
        worst, best = min(vals), max(vals)
        if key in ('rd', 'marketing'):
            worst, best = best, worst
        unit = 10 if key in ('gross', 'margin') else 1
        bands[key] = tuple(math.floor(x/unit + .5)*unit for x in (2*worst-median(vals), worst, median(vals), best))
    return bands


@lru_cache(maxsize=None)
def fy_end(y):
    # FY2007 Form 10-K. The last Saturday through FY2005, then the Saturday nearest March 31.
    march = dt.date(y, 3, 31)
    days = (march.weekday()-5) % 7
    if y >= 2006 and days > 3:
        days -= 7
    return (march - dt.timedelta(days=days)).isoformat()


@lru_cache(maxsize=None)
def fiscal_year(day):
    y = int(day[:4])
    return y + int(day > fy_end(y))


def window_label(duration, skipped, first_year):
    """The span is measured from the first day used, so only excluded years inside it are named (the AVGO label)."""
    return (('10-yr' if duration > 9.9 else f'{duration:.1f}-yr')
            + ''.join(f' ex-FY{y%100:02d}' for y in sorted(skipped) if y > first_year))


def market(as_of, prices, spx, eps, eps_now, current_fy, current_usable=True):
    days = sorted(day for day in prices if day <= as_of)
    close = prices[as_of][2]
    year = [day for day in days if day > minus_years(as_of, 1)]
    common = [day for day in year if day in spx]
    returns = [math.log(prices[cur][2] / prices[prev][2]) for prev, cur in zip(common, common[1:])]
    market_returns = [math.log(spx[cur][2] / spx[prev][2]) for prev, cur in zip(common, common[1:])]
    a_mean, m_mean = sum(returns) / len(returns), sum(market_returns) / len(market_returns)
    vol = math.sqrt(sum((value - a_mean) ** 2 for value in returns) / len(returns) * 252)
    beta = (sum((a - a_mean) * (m - m_mean) for a, m in zip(returns, market_returns))
            / sum((m - m_mean) ** 2 for m in market_returns))

    # Skip unusable years. Carry current EPS past March until Q4 is out. A guided year that fails the
    # one-off test has no P/E, so its own days leave the window (the NKE FY2018 rule).
    history = {**eps, current_fy: eps_now} if current_usable else dict(eps)
    start = max(minus_years(as_of, 10), fy_end(2001))
    window, skipped = {}, set()
    current_days = 0
    for day in days:
        if day > start:
            y = min(fiscal_year(day), current_fy)
            if y in history:
                window[day] = prices[day][2] / history[y]
                current_days += y == current_fy
            else:
                skipped.add(y)
    assert window and min(history.values()) > 0
    ranked = sorted(window.values())
    positions = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    percentiles = {label: round(ranked[int(fraction * (len(ranked) - 1))], 1)
                   for label, fraction in positions.items()}
    lows = {}
    for day, pe in window.items():
        cal_year = day[:4]
        if cal_year not in lows or pe < lows[cal_year][0]:
            lows[cal_year] = (pe, day)
    duration = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(min(window))).days / 365.25
    local_low = min(year, key=lambda day: prices[day][2])
    return {
        'CURRENT_PRICE': round(close, 2), 'PE_PCTL': percentiles,
        'PE_SAMPLE': (len(window), current_days),
        'PE_NOW_PCTL': round(sum(value <= close / eps_now for value in ranked) / len(ranked) * 100),
        'WINDOW_LABEL': window_label(duration, skipped, min(fiscal_year(min(window)), current_fy)),
        'YEARLY_MIN_PE': [(calendar_year, round(pe, 1), day) for calendar_year, (pe, day) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(prices[day][1] for day in year), 2),
        'VOL_52W_HIGH': round(max(prices[day][0] for day in year), 2),
        'REF_LOW': round(prices[local_low][2], 2), 'REF_LOW_LABEL': MONTHS[int(local_low[5:7]) - 1],
    }


def market_sources(day, listed):
    cut = '2021-08-04'
    return [
        dict(id='Market', title=f'NASDAQ {listed}, archived Yahoo Finance prices', published=min(day, '2021-08-03'),
             url='https://www.kaggle.com/datasets/paultimothymooney/stock-market-data',
             supports='Daily high, low and close in dollars on the common share basis, before cash dividends.'),
        dict(id='Benchmark', title='S&P 500, Yahoo Finance', published=day,
             url='https://finance.yahoo.com/quote/%5EGSPC/history/', supports='Matching daily closes for beta.')
    ] + ([dict(id='Recent', title=f'NASDAQ {listed}, Stock Analysis daily history', published=day,
               url='https://stockanalysis.com/stocks/ea/history/',
               supports=f'Daily high, low and close from {cut} through the as-of date, before dividends.')]
         if day >= cut else [])


def money(pair, whole=False):
    def amount(x):
        if whole:
            return f'${x:,.0f}'
        return f'(${-x:.2f})' if x < 0 else f'${x:.2f}'
    return amount(pair[0]) + (f' to {amount(pair[1])}' if pair[1] != pair[0] else '')


def years_text(years):
    """FY2008-FY2011, FY2013 and the like, from fiscal years given as strings or integers."""
    runs = []
    for y in sorted(map(int, years)):
        if runs and y == runs[-1][1] + 1:
            runs[-1][1] = y
        else:
            runs.append([y, y])
    return ', '.join(f"FY{a}" if a == b else f"FY{a}-FY{b}" for a, b in runs)


def range_text(pair):
    lo, hi = pair
    return f"{lo:+.1f}%" if lo == hi else f"{lo:+.1f}% to {hi:+.1f}%"


def operating_bridge(latest):
    """Reconcile EA's current release using both of its own comparative columns."""
    now, prior = (latest[k]['revenue'] for k in ('current', 'prior'))
    mix = latest['mix']
    changes = [f"{name} {a - b:+,.0f}" for name, (a, b) in mix.items()]
    # Keep geography, product type and distribution channel definitions separate.
    focus = next(k for k in ('Live services and other', 'Digital', 'Service and other', 'North America')
                 if k in mix)
    a, b = mix[focus]
    lines = [
        f"Year-on-year change in GAAP revenue ($M)   {'  |  '.join(changes)}  |  Total {now - prior:+,.0f}",
        f"{focus} accounted for {a / now:.1%} of revenue vs {b / prior:.1%} a year ago"
        f" and contributed {(a - b) / prior * 100:+.1f} points to total growth."
    ]
    if latest['bookings']:
        current, previous = latest['bookings']
        growth = pct(current, previous)
        lines.append(f"Net bookings were ${current:,.0f}M vs ${previous:,.0f}M ({growth:+.1f}%)."
                     f" The gap to GAAP revenue growth was {growth - pct(now, prior):+.1f} points.")
        if (current - previous) * (now - prior) < 0:
            lines.append("Bookings and GAAP revenue moved in opposite directions this quarter.")
    return '\n  '.join(lines)


def guidance(as_of, prints, guides, updates, annual, eps, ids):
    latest = prints[-1]
    y = annual['year']
    fy = y+1
    nq = latest['q'] % 4 + 1
    last = annual['years'][str(y)]
    applicable = [g for g in guides if g['published'] <= as_of and g['fy'] == fy]
    fy_guide = next((g for g in reversed(applicable) if not g['q']), None)
    quarter = next((g for g in reversed(applicable) if g['q'] == nq), None)
    comments = []
    if fy_guide and fy_guide.get('withdrawn'):
        ids.add(fy_guide['source'])
        comments.append("EA discontinued forward guidance while the acquisition is pending.")
        fy_guide, quarter = None, None
    quarter_pct = quarter_period = None
    if quarter:
        prev = next(p for p in prints if p['fy'] == fy-1 and p['q'] == nq)
        ids.update((quarter['source'], prev['source']))
        prior = prev['current']['revenue']
        quarter_pct = tuple(round(pct(x, prior), 1) for x in quarter['revenue'])
        quarter_period = f"Q{nq} FY{fy}"
        comments.append(f"{quarter_period} net revenue guide of {money(quarter['revenue'], whole=True)} million "
                        f"compares with ${prior:,.0f}M in {prev['quarter']}.")
    if fy_guide:
        # Method r3: a full-year GAAP net revenue guide in force sets BASE and the growth factor, as growth on the
        # latest full year; the quarter guide, on the same basis, stays in the text.
        forward = tuple(round(pct(x, last['revenue']), 1) for x in fy_guide['revenue'])
        period = f"FY{fy}"
        basis = 'fiscal-year revenue guide'
        if quarter:
            comments.append(f"The r3 rule takes the FY{fy} guide, {range_text(forward)} on FY{y}'s "
                            f"${last['revenue']:,.0f}M, for BASE and the growth factor; the quarter guide implies "
                            f"{range_text(quarter_pct)}.")
    elif quarter:
        forward, period, basis = quarter_pct, quarter_period, 'quarter revenue guide'
    else:
        sales = round(pct(latest['current']['revenue'], latest['prior']['revenue']), 1)
        forward = (sales, sales)
        period = latest['quarter']
        basis = 'reported net revenue growth'
        comments.append("With no current outlook, BASE uses the latest reported year-on-year net revenue change.")
    guide_margin = None
    midpoint = None
    one_off = None
    if fy_guide:
        ids.add(fy_guide['source'])
        level = sum(fy_guide['revenue'])/2
        midpoint = round(sum(fy_guide['eps'])/2, 3)
        comments.append(f"FY{fy} outlook ({fy_guide['published']}): GAAP net revenue "
                        f"{money(fy_guide['revenue'], whole=True)} million and diluted EPS {money(fy_guide['eps'])}.")
        bridge = 'annual guide midpoint'
        if 'margin' in fy_guide:
            guide_margin = sum(fy_guide['margin'])/2
            comments.append(f"Guided GAAP operating margin midpoint {guide_margin:.2f}%.")
        elif 'cost' in fy_guide:
            # No margin is derived from guided figures (the AAPL, AVGO and MSFT rule): display only.
            cost, opex = (sum(fy_guide[k])/2 for k in ('cost', 'opex'))
            comments.append(f"It also guides GAAP cost of revenue of ${cost:,.0f}M and operating expenses of "
                            f"${opex:,.0f}M; no margin is derived from them.")
        if 'one_off_eps' in fy_guide:
            ids.add(fy_guide.get('tax_source', fy_guide['source']))
            benefit = fy_guide['one_off_eps']
            comments.append(f"The EPS outlook includes a one-time tax benefit of about ${benefit:.2f} a share, "
                            f"against ${midpoint - benefit:.2f} without it.")
            # The one-off-benefit test of method r2 (AVGO FY2018), applied to the guided year on the
            # outlook's own figures, as the history applies it to FY2020 from the Q4 print.
            if benefit > midpoint - benefit:
                one_off = benefit
        elif 'note' in fy_guide:
            comments.append(fy_guide['note'])
    else:
        level = last['revenue']*(1 + sum(forward)/200)
        bridge = basis
    for note in updates:
        if latest['published'] < note['published'] <= as_of:
            ids.add(note['source'])
            comments.append(note['note'])
    if midpoint is not None and midpoint > 0 and one_off is None:
        anchor, label = midpoint, f"FY{fy} GAAP diluted EPS guidance midpoint"
        pe_basis = f"FY{fy} GAAP EPS guidance midpoint"
    else:
        actual = max(eps)
        anchor = eps[actual]
        if one_off is not None:
            comments.append(f"The benefit exceeds the rest of the guided EPS and no EPS excluding only it is given, "
                            f"so FY{fy} has no P/E: FY{actual}'s ${anchor:.2f} stands and FY{fy}'s days leave "
                            f"the P/E window (the method's one-off-benefit test).")
        elif midpoint is not None:
            comments.append("The guidance midpoint is nonpositive, so it has no P/E.")
        accounting = 'GAAP' if anchor == annual['years'][str(actual)]['eps'] else 'issuer-adjusted'
        pe_basis = f"FY{actual} {accounting} EPS carried forward"
        label = f"last usable full year, {pe_basis}"
    return dict(EPP_TODAY_EPS=anchor, EPS_LABEL=label, PE_BASIS=pe_basis, FWD_GUIDE=forward,
                FWD_GUIDE_LABEL=f"{period} {basis}", FWD_BASIS_SHORT=basis, FWD_PERIOD=period,
                GUIDE_TEXT=' '.join(comments), MARGIN_GUIDED=guide_margin is not None,
                MARGIN_SIGNAL_NAME='Guided operating margin change' if guide_margin is not None else 'Operating margin change',
                FY_MARGIN_BASE=guide_margin if guide_margin is not None else operating_margin(last),
                FY_REVENUE_B=level/1000, FY_REVENUE_LABEL=bridge, CURRENT_USABLE=one_off is None,
                QUARTER_GUIDE=quarter['revenue'] if quarter else None, FY_GUIDE=fy_guide,
                QUARTER_PCT=quarter_pct, QUARTER_PERIOD=quarter_period)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw or not '2008-01-01' <= as_of <= '2026-08-04':
        raise ValueError(f"{as_of} is outside the covered trading dates")
    def available(key):
        return [s for s in facts[key] if s['published'] <= as_of]
    calibration = facts['rule_t']
    if calibration['published'] > as_of:
        raise ValueError('Rule T calibration unavailable')
    annual = available('history_vintages')[-1]
    profile = available('profiles')[-1]
    prints = available('prints')
    previous, latest = prints[-2:]
    assert 4*(latest['fy']-previous['fy']) + latest['q']-previous['q'] == 1
    current, prior = latest['current'], latest['prior']
    signals = compare(current, prior)
    year, years = annual['year'], annual['years']
    assert year == latest['fy'] - (latest['q'] != 4)
    last = years[str(year)]
    fy = year + 1
    eps = {int(y): x for y, x in annual['eps_normalized'].items()}
    revenue = {int(y): row['revenue']/1000 for y, row in years.items()}
    shares = {int(y): row['shares'] for y, row in years.items()}
    dividend = available('dividends')[-1]
    annual_div = round(4*dividend['quarterly'], 3)
    listing = [x for x in available('listings') if x['effective'] <= as_of][-1]
    listed = listing['symbol']
    evidence = [profile['source'], latest['source']]
    ids = {x['source'] for x in calibration['pairs'].values()}
    ids.update(x['source'] for x in years.values())
    ids.update([annual['source'], *annual['supporting_sources'], previous['source'], *evidence,
                dividend['source'], listing['source']])
    forecast = guidance(as_of, prints, facts['guides'], facts['updates'], annual, eps, ids)
    quarter_guide, fy_guide = forecast.pop('QUARTER_GUIDE'), forecast.pop('FY_GUIDE')
    quarter_pct, quarter_period = forecast.pop('QUARTER_PCT'), forecast.pop('QUARTER_PERIOD')
    anchor_cap.check(as_of, fy, fy if forecast['EPS_LABEL'].endswith('guidance midpoint') else max(eps))
    prices = market(as_of, raw, spx, eps, forecast['EPP_TODAY_EPS'], fy, forecast['CURRENT_USABLE'])
    groups = [(k, v[0]/1000, pct(*v)) for k, v in latest['mix'].items()]
    why = (f"The FY{profile['fy']} Form 10-K describes the '{profile['cycle_quote']}'. "
           f"'{profile['quote']}'")
    if profile.get('development_quote'):
        why += f" It adds: '{profile['development_quote']}'"
    deal = available('merger')
    deal_text = ''
    if deal:
        evidence.extend(dict.fromkeys([deal[0]['source'], deal[-1]['source']]))
        ids.update(evidence)
        price = deal[0]['price']
        spread = pct(price, prices['CURRENT_PRICE'])
        deal_text = (f"{deal[-1]['note']} The ${price:.2f} cash price is {spread:+.2f}% versus the close. "
                     "Standalone scenarios exclude the timing and probability of completion.")
        why = deal_text + ' ' + why
    sources = [dict(id=k, **facts['sources'][k]) for k in sorted(ids)] + market_sources(as_of, listed)
    if any(s['published'] > as_of for s in sources):
        raise ValueError(f"{as_of} selected a source before its publication")
    latest_metrics = dict(
        quarter=latest['quarter'], release=latest['published'], revenue_m=current['revenue'],
        sales_b=current['revenue']/1000, sales_pct=round(signals['revenue'], 1),
        seq_pct=round(pct(current['revenue'], previous['current']['revenue']), 1),
        gross_margin=round(current['gross']/current['revenue']*100, 2), gross_bp=round(signals['gross'], 1),
        rd_m=current['rd'], rd_gap=round(signals['rd'], 1), marketing_m=current['marketing'],
        marketing_gap=round(signals['marketing'], 1), bookings=latest['bookings'],
        margin=round(operating_margin(current), 2), margin_bp=round(signals['margin'], 1),
        eps_q=current['eps'], eps_q_prior=prior['eps'])
    losses = [y for y, reason in annual['excluded'].items() if reason == 'GAAP loss']
    others = [y for y in annual['excluded'] if y not in losses]
    revenue_text = "Revenue, margins and EPS are GAAP."
    if annual['excluded']:
        parts = ([f"{years_text(losses)} ({'a GAAP loss' if len(losses) == 1 else 'GAAP losses'})"] if losses else [])
        parts += years_text(others).split(', ') if others else []
        excluded = parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' and ' + parts[-1]
        revenue_text += f" The EPS history excludes {excluded}."
    for y, text in annual['adjustments'].items():
        revenue_text += f" FY{y} {text}"
    # The latest note on a change of standard, while the latest print or the guided year compares across it.
    standard = [n for n in facts.get('standards', []) if n['published'] <= as_of and n['fy'] in (latest['fy'], fy)]
    if standard:
        ids.add(standard[-1]['source'])
        revenue_text += ' ' + standard[-1]['note']
    # The published effective rate is the fact, a negative one included (AVGO FY2018). A pre-tax loss has no
    # rate, so the latest earlier year with pre-tax income gives it (the AVGO FY09 rule). Display only.
    rate_year = next(y for y in range(year, 2001, -1) if years.get(str(y), {}).get('pretax', 0) > 0)
    tax_rate = years[str(rate_year)]['tax'] / years[str(rate_year)]['pretax']
    dividend_text = (f"a ${dividend['quarterly']:.2f} quarterly dividend (declared {dividend['published']})"
                     if annual_div else "no cash dividend")
    first, final = min(shares), max(shares)
    share_text = (f"diluted shares {shares[final]:,.0f}M in FY{final} vs {shares[first]:,.0f}M in FY{first}"
                  if final > first else f"diluted shares {shares[final]:,.0f}M in FY{final}")
    capital = f"{dividend_text}; {share_text}."
    prior_year = years.get(str(year - 1))
    annual_growth = (f" ({pct(last['revenue'], prior_year['revenue']):+.1f}% on FY{year - 1})" if prior_year else "")
    focus = next(k for k in ('Live services and other', 'Digital', 'Service and other', 'North America')
                 if k in latest['mix'])
    if deal:
        next_text = (f"While the sale is pending, the ${deal[0]['price']:.2f} cash offer anchors the price"
                     + ("; standalone guidance is withdrawn." if not fy_guide else "."))
        catalyst_1 = ((f"(1) Next release, if before completion: revenue against the {quarter_period} guide of "
                       f"{money(quarter_guide, whole=True)} million ({range_text(quarter_pct)} YoY).")
                      if quarter_guide else
                      (f"(1) Next release, if before completion: revenue against {signals['revenue']:+.1f}% "
                       f"in {latest['quarter']}."))
    elif quarter_guide:
        next_text = (f"The next release is read against the {quarter_period} revenue guide of "
                     f"{money(quarter_guide, whole=True)} million ({range_text(quarter_pct)} YoY).")
        catalyst_1 = (f"(1) Next release: revenue against the {quarter_period} guide of "
                      f"{money(quarter_guide, whole=True)} million ({range_text(quarter_pct)} YoY).")
    elif fy_guide:
        next_text = (f"With no quarter guide, the next release is read against the FY{fy} revenue outlook "
                     f"({range_text(forecast['FWD_GUIDE'])} on FY{year}).")
        catalyst_1 = (f"(1) Next release: revenue against the FY{fy} outlook "
                      f"({range_text(forecast['FWD_GUIDE'])} on FY{year}); no quarter guide.")
    else:
        next_text = "No outlook is in force, so the next release has no guide to be read against."
        catalyst_1 = (f"(1) Next release: revenue against {signals['revenue']:+.1f}% in {latest['quarter']}; "
                      "no outlook in force.")
    if fy_guide:
        outlook = (f"(3) FY{fy} outlook ({fy_guide['published']}): GAAP net revenue "
                   f"{money(fy_guide['revenue'], whole=True)} million and diluted EPS {money(fy_guide['eps'])}.")
    elif deal:
        outlook = "(3) No outlook: guidance was withdrawn while the acquisition is pending."
    else:
        outlook = f"(3) No FY{fy} outlook in numbers yet."
    if deal:
        catalyst_4 = (f"(4) The remaining conditions of the ${deal[0]['price']:.2f} cash offer "
                      f"(latest merger filing {deal[-1]['published']}).")
    elif latest['bookings']:
        b_now, b_prior = latest['bookings']
        catalyst_4 = (f"(4) Net bookings ${b_now:,.0f}M vs ${b_prior:,.0f}M ({pct(b_now, b_prior):+.1f}%) against "
                      f"GAAP revenue {signals['revenue']:+.1f}% in {latest['quarter']}.")
    else:
        catalyst_4 = (f"(4) Spending against sales in {latest['quarter']}: R&D growth {signals['rd']:+.1f}pp and "
                      f"marketing growth {signals['marketing']:+.1f}pp relative to revenue.")
    constants = {
        'TICKER': SYMBOL, 'LISTED_SYMBOL': listed, 'EXCHANGE': 'NASDAQ', 'COMPANY': 'Electronic Arts Inc.',
        'AS_OF': as_of, 'PRICE_DATE': as_of, 'METHODOLOGY': 'House v2, retro method r4. GAAP net revenue and diluted EPS.',
        'SOURCES': sources, 'PIT_PROFILE': dict(kind='SPECIAL' if deal else 'CYCLICAL', risk=3 if deal else 2,
                                               theme_watch=[], evidence=evidence, why=why),
        'REQUIRED_RETURN': .15, 'HORIZON_YEARS': 2, 'RULE_T': rule_t(calibration), **prices,
        'EPS_NORM': eps, 'EPS_EXCLUDED': {int(k): x for k, x in annual['excluded'].items()},
        'REVENUE_HIST': revenue, 'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E', 'FY_E_S': f'FY{fy%100:02d}E', 'FY_H': f'FY{fy+2}E', 'FY_PREV': f'FY{year%100:02d}',
        'PREV_FY_MARGIN': operating_margin(last), 'CHECK_OPERATING_MARGIN': forecast['FY_MARGIN_BASE'],
        'TAX_RATE': tax_rate, 'TAX_YEAR': rate_year, 'CONS_DIVIDEND': annual_div, 'VOL_DIVIDEND': annual_div,
        'LATEST': latest_metrics, 'PREV_SALES': (pct(previous['current']['revenue'], previous['prior']['revenue']),
                                                previous['quarter']),
        **forecast, 'SHARES_DIL_B': current['shares']/1000, 'GROUPS': groups,
        'GROUPS_BASIS': latest['quarter'] + ' reported net revenue',
        'DEAL_TEXT': deal_text,
        'SHARE_GAIN_TEXT': (f"Franchise: FY{year} net revenue ${last['revenue']:,.0f}M{annual_growth}; "
                            f"{focus} {latest['mix'][focus][0] / current['revenue']:.1%} of {latest['quarter']} revenue; "
                            f"R&D took {current['rd']/current['gross']:.1%} of gross profit vs "
                            f"{prior['rd']/prior['gross']:.1%} a year ago"),
        'BALANCE_TEXT': (f"Balance sheet ({latest['quarter']}): cash and short-term investments ${latest['liquid']:,.0f}M "
                         f"against ${latest['current_liab']:,.0f}M of current liabilities"),
        'REVENUE_TEXT': revenue_text, 'OPERATING_BRIDGE': operating_bridge(latest), 'CAPITAL_RETURN': capital,
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'Disruption theme', 'THEME_SIGNAL_TRIGGER': 'Players switch to substitute products',
        'KEY_TRIGGER_TAIL': next_text,
        'CATALYST_1': catalyst_1, 'CATALYST_3': outlook, 'CATALYST_4': catalyst_4,
    }
    destination = Path(out) / as_of
    destination.mkdir(parents=True, exist_ok=True)
    heading = f"#!/usr/bin/env python3\n# {listed} retrospective as of {as_of}. Generated by retro/build_ea.py.\n\n"
    values = "\n".join(f"{name} = {value!r}" for name, value in constants.items())
    (destination / "model.py").write_text(heading + values + "\n" + engine, encoding="utf-8")
    return latest["quarter"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dates", nargs="*")
    parser.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    parser.add_argument("--facts", type=Path, default=FACTS)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    facts, engine = json.loads(args.facts.read_text()), ENGINE.read_text()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = args.dates
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts["prints"])
    if not dates:
        parser.error("Supply trading dates or --weekly START END")
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), min(dates)) != 1:
        raise ValueError("Price cache has a new share basis. Reconcile before building.")
    for day in sorted(set(dates)):
        try:
            print(day, build(day, facts, raw, spx, engine, args.out))
        except anchor_cap.StaleAnchor as skipped:
            print(day, 'skipped:', skipped)


if __name__ == "__main__":
    main()
