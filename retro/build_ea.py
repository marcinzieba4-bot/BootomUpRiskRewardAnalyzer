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


def market(as_of, prices, spx, eps, eps_now, current_fy):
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

    history = {**eps, current_fy: eps_now}
    # Skip unusable years. Carry current EPS past March until Q4 is out.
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
        'WINDOW_LABEL': ('10-yr' if duration > 9.9 else f'{duration:.1f}-yr')
                        + ''.join(f' ex-FY{y%100:02d}' for y in sorted(skipped)),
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
            lines.append("Bookings and GAAP sales moved in opposite directions. Check the timing of revenue recognition.")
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
    if quarter:
        prev = next(p for p in prints if p['fy'] == fy-1 and p['q'] == nq)
        ids.update((quarter['source'], prev['source']))
        prior = prev['current']['revenue']
        forward = tuple(round(pct(x, prior), 1) for x in quarter['revenue'])
        period = f"Q{nq} FY{fy}"
        basis = 'quarter revenue guide'
        comments.append(f"{period} net revenue guide of {money(quarter['revenue'], whole=True)} million "
                        f"compares with ${prior:,.0f}M in {prev['quarter']}.")
    elif fy_guide:
        forward = tuple(round(pct(x, last['revenue']), 1) for x in fy_guide['revenue'])
        period = f"FY{fy}"
        basis = 'fiscal-year revenue guide'
    else:
        sales = round(pct(latest['current']['revenue'], latest['prior']['revenue']), 1)
        forward = (sales, sales)
        period = latest['quarter']
        basis = 'reported net revenue growth'
        comments.append("With no current outlook, BASE uses the latest reported year-on-year net revenue change.")
    guide_margin = None
    midpoint = None
    if fy_guide:
        ids.add(fy_guide['source'])
        level = sum(fy_guide['revenue'])/2
        midpoint = round(sum(fy_guide['eps'])/2, 3)
        comments.append(f"FY{fy} outlook dated {fy_guide['published']} gives GAAP net revenue of "
                        f"{money(fy_guide['revenue'], whole=True)} million and diluted EPS of {money(fy_guide['eps'])}.")
        bridge = 'annual guide midpoint'
        if 'margin' in fy_guide:
            guide_margin = sum(fy_guide['margin'])/2
            comments.append(f"Guided GAAP operating margin midpoint is {guide_margin:.2f}%.")
        elif 'cost' in fy_guide:
            cost, opex = (sum(fy_guide[k])/2 for k in ('cost', 'opex'))
            guide_margin = 100*(1 - (cost + opex)/level)
            comments.append(f"GAAP cost of revenue of ${cost:,.1f}M and operating expenses of ${opex:,.1f}M "
                            f"at the midpoints imply a {guide_margin:.2f}% operating margin.")
        if 'note' in fy_guide:
            comments.append(fy_guide['note'])
        if 'tax_source' in fy_guide:
            ids.add(fy_guide['tax_source'])
    else:
        level = last['revenue']*(1 + sum(forward)/200)
        bridge = basis
    for note in updates:
        if latest['published'] < note['published'] <= as_of:
            ids.add(note['source'])
            comments.append(note['note'])
    if midpoint is not None and midpoint > 0:
        anchor, label = midpoint, f"FY{fy} GAAP diluted EPS guidance midpoint"
        pe_basis = f"FY{fy} GAAP EPS guidance midpoint"
    else:
        if midpoint is not None:
            comments.append("The guidance midpoint is nonpositive, so it has no P/E.")
        actual = max(eps)
        anchor = eps[actual]
        accounting = 'GAAP' if anchor == annual['years'][str(actual)]['eps'] else 'issuer-adjusted'
        pe_basis = f"FY{actual} {accounting} EPS carried forward"
        label = f"last usable full year, {pe_basis}"
        if actual < y:
            years = 'year' if y - actual == 1 else 'years'
            comments.append(f"FY{actual} earnings predate {y - actual} excluded fiscal {years}. "
                            "Check whether that profit still represents the business.")
    return dict(EPP_TODAY_EPS=anchor, EPS_LABEL=label, PE_BASIS=pe_basis, FWD_GUIDE=forward,
                FWD_GUIDE_LABEL=f"{period} {basis}", FWD_BASIS_SHORT=basis, FWD_PERIOD=period,
                GUIDE_TEXT=' '.join(comments), MARGIN_GUIDED=guide_margin is not None,
                MARGIN_SIGNAL_NAME='Guided operating margin change' if guide_margin is not None else 'Operating margin change',
                FY_MARGIN_BASE=guide_margin if guide_margin is not None else operating_margin(last),
                FY_REVENUE_B=level/1000, FY_REVENUE_LABEL=bridge)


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
    prices = market(as_of, raw, spx, eps, forecast['EPP_TODAY_EPS'], fy)
    groups = [(k, v[0]/1000, pct(*v)) for k, v in latest['mix'].items()]
    why = (f"FY{profile['fy']} Form 10-K describes the '{profile['cycle_quote']}'. "
           f"'{profile['quote']}' Sales depend on release dates and consumer demand. "
           "No registered substitution theme identifies a direct replacement for these games.")
    if profile.get('development_quote'):
        why += f" The company describes its own development tools. '{profile['development_quote']}'"
    theme_summary = 'the game release cycle is the operating risk'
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
        theme_summary = 'the pending acquisition makes this a special situation'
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
    revenue_text = "Quarterly revenue and EPS are GAAP. The latest report supplies both quarters of the mix."
    if annual['excluded']:
        revenue_text += " EPS gaps in this history include " + ', '.join('FY'+y for y in annual['excluded']) + '.'
    for y, text in annual['adjustments'].items():
        revenue_text += f" FY{y} {text}"
    capital = (f"Quarterly dividend of ${dividend['quarterly']:.2f} announced in the filing dated "
               f"{dividend['published']}, annualized at ${annual_div:.2f}." if annual_div else
               "No cash dividend declared.")
    constants = {
        'TICKER': SYMBOL, 'LISTED_SYMBOL': listed, 'EXCHANGE': 'NASDAQ', 'COMPANY': 'Electronic Arts Inc.',
        'AS_OF': as_of, 'PRICE_DATE': as_of, 'METHODOLOGY': 'House v2, retro method r2. GAAP net revenue and diluted EPS.',
        'SOURCES': sources, 'PIT_PROFILE': dict(kind='SPECIAL' if deal else 'CYCLICAL', risk=3 if deal else 2,
                                               theme_watch=[], evidence=evidence, why=why),
        'REQUIRED_RETURN': .15, 'HORIZON_YEARS': 2, 'RULE_T': rule_t(calibration), **prices,
        'EPS_NORM': eps, 'EPS_EXCLUDED': {int(k): x for k, x in annual['excluded'].items()},
        'REVENUE_HIST': revenue, 'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E', 'FY_E_S': f'FY{fy%100:02d}E', 'FY_H': f'FY{fy+2}E', 'FY_PREV': f'FY{year%100:02d}',
        'PREV_FY_MARGIN': operating_margin(last), 'CHECK_OPERATING_MARGIN': forecast['FY_MARGIN_BASE'],
        'TAX_RATE': last['tax']/last['pretax'], 'CONS_DIVIDEND': annual_div, 'VOL_DIVIDEND': annual_div,
        'LATEST': latest_metrics, 'PREV_SALES': (pct(previous['current']['revenue'], previous['prior']['revenue']),
                                                previous['quarter']),
        **forecast, 'SHARES_DIL_B': current['shares']/1000, 'GROUPS': groups,
        'GROUPS_BASIS': latest['quarter'] + ' reported net revenue',
        'NEXT_PRINT': 'Next earnings release', 'DEAL_TEXT': deal_text,
        'SHARE_GAIN_TEXT': (f"The franchise score assumes repeat demand for titles such as {profile['franchise']}. "
                            f"R&D absorbed {current['rd']/current['gross']:.1%} of gross profit "
                            f"vs {prior['rd']/prior['gross']:.1%} a year ago."),
        'BALANCE_TEXT': (f"Cash and short-term investments of ${latest['liquid']:,.0f}M against "
                         f"${latest['current_liab']:,.0f}M of current liabilities."),
        'REVENUE_TEXT': revenue_text, 'OPERATING_BRIDGE': operating_bridge(latest), 'CAPITAL_RETURN': capital,
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'Disruption theme', 'THEME_SIGNAL_TRIGGER': 'Players switch to substitute products',
        'THEME_SUMMARY': theme_summary, 'KEY_TRIGGER_TAIL': 'High fixed development spending can amplify a sales miss.',
        'CATALYST_3': f"(3) Development spending growth versus sales ({signals['rd']:+.1f}pp gap).",
        'CATALYST_4': (f"(4) Track the conditions of the ${deal[0]['price']:.2f} cash offer." if deal else
                       f"(4) Marketing spending growth versus sales ({signals['marketing']:+.1f}pp gap).")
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
        print(day, build(day, facts, raw, spx, engine, args.out))


if __name__ == "__main__":
    main()
