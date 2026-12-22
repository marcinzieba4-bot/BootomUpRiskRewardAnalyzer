"""Issuer excerpts and classifications. The generator verifies each in its own submission."""

# Keyed to the year of the 10-K filing (FY end is the previous December).
RISKS = {
    2007: (
        'The resulting pressure on the price of services provided by us may result in reduced revenues and reduction of profits',
        'Track price pressure as voice customers switch providers.',
    ),
    2008: (
        'Accordingly, our competitors may be able to offer services at lower prices',
        'Compare retention with network spending as prices fall.',
    ),
    2009: (
        'could negatively affect the affordability of and demand for some of our products and services',
        'Watch customers reducing discretionary services in a downturn.',
    ),
    2010: (
        'could negatively affect the affordability of and demand for some of our products and services',
        'Check wireless retention and demand for new connections.',
    ),
    2011: (
        'an increased number of our consumer and business customers that are unable to pay for services',
        'Watch collection losses and customer turnover.',
    ),
    2012: (
        'an increased number of our consumer and business customers that are unable to pay for services',
        'Check credit losses against new service revenue.',
    ),
    2013: (
        'an increased number of our consumer and business customers that are unable to pay for services',
        'Track bad debt as device subsidies and pricing change.',
    ),
    2014: (
        'business customers that we serve may delay purchasing decisions',
        'Check enterprise spending and contract renewals.',
    ),
    2015: (
        'delay full implementation of service offerings or reduce their use of services',
        'Track business usage and the cost of funding the network.',
    ),
    2016: (
        'business customers that we serve may delay purchasing decisions',
        'Compare subscriber gains with the cost of equipment.',
    ),
    2017: (
        'delay full implementation of service offerings or reduce their use of services',
        'Compare wireline volume losses with new wireless connections.',
    ),
    2018: (
        'could negatively affect the affordability of and demand for some of our products and services',
        'Track plan affordability and customer departures.',
    ),
    2019: (
        'The potential costs associated with these attacks could exceed the insurance coverage we maintain',
        'Monitor network security losses and insurance coverage.',
    ),
    2020: (
        'Cyber attacks against companies, including Verizon, have increased in frequency, scope and potential harm',
        'Check outage costs and customer retention in both segments.',
    ),
    2021: (
        'The development and maintenance of systems to prevent such attacks is costly',
        'Track network protection expense and service reliability.',
    ),
    2022: (
        'Cyber attacks against companies, including Verizon, have increased in frequency, scope and potential harm',
        'Watch operational disruption and the cost of restoring service.',
    ),
    2023: (
        'we could experience lower than expected revenues and earnings',
        'Compare wireless price increases with customer departures.',
    ),
    2024: (
        'If we are unable to compete effectively, we could experience lower than expected revenues and earnings',
        'Test the cost of handset promotions against retention.',
    ),
    2025: (
        'it could adversely affect our competitive position and market share',
        'Check if bundled broadband and mobile subscriptions reduce churn.',
    ),
    2026: (
        'If we are unable to successfully differentiate our services and products from our competitors',
        'Track additional mobile lines and fiber subscriptions against promotional costs.',
    ),
}


def profile(year):
    risk, monitor = RISKS[year]
    tv = None
    if year >= 2020:
        tv = 'shift from traditional linear video to OTT offerings'
    elif year == 2019:
        tv = 'shift from traditional linear video to over-the-top offerings'
    elif year == 2018:
        tv = 'shift from traditional linear video to over the top offerings'
    elif year == 2017:
        tv = 'launch of video streaming products and services'
    elif year >= 2015:
        tv = 'the use of over-the-top video and user generated content and data accelerates'
    return dict(fy=year - 1, quote=risk, monitor=monitor, video_quote=tv, substitution=year >= 2018)


# SEC filing date, quote to check, description. A completion and an announcement have separate dates.
EVENTS = {
    '2009-01-09': (
        'completed its acquisition of Alltel Corporation',
        'Alltel joins wireless. Subscriber and revenue growth can include purchased operations.',
    ),
    '2013-09-03': (
        'approximately $58.89 billion in cash',
        'The announced purchase of the remaining wireless stake entails cash and share consideration. The historical share base still applies.',
    ),
    '2014-02-21': (
        'issued 1,274,764,121 shares',
        'Verizon completed the purchase of Vodafone’s indirect 45% wireless interest. Wireless sales were already consolidated. Earnings attribution, interest and diluted shares change together.',
    ),
    '2014-12-08': (
        'short-term pressure on its wireless segment EBITDA',
        'The company warns that holiday promotions could pressure margins and earnings.',
    ),
    '2016-04-01': (
        'completes sale of landline assets in California, Florida and Texas',
        'The Frontier landline sale changes wireline comparisons. Verizon shareholders receive no new stock from this sale.',
    ),
    '2017-07-27': (
        'sale of certain data centers',
        'The sale of data centers and the acquisition of Yahoo affect year-ago comparisons.',
    ),
    '2019-06-18': (
        'recasts the financial and operating results',
        'The new Consumer and Business groups reorganize the network businesses by customer.',
    ),
    '2021-11-23': (
        'of TracFone Wireless, Inc.',
        'TracFone expands the prepaid base. The issue of new shares enters the weighted average as reported.',
    ),
    '2024-09-05': (
        'Verizon Reaffirms Full-Year 2024 Guidance',
        'Verizon agreed to acquire Frontier and reaffirmed its outlook. Projections exclude unclosed operations.',
    ),
    '2026-01-20': (
        'completed the previously announced acquisition of Frontier Communications Parent',
        'Frontier joins the business. Consolidated growth can include newly acquired fiber operations.',
    ),
    '2026-06-29': (
        'severance charge in the range of $350 million to $450 million',
        'Verizon disclosed expected second-quarter severance charges. The notice gives no new annual EPS range.',
    ),
}
# Board dividend declarations carried by an 8-K accepted before the close of the declaration day (accession: quote).
# Every other declaration has no time of day and enters the next trading session (the MRSH rule).
DIVIDEND_FILINGS = {
    '0001193125-17-069284': 'today declared a quarterly dividend of 57.75 cents per outstanding share',
    '0001193125-26-030578': 'declared a quarterly dividend of $0.7075 on each outstanding share of common stock',
}
# FY2010 before the comparable $2.08 (2011-01-28): reported EPS and the special items Verizon listed by quarter.
# The listed items ($1.31 a share) exceed reported EPS ($0.90), the AAPL FY2002 test of method r2.
DISTORTED = dict(
    fy=2010,
    reported_eps=0.90,
    recast=(
        '2011-01-21',
        [
            'Earnings (Loss) Per Share, Reported | 0.54 | 0.58 | 0.39 | 0.22 | 0.16 | (0.42',
            'Adjusted Earnings Per Share* | 0.60 | 0.60 | 0.56 | 0.50 | 0.55 | 0.57 | 0.55',
        ],
    ),
    release=(
        '2011-01-25',
        [
            'Verizon reported 90 cents in 2010 EPS',
            '93 cents in diluted earnings per share (EPS), including 39 cents per share in net non-operational gains',
        ],
    ),
    quarters=[
        dict(quarter='Q1 FY2010', reported=0.16, before_items=0.55, source='R20110121'),
        dict(quarter='Q2 FY2010', reported=-0.42, before_items=0.57, source='R20110121'),
        dict(quarter='Q3 FY2010', reported=0.23, before_items=0.55, source='R20110121'),
        dict(quarter='Q4 FY2010', reported=0.93, items=-0.39, source='Q4_2010'),
    ],
    note=(
        'Reported EPS $0.90. The special items Verizon listed for the four quarters total $1.31 a share '
        '(Q1 $0.39, Q2 $0.99, Q3 $0.32, Q4 net gains of $0.39), more than the reported figure, so the year is '
        'distorted (the AAPL FY2002 test) until a full-year figure without them is published.'
    ),
)
DISTRIBUTIONS = {
    '2006-11-17': ('2006-11-20', 'Idearc', 'includes the Idearc Stock Dividend'),
    '2008-03-31': ('2008-04-01', 'FairPoint', 'FairPoint Communications'),
    '2010-07-01': ('2010-07-02', 'Frontier', 'New Communications Holdings Inc.'),
}

# Filings whose EPS for earlier fiscal years excludes a distributed business (owner decision 6, 2026-12-22; r2,
# "A distribution of a business"). Filing day: (distribution, ledger source key, fiscal years, verbatim strings).
# Verizon never recast earlier years for FairPoint.
RECASTS = {
    '2007-01-29': (
        'Idearc',
        'Q4_2006',
        [2005, 2006],
        (
            'Verizon’s adjusted earnings from continuing operations (non-GAAP) exclude income from directories '
            'publishing, Verizon Dominicana and PRT, and were 52 cents per share for the fourth quarter 2006 and $2.06 per '
            'share for the full year.',
            'Discontinued operations include Verizon’s former directory publishing unit, which was spun-off to '
            'shareholders in the fourth quarter 2006',
            'Diluted Adjusted Earnings per Common Share (3) (4) Income before discontinued operations | .52 | .51 | 2.0 | '
            '2.06 | 2.07',
        ),
    ),
    '2011-01-27': (
        'Frontier',
        'G20110127',
        [2010],
        (
            'On a comparable and adjusted basis (non-GAAP, adjusting for non-operational items and removing impacts from '
            'businesses since divested), 2010 EPS was $2.08.',
            'the spinoff to Frontier of local exchange and related landline assets in 14 states, effective on July 1, 2010',
        ),
    ),
}


# Each tuple gives the guide year, one or more verbatim strings, the applied
# numeric basis and the distinction between consolidated and divisional forecasts.
GUIDES = {
    '2007-01-31': (
        2007,
        ['operating income growth of at least 10 percent'],
        {},
        'The operating income target gives neither an operating margin nor EPS.',
    ),
    '2008-03-13': (
        2008,
        ['strong revenue growth trends in 2007 will continue'],
        {},
        'Management describes consolidated growth in words. The wireless margin target excludes wireline.',
    ),
    '2009-01-12': (
        2009,
        ['expects to increase consolidated revenues'],
        {},
        'Management expects growth in revenue and continuing earnings without a numeric range.',
    ),
    '2010-01-08': (
        2009,
        ['13 to 15 cents lower than 2008 adjusted EPS of $2.54'],
        dict(eps_range=[2.39, 2.41]),
        'Preliminary full-year adjusted EPS is 13–15 cents below the prior $2.54.',
    ),
    '2010-07-27': (
        2010,
        ['approximately 5 to 10 percent higher than the adjusted base of $1.01'],
        {},
        'The outlook covers the second half on a divestiture-adjusted base. No full-year EPS range.',
    ),
    '2010-10-22': (
        2010,
        ['approximately 5 percent to 10 percent greater than $1.01'],
        {},
        'The high end comment refers to second-half earnings excluding divested properties.',
    ),
    '2011-01-27': (
        2011,
        [
            'in the range of 4 percent to 8 percent in 2011',
            'Adjusted EPS | 0.54 | 0.55 | 0.51 | 0.48 | 2.08',
            'growth of 5 percent to 8 percent in 2011',
            'Consolidated Adjusted Operating Revenues | 104,426 | 102,511',
        ],
        dict(eps_growth=[5, 8], eps_base=2.08, revenue_growth=[4, 8], revenue_base_m=104426),
        'Use the comparable revenue and adjusted EPS bases excluding divestitures.',
    ),
    '2012-01-24': (
        2012,
        ['$2.40 to $2.61'],
        dict(eps_range=[2.40, 2.61]),
        'Use the stated adjusted EPS levels. Growth compares against a prior target.',
    ),
    '2014-02-24': (
        2014,
        ['targeting 4 percent consolidated revenue growth'],
        dict(revenue_growth=[4, 4]),
        'Consolidated target. The adjusted EBITDA margin outlook has no numeric operating-margin step.',
    ),
    '2015-01-22': (
        2015,
        ['Consolidated revenue growth of at least 4 percent'],
        dict(revenue_growth=[4, 4]),
        'The lower bound supplies a point estimate.',
    ),
    '2015-07-21': (
        2015,
        ['consolidated revenue growth of at least 3.0 percent', 'exclude revenue from AOL'],
        dict(revenue_growth=[3, 3]),
        'Lower bound excluding AOL. The bridge applies this to the prior year.',
    ),
    '2016-01-21': (
        2016,
        ['adjusted earnings to plateau'],
        {},
        'The earnings outlook describes a plateau without a numeric EPS range.',
    ),
    '2017-01-24': (
        2017,
        ['full-year 2017 consolidated adjusted EPS trends to be similar to consolidated revenue trends'],
        {},
        'Organic sales and adjusted earnings trends are qualitative.',
    ),
    '2018-01-23': (
        2018,
        ['Low single-digit percentage growth in adjusted EPS', '55 to 65 cent increase'],
        {},
        'The projected tax benefit is only one part of earnings. Underlying growth guidance is qualitative.',
    ),
    '2018-04-24': (
        2018,
        ['Low single-digit percentage growth in adjusted EPS'],
        {},
        'The earnings outlook gives no numerical range before the tax and accounting changes.',
    ),
    '2018-07-24': (
        2018,
        ['low-to-mid single-digit percentage rates'],
        {},
        'The updated revenue growth outlook is qualitative.',
    ),
    '2019-01-29': (
        2019,
        ['Low single-digit percentage growth in full-year consolidated revenues'],
        {},
        'Revenue growth and adjusted earnings guidance are qualitative.',
    ),
    '2019-04-23': (
        2019,
        ['expects low single-digit percentage growth in adjusted EPS'],
        {},
        'Raised adjusted earnings outlook, still qualitative and excluding the new lease standard.',
    ),
    '2019-10-25': (
        2019,
        ['Low single-digit percentage growth in adjusted 2019 EPS'],
        {},
        'Adjusted EPS growth is qualitative and excludes the lease standard.',
    ),
    '2020-01-30': (
        2020,
        ['Adjusted EPS growth (non-GAAP) of 2 to 4 percent'],
        dict(eps_growth=[2, 4], eps_base=4.81),
        'Apply growth to prior adjusted earnings. Consolidated revenue guidance is qualitative.',
    ),
    '2020-04-24': (
        2020,
        [
            'adjusted EPS growth (non-GAAP) of -2 to 2 percent',
            'withdrawing financial guidance related to Consolidated Revenues',
        ],
        dict(eps_growth=[-2, 2], eps_base=4.81),
        'Revenue outlook withdrawn. Revised adjusted EPS growth around a flat midpoint.',
    ),
    '2020-10-21': (
        2020,
        ['adjusted EPS growth (non-GAAP) of 0 to 2 percent'],
        dict(eps_growth=[0, 2], eps_base=4.81),
        'The fourth-quarter wireless service target covers only part of revenue.',
    ),
    '2021-01-26': (
        2021,
        ['$5.00 to $5.15'],
        dict(eps_range=[5, 5.15]),
        'The service and other revenue forecast excludes equipment.',
    ),
    '2021-07-21': (
        2021,
        ['$5.25 to $5.35'],
        dict(eps_range=[5.25, 5.35]),
        'Raised adjusted EPS. Service growth excludes equipment.',
    ),
    '2021-10-20': (
        2021,
        ['$5.35 to $5.40'],
        dict(eps_range=[5.35, 5.40]),
        'Raised adjusted EPS. Service growth excludes equipment.',
    ),
    '2022-01-25': (
        2022,
        ['$5.40 to $5.55'],
        dict(eps_range=[5.4, 5.55]),
        'Adjusted EPS now excludes acquisition-related amortization. Service growth excludes equipment.',
    ),
    '2022-04-22': (
        2022,
        ['lower end of the previously guided range of $5.40 to $5.55'],
        dict(eps_range=[5.4, 5.55]),
        'Lower end in words. Keep the numeric range.',
    ),
    '2022-07-22': (
        2022,
        ['$5.10 to $5.25'],
        dict(eps_range=[5.10, 5.25]),
        'Reduced adjusted EPS. Wireless and service growth exclude equipment.',
    ),
    '2023-01-24': (
        2023,
        ['$4.55 to $4.85'],
        dict(eps_range=[4.55, 4.85]),
        'Wireless service growth covers part of the company.',
    ),
    '2024-01-23': (
        2024,
        ['$4.50 to $4.70'],
        dict(eps_range=[4.50, 4.70]),
        'Wireless service revenue and adjusted EBITDA growth are separate targets.',
    ),
    '2025-01-24': (
        2025,
        ['growth of 0 to 3.0 percent'],
        dict(eps_growth=[0, 3], eps_base=4.59),
        'Apply the outlook to adjusted EPS before acquisition amortization.',
    ),
    '2025-07-21': (
        2025,
        ['Adjusted EPS5 growth of 1.0 percent to 3.0 percent'],
        dict(eps_growth=[1, 3], eps_base=4.59),
        'Raised adjusted EPS growth against the same prior-year base.',
    ),
    '2026-01-30': (
        2026,
        ['$4.90 to $4.95'],
        dict(eps_range=[4.9, 4.95]),
        'The outlook includes Frontier from closing. Mobility and broadband service growth is a partial measure.',
    ),
    '2026-04-27': (
        2026,
        ['$4.95 to $4.99'],
        dict(eps_range=[4.95, 4.99]),
        'Updated adjusted EPS. No consolidated growth range.',
    ),
    '2026-07-24': (
        2026,
        ['$4.99 to $5.04'],
        dict(eps_range=[4.99, 5.04]),
        'Updated adjusted EPS. Service growth is a partial measure.',
    ),
    '2026-10-26': (
        2026,
        ['$5.04 to $5.06'],
        dict(eps_range=[5.04, 5.06]),
        'Use dollar levels from the latest increase. Service growth is a partial measure.',
    ),
}
